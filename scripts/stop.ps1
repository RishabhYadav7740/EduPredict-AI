$file = Join-Path (Split-Path $PSScriptRoot) '.runtime/services.json'
if (!(Test-Path -LiteralPath $file)) { return }
$state = Get-Content -Raw -LiteralPath $file | ConvertFrom-Json
foreach ($entry in $state.processes) {
    $process = Get-Process -Id $entry.id -ErrorAction SilentlyContinue
    if ($process -and $process.StartTime.ToUniversalTime().Ticks.ToString() -eq $entry.start) {
        taskkill.exe /PID $process.Id /T /F | Out-Null
        if ($LASTEXITCODE -ne 0 -and (Get-Process -Id $process.Id -ErrorAction SilentlyContinue)) {
            throw "Could not stop EduPredict process $($process.Id)."
        }
    }
}
Remove-Item -LiteralPath $file


