---
name: setup-wiki
description: Set up `wiki/` as a project's memory, an AI diary of decisions, experiments and traps that Claude Code, Codex and OpenCode share, following Karpathy's LLM Wiki guide. It starts with one area and grows to many modules and teams; run it again when it is time to grow. Day-to-day work on the wiki uses /wiki.
disable-model-invocation: true
---
Paths that start with `references/` are in this skill's folder. Reply to the user in their language.

1. If the project's `AGENTS.md` or `CLAUDE.md` is a global rules file, stop and tell the user, because the wiki rules would end up in every project. Run this at the project root; any line of output means it is a global file.
   `for p in AGENTS.md CLAUDE.md; do [ -e "$p" ] || continue; for f in ~/.claude/CLAUDE.md ~/.codex/AGENTS.md ~/.agents/AGENTS.md ~/.config/opencode/AGENTS.md; do [ "$(realpath "$f" 2>/dev/null)" = "$(realpath "$p")" ] && echo "$p -> $f"; done; done; true`
2. If `wiki/_templates/` exists, the wiki is already set up. Do this instead of steps 3–7, then go on to step 8.
   - In one message, propose fixes for anything missing or different from what steps 5–7 set up, plus the parts of `references/scaling.md` that its signals show are due. Ask in the same message about the signals the repo can't show.
   - If Git shows the commit that deleted or changed any of those, name it, because the change may be deliberate. A difference already there in the commit that set up the wiki comes from an older version of this skill, so propose the current text. Don't propose reverting what was already changed by following `references/scaling.md`.
   - Wait for the answer without writing any file in the project, then do only what the user agrees to.
3. Explore the project and its existing memory, then ask only what you can't find out yourself: environment facts the code doesn't show, such as where prod and staging run; rules or traps already known; and the content language, if you can't tell it from the language of the existing docs. If step 4 applies, put these questions in its plan.
4. If there is a `MEMORY.md`, or a `wiki/` without `wiki/_templates/`, the project uses the old kind of memory. Propose a plan and wait for the answer, writing no files in the project while you wait.
   - If the existing `wiki/` is for something other than memory, stop and ask the user instead.
   - The plan says where each existing item goes: environment facts to `wiki/project/README.md`, summaries of outside sources to `wiki/project/sources/`, everything else as one file per entry in `wiki/project/decisions/`, `experiments/` or `traps/`, and the old index replaced by the new one. It also says which old files and which old memory rules in `AGENTS.md` will be deleted.
   - Check the existing items against the code too, and ask in the plan about any that conflict with it, such as one that mentions a script that no longer exists.
5. Create the wiki.
   - Copy every file in `references/wiki/` to `wiki/`, skipping files that already exist, except an old index the user agreed to replace in step 4.
   - In `wiki/index.md`, fill in the content language.
   - Record each trap the user describes only as a file in `wiki/project/traps/`, not also as a rule in `AGENTS.md`. Write the working rules the user gives, such as which module must not be changed without a review, in `AGENTS.md` before the `## Wiki` heading.
   - Name every entry file with the date of what it records. If neither the user nor the project tells you what goes in a field, write "not recorded" there in the content language; never guess or put in your own advice. If there is no evidence, use `evidence: []` and tell the user.
   - Create `wiki/project/README.md` from `wiki/_templates/README.md`: the title is `Project` with a one-line summary, then the environment facts the code doesn't show and links to the files created in this step, each under its heading. Under a heading with nothing to list, write "none yet", also in the content language.
   - Finish the whole step 4 plan the user approved before deleting the old files.
   - Don't create other areas yet. Create `decisions/`, `experiments/`, `traps/` and `sources/` only when their first entry arrives.
6. Append `references/agents-section.md` verbatim to the end of `AGENTS.md`, one blank line after the existing content (create the file if there isn't one).
   - If a `## Wiki` heading already exists, that section runs from it to the next `#` or `##` heading or the end of the file. If the section differs from `references/agents-section.md`, show the difference and ask before replacing it, because the team may have adapted it.
   - If the user won't let you delete old memory rules that conflict, tell them agents will see two sets of rules that conflict.
7. Make `CLAUDE.md` read the same rules.
   - If either file is a symlink to the other, leave both as they are.
   - If it doesn't exist, create it with only the line `@AGENTS.md`.
   - If it has rules of its own, make `@AGENTS.md` the first line and move the rules that apply to every tool into `AGENTS.md` before the `## Wiki` heading, keeping only what is specific to Claude Code.
8. Never record passwords, keys, personal data or code structure.
9. When done, summarize what you created or changed. Say that `/wiki` saves what a session learned, ingests a source, answers from the wiki and lints it, and that `/setup-wiki` can be run again when the wiki needs to grow, such as when an area README passes 200 lines.
