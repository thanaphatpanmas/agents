## Wiki

`wiki/` is this project's diary: what was decided, what was tried and whether it worked, and which traps to avoid, so that no session redoes or relearns them. Keep only what the code, Git history and docs do not tell. Never write code structure, how-to procedures, open tasks, secrets or personal data there.

Read
- At the start of a task, read `wiki/index.md`, then `wiki/project/README.md` and the `README.md` of each area the task touches.
- For detail, search that area with `rg` and open only the files it finds. Never read a whole folder.
- Before trying an approach, search the `experiments/` folders with `rg` for it and respect any "Do not retry unless" you find.
- After the context is compacted, which shows as a summary in place of earlier messages, read the index, those READMEs and the experiment file of any loop you are running again before your next step, even if the summary looks complete.

Write
- When you make a decision, finish a round of experiments or hit a trap, add one file right away in `wiki/<area>/decisions/`, `experiments/` or `traps/`, named `YYYY-MM-DD-<slug>.md`, from `wiki/_templates/`, with `evidence` filled in. If no area fits, use `project`. A summary of an outside source goes in `wiki/<area>/sources/<slug>.md`.
- Decisions live only here: when `domain-modeling` offers an ADR, add a decision file as above instead of creating `docs/adr/`. Domain terms go in the `GLOSSARY.md` it keeps.
- One loop run is one experiment file with a row per attempt, discarded ones included. Create the file after the first attempt and append each later row as soon as it is measured, so nothing waits for the loop to end; past the size cap, continue in a new file that links back.
- Apart from those rows, write each of those files once. Later, only change `status` and `superseded_by`, add missing `evidence`, or fill in what was not recorded. A README is edited in place to show what is true now.
- When the current truth changes, update the area README and set `superseded_by` in the old file.
- Delete what was wrong, mark what became outdated `superseded`, and keep failed experiments as `discarded`.
- When something contradicts the wiki, tell the user. Never overwrite silently.
- Only the main agent writes the wiki; subagents report what they found.
- When the code may be dropped, as in a loop or a spike, keep wiki changes out of code commits so they can still reach main, and drop that code by undoing only its own files: a whole-tree reset such as `git reset --hard`, `git checkout .`, `git clean` or `git stash` also wipes wiki changes not yet committed.
- Write what you add in the content language set in `wiki/index.md`; keep template headings, file names, keys and technical terms in English.

Size
- `index.md` stays under 100 lines, a README under 200 and any other file under 60. When a README outgrows that, tell the user to split the area with `/setup-wiki`; when another file does, move detail into new files.
