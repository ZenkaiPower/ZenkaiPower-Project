$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

& "$PSScriptRoot/website-stop.ps1"
& docker run --rm --name zenkaipower-pages-preview --platform linux/amd64 -p 4000:4000 `
    --mount "type=bind,source=$repoRoot,target=/work" --entrypoint python3 `
    zenkaipower/zenkaipower:latest -u web/preview.py
if ($LASTEXITCODE -ne 0) { throw 'Website preview failed.' }
