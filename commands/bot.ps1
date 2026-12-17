param([string]$Username = 'SparkingBot')

$ErrorActionPreference = 'Stop'
& "$PSScriptRoot/bot-build.ps1"
& "$PSScriptRoot/bot-config.ps1" -Username $Username
& "$PSScriptRoot/deploy.ps1"
