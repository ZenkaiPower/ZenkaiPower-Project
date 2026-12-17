param([string]$Username = 'SparkingBot')

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

if (Test-Path -LiteralPath (Join-Path $repoRoot 'server/bot.local.json')) {
    throw 'server/bot.local.json already exists. For this bot, set ZENKAIPOWER_BOT_CREDENTIAL to the original credential, then run bot-build.ps1 and deploy.ps1.'
}
if ($env:ZENKAIPOWER_BOT_CREDENTIAL -cnotmatch '^[a-f0-9]{64}$') {
    throw 'Set ZENKAIPOWER_BOT_CREDENTIAL in this PowerShell session to a credential with exactly 64 lowercase hex characters.'
}

& docker run --rm --entrypoint python3 -e ZENKAIPOWER_BOT_CREDENTIAL `
    --mount "type=bind,source=$repoRoot,target=/work" -w /work zenkaipower/zenkaipower:latest `
    server/tools/bot_config.py --username "$Username"
if ($LASTEXITCODE -ne 0) { throw 'Bot configuration failed.' }
