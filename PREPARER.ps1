$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
docker info | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Demarrer Docker Desktop en mode conteneurs Linux." }
docker compose --profile outils run --build --rm entrainement
if ($LASTEXITCODE -ne 0) { throw "Entrainement echoue. Consulter les messages." }
docker compose --profile outils run --rm entrainement python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests echoues." }
docker compose build api
if ($LASTEXITCODE -ne 0) { throw "Construction API echouee." }
Write-Host "Preparation terminee. Lancer ensuite DEMARRER.ps1."
