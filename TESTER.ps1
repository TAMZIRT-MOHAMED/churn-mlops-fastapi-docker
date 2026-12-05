$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
docker compose --profile outils run --rm entrainement python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests API echoues." }
docker compose --profile outils run --rm entrainement python scripts/smoke_api.py http://api:8000
if ($LASTEXITCODE -ne 0) { throw "Test conteneur echoue. Demarrer API." }
docker compose --profile outils run --rm dags-check
if ($LASTEXITCODE -ne 0) { throw "Verification des DAGs echouee." }
