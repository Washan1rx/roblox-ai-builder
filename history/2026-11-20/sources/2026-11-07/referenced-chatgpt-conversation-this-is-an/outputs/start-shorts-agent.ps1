param(
    [string]$Idea,
    [ValidateRange(10,60)][int]$Seconds = 30,
    [ValidateRange(1,8)][int]$Scenes = 3,
    [string]$OutputDirectory,
    [switch]$PlanOnly,
    [switch]$Json,
    [switch]$Trace
)
$ErrorActionPreference = 'Stop'
$shortsPython = Join-Path (Split-Path $PSScriptRoot -Parent) 'work\shorts-env\Scripts\python.exe'
$shortsArgs = @((Join-Path $PSScriptRoot 'start-shorts-agent.py'), '--seconds', $Seconds, '--scenes', $Scenes)
if ($Idea) { $shortsArgs += @('--idea', $Idea) }
if ($OutputDirectory) { $shortsArgs += @('--output-dir', $OutputDirectory) }
if ($PlanOnly) { $shortsArgs += '--plan-only' }
if ($Json) { $shortsArgs += '--json' }
if ($Trace) { $shortsArgs += '--trace' }
& $shortsPython @shortsArgs
if ($LASTEXITCODE -ne 0) { throw "Local Claude Code failed ($LASTEXITCODE)" }
