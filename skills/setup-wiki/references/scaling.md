# Scaling the wiki

When `/setup-wiki` runs again in a project whose wiki is already set up, the skill checks the signals in this table, proposes only the parts that are due, and does only the parts the user agrees to.

| Signal | Turn on (section below) |
| --- | --- |
| A module or team keeps getting entries of its own | New area |
| An area README is over its size cap in the `## Wiki` section | Sub-area |
| A folder has more than about 1,000 files | Split by year |
| The project keeps long-lived branches, such as release branches | Read from main |
| `rg` keeps missing entries because they use different words | Search tool |

## New area

- Name it in English kebab-case after the module or team it covers, such as `payments`, rather than after a code path that may move.
- Create `wiki/<area>/README.md` from `wiki/_templates/README.md` and add a line for it to `wiki/index.md`.
- Move existing entry files that belong to the new area with `git mv`, move their links from the old area's README to the new README, then fix any other links that point to them.

## Sub-area

- Split `wiki/<area>/` into `wiki/<area>/<sub-area>/` folders with the same layout.
- The area README keeps only a summary and links to its sub-areas.
- Change the Write rules in the `## Wiki` section of `AGENTS.md` so entries of a split area go in its sub-area folders.

## Split by year

- Move files into year folders, such as `decisions/2026/2026-12-26-<slug>.md`, with `git mv`, then fix the links.
- Change the Write rules in the `## Wiki` section of `AGENTS.md` so new files go in the year folder.

## Read from main

- Add this line to the Read rules in the `## Wiki` section of `AGENTS.md`: "On a long-lived branch such as a release branch, read READMEs from main: `git show origin/main:wiki/<area>/README.md`."

## Search tool

- Try [qmd](https://github.com/tobi/qmd), which Karpathy recommends: local search that combines BM25 with vectors, available as a CLI and as an MCP server.
- Change the line in the `## Wiki` section of `AGENTS.md` that says to search with `rg` so it uses this tool.
