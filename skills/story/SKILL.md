---
name: story
description: Take an idea, issue, spec, bug or small change to a reviewed pull request by chaining the planning, build, review and delivery skills.
argument-hint: "[idea | bug | small change | #issue | issue URL | spec path] [compare | no-compare]"
disable-model-invocation: true
---

# Story

Story is the conductor. Each skill it calls owns its procedure; Story picks the route, hands what one skill produced to the next, keeps the run's state, and delivers one pull request per spec.

Reply in the user's language. Write specs and tickets in English unless the repo's recent issues use another language.

## Calling skills

- Call each skill with the Skill tool; when the tool takes only a name, write the arguments in your message just before the call. Five are user-invoked and don't answer to it: `to-spec`, `to-tickets`, `setup-matt-pocock-skills`, `to-questionnaire` and `improve-codebase-architecture`. For those, read `../<name>/SKILL.md` from this skill's folder and follow it here, resolving its links from its own folder. Without a Skill tool, reach every skill that way
- Give a skill only its arguments and the files it already knows (`.story/<slug>/` with its `spec.md` and `evidence.md`), so it runs exactly as it does on its own
- A handoff is not an approval gate: carry the answers, confirmed seams, spec and tickets forward, and ask the user only what the next skill itself asks
- Under the OpenCode `orchestrator`, `worker` takes the build slices, the review fixes and the `screenshot` captures; everything that asks the user something stays with you
- A skill that isn't installed stops the run at that step: name it
- When the user says to go on without asking, take each question's recommended answer, record it in `progress.md` as an assumption, and still let `pr` ask before it pushes

## 1. Start

Stop and tell the user when this isn't a git repo or a merge or rebase is in progress. On a fresh start with uncommitted changes, ask whether to commit or stash them first, because `commit` stages everything.

Keep the run's state in `.story/<slug>/progress.md` as `references/state.md` describes: create it before the first skill, or resume from it when a `.story/` folder matches the request.

## 2. Route and plan

Read the request and the code it touches, then take the first row that fits. Tell the user the route in one line, record it, and reroute when the impact turns out larger. Unrelated requests in one message get one run each.

**Grill** means calling `grilling` and `domain-modeling` together, as `grill-with-docs` does. A **slice** is work that fits one fresh context window.

| The request | Plan, then branch → build → review → deliver |
| --- | --- |
| See work that is already built | `screenshot`, then stop: nothing else runs |
| Something broken, throwing, failing or slow | none: the build is `diagnosing-bugs` |
| A small change: one local behavior on existing components and contracts | short spec |
| A spec, as an issue or a file, that settles the behavior | grill what it leaves open → `to-tickets` if it won't fit one slice and has none |
| An idea, task list or issue that doesn't settle the behavior yet | grill → `to-spec` → `to-tickets` if it won't fit one slice |
| Code that should get easier to change, with no behavior asked for | `improve-codebase-architecture`, which grills the candidate the user picks → `to-spec` → `to-tickets` if it won't fit one slice |

A change to authorization, tenant isolation, how money is computed or charged, deleting data, a schema or data migration, or a trust boundary such as uploads or untrusted input is never small, and its review adds the security pass.

**Detours** from any planning step: a question to answer by trying it (does this logic hold up, what should this look like) goes to `prototype`, whose verdict goes into the spec rather than the code, its code staying on its throwaway branch; a decision only someone else can make goes to `to-questionnaire`, with its file written into `.story/<slug>/`: record it under Open and stop until the answers come back. Then the plan goes on with the answer.

**Short spec**: write `.story/<slug>/spec.md` with Problem, Seam (the public interface whose behavior changes, where its test goes, what that test catches and misses), Acceptance criteria (`AC1`…, each checkable from outside) and Out of scope. Confirm it with the user in one message; that confirmation covers the seam `tdd` asks for.

