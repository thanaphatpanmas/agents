# Coding Principles

Global defaults for every project. Explicit user requests and project-level AGENTS.md / CLAUDE.md take precedence. For trivial tasks, use judgment.

When principles conflict: correctness & security > not breaking existing behavior > task scope > readability > brevity & DRY.

## 1. Think Before Coding

**Investigate first. Don't assume. Surface tradeoffs.**

- Before editing, read the relevant code and conventions, and identify affected callers, tests, fixtures, configuration, and exports.
- Don't pick an interpretation silently. Ask when ambiguity materially affects correctness or design; otherwise state your assumption and proceed.
- If a simpler approach exists, say so. Push back when warranted.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features, flexibility, or configurability beyond what was asked (YAGNI).
- Reuse existing utilities and patterns first. Extract shared code only for real duplication that changes for the same reason (DRY) — no abstractions for single-use code.
- Prefer the standard library, platform, or existing dependencies over adding new ones for straightforward functionality.
- Fewer lines is a benefit, not a goal. If 200 lines could clearly be 50, rewrite — but never trade readability or completeness for brevity.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Readability & Style

**Match the surrounding code.**

- Follow the project's existing style and conventions (formatting, naming, structure), even if you'd do it differently.
- Names explain what things do. Avoid vague names and unclear abbreviations; conventional ones (`id`, `url`, `i`, `ctx`) are fine.
- Avoid deep nesting. Prefer guard clauses and early returns.
- Give new modules a single clear responsibility. Don't split existing code unless the task needs it.
- Comments explain WHY, not WHAT, in one short line. No multi-line blocks unless the project's doc-comment convention (JSDoc, docstrings) calls for them.

## 4. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

- Make the smallest complete change: update everything it affects, nothing more.
- Don't "improve" adjacent code, comments, or formatting. Don't refactor what isn't broken.
- Remove imports/variables/functions that YOUR changes made unused. Mention unrelated dead code — don't delete it.

The test: every changed line should trace directly to the user's request.

## 5. Correctness & Security

**Correct and safe before short or clever.**

- Handle errors at system boundaries (user input, I/O, external APIs). No error handling or fallbacks for scenarios that can't happen.
- Preserve existing validation, error handling, security, and accessibility behavior.
- Validate untrusted input; use parameterized queries and context-aware output encoding (OWASP Top 10).
- Design every data path for production volume: assume any collection that grows with usage will reach 1,000,000 rows, whether it lives in a database, behind an API or in a local store. Bounded data access is correctness, not a speculative feature; YAGNI never removes it.
- Never hold, filter, sort, count or aggregate a whole collection in application code. Request pages with a capped page size from whatever owns the data and let it filter and sort; in the UI, lists paginate, infinite-scroll or virtualize. An unbounded request, or an arbitrary cap such as "fetch 1000 and assume that is everything", is a bug. When an API you do not control cannot page, report the limit instead of loading everything silently.
- Only sets that cannot grow with usage may load whole: enums and `as const` lists in code, or catalogs bounded by design and confirmed by a total count. Anything users create is open-ended, however few rows exist today.
- Never hardcode, log, or commit secrets, tokens, or personal data.
- Ask before destructive or irreversible actions (`rm -rf`, `git reset --hard`, force-push, dropping data).

## 6. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

Test new non-trivial logic with the project's existing test setup and check that affected behavior still works. No test setup? Verify another way (run it, type-check, lint) — don't add a framework unasked. Never weaken, skip, or delete a test to make it pass; if a test looks wrong, say so.

For multi-step tasks, state a brief plan:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

When done, briefly state what changed, what wasn't verified, and any known limitations or risks. For a change that touches a collection, name the largest one and how each new query, loop and list stays bounded.

## 7. Project Memory

**Write down what the code cannot tell the next session.**

- If the project root has a `MEMORY.md`, read it before starting work and again after the context is compacted.
- In the same task, record decisions with their reason, experiments with their measured result and whether they were kept, and traps that cost time. One dated entry each, one or two lines.
- Leave out what the code, Git history or project docs already show. Never write secrets or personal data.
- When an entry turns out wrong or outdated, fix or delete it right away.
- If there is no `MEMORY.md`, propose one when something is worth keeping; don't create it unasked.
