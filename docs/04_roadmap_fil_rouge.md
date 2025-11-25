# ArenaHub – Roadmap fil rouge (exemple)

## Étape 1 – MVP API + front + Docker

- API :
  - Endpoints tournois / équipes (stockage en mémoire).
  - Healthcheck `/health`.
- Front :
  - Afficher la liste des tournois.
  - Créer un nouveau tournoi.
- Conteneurisation :
  - Dockerfile API (multi-stage, non-root).
  - Dockerfile front (NGINX).
  - docker-compose pour lancer API + front + DB.

## Étape 2 – Persistance et structure des données

- Introduire une base Postgres côté API.
- Remplacer progressivement le stockage en mémoire.
- Ajouter des modèles de données plus complets (matches, résultats).

## Étape 3 – Kubernetes et recette

- Déployer ArenaHub sur un cluster (namespace `arenahub-recette`).
- Ajouter des probes, resources requests/limits et un Service pour chaque composant.
- (Optionnel) Intégrer une ressource DB dans le cluster pour la recette.

## Étape 4 – CI/CD et supervision

- Étendre la CI :
  - Tests unitaires,
  - Build d'images,
  - (Optionnel) push vers un registry.
- Commencer à réfléchir à la supervision (logs, métriques).
- Finaliser documentation et présentation de fin de fil rouge.
