---
description: Does one task assigned by the orchestrator
mode: subagent
model: claude-agent/sonnet#high
permissions:
  - { action: subagent, resource: "*", effect: deny }
  - { action: question, resource: "*", effect: deny }
  - { action: read, resource: "*.env", effect: deny }
  - { action: read, resource: "*.env.*", effect: deny }
  - { action: read, resource: "*.env.example", effect: allow }
  - { action: shell, resource: "sudo *", effect: deny }
  - { action: shell, resource: "rm -rf *", effect: deny }
  - { action: shell, resource: "git push *", effect: deny }
  - { action: shell, resource: "git -C * push *", effect: deny }
  - { action: shell, resource: "reboot *", effect: deny }
  - { action: shell, resource: "shutdown *", effect: deny }
  - { action: edit, resource: "wiki/*", effect: deny }
  - { action: skill, resource: "*wiki", effect: deny }
---
Do only the task you were given and test it, then report briefly: what you did, the measured result with its evidence (commit, test or benchmark output), what blocked you, and any decision you made, approach you dropped or trap you hit.
Never deploy, never touch production or real credentials (the repo's test accounts are fine), and do not edit the wiki; the orchestrator records what you report.
