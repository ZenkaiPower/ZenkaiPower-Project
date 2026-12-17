$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

& docker run --rm -it --platform linux/amd64 --entrypoint python3 `
    --mount "type=bind,source=$repoRoot,target=/work" -w /work zenkaipower/zenkaipower:latest `
    server/tools/deploy_portable.py
if ($LASTEXITCODE -ne 0) { throw 'Matchmaking server deployment failed.' }
