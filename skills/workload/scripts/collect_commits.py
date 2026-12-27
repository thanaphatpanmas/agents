#!/usr/bin/env python3
"""Group the user's git commits by work day for writing a workload timesheet.

Usage:
  collect_commits.py --since 2026-10-12 --until 2026-10-18 [--repo PATH_OR_NAME ...] [--author TEXT ...]

--repo takes a path, or a project name that is looked up as a git repo under the home folder.
Without --author, a commit counts when its author name or email is exactly the repo's
git config user.name or user.email. Each --author is plain text found anywhere in
"Name <email>", ignoring case.
Commits made before 05:00 count toward the previous day (late-night work).
"""
import argparse
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from find_repo import resolve_repo

LATE_NIGHT_CUTOFF_HOUR = 5
# Common code-layout directory names across ecosystems; they say where code lives, not which feature it is
NOISE_DIRS = {
    # repo / source roots
    "packages", "apps", "libs", "lib", "src", "app", "source", "main", "internal", "pkg", "cmd",
    # feature grouping
    "features", "modules", "domain", "domains",
    # UI layers
    "components", "pages", "views", "screens", "layouts", "routes", "router", "hooks",
    "store", "stores", "styles", "assets", "public", "static", "templates",
    # backend layers
    "controllers", "handlers", "services", "repositories", "models", "entities",
    "schemas", "dto", "dtos", "middleware", "api",
    # shared code
    "utils", "helpers", "types", "interfaces", "constants",
    # i18n
    "locales", "i18n", "translations",
    # tests
    "test", "tests", "__tests__", "spec", "specs", "fixtures", "mocks", "__mocks__",
    # misc
    "scripts", "screenshots", "images",
}
# Attribution trailers say who helped, not what was done
TRAILER = re.compile(r"(co-authored-by|signed-off-by):", re.IGNORECASE)
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
NUMSTAT = re.compile(r"(\d+|-)\t(\d+|-)\t(.+)")


def git(repo, *args):
    """stdout of a git command, or None when it fails."""
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def log_records(repo, *args):
    """Yield one git log record at a time, so a long history is never held whole."""
    with subprocess.Popen(["git", "-C", str(repo), "log", *args], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, encoding="utf-8", errors="replace") as proc:
        record = []
        for line in proc.stdout:
            # Every record starts a line with \x1e; body and numstat lines never do
            if line.startswith("\x1e") and record:
                yield "".join(record)
                record = []
            record.append(line)
        if record:
            yield "".join(record)
        error = proc.stderr.read().strip()
    if proc.returncode:
        sys.exit(f"git log failed in {repo}: {error}")


def area_of(path):
    # numstat writes a rename as "dir/{old => new}/file" or "old => new"; the work is at the new path
    path = re.sub(r"\{[^{}]* => ([^{}]*)\}", r"\1", path).split(" => ")[-1]
    parts = [p for p in Path(path).parent.parts if p.lower() not in NOISE_DIRS]
    if not parts:
        return Path(path).name
    return "/".join(parts)


def identity(repo, authors):
    """The --author filters for git, and a check for exactly the user's own name or email."""
    if authors:
        return authors, lambda name, email: True
    name, email = git(repo, "config", "user.name"), git(repo, "config", "user.email")
    if not name and not email:
        sys.exit(f"No git user.name or user.email in {repo}; pass --author")
    return [v for v in (name, email) if v], \
        lambda n, e: n == name or (email is not None and e.lower() == email.lower())


