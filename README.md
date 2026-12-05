# TP 6 — API de prédiction Churn sous Windows

Projet du module Cloud DataOps MLOps, encadré par Pr. ROUTAIB Hayat.
Ce dossier contient le code, un modèle recréé, les tests, les trois DAGs, les Dockerfiles et la CI GitHub Actions.

## Provenance et résultats

L'ancien fichier model.joblib et la base MLflow de votre ordinateur Linux ne nous ont pas été transmis.
Ce projet reconstruit donc un modèle à partir du générateur synthétique récupéré des TP précédents : 7 000 clients, graine 42, avec anomalies injectées.
Les résultats et les numéros de version sont propres à cette reconstruction, pas ceux du compte rendu TP5.
Un modèle exporté est inclus pour inspection. Pour Windows/Docker, commencez par PREPARER.ps1 : il le régénère dans Linux avec les dépendances du conteneur.
Aucune métrique ancienne n'est codée en dur. Le scénario de client à risque est réellement testé.
Les bornes de l'API sont des choix explicites du projet, pas des valeurs imposées par l'énoncé.

## 1. Préparer Windows

- Extraire entièrement le ZIP, par exemple dans `C:\Projets\TP6_Churn_Windows` (pas directement dans l'archive).
- Démarrer Docker Desktop et attendre que le moteur soit prêt.
- Utiliser le moteur **conteneurs Linux** de Docker Desktop.
- Une connexion Internet est requise au premier build pour télécharger les images et les bibliothèques.
- Ouvrir **PowerShell dans ce dossier** : l'explorateur doit afficher README.md, compose.yaml et les scripts PS1.
- Aucun Python, MLflow ou Airflow natif Windows n'est nécessaire pour les commandes Docker ci-dessous.

Vérifier :

```powershell
docker version
docker compose version
docker info --format '{{.OSType}}'
```

La dernière commande doit afficher `linux`.

## 2. Préparer les données, entraîner et tester

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\PREPARER.ps1
```

Cette option s'applique seulement au processus lancé ; elle ne modifie pas la politique permanente de Windows.
Le script exécute successivement :

1. Construction de l'environnement d'entraînement.
2. Génération de 7 070 lignes brutes puis dédoublonnage en 7 000 clients.
3. Conversion des consommations négatives en valeurs manquantes.
4. Split stratifié 80/20, graine 42, imputation médiane apprise sur l'entraînement uniquement.
5. Quatre configurations : logistique C=0,1 et C=1 ; forêt 200 arbres profondeur 6 ; forêt 300 arbres sans limite.
6. Enregistrement dans MLflow, seuil AUC 0,75, alias champion et export du pipeline complet.
7. Tests API et données puis construction de `churn-api:1.0`.

Les fichiers de suivi sont `mlflow.db`, `mlartifacts/`, `model/metadata.json` et `resultats/comparaison.json`.
Chaque nouvelle préparation crée quatre nouveaux runs. La sélection porte uniquement sur ces quatre runs.
Le numéro de version affiché est donc susceptible d'augmenter à chaque préparation.

## 3. Démarrer l'API

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\DEMARRER.ps1
```

Ouvrir :

- Documentation interactive : http://localhost:8000/docs
- État : http://localhost:8000/health

Le modèle est chargé au démarrage via lifespan. /health n'est disponible qu'après ce chargement.
Le conteneur de l'API ne contient ni MLflow ni Airflow. Il utilise le pipeline exporté, ses métadonnées, FastAPI et les dépendances de prédiction.

## 4. Envoyer une prédiction dans PowerShell

```powershell
$client = Get-Content .\exemples\client.json -Raw
Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -ContentType 'application/json' -Body $client
```

La sortie contient `probabilite`, `classe` (seuil 0,5) et `version_modele`.
Pour utiliser curl sous Windows, appeler **curl.exe**, car curl peut être un alias PowerShell :

```powershell
curl.exe -s http://localhost:8000/health
curl.exe -s -X POST http://localhost:8000/predict -H "Content-Type: application/json" --data-binary "@exemples/client.json"
curl.exe -i -X POST http://localhost:8000/predict -H "Content-Type: application/json" --data-binary "@exemples/client_invalide.json"
```

La dernière requête doit retourner HTTP 422 : `Hebdo` n'est pas autorisé.
Les caractéristiques attendues sont :

| Champ | Règle |
|---|---|
| anciennete_mois | Entier de 0 à 1 200 |
| contrat | Mensuel, Annuel ou Biennal |
| forfait | Prepaye, Postpaye ou Pro |
| region | Nord, Centre, Sud ou Oriental |
| charges_mensuelles | Nombre fini de 0 à 5 000 |
| data_go_mois | Nombre fini de 0 à 100 000 |
| nb_appels_service_client | Entier de 0 à 1 000 |

Les champs supplémentaires sont refusés. client_id et churn ne doivent pas être envoyés.

## 5. Bonus predict_batch

```powershell
$objet = Get-Content .\exemples\client.json -Raw | ConvertFrom-Json
$lot = ConvertTo-Json -InputObject @($objet, $objet)
Invoke-RestMethod -Uri http://localhost:8000/predict_batch -Method Post -ContentType 'application/json' -Body $lot
```

L'endpoint accepte entre 1 et 1 000 clients et renvoie une liste de prédictions.

## 6. Lancer tous les contrôles

Après démarrage de l'API :

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\TESTER.ps1
```

Ce script exécute les tests unitaires, une requête réelle vers le conteneur API et le chargement des trois DAGs dans une image Linux Airflow.
Les DAGs livrés sont une reconstruction cohérente de la chaîne :

- `dataops_preparation` : génération et préparation.
- `mlops_entrainement` : quatre tâches mappées puis sélection, porte qualité et export.
- `mlops_validation_api` : vérification HTTP de /health.

Le service `dags-check` sert au **test de chargement** exigé dans la CI ; il ne lance pas une interface Airflow ni les tâches.
Pour exécuter réellement ces DAGs plus tard dans Airflow, il faudra un déploiement Airflow et ses dépendances d'entraînement ; ce n'est pas nécessaire au parcours API/Docker de ce TP.
La version Airflow 3.1.0 de ce dossier est figée pour la validation dans Docker ; elle diffère du 3.4.0 de vos anciennes captures.

Commandes individuelles :

```powershell
docker compose --profile outils run --rm entrainement python -m pytest -q
docker compose --profile outils run --rm dags-check
docker compose ps
docker compose logs --tail 100 api
docker image inspect churn-api:1.0 --format '{{.Size}}'
docker images churn-api
```

La taille inspectée est en octets et doit être relevée sur votre ordinateur. Elle ne représente pas exactement la taille compressée d'un registre.

## 7. Consulter MLflow (optionnel)

Après PREPARER.ps1 :

```powershell
docker compose --profile suivi up -d mlflow
```

Ouvrir http://localhost:5000 et l'expérience churn-telecom.
La base est conservée dans le dossier Windows monté dans le conteneur.
Pour charger les artefacts MLflow de cette reconstruction, utiliser cet environnement Docker où le projet est monté sous /workspace.
L'API, elle, n'a pas besoin du serveur MLflow et fonctionne avec l'export local.

## 8. GitHub Actions

Créer un dépôt GitHub public vide, puis dans le dossier :

```powershell
git init
git add .
git commit -m "TP6 API Docker et CI"
git branch -M main
git remote add origin https://github.com/VOTRE_COMPTE/VOTRE_DEPOT.git
git push -u origin main
```

Remplacer VOTRE_COMPTE et VOTRE_DEPOT. Ne pas réexécuter git init si vous utilisez déjà un dépôt existant.
Les données générées, modèles et bases de suivi sont exclus de Git : la CI les recrée.
Le workflow contient :

- `modele-api` : génération, nettoyage, quatre entraînements, promotion, export, tests API, build et test du conteneur.
- `dags-airflow` : chargement et vérification des trois DAGs.

Les modèles et résultats sont téléchargeables dans les artifacts du job. Le dépôt et le workflow doivent encore être exécutés avec votre compte : aucun succès GitHub distant n'est prétendu dans ce ZIP.
Le bonus choisi est predict_batch ; la publication sur GHCR n'est pas configurée.

### Montrer une CI en échec, puis la corriger

1. Dans tests/test_api.py, changer temporairement le statut attendu de /health de 200 en 201.
2. Faire un commit et un push ; capturer le test et le job en échec.
3. Remettre 200, faire un nouveau commit et push ; capturer le succès.
4. Conserver la version corrigée dans le dépôt final.

## 9. Captures pour le compte rendu

1. Préparation et quatre métriques d'entraînement.
2. Tests pytest réussis.
3. /docs et une prédiction correcte.
4. Entrée invalide refusée avec 422.
5. Image Docker construite, taille mesurée et conteneur actif.
6. /health et /predict via curl.exe contre le conteneur.
7. Les deux jobs GitHub Actions en succès.
8. Le test volontairement cassé et la CI en échec, puis corrigée.
9. Les trois DAGs chargés sans erreur et le bonus batch.

## 10. Arrêter et résoudre les problèmes courants

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ARRETER.ps1
docker compose --profile suivi stop mlflow
```

- Docker inaccessible : démarrer Docker Desktop, vérifier le mode Linux et docker info.
- Port 8000 occupé : fermer l'autre service ou adapter le port hôte dans compose.yaml et dans les commandes clientes.
- Fichier modèle absent ou incohérent : relancer PREPARER.ps1 puis DEMARRER.ps1.
- Modification du code API ou du modèle : reconstruire avec `docker compose build api`, puis `docker compose up -d --force-recreate api`.
- Erreur pendant le téléchargement d'une image ou d'une dépendance : vérifier Internet et copier le message complet.
- Ne pas remplacer ce modèle par l'ancien joblib seul : il faut aussi ses métadonnées et un environnement scikit-learn compatible.

Références : https://fastapi.tiangolo.com/deployment/docker/ ; https://fastapi.tiangolo.com/advanced/events/ ; https://docs.docker.com/compose/install/ ; https://docs.github.com/actions
