# Architecture technique ArenaHub (version initiale)

## Vue globale

- **API ArenaHub** (FastAPI) :
  - Endpoints pour lister / créer des tournois et gérer les équipes.
  - Stockage en mémoire dans un premier temps, en vue d'une migration vers une base Postgres.
- **Front ArenaHub** (HTML/JS) :
  - Affiche la liste des tournois et permet d'en créer.
  - Appelle l'API via `fetch()`.
- **Base de données Postgres** :
  - Déclarée dans Docker Compose pour préparer une persistance réelle.
  - L'application sera progressivement adaptée pour l'utiliser.
- **Infrastructure** :
  - Mode développement via Docker Compose.
  - Mode recette prévu via Kubernetes (namespace `arenahub-recette`).

## Mode développement – Docker Compose

Services principaux :
- `api` : Arenahub API, exposée sur http://localhost:8080.
- `front` : front NGINX, exposé sur http://localhost:8081.
- `db` : Postgres 16, exposé sur le port 5432.

## Mode recette – Kubernetes

Namespace : `arenahub-recette`.

Objets :
- `ConfigMap` : paramètres non sensibles (APP_ENV, FRONT_ORIGIN).
- `Secret` : compte et mot de passe Postgres.
- `Deployment` + `Service` pour l'API (ClusterIP).
- `Deployment` + `Service` NodePort pour le front.
- (Évolution fil rouge) : ajout d'une ressource pour la base de données.
