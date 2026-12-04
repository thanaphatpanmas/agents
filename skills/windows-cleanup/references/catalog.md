# Cleanup catalog

How to judge what the scan found. Read it before classifying.

## Contents

- [Finding the owner](#finding-the-owner)
- [Groups](#groups)
- [Clean through the owner's tool](#clean-through-the-owners-tool)
- [Never delete](#never-delete)
- [Look before you judge](#look-before-you-judge)

## Finding the owner

A folder is orphaned only when nothing on the machine still uses it. Check, in order, and write down which check settled it:

1. **Installed programs**: match the folder name against registry display names, publishers, install locations and uninstall paths, ignoring case, spaces, `-`, `_` and version numbers.
2. **Store apps**: `%LOCALAPPDATA%\Packages\<family name>` belongs to the Appx package with that family name. The scan marks each one `installed` or `NOT-INSTALLED`.
3. **Running processes and services**: an executable or service binary inside or named after the folder means it is in use, installed or not.
4. **PATH and portable tools**: tools unpacked by hand (`C:\tools\flutter`, a Godot folder) never appear as installed. A cache whose tool is on PATH (`.dartServer` for Flutter) is in use.
5. **Last write**: recent activity means something writes there. It doesn't prove the owner is installed: launchers write for their games, and shared runtimes write for many apps.
6. **Inside the folder**: when the name says nothing, look (see [Look before you judge](#look-before-you-judge)).

Names that don't match their app:

| Folder | Owner |
| --- | --- |
| `Roaming\Code`, `.vscode` | Visual Studio Code |
| `Henry++` | Mem Reduct, simplewall and other Henry++ tools |
| `LocalLow\<studio>` | a Unity game by that studio (`Baikun` = SpiritVale). Look the studio up if unsure |
| `com.<company>.<app>` | the app in reverse-domain form |
| `<app>-updater` | electron-updater's downloaded installers for `<app>` |
| `SquirrelTemp`, `Package Cache` (per user) | Squirrel and WiX installers in progress or cached |
| `ATI`, `AMD*`, `CNext` | AMD drivers and Adrenalin |
| `.dartServer`, `.dart-tool`, `.flutter-devtools`, `Pub` | Flutter and Dart |
| `Jedi` | the Python language server inside editors |
| `ms-playwright`, `ms-playwright-go` | Playwright browsers for Node and for Go |
| `Electronic Arts`, `EADesktop`, `Origin`, `Link2EA` | the EA app (Origin is its retired predecessor) |
| `BattlEye`, `EasyAntiCheat` | anti-cheat used by installed games; keep while any game uses it |

## Groups

Put every candidate in exactly one group, and say in one line what deleting it costs.

| Group | Examples | Cost of deleting | Default |
| --- | --- | --- | --- |
| Temp | `%TEMP%` and `C:\Windows\Temp` children, crash dumps (`*.dmp`, `wsl-crashes`, `CrashDumps`, WER reports), diagnostics output, leftover installers (`*.msi`, `*.tar.gz`) | nothing; files in use are skipped | recommend |
| Leftovers of removed apps | app data, Program Files folders and Store app data whose owner is gone | that app's settings if it is reinstalled | recommend, after checking for saves |
| Installers kept by updaters | `*-updater`, `SquirrelTemp`, `Download` folders of launchers | the next update downloads again | recommend |
| Developer caches | npm, pnpm, Yarn, pip, uv, Poetry, NuGet, Gradle, Maven, Cargo, Go, Playwright, Electron | the next install downloads again | offer |
| App caches of installed apps | browser `Cache`, `Code Cache`, `GPUCache`; Discord, VS Code `CachedExtensionVSIXs`; Steam `htmlcache`; Epic `webcache*`; GPU shader caches (`DxCache`, `VkCache`, `D3DSCache`) | that app starts slower once; close the app first | offer |
| Windows | Recycle Bin, `SoftwareDistribution\Download`, Delivery Optimization, `Windows.old`, thumbnail cache | see [Clean through the owner's tool](#clean-through-the-owners-tool) | offer |
| Broken entries | startup entries and shortcuts whose program is gone | none | offer |
| Big but in use | WSL and Docker disks, game installs, VS Code extensions | the user's environment; not junk | report only, with how to shrink it |
| Installed but unused | apps not opened for months (last write of their data, not install date) | the app; uninstall through Settings → Apps or `winget uninstall` | report only, ask |
| Ask the user | unknown owner; may hold saves, worlds, projects, autosaves or credentials; anything in Downloads | could be the user's own work | ask item by item |

## Clean through the owner's tool

When a tool owns a cache, its own command keeps its index consistent and frees space that deleting folders misses. Prefer it, and say which command you will run when asking:

| What | Command |
| --- | --- |
| npm | `npm cache clean --force` |
| pnpm | `pnpm store prune` (keeps packages still linked by projects) |
| Yarn | `yarn cache clean` |
| pip | `pip cache purge` |
| uv | `uv cache clean` |
| NuGet | `dotnet nuget locals all --clear` |
| Go | `go clean -modcache` and `go clean -cache` |
| Docker | `docker system df`, then `docker builder prune` and `docker image prune` (all images or volumes only when the user asks, since volumes hold data) |
| WSL disk | report its size. To give space back: `wsl --shutdown`, then `wsl --manage <distro> --set-sparse true`, or `Optimize-VHD` with Hyper-V tools (admin). Never delete a `.vhdx` |
| Recycle Bin | `Clear-RecycleBin -Force` (only with the user's explicit yes: it is their last undo) |
| Windows Update leftovers, `Windows.old`, Delivery Optimization | `cleanmgr` or Settings → System → Storage → Temporary files (admin). Component store: `DISM /Online /Cleanup-Image /StartComponentCleanup` (admin) |
| Thumbnail cache | Disk Cleanup → Thumbnails, or delete `thumbcache_*.db` after restarting Explorer |

Run admin commands only when the session is elevated; otherwise give the user the command to run in an elevated terminal.

## Never delete

The delete script refuses most of these; the rest need your judgment.

- Anything under `C:\Windows` except `Temp`, `Minidump`, `LiveKernelReports`, `MEMORY.DMP`. `WinSxS`, `Installer` and `SoftwareDistribution` are cleaned only through the tools above.
- `C:\ProgramData\Package Cache` and per-user `Package Cache`: installers needed to repair or uninstall programs.
- Store app data (`Packages\*`) of installed apps, and anything in `Microsoft` folders under AppData.
- User folders: Documents, Desktop, Pictures, Videos, Music, Saved Games, OneDrive. Downloads only file by file, with a yes for each.
- Credentials and keys: `.ssh`, `.gnupg`, `.aws`, `.azure`, `.kube`, `.docker\config.json`, password manager data, browser profiles (only their cache folders are candidates).
- Game saves and worlds: `Saved Games`, `Documents\My Games`, `.minecraft\saves`, `LocalLow\<studio>`, `Roaming\<game>` (Elden Ring keeps saves in `Roaming\EldenRing`). A game being uninstalled doesn't make its saves junk.
- Autosave and recovery files: `*.blend` in Temp, Office `*.asd`, editor backups. They are the only copy of unsaved work.
- WSL and virtual machine disks (`*.vhdx`, `*.vmdk`), Docker data, Python and Node installs, user site-packages, global npm packages.
- The agent's own working folders (for Claude Code `%TEMP%\claude`), and anything a running process holds.
- Registry keys other than broken startup entries. Registry cleaners free nothing measurable and break things.

## Look before you judge

For a folder you can't place, list what is inside before asking:

- `Local State`, `Network`, `Partitions`, `Code Cache` together: Chromium or Electron app data. The app name is the folder name; search for an exe or shortcut with that name.
- An exe, `unins000.exe` or `uninstall.exe`: a leftover install. If its uninstaller is still there and the registry has no entry, the app was removed by hand.
- `saves`, `profiles`, `worlds`, `*.sav`, `*.db` of a game or app: user data. Ask.
- Only logs, caches, dumps or `*.tmp`: junk, whatever the owner.
- A size that rounds to 0 can still hold files. Report the file count and the bytes, not "empty".
- When it is still unclear, say what you found and ask; don't guess.
