param([switch]$DryRun)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$resetArgs = @()
if ($DryRun) { $resetArgs += '--dry-run' }

& docker run --rm -it --platform linux/amd64 --entrypoint python3 `
    --mount "type=bind,source=$repoRoot,target=/work" -w /work zenkaipower/zenkaipower:latest `
    server/tools/clear_d1.py @resetArgs
if ($LASTEXITCODE -ne 0) { throw 'Server factory reset command failed.' }
