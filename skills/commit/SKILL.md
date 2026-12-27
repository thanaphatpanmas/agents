---
name: commit
description: Stage every change in a git repo (the current one, or a project the user names), or only what is already staged when asked, write a detailed Conventional Commits message from the actual diff, sized to the change, then ask whether to commit only or commit and push. Use when the user asks, in any language, to commit, commit and push, or save their work to git, or runs /commit. Not for amending, rebasing, squashing, splitting commits, or opening pull requests.
argument-hint: "[project name or path] [push|no-push] [staged-only] [notes for the message]"
---

# Commit

The user finishes a working session and wants all of it in one commit, with a message that tells a future reader exactly what changed and why, without writing it themselves. The message is the permanent record, so build it from the diff, not from memory of the conversation; the conversation supplies the why.

Reply to the user in their language; write the commit message in English (step 3).

## 1. Pick the project, check the repo state

The project comes first in the request: `/commit web-app push`, "commit mobile-app". With no project named, use the current repo.

- **Path**: use it as is
- **Name**: `python3 <skill-dir>/scripts/find_repo.py <name>` prints the path of the git repo with that name under the home folder, matching loosely (`mobile-app` = `Mobile App` = `mobile_app`). On no match or several, ask the user for the path
- **Several projects**: run the whole skill for each in turn, one commit per repo

A word that reads as message notes (`/commit fix the login typo`) is not a project, and `push`, `no-push` and `staged-only` never are.

Below, `<repo>` is the project's path, or `.` for the current repo; pass it to every git command with `-C`.

```bash
python3 <skill-dir>/scripts/preflight.py <repo>   # changes nothing
git -C <repo> log -n 20 --format='%s'             # fails in a new repo: this is the first commit
```

`preflight.py` prints the branch, what staging would add and what it would leave out. It exits 1 with `stop: <reason>` when there is nothing to commit, no git repo, a detached HEAD, or an unfinished merge, rebase, cherry-pick or revert: tell the user and stop, without trying to fix it.

Commit on the current branch, whatever it is. Never create or switch branches.

## 2. Stage, safely

Everything goes in: new files, modifications and deletions. Commit only the staged part when the user says so (`staged-only`, "only what's staged"); when the output says `partly staged` and the request doesn't decide, ask.

The script holds back, each with its reason, what must never be committed: secrets (`.env*` but not templates like `.env.example`, keys, credential files, `*.tfstate`, and contents with a private key, token, password or login in a URL), new generated or local files `.gitignore` misses (`node_modules/`, `dist/`, `.venv/`, `.DS_Store`, logs, local databases, dumps), files over 5 MB and text files adding 20,000 lines or more. It never prints a secret's value; never repeat one either.

Ask about everything held in one question: leave it out (the default), add it to `.gitignore`, or include it anyway. Write any `.gitignore` lines, then stage:

```bash
python3 <skill-dir>/scripts/preflight.py <repo> --stage [--include <path>]... [--allow-secret <path>]...
python3 <skill-dir>/scripts/preflight.py <repo> --staged-only [--include <path>]... [--allow-secret <path>]...
```

- `--include` passes a generated or large path (a folder ends with `/`); `--allow-secret` a secret, once the user says it isn't a real one
- `--stage` checks what it staged once more and leaves out anything newly held, so ask about that too. Exit 1: nothing left to commit, or a file changed during the check, so run it again
- `--staged-only` checks the index and never changes it. On exit 1 it lists what the index shouldn't hold: after the user answers, unstage with `git -C <repo> reset -q -- <path>` or pass the answer, and run it again

Read the diff with the command it prints last, which leaves out lockfiles, minified and included files: their names are enough. If it is still very large, go file by file or area by area.

## 3. Write the message

Read `references/templates.md` before writing, and follow it: the rules (Conventional Commits, where a repo's own commitlint or contributing rules win), the one skeleton every commit uses, how to pick small, medium or large, and examples of each. In short: an English `type(scope): summary` subject in the imperative, then a body that gives the why first and covers every meaningful change at the depth its size calls for.

## 4. Ask: commit only, or commit and push

Skip the question when the request already decides it (`/commit push`, `/commit no-push`, "commit and push", "don't push").

Otherwise ask one question, with AskUserQuestion if available (if not, show the message, ask in chat and wait), showing the full message as the preview of each option:

- **Commit and push**: say where it goes, e.g. "Push `main` to `origin/main`". Leave this option out when the repo has no remote (`git -C <repo> remote` prints nothing) and say why.
- **Commit only**

If the user answers with changes to the message, revise it and ask again. If they cancel, leave the index as it is and, when you staged it, tell them `git -C <repo> reset -q` unstages it.

## 5. Commit

Pass the message through a quoted heredoc so `$`, backticks and line breaks are kept exactly:

```bash
git -C <repo> commit -F - <<'EOF'
<message>
EOF
```

- Never use `--no-verify` or `--amend`, change git config, or turn off commit signing
- If a hook auto-fixed files (formatter, linter), run `python3 <skill-dir>/scripts/preflight.py <repo> --restage`, which adds again only the paths already staged and checks them, and commit again with the same message, once. Under staged-only, ask first when a fixed file also had unstaged changes: adding it again would take them in
- If a hook fails with real errors (tests, type errors, lint it can't fix), or the commit fails for any other reason (signing, missing `user.name`), stop and show the error. Fix code only if the user asks; the changes stay staged

Then `git -C <repo> log -1 --format='%h %s'` must show a new hash with your subject; anything else means the commit didn't happen.

## 6. Push (if chosen)

```bash
git -C <repo> rev-parse --abbrev-ref --symbolic-full-name '@{u}' # prints <remote>/<name>; fails when there is no upstream
git -C <repo> push                                               # upstream is <remote>/<branch>
git -C <repo> push -u <remote> <branch>                          # no upstream, or one with another name
```

- No upstream: push to `origin`, or ask which remote when there are several and none is `origin`
- Upstream with another name: a branch cut with `git switch -c feat origin/main` tracks `main`, so plain `git push` fails, and git's hint to push `HEAD:main` would put the work straight on the base branch. Push to the branch's own name on that remote with `-u` instead
- Rejected because the remote has new commits: never force-push. Tell the user, and offer `git -C <repo> pull --rebase` followed by `git -C <repo> push`; run it only after they agree. If the rebase hits conflicts, stop and hand back, mentioning `git -C <repo> rebase --abort`
- Rejected for any other reason (authentication, protected branch, server hook): show the error and stop. The commit stays local

After a push, `git -C <repo> status -sb` must show the branch without `ahead`.

## 7. Report

Keep it short:

- short hash, branch and subject line, plus the project when it isn't the current repo
- pushed to `<remote>/<branch>`, or committed locally only
- what was left out and why, hook auto-fixes, and anything else the user should know
- the full message, only if the user didn't already see it in step 4
