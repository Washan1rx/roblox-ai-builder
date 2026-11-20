param(
    [string]$Idea,
    [ValidateRange(10,60)][int]$Seconds = 30,
    [ValidateRange(1,8)][int]$Scenes = 3,
    [string]$OutputDirectory,
    [string]$PlanFile,
    [string]$Resume,
    [switch]$PlanOnly
)
$ErrorActionPreference = 'Stop'
$shortsPython = Join-Path (Split-Path $PSScriptRoot -Parent) 'work\shorts-env\Scripts\python.exe'
$shortsArgs = @((Join-Path $PSScriptRoot 'make-short.py'), '--seconds', $Seconds, '--scenes', $Scenes)
if ($Idea) { $shortsArgs += @('--idea', $Idea) }
if ($OutputDirectory) { $shortsArgs += @('--output-dir', $OutputDirectory) }
if ($PlanFile) { $shortsArgs += @('--plan-file', $PlanFile) }
if ($Resume) { $shortsArgs += @('--resume', $Resume) }
if ($PlanOnly) { $shortsArgs += '--plan-only' }
if (-not ($Idea -or $PlanFile -or $Resume)) { throw 'Provide -Idea, -PlanFile or -Resume' }
& $shortsPython @shortsArgs
if ($LASTEXITCODE -ne 0) { throw "Shorts pipeline failed ($LASTEXITCODE). Previous steps remain in the run folder." }
