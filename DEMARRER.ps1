$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
docker compose up -d api
if ($LASTEXITCODE -ne 0) { throw "Demarrage echoue. Executer PREPARER.ps1." }
Write-Host "API : http://localhost:8000/docs"
Write-Host "Etat : http://localhost:8000/health"
