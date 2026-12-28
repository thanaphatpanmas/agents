# Run state

`.story/<slug>/` holds one run: `progress.md`, the short spec, and what `screenshot` and `to-questionnaire` write there. The slug is `<issue>-<short-name>` when an issue is known, otherwise `<short-name>`; keep the folder when an issue is created later.

When you create the folder, write `*` into `.story/.gitignore`, and add Playwright output (`test-results/`, `playwright-report/`, `.playwright-cli/`) to `.git/info/exclude` when `.gitignore` doesn't cover it: `commit` stages everything.

## progress.md

Pointers and decisions only. The spec, tickets, diffs and logs stay where they live.

```markdown
# <short name>

- Request: <the user's words, verbatim>
- Route: <row of the route table> — <why, in one line>
- Branch: <branch> from <base>
- Spec: <issue URL | .scratch/<feature>/spec.md | .story/<slug>/spec.md>
- Tickets: <#n committed <sha>; #n next | none>
- Before/after: on | off — <why>
- Next: <the next skill or step, or what the run waits for>
- Assumptions: <answers you chose without asking>
- Open: <questions waiting on the user, or on a questionnaire's recipient>
```

Update it when a skill returns, before you wait on the user, and before an issue is published: name it in `Next`. `pr` finds its own open PR.

## Resume

1. Read `progress.md`, then check what it points to: the branch, the spec and the tickets
2. An issue named in `Next` may already be published: search the tracker for its title before running the skill again, and reuse what you find
3. Changes on the recorded branch, or on the base before branching, are this run's work in progress; ask about anything else
4. Go on from `Next`. When the request has changed, go back to the earliest skill it affects, keeping the existing issues and PR
