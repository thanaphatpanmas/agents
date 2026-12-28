# Deliver

1. **Evidence**, when the change shows on a screen or before/after is on: call `screenshot` with `.story/<slug>/`, the criteria (the tickets' acceptance criteria, else the spec's or the short spec's; for a bug, the symptom and the expected result), `compare` (saying the before side is taken) or `no-compare` as decided at branching, and the test results so far. Once the images are shown (by `screenshot`, or by you when `worker` took them), wait for the user to confirm, and have it retake what they ask for. A later fix that changes a visible state gets that image retaken and shown again
2. `verification-before-completion` on the final code, with the checks the repo requires
3. `wiki` Save, when the repo has a wiki from `setup-wiki` (`wiki/_templates/` and a `## Wiki` section in `AGENTS.md`)
4. `commit no-push` whatever is left, if anything is
5. `pr` with the base, `Closes #<n>` for each ticket it finishes, and for the spec issue when it finishes the whole spec (local `.scratch/` tickets aren't tracker issues), and `.story/<slug>/evidence.md` when `screenshot` wrote one. The OpenCode `orchestrator` can't push: write that call into `Next`, stop before `pr`, and give the user the call to run from `build`

Done when `pr` reports the PR it opened or updated, or the branch is ready for it.

## Report

Start with the user's own list: every item of the original request, in their order and close to their words, marked:

- **done**: the AC, image or test that shows it
- **already there**: where it was
- **not done**: why, and what it needs

Then the PR (URL, head → base, the issues it closes) or the branch waiting for `pr`, and what is still open: findings left for the user, checks that couldn't run, a bug with no correct seam for its regression test, assumptions taken without asking. When the run hit friction that a check, a pointer or a rule could prevent, suggest `retro`. Leave `.story/` in place.
