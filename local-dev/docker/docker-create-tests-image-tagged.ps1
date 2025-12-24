$location = Get-Location
Set-Location $PSScriptRoot

trap {
    Set-Location $location
}

docker build --no-cache -f $PSScriptRoot\..\..\ci\Dockerfile-Tests -t web-pubsub-service-tests:latest $PSScriptRoot\..\..

Set-Location $location