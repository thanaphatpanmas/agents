---
name: windows-cleanup
description: Find and remove junk on a Windows PC, like Mole on macOS. Scans every app-data, install, cache, temp, dump and Downloads location, checks each one against the programs installed, running and on PATH now, explains what each item is and what deleting it costs, asks the user to choose before anything is deleted, then deletes only what they approved and verifies it. Use whenever the user, in Thai or English, asks to clean up, free disk space, remove leftovers of uninstalled programs, find junk or large cache folders, or says the disk is full, or asks why a removed app still shows up (เคลียร์ขยะ, ล้างเครื่อง, ไฟล์ค้าง, พื้นที่เต็ม, โปรแกรมที่ลบไปแล้วยังเหลือ), even if they don't say "cleanup". Windows only. Not for cleaning a code repository, git history or a single project's build output.
argument-hint: "[focus: all | temp | leftovers | dev caches | <app name>]"
---

# Windows Cleanup

The user wants their disk back without losing anything they still need. A wrong delete costs far more than a missed gigabyte: settings of an app they still use, a game save, the only copy of unsaved work. So the job has two halves, and both matter: search everywhere, and ask before every delete.

Reply in the user's language. Write paths exactly as they are on disk so the user can check them.

## Ground rules

- **Read-only until the user chooses.** Scanning, measuring and looking inside folders change nothing. Deleting, uninstalling, emptying the Recycle Bin, running cache-clean commands and editing the registry all need the user's yes for that exact item in this conversation. A yes from an earlier cleanup doesn't carry over: every new scan gets new questions.
- **Delete only the approved paths**, through `scripts/remove.ps1`. It refuses system and user folders, never follows junctions, and can be run again after an interruption.
- **Don't stop processes or uninstall apps yourself.** Close-the-app and uninstall steps go to the user as instructions, or run only after they say so.
- **Evidence, not names.** "Looks unused" isn't enough: say which check settled it (not in the installed list, no process, no PATH entry, last written on a date).

## 1. Scan

Run the scan in the background (it reads tens of thousands of files; expect 15 s to a few minutes) and wait for it to finish:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <skill-dir>/scripts/scan.ps1 -OutFile <scratch-dir>/scan.txt
```

It writes one text report: drives, installed programs, Store apps, running processes, non-Microsoft services, PATH, broken startup entries and shortcuts, WSL distributions, Recycle Bin, then every folder in Roaming, Local, LocalLow, `Local\Programs`, ProgramData, Program Files and the user's dot-folders, with size, file count, last write, hints (`electron/chromium-data`, `has-exe`, `may-hold-saves`, `virtual-disk`) and its top entries. Then Store app data marked installed or not, the largest Temp entries, autosave files in Temp, known cache and dump locations, and old installers in Downloads.

Read the whole report (use the Read tool; `grep` may call it binary). If the user named a focus (`/windows-cleanup dev caches`, an app name), still scan everything but report only that focus, and mention in one line anything big outside it.

`admin=False` in the header means `C:\Windows\Temp`, other users' data and some ProgramData folders were partly unreadable. Say so in the report and offer to rerun from an elevated terminal; don't try to elevate yourself.

## 2. Classify

Read [the catalog](references/catalog.md) first. For every folder and entry:

1. Find its owner and whether that owner is still installed, running, or on PATH ([Finding the owner](references/catalog.md#finding-the-owner)).
2. Decide what it holds: cache, logs or dumps, downloaded installers, settings, or user data (saves, projects, worlds, autosaves, credentials).
3. Put it in one group from [Groups](references/catalog.md#groups), with the one-line cost of deleting it.

When the owner or the contents are unclear, look inside before deciding (list it, read `Local State` or a config file, look for an exe or uninstaller). If it is still unclear, it goes to "Ask the user", never to a delete group. Skip anything on the [Never delete](references/catalog.md#never-delete) list, except to report it when it is big.

Don't trust a size of 0: a folder showing `0 B` with files, or a few KB, still has contents; give the file count.

## 3. Report

Show the findings before asking anything, grouped as in the catalog. For each candidate:

| Path | Size | Last used | Owner and status | Evidence | Cost of deleting |
| --- | --- | --- | --- | --- | --- |

Keep big groups readable: list items over 1 MB one per row, and roll small ones into one row with their count and total ("18 empty or near-empty folders of removed apps, 340 KB"), naming them underneath.

After the candidates, add:

- **Kept on purpose**: what looks like junk but isn't, and why (autosaves, saves, installer caches, in-use tools).
- **Big but in use**: WSL/Docker disks, games, extensions, with how to shrink them safely.
- **Installed but unused**: apps whose data hasn't changed in months, with size, as uninstall suggestions only.
- Total that could be freed, and the free space on each drive now.

## 4. Ask, in detail

The user wants to decide everything. Ask with the question tool (AskUserQuestion in Claude Code), and make each question stand on its own: name the items, sizes and cost in the question or options, since the report may not be on screen.

1. **Groups**: one multi-select question per set of up to 4 groups, the safest first and marked recommended. Each option says what is in it, its size, and the cost.
2. **Items to ask about**: one question per item (or up to 4 related items as a multi-select), with what you found inside and what would be lost. Options: delete, keep, or look deeper.
3. **Actions that aren't a folder delete**: owner-tool commands (`pnpm store prune`, `docker builder prune`), Recycle Bin, Disk Cleanup, broken startup entries. One option each, with the exact command.
4. **How to delete** when it matters: permanently (frees space now; recommended for temp and caches) or to the Recycle Bin (undo possible, but frees nothing until emptied; good for app leftovers).
5. **Final check**: list exactly what will go, with the total, and ask once more before running. If the user changes anything, show the new list and ask again.

An unanswered or unclear choice means keep. If the user picks "Other", follow what they wrote and confirm your reading of it when it widens what gets deleted.

## 5. Delete

Write the approved paths, one per line, to a list file in the scratch folder. A line ending in `\*` empties a folder but keeps it, which is how Temp is cleaned. Pass the names to keep inside such folders with `-Keep`: always the agent's own folder (`claude` for Claude Code) and autosave files (`*.blend`, `*.asd`) unless the user approved them by name.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <skill-dir>/scripts/remove.ps1 -ListFile <scratch-dir>/approved.txt -Keep claude,*.blend,*.asd -DryRun
powershell -NoProfile -ExecutionPolicy Bypass -File <skill-dir>/scripts/remove.ps1 -ListFile <scratch-dir>/approved.txt -Keep claude,*.blend,*.asd -LogFile <scratch-dir>/remove.log
```

- Run `-DryRun` first. If it says `BLOCKED` or the sizes differ a lot from the report, stop and tell the user before the real run.
- Run the real delete in the background: large deletes take minutes, and a run cut off midway can't report what it did. Add `-RecycleBin` if the user chose it.
- If a run is interrupted, run the same command again. Paths already gone show as `MISSING`, so it continues where it stopped.
- Run approved owner-tool commands separately, one at a time, and read their output.

## 6. Verify and report

From the log and a final existence check:

- Freed space per group and in total, and the drive's free space before and after. If a run was interrupted and the freed amount is partly unknown, say so instead of guessing.
- `PARTIAL` items: what was left and why (in use, needs admin), and how to finish (close the app, reboot, elevated terminal).
- What the user will notice: caches downloading again, an app starting slower once, settings gone for an app they reinstall later.
- What was kept on purpose, and the remaining suggestions (uninstalls, WSL compacting) that you didn't act on.
