<#
.SYNOPSIS
  Deletes exactly the paths listed in a file, after the user approved them. Safe to run again: paths already
  gone are reported as MISSING, so an interrupted run resumes where it stopped.
.DESCRIPTION
  List file: one path per line, # starts a comment. A line ending in \* empties that folder but keeps the
  folder itself. -Keep names (wildcards allowed) are never deleted inside a \* folder.
  Never follows junctions or symlinks: the link is removed, its target is untouched.
  Refuses system folders, the roots of user folders, and user document folders.
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File remove.ps1 -ListFile approved.txt -DryRun
  powershell -NoProfile -ExecutionPolicy Bypass -File remove.ps1 -ListFile approved.txt -Keep claude,*.blend -LogFile remove.log
#>
param(
  [Parameter(Mandatory = $true)][string]$ListFile,
  [string[]]$Keep = @(),
  [switch]$DryRun,
  [switch]$RecycleBin,
  [string]$LogFile
)

$ErrorActionPreference = 'Stop'
$U = $env:USERPROFILE
# powershell -File passes "a,b" as one string, so split it here.
$Keep = @($Keep | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })

function Format-Size([long]$bytes) {
  if ([Math]::Abs($bytes) -ge 1GB) { return '{0:N2} GB' -f ($bytes / 1GB) }
  if ([Math]::Abs($bytes) -ge 1MB) { return '{0:N1} MB' -f ($bytes / 1MB) }
  if ([Math]::Abs($bytes) -ge 1KB) { return '{0:N0} KB' -f ($bytes / 1KB) }
  return "$bytes B"
}

Add-Type -Namespace WinCleanup -Name Native -MemberDefinition '[DllImport("kernel32.dll", CharSet = CharSet.Unicode)] public static extern uint GetLongPathName(string shortPath, System.Text.StringBuilder longPath, uint size);'

