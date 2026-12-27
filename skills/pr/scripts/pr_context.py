#!/usr/bin/env python3
"""Print, as JSON, what the pr skill needs to open a PR/MR for the current branch.

Usage:
  pr_context.py REPO [--base BRANCH]

Reports the branch and its push state, the remote and its hosting platform, whether
gh/glab are installed and logged in for that host, PR/MR templates, and the base branch.
Without --base, the base is read from the commit graph: the remote branch that HEAD has
the fewest commits beyond, so a stacked branch (feature-b on feature-a on dev) gets
feature-a, and a branch cut from dev gets dev while dev is ahead of main. From a
long-lived branch (main, dev, uat, prod...) only other long-lived branches are offered,
always marked ambiguous, since promotion order (dev -> main -> prod) is a team choice.
With --base, only that branch is checked. A failing git command stops the script, so an
error never reads as a clean worktree or a pushed branch.
Run `git fetch --prune <remote>` first so remote branches are current.
"""
import heapq
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

# Long-lived branches win a tie over feature branches cut from the same commit.
INTEGRATION_BRANCHES = (
    "main", "master", "develop", "dev", "development",
    "staging", "test", "testing", "uat", "release", "prod", "production",
)
MAX_CANDIDATES = 5
IN_PROGRESS = {
    "MERGE_HEAD": "merge",
    "rebase-merge": "rebase",
    "rebase-apply": "rebase",
    "CHERRY_PICK_HEAD": "cherry-pick",
    "REVERT_HEAD": "revert",
}
TEMPLATE_PATHSPECS = [
    f":(icase,glob){path}" for path in (
        "pull_request_template.md", ".github/pull_request_template.md", "docs/pull_request_template.md",
        ".github/pull_request_template/*.md", ".gitlab/merge_request_templates/*.md",
    )
]
AHEAD_BEHIND = "%(ahead-behind:HEAD)"  # git 2.41+: counts every branch in one pass


def git(repo, *args):
    """Run git in repo; return stdout, or None when the command fails."""
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def required(repo, *args):
    """Like git(), for commands that must work: a failure stops the script."""
    out = git(repo, *args)
    if out is None:
        sys.exit(f"git {args[0]} failed in {repo}")
    return out


