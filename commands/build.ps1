$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$image = 'zenkaipower/zenkaipower:latest'

Push-Location $repoRoot
try {
    $version = (Get-Content -Raw game-info.json | ConvertFrom-Json).version
    if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'Set the release version in game-info.json to major.minor.patch.' }

    & docker tag $image zenkaipower:latest
    if ($LASTEXITCODE -ne 0) { throw 'Docker image tagging failed.' }

    $oldSkipImageBuild = $env:ZENKAIPOWER_SKIP_IMAGE_BUILD
    $oldRepository = $env:GITHUB_REPOSITORY
    $oldReleaseTag = $env:ZENKAIPOWER_RELEASE_TAG
    try {
        $env:ZENKAIPOWER_SKIP_IMAGE_BUILD = '1'
        $env:GITHUB_REPOSITORY = 'ZenkaiPower/ZenkaiPower-Project'
        $env:ZENKAIPOWER_RELEASE_TAG = "v$version"
        & (Join-Path $repoRoot 'port/release/build.ps1') all -Release
        & (Join-Path $repoRoot 'port/release/build.ps1') android -Release
    } finally {
        $env:ZENKAIPOWER_SKIP_IMAGE_BUILD = $oldSkipImageBuild
        $env:GITHUB_REPOSITORY = $oldRepository
        $env:ZENKAIPOWER_RELEASE_TAG = $oldReleaseTag
    }
} finally {
    Pop-Location
}
