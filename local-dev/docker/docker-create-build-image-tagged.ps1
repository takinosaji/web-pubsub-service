$location = Get-Location
Set-Location $PSScriptRoot

trap {
    Set-Location $location
}

docker build --no-cache -f $PSScriptRoot\..\..\ci\Dockerfile-Build -t web-pubsub-service-build:latest $PSScriptRoot\..\..

Set-Location $location