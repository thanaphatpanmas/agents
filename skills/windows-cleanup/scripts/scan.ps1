<#
.SYNOPSIS
  Read-only inventory for windows-cleanup: what is installed and running, and what every app-data, install,
  cache and temp location holds. Deletes nothing.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File scan.ps1 -OutFile C:\path\scan.txt
#>
param(
  [Parameter(Mandatory = $true)][string]$OutFile,
  [int]$DownloadsDays = 30
)

$ErrorActionPreference = 'SilentlyContinue'
$started = Get-Date
$lines = New-Object System.Collections.Generic.List[string]
function Add-Line([string]$text) { $lines.Add($text) }

# Walks a tree without following junctions or symlinks (AppData has junction loops such as "Application Data").
function Measure-Tree([string]$path) {
  $bytes = [long]0; $files = 0; $latest = [datetime]::MinValue; $denied = $false
  $item = Get-Item -LiteralPath $path -Force
  if (-not $item) { return $null }
  if (-not $item.PSIsContainer) {
    return [pscustomobject]@{ Bytes = $item.Length; Files = 1; Latest = $item.LastWriteTime; Denied = $false }
  }
  $stack = New-Object System.Collections.Generic.Stack[System.IO.DirectoryInfo]
  $stack.Push([System.IO.DirectoryInfo]$item.FullName)
  while ($stack.Count -gt 0) {
    $dir = $stack.Pop()
    try {
      foreach ($f in $dir.EnumerateFiles()) {
        $bytes += $f.Length; $files++
        if ($f.LastWriteTime -gt $latest) { $latest = $f.LastWriteTime }
      }
      foreach ($d in $dir.EnumerateDirectories()) {
        if (($d.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0) { $stack.Push($d) }
      }
    } catch { $denied = $true }
  }
  if ($latest -eq [datetime]::MinValue) { $latest = $item.LastWriteTime }
  [pscustomobject]@{ Bytes = $bytes; Files = $files; Latest = $latest; Denied = $denied }
}

function Format-Size([long]$bytes) {
  if ($bytes -ge 1GB) { return '{0:N2} GB' -f ($bytes / 1GB) }
  if ($bytes -ge 1MB) { return '{0:N1} MB' -f ($bytes / 1MB) }
  if ($bytes -ge 1KB) { return '{0:N0} KB' -f ($bytes / 1KB) }
  return "$bytes B"
}

function Get-Hint([string]$path) {
  $names = @(Get-ChildItem -LiteralPath $path -Force | Select-Object -First 200 | ForEach-Object Name)
  $hints = @()
  if ($names -contains 'Local State' -and ($names -contains 'Network' -or $names -contains 'Partitions' -or $names -contains 'Code Cache')) { $hints += 'electron/chromium-data' }
  if (@($names | Where-Object { $_ -like '*.exe' }).Count) { $hints += 'has-exe' }
  if (@($names | Where-Object { $_ -match '(?i)^(saves?|savegames?|profiles?|worlds?)$' }).Count) { $hints += 'may-hold-saves' }
  if (@($names | Where-Object { $_ -like '*.vhdx' -or $_ -like '*.vmdk' }).Count) { $hints += 'virtual-disk' }
  $top = ($names | Select-Object -First 8) -join ', '
  [pscustomobject]@{ Hints = ($hints -join ' '); Top = $top }
}

function Add-FolderRows([string]$title, [string[]]$roots, [switch]$DotOnly) {
  Add-Line ''
  Add-Line "## $title"
  Add-Line 'size | files | last write | path | hints | top entries'
  foreach ($root in $roots) {
    if (-not (Test-Path -LiteralPath $root)) { continue }
    $dirs = Get-ChildItem -LiteralPath $root -Directory -Force | Where-Object { ($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -eq 0 }
    if ($DotOnly) { $dirs = $dirs | Where-Object { $_.Name -like '.*' } }
    foreach ($d in $dirs) {
      $m = Measure-Tree $d.FullName
      $h = Get-Hint $d.FullName
      $flag = if ($m.Denied) { ' access-denied-partly' } else { '' }
      Add-Line ('{0} | {1} | {2:yyyy-MM-dd} | {3} | {4}{5} | {6}' -f (Format-Size $m.Bytes), $m.Files, $m.Latest, $d.FullName, $h.Hints, $flag, $h.Top)
    }
  }
}

$L = $env:LOCALAPPDATA; $R = $env:APPDATA; $U = $env:USERPROFILE; $P = $env:ProgramData
$LL = Join-Path $U 'AppData\LocalLow'
# %TEMP% is often an 8.3 short path (C:\Users\ABCDEF~1\...); print the long form so paths copy cleanly into the delete list.
$env:TEMP = Join-Path $L 'Temp'

Add-Line "# windows-cleanup scan  $($started.ToString('yyyy-MM-dd HH:mm'))  user=$env:USERNAME  admin=$(([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator))"

Add-Line ''
Add-Line '## Drives'
Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Used -ne $null } | ForEach-Object {
  Add-Line ('{0}:  free {1} of {2}' -f $_.Name, (Format-Size $_.Free), (Format-Size ($_.Used + $_.Free)))
}

Add-Line ''
Add-Line '## Installed programs (registry): name | publisher | version | install date | install location | uninstall exe'
$uninstallKeys = 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKCU:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*'
Get-ItemProperty $uninstallKeys | Where-Object { $_.DisplayName -and -not $_.SystemComponent } | Sort-Object DisplayName -Unique | ForEach-Object {
  $exe = ''
  if ($_.UninstallString -match '"?([A-Za-z]:\\[^"]+?\.exe)') { $exe = $Matches[1] }
  Add-Line ('{0} | {1} | {2} | {3} | {4} | {5}' -f $_.DisplayName, $_.Publisher, $_.DisplayVersion, $_.InstallDate, $_.InstallLocation, $exe)
}

Add-Line ''
Add-Line '## Store (Appx) packages: name | family name'
Get-AppxPackage | Sort-Object Name -Unique | ForEach-Object { Add-Line ('{0} | {1}' -f $_.Name, $_.PackageFamilyName) }

Add-Line ''
Add-Line '## Running processes (distinct executables)'
Get-Process | Where-Object Path | Sort-Object Path -Unique | ForEach-Object { Add-Line $_.Path }

Add-Line ''
Add-Line '## Non-Microsoft services: name | state | start | binary'
Get-CimInstance Win32_Service | Where-Object { $_.PathName -and $_.PathName -notmatch '(?i)\\Windows\\(System32|SysWOW64|servicing)\\' } | Sort-Object Name | ForEach-Object {
  Add-Line ('{0} | {1} | {2} | {3}' -f $_.Name, $_.State, $_.StartMode, $_.PathName)
}

Add-Line ''
Add-Line '## PATH entries (portable tools live here too)'
(([Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')) -split ';') |
  Where-Object { $_ } | Sort-Object -Unique | ForEach-Object {
    $state = if (Test-Path -LiteralPath ([Environment]::ExpandEnvironmentVariables($_))) { 'ok' } else { 'MISSING' }
    Add-Line "$state | $_"
  }

Add-Line ''
Add-Line '## Startup entries whose program is missing: key | name | command'
'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run', 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run', 'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run' | ForEach-Object {
  $key = $_
  $props = Get-ItemProperty -LiteralPath $key
  if (-not $props) { return }
  $props.PSObject.Properties | Where-Object { $_.Name -notlike 'PS*' } | ForEach-Object {
    $cmd = [Environment]::ExpandEnvironmentVariables([string]$_.Value)
    if ($cmd -match '^"([^"]+)"' -or $cmd -match '^(\S+\.exe)') {
      if (-not (Test-Path -LiteralPath $Matches[1])) { Add-Line ('{0} | {1} | {2}' -f $key, $_.Name, $_.Value) }
    }
  }
}

Add-Line ''
Add-Line '## Shortcuts whose target is missing'
$shell = New-Object -ComObject WScript.Shell
$linkRoots = (Join-Path $R 'Microsoft\Windows\Start Menu'), (Join-Path $P 'Microsoft\Windows\Start Menu'), [Environment]::GetFolderPath('Desktop'), (Join-Path $env:PUBLIC 'Desktop')
Get-ChildItem $linkRoots -Recurse -Filter *.lnk -Force | ForEach-Object {
  $target = $shell.CreateShortcut($_.FullName).TargetPath
  if ($target -and $target -match '^[A-Za-z]:\\' -and -not (Test-Path -LiteralPath $target)) { Add-Line ('{0} -> {1}' -f $_.FullName, $target) }
}

Add-Line ''
Add-Line '## WSL distributions'
$env:WSL_UTF8 = '1'
$wsl = & wsl.exe -l -v 2>$null
if ($LASTEXITCODE -eq 0 -and $wsl) { $wsl | ForEach-Object { Add-Line ($_ -replace "`0", '') } } else { Add-Line '(WSL not installed or not answering)' }

Add-Line ''
Add-Line '## Recycle Bin'
$bin = (New-Object -ComObject Shell.Application).NameSpace(10)
$binBytes = [long]0; $binCount = 0
foreach ($i in $bin.Items()) { $binBytes += [long]$i.Size; $binCount++ }
Add-Line ('{0} items, {1}' -f $binCount, (Format-Size $binBytes))

Add-FolderRows 'Roaming (%APPDATA%)' @($R)
Add-FolderRows 'Local (%LOCALAPPDATA%)' @($L)
Add-FolderRows 'LocalLow' @($LL)
Add-FolderRows 'Per-user programs (%LOCALAPPDATA%\Programs)' @((Join-Path $L 'Programs'))
Add-FolderRows 'ProgramData' @($P)
Add-FolderRows 'Program Files' @($env:ProgramFiles, ${env:ProgramFiles(x86)})
Add-FolderRows 'User dot-folders' @($U) -DotOnly

Add-Line ''
Add-Line '## Store app data (%LOCALAPPDATA%\Packages): size | last write | folder | installed?'
$families = @(Get-AppxPackage | ForEach-Object PackageFamilyName)
Get-ChildItem -LiteralPath (Join-Path $L 'Packages') -Directory -Force | ForEach-Object {
  $m = Measure-Tree $_.FullName
  $state = if ($families -contains $_.Name) { 'installed' } else { 'NOT-INSTALLED' }
  Add-Line ('{0} | {1:yyyy-MM-dd} | {2} | {3}' -f (Format-Size $m.Bytes), $m.Latest, $_.Name, $state)
}

Add-Line ''
Add-Line '## Temp folders: size | files | last write | path'
foreach ($t in @($env:TEMP, (Join-Path $env:SystemRoot 'Temp'))) {
  if (-not (Test-Path -LiteralPath $t)) { continue }
  $m = Measure-Tree $t
  $note = if ($m.Denied) { ' (partly access-denied; run elevated to see all)' } else { '' }
  Add-Line ('TOTAL {0} | {1} | {2:yyyy-MM-dd} | {3}{4}' -f (Format-Size $m.Bytes), $m.Files, $m.Latest, $t, $note)
  Get-ChildItem -LiteralPath $t -Force | ForEach-Object {
    $c = Measure-Tree $_.FullName
    [pscustomobject]@{ Bytes = $c.Bytes; Row = ('{0} | {1} | {2:yyyy-MM-dd} | {3}' -f (Format-Size $c.Bytes), $c.Files, $c.Latest, $_.FullName) }
  } | Sort-Object Bytes -Descending | Select-Object -First 40 | ForEach-Object { Add-Line ('  ' + $_.Row) }
}
Add-Line 'Temp files that look like unsaved work (autosave/recovery) - keep unless the user says otherwise:'
Get-ChildItem -LiteralPath $env:TEMP -Recurse -Force -File | Where-Object { $_.Name -match '(?i)(\.blend\d*|\.asd|\.wbk)$|autosave|recover' } |
  Select-Object -First 50 | ForEach-Object { Add-Line ('  {0} | {1:yyyy-MM-dd} | {2}' -f (Format-Size $_.Length), $_.LastWriteTime, $_.FullName) }

Add-Line ''
Add-Line '## Known cache, dump and leftover locations that exist: size | files | last write | path'
$known = @(
  "$L\CrashDumps", "$L\Microsoft\Windows\WER", "$P\Microsoft\Windows\WER", "$env:SystemRoot\Minidump", "$env:SystemRoot\MEMORY.DMP",
  "$env:SystemRoot\LiveKernelReports", "$env:SystemRoot\SoftwareDistribution\Download", "$env:SystemDrive\Windows.old",
  "$env:SystemRoot\ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache",
  "$L\Microsoft\Windows\Explorer\thumbcache_*.db", "$L\Microsoft\Windows\INetCache", "$L\D3DSCache",
  "$L\AMD\DxCache", "$L\AMD\DxcCache", "$L\AMD\GLCache", "$L\AMD\VkCache", "$L\NVIDIA\DXCache", "$L\NVIDIA\GLCache", "$LL\NVIDIA\PerDriverVersion\DXCache",
  "$L\Google\Chrome\User Data\*\Cache", "$L\Google\Chrome\User Data\*\Code Cache", "$L\Google\Chrome\User Data\*\GPUCache",
  "$L\Microsoft\Edge\User Data\*\Cache", "$L\Microsoft\Edge\User Data\*\Code Cache", "$L\Microsoft\Edge\User Data\*\GPUCache",
  "$L\BraveSoftware\Brave-Browser\User Data\*\Cache", "$L\BraveSoftware\Brave-Browser\User Data\*\Code Cache", "$L\BraveSoftware\Brave-Browser\User Data\*\GPUCache",
  "$L\Mozilla\Firefox\Profiles\*\cache2",
  "$R\Code\Cache", "$R\Code\CachedData", "$R\Code\CachedExtensionVSIXs", "$R\Code\logs", "$R\discord\Cache", "$R\Slack\Cache", "$R\Microsoft\Teams\Cache",
  "$L\npm-cache", "$L\pnpm-cache", "$L\pnpm\store", "$L\Yarn\Cache", "$L\pip\cache", "$L\uv\cache", "$L\pypoetry\Cache", "$L\Jedi",
  "$U\.nuget\packages", "$L\NuGet\v3-cache", "$U\.gradle\caches", "$U\.m2\repository", "$U\.cargo\registry", "$L\go-build", "$U\go\pkg\mod",
  "$L\ms-playwright", "$L\ms-playwright-go", "$L\electron\Cache", "$L\electron-builder\Cache", "$U\.cache",
  "$L\Docker\wsl", "$L\Steam\htmlcache", "${env:ProgramFiles(x86)}\Steam\steamapps\shadercache", "$env:ProgramFiles\Steam\steamapps\shadercache",
  "$L\EpicGamesLauncher\Saved\webcache*", "$L\SquirrelTemp", "$L\*-updater", "$L\Package Cache"
)
foreach ($pattern in $known) {
  foreach ($hit in @(Resolve-Path -Path $pattern | ForEach-Object ProviderPath)) {
    $m = Measure-Tree $hit
    if ($m) { Add-Line ('{0} | {1} | {2:yyyy-MM-dd} | {3}' -f (Format-Size $m.Bytes), $m.Files, $m.Latest, $hit) }
  }
}

Add-Line ''
Add-Line "## Downloads: installers and archives older than $DownloadsDays days (user files: ask item by item)"
$downloads = Join-Path $U 'Downloads'
$installerTypes = '.exe', '.msi', '.msix', '.msixbundle', '.appx', '.zip', '.7z', '.rar', '.iso', '.img', '.gz', '.tgz', '.xz', '.dmg', '.pkg'
Get-ChildItem -LiteralPath $downloads -File -Force -Recurse -Depth 1 |
  Where-Object { $installerTypes -contains $_.Extension.ToLowerInvariant() -and $_.LastWriteTime -lt $started.AddDays(-$DownloadsDays) } |
  Sort-Object Length -Descending | Select-Object -First 40 |
  ForEach-Object { Add-Line ('{0} | {1:yyyy-MM-dd} | {2}' -f (Format-Size $_.Length), $_.LastWriteTime, $_.FullName) }

Add-Line ''
Add-Line ("# done in {0:N0} s" -f ((Get-Date) - $started).TotalSeconds)
$dir = Split-Path -Parent $OutFile
if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
[System.IO.File]::WriteAllLines($OutFile, $lines, (New-Object System.Text.UTF8Encoding($true)))
Write-Output "scan written to $OutFile ($($lines.Count) lines)"