def lines(repo, *args):
    """Yield git's output one line at a time, so a remote with thousands of branches is never held whole."""
    with subprocess.Popen(["git", "-C", repo, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="surrogateescape") as proc:
        for line in proc.stdout:
            yield line.rstrip("\n")
        error = proc.stderr.read().strip()
    if proc.returncode:
        sys.exit(f"git {args[0]} failed in {repo}: {error}")


def parse_remote(url):
    """Host and project path from an https or ssh remote URL, without credentials."""
    scp = re.match(r"^(?:[^@/]+@)?([^:/]+):(?!//)(.+)$", url)
    if scp and "://" not in url:
        host, path = scp.groups()
    else:
        parts = urlsplit(url)
        host, path = parts.hostname or "", parts.path
    path = re.sub(r"\.git$", "", path.strip("/"))
    return host, path


def cli_status(tool, host):
    if not shutil.which(tool):
        return {"installed": False, "authenticated": False}
    try:
        result = subprocess.run(
            [tool, "auth", "status", "--hostname", host], capture_output=True, text=True, timeout=30
        )
        authenticated = result.returncode == 0
    except subprocess.TimeoutExpired:
        authenticated = None
    return {"installed": True, "authenticated": authenticated}


def detect_platform(host, cli):
    if host == "github.com":
        return "github"
    if host == "gitlab.com":
        return "gitlab"
    # Self-hosted: trust whichever CLI is logged in to this host, then the host name.
    if cli["gh"]["authenticated"]:
        return "github"
    if cli["glab"]["authenticated"]:
        return "gitlab"
    if "github" in host:
        return "github"
    if "gitlab" in host:
        return "gitlab"
    return "unknown"


def pick_remote(repo, branch):
    remotes = required(repo, "remote").split()
    configured = git(repo, "config", f"branch.{branch}.remote")
    if configured in remotes:
        return configured
    if "origin" in remotes:
        return "origin"
    return remotes[0] if len(remotes) == 1 else None


def default_branch(repo, remote):
    head = git(repo, "symbolic-ref", "--short", f"refs/remotes/{remote}/HEAD")
    if head:
        return head.removeprefix(f"{remote}/")
    for name in ("main", "master"):
        if git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/{remote}/{name}"):
            return name
    return None


def ahead_behind(repo, ref):
    """(commits only in HEAD, commits only in ref)."""
    behind, ahead = (int(n) for n in required(repo, "rev-list", "--left-right", "--count", f"{ref}...HEAD").split())
    return ahead, behind


def counts_in_one_pass(repo):
    return git(repo, "for-each-ref", "--count=1", f"--format={AHEAD_BEHIND}") is not None


def remote_branches(repo, remote):
    """Yield (name, ahead, behind) for each branch on the remote."""
    prefix = f"refs/remotes/{remote}/"
    if counts_in_one_pass(repo):
        for line in lines(repo, "for-each-ref", f"--format=%(refname)%00{AHEAD_BEHIND}", prefix):
            ref, counts = line.split("\0")
            only_ref, only_head = counts.split()
            yield ref[len(prefix):], int(only_head), int(only_ref)
        return
    for ref in lines(repo, "for-each-ref", "--format=%(refname)", prefix):
        yield (ref[len(prefix):], *ahead_behind(repo, ref))


def rank_bases(repo, remote, branch, default, long_lived):
    """The closest few remote branches this one could target, and how many could at all."""
    total = 0

    def candidates():
        nonlocal total
        for name, ahead, behind in remote_branches(repo, remote):
            # ahead == 0: the branch already holds everything here (merged, or stacked on top of it).
            if name in ("HEAD", branch) or ahead == 0:
                continue
            rank = 0 if name == default else 1 if name in INTEGRATION_BRANCHES else 2
            # From a long-lived branch, feature branches left on the remote after merging are not targets.
            if long_lived and rank == 2:
                continue
            total += 1
            yield {"branch": name, "ahead": ahead, "behind": behind, "rank": rank}

    # Fewest commits beyond wins; on a tie, long-lived branches beat feature branches,
    # then the one whose tip is nearest the fork point (dev contains main, but a branch cut from main sits on main).
    best = heapq.nsmallest(MAX_CANDIDATES, candidates(),
                           key=lambda c: (c["ahead"], c["rank"] == 2, c["behind"], c["rank"], c["branch"]))
    return best, total


def suggest_base(candidates, total):
    if not candidates:
        return None, "no remote branch is behind this branch: it is already merged or has no commits of its own", False
    best = candidates[0]
    # As close and of the same kind (long-lived or feature): unless exactly one of them still sits at the
    # fork point (dev == main, two stacked parents on one commit, or all moved on), the graph can't tell.
    tied = [c for c in candidates if c["ahead"] == best["ahead"] and (c["rank"] == 2) == (best["rank"] == 2)]
    ambiguous = len(tied) > 1 and sum(c["behind"] == 0 for c in tied) != 1
    reason = (
        f"{best['ahead']} commit(s) here are not on {best['branch']}, "
        f"the fewest of {total} remote branches"
    )
    if ambiguous:
        reason += f"; tied with {', '.join(c['branch'] for c in tied if c is not best)}"
    return best["branch"], reason, ambiguous


def named_base(repo, remote, branch, base):
    """The base the user named, checked; the graph is not searched."""
    if base == branch:
        sys.exit(f"The base can't be {branch} itself: name the branch it should merge into")
    if git(repo, "check-ref-format", f"refs/heads/{base}") is None:
        sys.exit(f"'{base}' is not a branch name")
    if not git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/{remote}/{base}"):
        sys.exit(f"Base branch '{base}' is not on {remote}; push it or pick another")
    ahead, behind = ahead_behind(repo, f"{remote}/{base}")
    candidate = {"branch": base, "ahead": ahead, "behind": behind}
    if not ahead:
        return None, f"{base} already holds every commit on {branch}", candidate
    return base, "named by the user", candidate


def git_path_exists(repo, name):
    path = required(repo, "rev-parse", "--git-path", name)
    return (Path(repo) / path).exists()


def main():
    args = sys.argv[1:]
    base_arg = None
    if "--base" in args:
        i = args.index("--base")
        if i + 1 >= len(args):
            sys.exit(__doc__)
        base_arg = args[i + 1]
        del args[i : i + 2]
    if len(args) != 1:
        sys.exit(__doc__)

    repo = git(args[0], "rev-parse", "--show-toplevel")
    if not repo:
        sys.exit(f"Not a git repository: {args[0]}")
    branch = git(repo, "branch", "--show-current")
    if not branch:
        sys.exit("HEAD is detached: check out a branch first")
    head = git(repo, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    if not head:
        sys.exit(f"{branch} has no commits yet")

    in_progress = next((op for marker, op in IN_PROGRESS.items() if git_path_exists(repo, marker)), None)
    dirty = len(required(repo, "status", "--porcelain").splitlines())

    remote = pick_remote(repo, branch)
    if not remote:
        sys.exit("No remote to open a pull request on (none, or several and none is 'origin')")
    host, project = parse_remote(required(repo, "remote", "get-url", remote))
    cli = {"gh": cli_status("gh", host), "glab": cli_status("glab", host)}
    default = default_branch(repo, remote)

    # Compare with the same-named remote branch, not @{u}: `checkout -b feat origin/main` tracks main.
    remote_branch = f"{remote}/{branch}"
    upstream = git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    remote_branch_exists = bool(git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/{remote_branch}"))
    push = {
        "remote_branch_exists": remote_branch_exists,
        "tracks_remote_branch": upstream == remote_branch,
        "unpushed": None,
        "behind": None,
    }
    if remote_branch_exists:
        push["unpushed"], push["behind"] = ahead_behind(repo, remote_branch)

    long_lived = branch == default or branch in INTEGRATION_BRANCHES
    if base_arg:
        suggested, reason, candidate = named_base(repo, remote, branch, base_arg)
        ambiguous, candidates = False, [candidate]
    else:
        candidates, total = rank_bases(repo, remote, branch, default, long_lived)
        suggested, reason, ambiguous = suggest_base(candidates, total)
        if long_lived and suggested:
            reason = f"{branch} is a long-lived branch, so this is a promotion PR; confirm the target. {reason}"
            ambiguous = True

    print(json.dumps({
        "repo": repo,
        "branch": branch,
        "head_oid": head,
        "on_default_branch": branch == default,
        "long_lived_branch": long_lived,
        "in_progress": in_progress,
        "uncommitted_files": dirty,
        "remote": remote,
        "host": host,
        "project": project,
        "web_url": f"https://{host}/{project}" if host and project else None,
        "platform": detect_platform(host, cli),
        "cli": cli,
        "default_branch": default,
        "push": push,
        "base": {
            "suggested": suggested,
            "oid": required(repo, "rev-parse", f"refs/remotes/{remote}/{suggested}") if suggested else None,
            "reason": reason,
            "ambiguous": ambiguous,
            "candidates": [{k: c[k] for k in ("branch", "ahead", "behind")} for c in candidates[:MAX_CANDIDATES]],
        },
        "templates": required(repo, "ls-files", "--", *TEMPLATE_PATHSPECS).splitlines(),
    }, indent=2))


if __name__ == "__main__":
    main()