**Tracker**, only before `to-spec` or `to-tickets`: they publish to the tracker `setup-matt-pocock-skills` configures, so run setup first when `docs/agents/issue-tracker.md` is missing. When `CLAUDE.md` only imports `AGENTS.md` (`@AGENTS.md`), have setup write its `## Agent skills` block in `AGENTS.md`, where every tool reads it. Without `docs/agents/triage-labels.md`, which only comes with `triage`, publish without triage labels.

Done when the route is recorded and its plan is finished: the spec published or the short spec confirmed, and the tickets published when there are any.

## 3. Branch and build

Branch before the first code edit; `commit` never creates one. The base is the branch the user names, else the current branch when it is the default branch or `dev`; on any other branch, ask.

```bash
git switch -c <type>/<issue>-<short-name> <base>   # <type>/<short-name> without a tracker issue
```

Then, if planning left files such as `GLOSSARY.md` or wiki entries, `commit no-push` them on their own.

**Before/after**: settle it now by `screenshot`'s rule: the user's `compare` or `no-compare`, else on for a change to existing behavior or display and for a refactor that must look the same, off for something new or a one-line copy or style edit. When it is on, call `screenshot` with `.story/<slug>/`, the spec and its tickets, `compare` and "before side only", before the first code edit. A bug is the exception: take it once `diagnosing-bugs` has minimised the repro, with the symptom and the repro's data, before anything the app runs is edited, and pass that step on in a bug's handoff.

**Build** anything but a bug with `tdd` at the seams the spec confirmed; tell `tdd` they are confirmed, so it asks only about a new one. A copy or style edit uses the existing checks instead. Build a bug with `diagnosing-bugs`, keeping its throwaway loops and harnesses in `.story/<slug>/`. When the right result is a rule the report doesn't settle (how money rounds, who may see what), ask the user once the cause is confirmed and before the fix, naming the other callers the fix changes.

- **One slice** (a bug, a small change, a spec without tickets): build it here, or hand it to `worker` under the orchestrator
- **Tickets**: one at a time in blocking order, all on this branch, each to a fresh subagent when you have them, otherwise here
- **A handoff** carries the ticket, short spec or bug report, the spec reference, the skill to build with and its confirmed seams, and the repo's test commands. The subagent leaves its changes uncommitted and stops at any question for the user, which you ask and answer back to it, or to a fresh one with the handoff and the uncommitted tree. It reports the test output, a bug's confirmed cause or the missing seam for its regression test, and any decision, dropped approach or trap
- `commit no-push` each slice before the next, with `Refs: #<n>` for a tracker ticket or the bug's confirmed cause as notes, after reading a subagent's diff and test output yourself
- A failing check goes back with its output; after three rounds that still fail, stop and show the user

Done when every slice is committed with its tests passing.

## 4. Review

Everything is committed, so each check reads `<base>...HEAD`.

1. **Against the request**: quote each item of the original request and each acceptance criterion, point to where the diff answers it, and sort the rest: **missing** (build it, or carry it to the report with the reason), **extra** (remove it, or ask when it may be wanted), **wrong** (fix it)
2. **Code**: in Claude Code, the built-in `code-review` with `<base>...HEAD` as its target, waiting for its findings; elsewhere `scrutinize` on that diff, in a fresh subagent when you have one. Fix what the change introduced (a Nit only when you agree with it), do the refactoring `tdd` leaves to review, and list pre-existing bugs for follow-up. A rework or reject verdict, or a simpler approach that changes what was agreed, goes to the user
3. **Security**, for the sensitive changes above: `security-review` in Claude Code when there is an `origin` remote. Otherwise run `scrutinize` in a fresh subagent, aimed at who can reach each changed entry point, whose records it reaches, what input it trusts and what money or stored data it changes; add the security part of `best-practices` when headers, cookies, rendered HTML or dependencies changed
4. Rerun the checks the fixes touch, then `commit no-push` them

Done when each missing, extra or wrong item is fixed, kept by the user or carried to the report, and each finding the change introduced is fixed, a Nit you declined, or left by the user's call.

## 5. Deliver

Follow `references/delivery.md`: evidence, final verification, wiki, commit, `pr` and the report.
