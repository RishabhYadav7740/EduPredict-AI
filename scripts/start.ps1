param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
if (Test-Path '.runtime/services.json') { & "$PSScriptRoot/stop.ps1" }
if (!(Test-Path '.venv/Scripts/python.exe') -or !(Test-Path 'frontend/node_modules/vite/bin/vite.js')) {
    & "$PSScriptRoot/setup.ps1"
}
$runtime = (New-Item -ItemType Directory -Force '.runtime').FullName
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
$node = (Get-Command node.exe).Source
$front = (Resolve-Path 'frontend').Path

function Find-FreePort([int]$start) {
    foreach ($port in $start..($start + 30)) {
        $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port)
        try { $listener.Start(); return $port } catch [Net.Sockets.SocketException] {} finally { $listener.Stop() }
    }
    throw "No available local port after $start."
}
function Wait-Ready($process, $url) {
    foreach ($attempt in 1..90) {
        if ($process.HasExited) { throw "Service exited. See logs in $runtime." }
        try { $response = Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 $url; if ($response.StatusCode -eq 200) { return } } catch {}
        Start-Sleep -Milliseconds 600
    }
    throw "Timed out waiting for $url. See logs in $runtime."
}
$apiPort = Find-FreePort 8000
$webPort = Find-FreePort 5173
$api = "http://127.0.0.1:$apiPort"
$web = "http://127.0.0.1:$webPort"
$env:EDUPREDICT_API_TARGET = $api
$services = @()
function Save-Services {
    @{api=$api;web=$web;processes=@($services | ForEach-Object {
        @{id=$_.Id;start=$_.StartTime.ToUniversalTime().Ticks.ToString()}
    })} | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $runtime 'services.json')
}
try {
    $services += Start-Process -FilePath $python -ArgumentList @('-m','uvicorn','backend.main:app','--host','127.0.0.1','--port',$apiPort) -WorkingDirectory (Get-Location).Path -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $runtime 'api.out.log') -RedirectStandardError (Join-Path $runtime 'api.err.log')
    Save-Services
    Wait-Ready $services[0] "$api/health"
    $services += Start-Process -FilePath $node -ArgumentList @('node_modules/vite/bin/vite.js','--host','127.0.0.1','--port',$webPort,'--strictPort') -WorkingDirectory $front -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $runtime 'web.out.log') -RedirectStandardError (Join-Path $runtime 'web.err.log')
    Save-Services
    Wait-Ready $services[1] "$web/api/health"
    Write-Host "Browser: $web/dashboard    API: $api    Swagger: $api/docs"
    if (!$NoBrowser) { Start-Process "$web/dashboard" }
} catch {
    & "$PSScriptRoot/stop.ps1"
    throw
}

