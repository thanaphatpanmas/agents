#!/usr/bin/env python3
"""Check what a commit would hold, and stage it without secrets or generated files.

Usage:
  preflight.py REPO                 report only: the branch, what would be staged, what is left out
  preflight.py REPO --stage         stage every change except what is left out
  preflight.py REPO --restage       after a hook rewrote files, re-add only the paths already staged
  preflight.py REPO --staged-only   check the index as it is; it is never changed
  --include PATH         stage a generated, large or bulky path anyway (a folder ends with /)
  --allow-secret PATH    stage a path flagged as a secret, once the user says it is not a real one

Exit 1 means stop, and the output says why. A value that looks secret is never printed.
"""
import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

LARGE = 5 * 1024 * 1024  # bytes in one file
BULKY = 20_000  # lines added to one text file
SHOW = 200  # lines printed per list; the rest is counted
UNMERGED = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}
IN_PROGRESS = {"MERGE_HEAD": "merge", "rebase-merge": "rebase", "rebase-apply": "rebase",
               "CHERRY_PICK_HEAD": "cherry-pick", "REVERT_HEAD": "revert"}

TEMPLATE = re.compile(r"\.(example|sample|template|dist)(\.|$)", re.I)
SECRET_FILES = {".netrc", ".git-credentials", ".pgpass", ".htpasswd", "credentials.json"}
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".p8", ".jks", ".keystore", ".ppk", ".tfstate", ".tfstate.backup")
SECRET_JSON = re.compile(r"(service[-_]?account|client[-_]?secret).*\.json$")
SSH_KEYS = ("id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")
# Only new files count: a repo that already tracks dist/ meant to
GENERATED_DIRS = {
    "node_modules", "dist", "build", "target", "coverage", ".next", ".nuxt", ".svelte-kit", ".turbo",
    ".parcel-cache", ".cache", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv", "venv",
    ".tox", ".gradle", ".terraform", ".idea", ".nyc_output", ".dart_tool",
}
GENERATED_FILES = re.compile(
    r"^(\.DS_Store|Thumbs\.db|desktop\.ini|\.eslintcache)$"
    r"|\.(log(\.\d+)?|swp|swo|pyc|class|o|tsbuildinfo|sqlite3?|db|dump|rdb)$", re.I)
