# ArenaHub – Fil rouge (gestion de tournois e-sport)

Ce dépôt est un squelette complet pour un projet fil rouge intitulé **ArenaHub** :
une mini-plateforme de gestion de tournois e-sport / LAN (tournois, équipes, matches).

## Contenu technique

- API REST (Python / FastAPI)
  - Gestion minimale des tournois et des équipes (stockage en mémoire pour démarrer).
  - Endpoints de base pour lister / créer des tournois et inscrire des équipes.
- Front très simple (HTML + JavaScript, servi par NGINX)
  - Affiche la liste des tournois.
  - Permet de créer un tournoi.
  - Permet de visualiser les équipes d’un tournoi (extension possible dans le fil rouge).
- Docker
  - `app/api/Dockerfile` : multi-stage, exécution non-root.
  - `app/front/Dockerfile` : NGINX statique.
  - `docker-compose.yml` : services API, front et Postgres (DB à intégrer dans une étape ultérieure).
- Kubernetes
  - Manifests dans `k8s/` pour un environnement de recette (`arenahub-recette`).
  - Deployments, Services, ConfigMap, Secret.
- CI minimale
  - Workflow GitHub Actions (`.github/workflows/build-api.yml`) pour builder l’image de l’API.
- Documentation
  - Docs dans le dossier `docs/` pour t’aider à rédiger ton rapport fil rouge.

Tu peux t’appuyer sur ce squelette pour :
- faire évoluer l’API (ajout de persistance, matches, résultats),
- enrichir le front,
- améliorer les manifests Kubernetes et la CI,
- documenter l’évolution du projet tout au long du fil rouge.
