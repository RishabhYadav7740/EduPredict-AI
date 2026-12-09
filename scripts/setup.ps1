$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
if (!(Test-Path '.venv/Scripts/python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment setup failed.' }
}
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
$env:DISABLE_SQLALCHEMY_CEXT = '1'
& $python -m pip install --no-binary sqlalchemy -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
if (!(Test-Path 'models/student_pipeline.pkl')) {
    & $python -m ml.train
    if ($LASTEXITCODE -ne 0) { throw 'Model training failed.' }
}
if (!(Test-Path '.env')) { Copy-Item .env.example .env }
$npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
if (!$npm) {
    $tools = New-Item -ItemType Directory -Force '.tools'
    $archive = Join-Path $tools.FullName 'npm.tgz'
    if (!(Test-Path '.tools/package/bin/npm-cli.js')) {
        curl.exe -fsSL 'https://registry.npmjs.org/npm/-/npm-11.6.2.tgz' -o $archive
        if ($LASTEXITCODE -ne 0) { throw 'Project npm download failed.' }
        tar -xzf $archive -C $tools.FullName
        if ($LASTEXITCODE -ne 0) { throw 'Project npm extraction failed.' }
    }
}
Push-Location frontend
try {
    if ($npm) { & $npm.Source ci } else { node ../.tools/package/bin/npm-cli.js ci }
    if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed.' }
} finally { Pop-Location }