LOCKFILES = {
    "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "bun.lockb",
    "deno.lock", "cargo.lock", "poetry.lock", "uv.lock", "pipfile.lock", "gemfile.lock", "composer.lock",
    "go.sum", "flake.lock", "mix.lock", "pubspec.lock", "podfile.lock", "packages.lock.json", "gradle.lockfile",
}
MINIFIED = re.compile(r"\.min\.(js|css)$|\.map$", re.I)
DOCS = re.compile(r"\.(md|mdx|rst|adoc|txt)$", re.I)
TOKENS = [
    ("private key", re.compile(rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----")),
    ("AWS access key", re.compile(rb"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})")),
    ("GitLab token", re.compile(rb"\bglpat-[A-Za-z0-9_-]{20,}")),
    ("Slack token", re.compile(rb"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("Stripe key", re.compile(rb"\b[rs]k_(?:live|test)_[A-Za-z0-9]{16,}")),
    ("Google API key", re.compile(rb"\bAIza[0-9A-Za-z_-]{35}")),
    ("API key", re.compile(rb"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}")),
]
# Docs and templates are full of example values, so these two only run on other files
URL_LOGIN = re.compile(rb"\b[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:([^\s/@'\"]{3,})@[^\s/'\"]")
ASSIGNED = re.compile(rb"(?i)[a-z0-9_.-]*(?:password|passwd|secret|api[_-]?key|access[_-]?key|token)[a-z0-9_.-]*"
                      rb"['\"]?\s*[:=]\s*['\"]?([^\s'\"`,;]{12,})")


@dataclass
class Change:
    path: str
    status: str
    mode: str
    oid: str
    added: int = 0
    deleted: int = 0
    binary: bool = False
    size: int = 0


def stop(message):
    print(f"stop: {message}")
    sys.exit(1)


def git(repo, *args, env=None, data=None, check=True):
    result = subprocess.run(["git", "--no-optional-locks", "--literal-pathspecs", "-C", repo, *args],
                            input=data, capture_output=True, env=env)
    if check and result.returncode:
        stop(f"git {args[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result


def text(repo, *args):
    result = git(repo, *args, check=False)
    return result.stdout.decode().strip() if result.returncode == 0 else None


def encode(path):
    return path.encode("utf-8", "surrogateescape")


def decode(raw):
    return raw.decode("utf-8", "surrogateescape")


def shown(path):
    return encode(path).decode("utf-8", "replace").replace("\n", "\\n")


def paths_in(paths):
    return b"\0".join(map(encode, paths))


def status(repo):
    out = git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames").stdout
    return [(decode(item[:2]), decode(item[3:])) for item in out.split(b"\0") if item]


def staged(repo, env=None):
    """Every path the index changes against HEAD, with its blob, size class and line counts."""
    raw = git(repo, "diff", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev", env=env).stdout.split(b"\0")
    changes = {}
    for meta, path in zip(raw[0::2], raw[1::2]):
        _, mode, _, oid, state = decode(meta).split(" ")
        changes[decode(path)] = Change(decode(path), state[0], mode, oid)
    for item in git(repo, "diff", "--cached", "--numstat", "-z", "--no-renames", env=env).stdout.split(b"\0"):
        if item.count(b"\t") < 2:
            continue
        added, deleted, path = item.split(b"\t", 2)
        change = changes.get(decode(path))
        if change:
            change.binary = added == b"-"
            change.added, change.deleted = (0, 0) if change.binary else (int(added), int(deleted))
    blobs = [c for c in changes.values() if c.status != "D" and c.mode != "160000"]
    if blobs:
        out = git(repo, "cat-file", "--batch-check", data="".join(f"{c.oid}\n" for c in blobs).encode()).stdout
        for change, line in zip(blobs, out.decode().splitlines()):
            parts = line.split()
            change.size = int(parts[2]) if len(parts) == 3 else 0
    return changes


def contents(repo, changes):
    """Yield (change, bytes) for each text blob small enough to read."""
    wanted = [c for c in changes if not c.binary and c.status != "D" and c.mode != "160000" and c.size <= LARGE]
    if not wanted:
        return
    with subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        for change in wanted:
            proc.stdin.write(f"{change.oid}\n".encode())
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            size = int(header[2]) if len(header) == 3 else 0
            data = proc.stdout.read(size)
            proc.stdout.read(1)
            yield change, data
        proc.stdin.close()


def secret_name(name):
    lower = name.lower()
    if TEMPLATE.search(lower):
        return False
    if lower == ".env" or lower.startswith(".env."):
        return True
    if lower.startswith(SSH_KEYS):
        return not lower.endswith(".pub")
    return lower in SECRET_FILES or lower.endswith(SECRET_SUFFIXES) or bool(SECRET_JSON.search(lower))


def plausible(value):
    # A real value mixes letters and digits; ${VAR}, <placeholder>, #selector and calls are not values
    return (value[:1] not in b"$<{%[(#./" and b"(" not in value
            and re.search(rb"[A-Za-z]", value) is not None and re.search(rb"\d", value) is not None)


def secret_in(path, data):
    """The kind of the first secret-looking value and its line, never the value itself."""
    found = [(m.start(), kind) for kind, pattern in TOKENS if (m := pattern.search(data))]
    name = path.rsplit("/", 1)[-1]
    if not DOCS.search(name) and not TEMPLATE.search(name):
        login = next((m for m in URL_LOGIN.finditer(data) if m.group(1)[:1] not in b"$<{%"), None)
        if login:
            found.append((login.start(), "login in a URL"))
        assigned = next((m for m in ASSIGNED.finditer(data) if plausible(m.group(1))), None)
        if assigned:
            found.append((assigned.start(), "password or token"))
    if not found:
        return None
    start, kind = min(found)
    line = data.count(b"\n", 0, start) + 1
    return f"{kind}, line {line}"


class Repo:
    def __init__(self, path):
        top = text(path, "rev-parse", "--show-toplevel")
        if top is None:
            stop(f"not a git repository: {path}")
        self.path = top
        self.has_head = text(top, "rev-parse", "-q", "--verify", "HEAD") is not None
        self._dirs = {}

    def tracks_dir(self, prefix):
        if prefix not in self._dirs:
            self._dirs[prefix] = self.has_head and bool(text(self.path, "ls-tree", "--name-only", "HEAD", "--", prefix))
        return self._dirs[prefix]

    def name_reasons(self, path, new):
        """Reasons known from the path alone. Deletions and files already tracked are never generated."""
        name = path.rsplit("/", 1)[-1]
        reasons = []
        if secret_name(name):
            reasons.append(("secret", "file name"))
        if new:
            parts = path.split("/")
            folder = next((i for i, part in enumerate(parts[:-1]) if part in GENERATED_DIRS
                           and not self.tracks_dir("/".join(parts[:i + 1]))), None)
            if folder is not None:
                reasons.append(("generated", "/".join(parts[:folder + 1]) + "/"))
            elif GENERATED_FILES.search(name):
                reasons.append(("generated", path))
        return reasons

    def add(self, paths, env=None):
        if paths:
            git(self.path, "add", "-A", "--pathspec-from-file=-", "--pathspec-file-nul", env=env, data=paths_in(paths))

    def unstage(self, paths, env=None):
        if paths:
            git(self.path, "reset", "-q", "--pathspec-from-file=-", "--pathspec-file-nul", env=env, data=paths_in(paths))


def size_on_disk(repo, path):
    try:
        return os.lstat(Path(repo, path)).st_size
    except OSError:
        return 0


def lfs_paths(repo, paths):
    if not paths:
        return set()
    out = git(repo, "check-attr", "-z", "--stdin", "filter", data=paths_in(paths) + b"\0").stdout.split(b"\0")
    return {decode(p) for p, _, value in zip(out[0::3], out[1::3], out[2::3]) if value == b"lfs"}


def content_reasons(repo, changes):
    reasons = {}
    for change in changes.values():
        if change.status == "D" or change.mode == "160000":
            continue
        name = change.path.rsplit("/", 1)[-1].lower()
        if name in LOCKFILES:
            continue
        if change.size > LARGE:
            reasons.setdefault(change.path, []).append(("large", f"{change.size / 1024 / 1024:.1f} MB"))
        elif not change.binary and change.added >= BULKY:
            reasons.setdefault(change.path, []).append(("bulky", f"{change.added:,} lines added"))
    for change, data in contents(repo, changes.values()):
        found = secret_in(change.path, data)
        if found:
            reasons.setdefault(change.path, []).append(("secret", found))
    return reasons


def blocking(path, reasons, include, allow):
    """The reasons still holding the path back after the user's answers."""
    def answered(kind):
        if kind == "secret":
            return path in allow
        return any(path == item or (item.endswith("/") and path.startswith(item)) for item in include)
    return [(kind, detail) for kind, detail in reasons if not answered(kind)]


def print_list(title, lines):
    print(f"{title}:")
    for line in lines[:SHOW]:
        print(f"  {line}")
    if len(lines) > SHOW:
        print(f"  ... and {len(lines) - SHOW} more")


def print_staged(title, changes, names_only):
    added = sum(c.added for c in changes.values())
    deleted = sum(c.deleted for c in changes.values())
    lines = []
    for change in changes.values():
        if change.binary:
            size = f"binary {change.size / 1024:.0f} KB" if change.status != "D" else "binary"
        else:
            size = " ".join(n for n in (f"+{change.added}" * bool(change.added),
                                        f"-{change.deleted}" * bool(change.deleted)) if n)
        mark = "  (names only)" if change.path in names_only else ""
        lines.append(f"{change.status}  {shown(change.path)}  {size}{mark}".rstrip())
    print_list(f"{title} ({len(changes)} paths, +{added} -{deleted})", lines)


def print_held(title, held):
    groups = {}
    for path, reasons in held.items():
        for kind, detail in reasons:
            key = (kind, detail if kind == "generated" else path, "" if kind == "generated" else detail)
            groups[key] = groups.get(key, 0) + 1
    lines = []
    for (kind, key, detail), count in groups.items():
        if kind == "generated":
            lines.append(f"{shown(key)}  generated" + (f": {count} new files" if key.endswith("/") else ""))
        else:
            lines.append(f"{shown(key)}  {kind}: {detail}")
    print_list(title, lines)
    print("  answers: leave out (default), add to .gitignore, --include PATH (a folder ends with /),"
          " or for a secret --allow-secret PATH once the user says it is not a real one")


def diff_command(repo, names_only):
    excludes = " ".join(shlex.quote(f":(exclude,literal){p}") for p in sorted(names_only))
    return f"git -C {shlex.quote(repo)} diff --cached" + (f" -- . {excludes}" if excludes else "")


def names_only_of(changes, include):
    return {p for p, c in changes.items()
            if p.rsplit("/", 1)[-1].lower() in LOCKFILES or MINIFIED.search(p)
            or (c.status != "D" and any(p == i or (i.endswith("/") and p.startswith(i)) for i in include))}


def check_index(repo, include, allow):
    changes = staged(repo.path)
    if not changes:
        stop("nothing is staged")
    entries = {path: xy for xy, path in status(repo.path)}
    held = {}
    for path, change in changes.items():
        if change.status != "D":
            held[path] = repo.name_reasons(path, change.status == "A")
    for path, reasons in content_reasons(repo.path, changes).items():
        held.setdefault(path, []).extend(reasons)
    held = {p: r for p, r in ((p, blocking(p, r, include, allow)) for p, r in held.items()) if r}
    names_only = names_only_of(changes, include)
    print_staged("staged", {p: c for p, c in changes.items() if p not in held}, names_only)
    unstaged = sum(1 for path, xy in entries.items() if xy[1] != " ")
    if unstaged:
        print(f"not staged, and stays out: {unstaged} paths")
    if held:
        print_held("blocked: the index holds these, and nothing was changed", held)
        sys.exit(1)
    print(f"read the diff: {diff_command(repo.path, names_only)}")


def main():
    parser = argparse.ArgumentParser(description="Check what a commit would hold, and stage it safely.")
    parser.add_argument("repo")
    mode = parser.add_mutually_exclusive_group()
    for flag in ("--stage", "--restage", "--staged-only"):
        mode.add_argument(flag, dest="mode", action="store_const", const=flag[2:])
    parser.add_argument("--include", action="append", default=[], metavar="PATH")
    parser.add_argument("--allow-secret", action="append", default=[], metavar="PATH")
    args = parser.parse_args()

    repo = Repo(args.repo)
    branch = text(repo.path, "symbolic-ref", "-q", "--short", "HEAD")
    if not branch:
        stop("HEAD is detached: check out a branch first")
    for marker, operation in IN_PROGRESS.items():
        if Path(repo.path, text(repo.path, "rev-parse", "--git-path", marker)).exists():
            stop(f"a {operation} is in progress: finish or abort it first")
    entries = status(repo.path)
    if any(xy in UNMERGED for xy, _ in entries):
        stop("there are unmerged paths: resolve them first")
    print(f"repo: {repo.path}\nbranch: {branch}" + ("" if repo.has_head else " (no commits yet)"))
    if args.mode == "staged-only":
        return check_index(repo, args.include, args.allow_secret)
    if not entries:
        stop("nothing to commit: the working tree is clean")

    index_paths = {path for xy, path in entries if xy[0] not in " ?"}
    candidates = [path for xy, path in entries if args.mode != "restage" or path in index_paths]
    if not candidates:
        stop("nothing is staged to add again")
    new = {path for xy, path in entries if xy == "??" or xy[0] == "A"}
    held = {}
    for path in candidates:
        if os.path.lexists(Path(repo.path, path)):
            reasons = blocking(path, repo.name_reasons(path, path in new), args.include, args.allow_secret)
            if reasons:
                held[path] = reasons
    # Hashing a huge file only to learn it is huge would write it into .git; LFS files stage as small pointers
    big = [p for p in candidates if p not in held and size_on_disk(repo.path, p) > LARGE]
    for path in set(big) - lfs_paths(repo.path, big):
        reasons = blocking(path, [("large", f"{size_on_disk(repo.path, path) / 1024 / 1024:.1f} MB")],
                           args.include, args.allow_secret)
        if reasons:
            held[path] = reasons
    # git add fails on a deletion that is already staged, and it needs nothing more
    gone = {path for xy, path in entries if xy[0] == "D" and not os.path.lexists(Path(repo.path, path))}
    to_add = [p for p in candidates if p not in held and p not in gone]

    # Stage into a copy of the index first, so the checks read exactly what the commit would hold
    with tempfile.TemporaryDirectory() as scratch:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(scratch, "index"))}
        index = Path(repo.path, text(repo.path, "rev-parse", "--git-path", "index"))
        if index.exists():
            # With its own timestamp, git can tell a file edited in the same instant as the index was written
            shutil.copy2(index, env["GIT_INDEX_FILE"])
        repo.add(to_add, env)
        repo.unstage([p for p in held if p in index_paths], env)
        changes = staged(repo.path, env)
    for path, reasons in content_reasons(repo.path, changes).items():
        reasons = blocking(path, reasons, args.include, args.allow_secret)
        if reasons:
            held.setdefault(path, []).extend(reasons)
    final = {p: c for p, c in changes.items() if p not in held}
    names_only = names_only_of(final, args.include)

    if not args.mode:
        print_staged("would stage", final, names_only)
        if held:
            print_held("would leave out", held)
        partly = index_paths and any(xy[1] != " " for xy, _ in entries)
        if partly:
            print(f"partly staged: {len(index_paths)} paths are staged and others are not;"
                  " ask whether to commit only the staged part (--staged-only) unless the request says")
        return
    if not final:
        if held:
            print_held("left out", held)
        stop("nothing left to commit once the held paths are left out")

    repo.add([p for p in to_add if p not in held])
    repo.unstage([p for p in held if p in index_paths or p in changes])
    now = staged(repo.path)
    moved = sorted({p for p, c in final.items() if p not in now or now[p].oid != c.oid}
                   | {p for p in now if p not in final})
    if moved:
        repo.unstage(moved)
        stop("changed while being checked, so unstaged: " + ", ".join(map(shown, moved)) + "; run again")
    print_staged("staged", final, names_only)
    if held:
        print_held("left out, ask the user", held)
    print(f"read the diff: {diff_command(repo.path, names_only)}")


if __name__ == "__main__":
    main()
