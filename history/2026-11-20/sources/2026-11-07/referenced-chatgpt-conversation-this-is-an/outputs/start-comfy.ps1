param([switch]$Background)
$ErrorActionPreference = 'Stop'
$comfyRoot = Split-Path $PSScriptRoot -Parent
$comfyPython = Join-Path $comfyRoot 'work\comfy-env\Scripts\python.exe'
$comfyMain = Join-Path $comfyRoot 'work\ComfyUI\main.py'
$comfyImages = Join-Path $PSScriptRoot 'comfy-images'
$comfyArgs = @($comfyMain, '--listen', '127.0.0.1', '--port', '8188', '--disable-auto-launch', '--offline', '--disable-all-custom-nodes', '--preview-method', 'none', '--reserve-vram', '1.0', '--output-directory', $comfyImages)
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
if ($Background) {
    try {
        $comfyExisting = Invoke-RestMethod -Uri 'http://127.0.0.1:8188/system_stats' -TimeoutSec 2
        if ($comfyExisting.system) { Write-Output 'ComfyUI is already running: http://127.0.0.1:8188'; return }
    } catch { }
    $comfyLog = Join-Path $comfyRoot 'work\comfy-server.log'
    $comfyErrorLog = Join-Path $comfyRoot 'work\comfy-server-error.log'
    $comfyQuotedArgs = $comfyArgs | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }
    $comfyProcess = Start-Process -FilePath $comfyPython -ArgumentList $comfyQuotedArgs -WorkingDirectory (Split-Path $comfyMain -Parent) -WindowStyle Hidden -RedirectStandardOutput $comfyLog -RedirectStandardError $comfyErrorLog -PassThru
    $comfyProcess.Id | Set-Content -LiteralPath (Join-Path $comfyRoot 'work\comfy-server.pid')
    Write-Output "ComfyUI starting, PID $($comfyProcess.Id). Address: http://127.0.0.1:8188"
} else {
    & $comfyPython @comfyArgs
    if ($LASTEXITCODE -ne 0) { throw "ComfyUI exited with code $LASTEXITCODE" }
}
