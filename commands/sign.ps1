$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$image = 'zenkaipower/zenkaipower:latest'

Push-Location $repoRoot
try {
    $version = (Get-Content -Raw game-info.json | ConvertFrom-Json).version
    if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Set the release version in game-info.json to major.minor.patch.' }

    $extractAndSign = @'
version=$1
staging=$(mktemp -d)
python3 -m zipfile -e "release/ZenkaiPower-v${version}-linux-x64.zip" "$staging/linux"
python3 -m zipfile -e "release/ZenkaiPower-v${version}-windows-x64.zip" "$staging/windows"
exec python3 port/tools/make_online_signature.py --stdout \
  --build "$staging/linux/ZenkaiPower-Linux/ZenkaiPower" \
  --build "$staging/windows/ZenkaiPower-Windows/ZenkaiPower.exe" \
  --build "release/ZenkaiPower-v${version}-android-arm64.apk"
# Absorb the final line ending added by Windows PowerShell.
'@
    $extractAndSign = $extractAndSign -replace "`r", ''
    $policyOutput = $extractAndSign | & docker run --rm -i --platform linux/amd64 --entrypoint /bin/sh `
        --mount "type=bind,source=$repoRoot,target=/work,readonly" -w /work $image `
        -es -- "$version"
    if ($LASTEXITCODE -ne 0) { throw 'Signature generation failed; policy was not changed.' }

    $policyJson = $policyOutput -join "`n"
    $policy = $policyJson | ConvertFrom-Json -ErrorAction Stop
    if ($policy.scheme -ne 'zenkaipower-binaries-v2' -or $policy.signatures -isnot [pscustomobject]) {
        throw 'Invalid signature policy; policy was not changed.'
    }
    [System.IO.File]::WriteAllText(
        (Join-Path $repoRoot 'server/data/game_data_signature.json'),
        $policyJson + "`n", [System.Text.UTF8Encoding]::new($false))
} finally {
    Pop-Location
}
