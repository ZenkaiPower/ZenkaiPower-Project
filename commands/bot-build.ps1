$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

& docker run --rm --platform linux/amd64 --entrypoint /bin/sh -e ZENKAIPOWER_BOT_CREDENTIAL `
    --mount "type=bind,source=$repoRoot,target=/src" -w /src zenkaipower/zenkaipower:latest `
    port/bot/build.sh all
if ($LASTEXITCODE -ne 0) { throw 'Bot build failed.' }