# Expands variables and 8.3 short names (C:\Users\ABCDEF~1) so the protection checks compare like with like.
function Get-FullPath([string]$p) {
  $full = [System.IO.Path]::GetFullPath([Environment]::ExpandEnvironmentVariables($p.Trim()))
  if ($full.Contains('~')) {
    $buffer = New-Object System.Text.StringBuilder 1024
    $probe = $full
    $tail = ''
    while ($probe -and -not (Test-Path -LiteralPath $probe)) { $tail = '\' + (Split-Path -Leaf $probe) + $tail; $probe = Split-Path -Parent $probe }
    if ($probe -and [WinCleanup.Native]::GetLongPathName($probe, $buffer, 1024) -gt 0) { $full = $buffer.ToString() + $tail }
  }
  if ($full.Length -gt 3) { $full = $full.TrimEnd('\') }
  $full
}

# Deleting these (or anything under the first group) would break Windows, an app or the user's own files.
$blockedTrees = @(
  "$env:SystemRoot", "$env:ProgramData\Package Cache", "$env:ProgramData\Microsoft", "$env:ProgramData\Packages",
  "$U\Documents", "$U\Desktop", "$U\Pictures", "$U\Videos", "$U\Music", "$U\Saved Games", "$U\OneDrive", "$U\Favorites", "$U\Contacts",
  "$U\.ssh", "$U\.gnupg", "$U\AppData\Roaming\Microsoft\Credentials", "$U\AppData\Local\Microsoft\Credentials",
  "$U\AppData\Roaming\Microsoft\Protect", "$U\AppData\Roaming\Microsoft\SystemCertificates", "$U\AppData\Local\Microsoft\Windows\UsrClass.dat"
) | ForEach-Object { Get-FullPath $_ }
$allowedInsideProtected = @("$env:SystemRoot\Temp", "$env:SystemRoot\Minidump", "$env:SystemRoot\LiveKernelReports", "$env:SystemRoot\MEMORY.DMP", "$env:ProgramData\Microsoft\Windows\WER\ReportArchive", "$env:ProgramData\Microsoft\Windows\WER\ReportQueue") | ForEach-Object { Get-FullPath $_ }
$blockedExact = @(
  $U, "$U\AppData", "$U\AppData\Roaming", "$U\AppData\Local", "$U\AppData\LocalLow", "$U\AppData\Local\Programs",
  "$U\AppData\Local\Packages", "$U\AppData\Local\Microsoft", "$U\AppData\Roaming\Microsoft", "$U\Downloads", $env:ProgramData,
  $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:PUBLIC, "$env:SystemDrive\Users", $env:TEMP, "$U\AppData\Local\Temp"
) | Where-Object { $_ } | ForEach-Object { Get-FullPath $_ }

function Test-Under([string]$path, [string]$root) { $path -eq $root -or $path.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase) }

function Get-BlockReason([string]$path) {
  if ($path.Length -le 3) { return 'drive root' }
  foreach ($b in $blockedExact) { if ($path -eq $b) { return "protected folder itself ($b); list its children instead" } }
  foreach ($a in $allowedInsideProtected) { if (Test-Under $path $a) { return $null } }
  foreach ($b in $blockedTrees) { if (Test-Under $path $b) { return "inside protected folder ($b)" } }
  return $null
}

function Measure-Tree([string]$path) {
  $bytes = [long]0
  $item = Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
  if (-not $item) { return [long]0 }
  if (-not $item.PSIsContainer) { return [long]$item.Length }
  if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { return [long]0 }
  $stack = New-Object System.Collections.Generic.Stack[System.IO.DirectoryInfo]
  $stack.Push([IO.DirectoryInfo]$item.FullName)
  while ($stack.Count -gt 0) {
    $dir = $stack.Pop()
    try {
      foreach ($f in $dir.EnumerateFiles()) { $bytes += $f.Length }
      foreach ($d in $dir.EnumerateDirectories()) { if (($d.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) { $stack.Push($d) } }
    } catch { }
  }
  $bytes
}

# Best effort, bottom-up: a locked file is skipped and everything else still goes.
function Remove-Tree([string]$path) {
  $item = Get-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
  if (-not $item) { return }
  if (-not $item.PSIsContainer) {
    try { $item.Attributes = 'Normal'; $item.Delete() } catch { }
    return
  }
  if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
    try { [IO.Directory]::Delete($item.FullName, $false) } catch { }
    return
  }
  $order = New-Object System.Collections.Generic.List[string]
  $stack = New-Object System.Collections.Generic.Stack[System.IO.DirectoryInfo]
  $stack.Push([IO.DirectoryInfo]$item.FullName)
  while ($stack.Count -gt 0) {
    $dir = $stack.Pop()
    $order.Add($dir.FullName)
    try {
      foreach ($f in $dir.EnumerateFiles()) { try { $f.Attributes = 'Normal'; $f.Delete() } catch { } }
      foreach ($d in $dir.EnumerateDirectories()) {
        if ($d.Attributes -band [IO.FileAttributes]::ReparsePoint) { try { [IO.Directory]::Delete($d.FullName, $false) } catch { } }
        else { $stack.Push($d) }
      }
    } catch { }
  }
  for ($i = $order.Count - 1; $i -ge 0; $i--) { try { [IO.Directory]::Delete($order[$i], $false) } catch { } }
}

function Send-ToRecycleBin([string]$path) {
  Add-Type -AssemblyName Microsoft.VisualBasic
  $mode = [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin
  $ui = [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs
  try {
    if (Test-Path -LiteralPath $path -PathType Container) { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($path, $ui, $mode) }
    else { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($path, $ui, $mode) }
  } catch { }
}

$out = New-Object System.Collections.Generic.List[string]
function Write-Result([string]$text) { $out.Add($text); Write-Output $text }

$targets = New-Object System.Collections.Generic.List[string]
foreach ($raw in [IO.File]::ReadAllLines((Get-FullPath $ListFile))) {
  $line = $raw.Trim()
  if (-not $line -or $line.StartsWith('#')) { continue }
  $emptyOnly = $line.EndsWith('\*')
  $path = Get-FullPath ($line -replace '\\\*$', '')
  if ($emptyOnly) {
    $reason = Get-BlockReason (Join-Path $path 'x')
    if ($reason) { Write-Result "BLOCKED  $line  ($reason)"; continue }
    if (-not (Test-Path -LiteralPath $path)) { Write-Result "MISSING  $line"; continue }
    Get-ChildItem -LiteralPath $path -Force -ErrorAction SilentlyContinue | ForEach-Object {
      $name = $_.Name
      if (@($Keep | Where-Object { $name -like $_ }).Count) { Write-Result "KEPT     $($_.FullName)" } else { $targets.Add($_.FullName) }
    }
    continue
  }
  $reason = Get-BlockReason $path
  if ($reason) { Write-Result "BLOCKED  $path  ($reason)"; continue }
  if (-not (Test-Path -LiteralPath $path)) { Write-Result "MISSING  $path"; continue }
  $targets.Add($path)
}

$drives = @{}
foreach ($t in $targets) { $drives[$t.Substring(0, 1)] = $true }
$freeBefore = @{}
foreach ($d in $drives.Keys) { $freeBefore[$d] = (Get-PSDrive $d).Free }

$total = [long]0; $left = [long]0
foreach ($t in $targets) {
  $before = Measure-Tree $t
  if ($DryRun) { Write-Result ('WOULD    {0,10}  {1}' -f (Format-Size $before), $t); $total += $before; continue }
  if ($RecycleBin) { Send-ToRecycleBin $t } else { Remove-Tree $t }
  if (Test-Path -LiteralPath $t) {
    $rest = Measure-Tree $t
    $left += $rest; $total += ($before - $rest)
    Write-Result ('PARTIAL  {0,10} freed, {1} left (in use or needs admin)  {2}' -f (Format-Size ($before - $rest)), (Format-Size $rest), $t)
  } else {
    $total += $before
    Write-Result ('DELETED  {0,10}  {1}' -f (Format-Size $before), $t)
  }
}

$verb = if ($DryRun) { 'would free' } elseif ($RecycleBin) { 'moved to Recycle Bin' } else { 'freed' }
Write-Result ('TOTAL    {0} {1} across {2} item(s); {3} could not be removed' -f $verb, (Format-Size $total), $targets.Count, (Format-Size $left))
if (-not $DryRun -and -not $RecycleBin) {
  foreach ($d in $drives.Keys) { Write-Result ('DRIVE    {0}: free space grew by {1}' -f $d, (Format-Size ((Get-PSDrive $d).Free - $freeBefore[$d]))) }
}
if ($LogFile) { [IO.File]::AppendAllLines((Get-FullPath $LogFile), $out) }
