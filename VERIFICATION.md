# Vérification de cette livraison

- Reconstruction complète exécutée ici : génération, préparation, quatre entraînements, MLflow et export.
- 8 tests pytest réussis : API, validation 422, client à risque, batch et données.
- Test HTTP réel avec Uvicorn réussi : /health, /predict et ouverture de /docs.
- Syntaxe des fichiers Python et structure YAML de Compose et de la CI contrôlées.
- Docker n’est pas disponible dans cet environnement : les builds d’images, le chargement réel des DAGs dans leur image et les jobs GitHub restent à exécuter sur votre Docker Desktop et votre dépôt.
- Les scripts PowerShell doivent aussi être exécutés sur Windows.
- Ce fichier ne constitue pas un compte rendu de résultats obtenus sur votre machine.

Modèle recréé localement : AUC = 0.8076740740062157.
Voir README.md pour la provenance et les commandes Windows.