def read_commits(repo, authors, since, until):
    patterns, is_user = identity(repo, authors)
    # The stash ref holds uncommitted work, not commits. --since checks the committer date, which is never
    # earlier than the author date, so it only bounds the search; the range itself is applied below
    records = log_records(
        repo, "--exclude=refs/stash", "--all", "--no-merges", "--fixed-strings", "--regexp-ignore-case",
        *(f"--author={p}" for p in patterns), f"--since={since.isoformat()}",
        "--date=iso-strict", "--numstat", "--pretty=format:%x1e%H%x09%ad%x09%an%x09%ae%x09%s%x1f%b%x1f",
    )
    for record in records:
        header, body, numstat = record[1:].split("\x1f", 2)
        sha, when, name, email, subject = header.split("\t", 4)
        if not is_user(name, email):
            continue
        # Commits may carry any timezone (e.g. UTC "Z"); the work day is the user's local day
        when = datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone()
        # Author date, not committer date: a rebase days later must not move the work out of its week
        if not since <= when < until:
            continue
        commit = {
            "sha": sha, "subject": subject, "when": when,
            "body": [line for line in body.splitlines() if line.strip() and not TRAILER.match(line)],
            "added": 0, "deleted": 0,
            "areas": Counter(),
        }
        for line in numstat.splitlines():
            m = NUMSTAT.match(line)
            if not m:
                continue
            added = int(m[1]) if m[1] != "-" else 0
            deleted = int(m[2]) if m[2] != "-" else 0
            commit["added"] += added
            commit["deleted"] += deleted
            commit["areas"][area_of(m[3])] += added + deleted or 1
        yield commit


def work_day(when):
    if when.hour < LATE_NIGHT_CUTOFF_HOUR:
        return (when - timedelta(days=1)).date()
    return when.date()


def labels(tops):
    """Folder names, with the parent folder added where two repos share one."""
    names = Counter(top.name for top in tops)
    return {top: top.name if names[top.name] == 1 else f"{top.parent.name}/{top.name}" for top in tops}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", required=True, type=date.fromisoformat)
    parser.add_argument("--until", required=True, type=date.fromisoformat, help="inclusive")
    parser.add_argument("--repo", action="append", default=[], help="path or project name; repeatable; default: cwd")
    parser.add_argument("--author", action="append", default=[],
                        help="repeatable; default: git config user.name and user.email of each repo")
    args = parser.parse_args()

    # Widen the window so late-night commits land on the right day
    since = (datetime.combine(args.since, datetime.min.time()) + timedelta(hours=LATE_NIGHT_CUTOFF_HOUR)).astimezone()
    until = (datetime.combine(args.until + timedelta(days=1), datetime.min.time()) + timedelta(hours=LATE_NIGHT_CUTOFF_HOUR)).astimezone()

    tops = []
    for value in args.repo or ["."]:
        path = resolve_repo(value) if args.repo else Path(".")
        top = git(path, "rev-parse", "--show-toplevel")
        if top is None:
            sys.exit(f"Not a git repository: {value}")
        top = Path(top).resolve()
        if top not in tops:  # the same repo named twice, e.g. by name and by path
            tops.append(top)
    label = labels(tops)

    by_day, seen_shas = defaultdict(list), set()
    for top in tops:
        seen, found, copies = set(), 0, 0
        for c in read_commits(top, args.author, since, until):
            # A clone or worktree of the same repo holds the very same commit; a rebased or cherry-picked
            # copy on another branch of this repo has a new hash but the same subject and author time
            key = (c["subject"], c["when"])
            if c["sha"] in seen_shas or key in seen:
                copies += 1
                continue
            seen_shas.add(c["sha"])
            seen.add(key)
            found += 1
            c["repo"] = label[top]
            by_day[work_day(c["when"])].append(c)
        who = ", ".join(args.author) if args.author else "git config user.name or user.email"
        print(f"# {label[top]}  {top}  author: {who}  {found} commits"
              + (f", {copies} copies skipped" if copies else ""))

    day = args.since
    while day <= args.until:
        commits = sorted(by_day.get(day, []), key=lambda c: c["when"])
        print(f"## {day.strftime('%d/%m/%Y')} {WEEKDAYS[day.weekday()]}"
              + ("" if commits else "  (no commits)"))
        for c in commits:
            late = " late-night" if c["when"].date() != day else ""
            areas = ", ".join(a for a, _ in c["areas"].most_common(3))
            print(f"- {c['when'].strftime('%H:%M')}{late} [{c['repo']}] {c['sha'][:8]} {c['subject']}"
                  f"  (+{c['added']}/-{c['deleted']})  areas: {areas}")
            for line in c["body"]:
                print(f"    {line}")
        day += timedelta(days=1)


if __name__ == "__main__":
    main()
