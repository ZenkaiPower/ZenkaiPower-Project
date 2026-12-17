$ErrorActionPreference = 'Stop'

$named = & docker ps -q --filter 'name=^/zenkaipower-pages-preview$'
if ($LASTEXITCODE -ne 0) { throw 'Could not find the website preview container.' }
$older = & docker ps -q --filter 'ancestor=zenkaipower/zenkaipower:latest' --filter 'publish=4000'
if ($LASTEXITCODE -ne 0) { throw 'Could not check for older website preview containers.' }

foreach ($container in (@($named) + @($older) | Where-Object { $_ } | Select-Object -Unique)) {
    & docker stop $container
    if ($LASTEXITCODE -ne 0) { throw "Could not stop website preview container $container." }
}
