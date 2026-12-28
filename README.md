# Agents

Shared instructions and reusable skills for working with coding agents across projects.

## Start here

- [Coding principles](AGENTS.md) — The shared instructions for investigating, implementing, and verifying changes.
- [Setup and sync](sync/README.md) — Shared instructions and skills for Codex, Claude Code and OpenCode, with settings and verification for [OpenCode](sync/opencode.md), [Claude Code](sync/claude-code.md) and [Codex](sync/codex.md).
- [Story workflow](docs/skills/story.md) — How the planning and delivery skills fit together.

## Skills in this repository

| Skill | Purpose |
| --- | --- |
| [Commit](skills/commit/SKILL.md) | Stage every change safely, or only what is already staged, and write a Conventional Commit. |
| [PR](skills/pr/SKILL.md) | Prepare a reviewable pull request or merge request. |
| [Screenshot](skills/screenshot/SKILL.md) | Show finished work as annotated screenshots: the result, each acceptance criterion or before/after. |
| [Setup Wiki](skills/setup-wiki/SKILL.md) | Give a project a `wiki/` as its memory, an AI diary of decisions, experiments and traps shared by Claude Code, Codex and OpenCode, that grows from one area to many modules. |
| [Short Notes](skills/short-notes/SKILL.md) | Save concise, reusable personal notes. |
| [Story](skills/story/SKILL.md) | Take an idea, issue, spec, bug or small change to a reviewed pull request by chaining the planning, build, review and delivery skills. |
| [Wiki](skills/wiki/SKILL.md) | Work on a wiki from Setup Wiki: save what a session learned, ingest a source, answer from the wiki and lint it. |
| [Workload](skills/workload/SKILL.md) | Summarize work from Git history and pull requests. |

Commit, PR, Screenshot and Workload have tests in [`tests/`](tests/), which also check the files Story links to; see [how to run them](sync/skill-tests.md).

## Agents in this repository

An `orchestrator` holds the goal, splits the work and keeps the wiki; a `worker` does one task at a time. [Where they are installed](sync/_agents.md).

| Tool | Orchestrator | Worker |
| --- | --- | --- |
| OpenCode | [Claude Opus](agents/opencode/orchestrator.md) | [Claude Sonnet high](agents/opencode/worker.md) (GPT Sol high on request) |

The repository is released under the [MIT License](LICENSE).
