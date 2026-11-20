param(
    [Parameter(Mandatory=$true)][string]$TextFile,
    [string]$OutputDirectory = (Join-Path $PSScriptRoot ('speech-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))),
    [switch]$Video
)
$ErrorActionPreference = 'Stop'
$speechPython = Join-Path (Split-Path $PSScriptRoot -Parent) 'work\shorts-env\Scripts\python.exe'
$speechArgs = @((Join-Path $PSScriptRoot 'speech-stage.py'), (Resolve-Path -LiteralPath $TextFile).Path, '--output-dir', $OutputDirectory)
if ($Video) { $speechArgs += '--video' }
& $speechPython @speechArgs
if ($LASTEXITCODE -ne 0) { throw "Speech stage failed ($LASTEXITCODE)" }
