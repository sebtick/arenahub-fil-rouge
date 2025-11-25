Voici une version bien plus complète de ton `README.md` en français, prête à coller :

````markdown
# ArenaHub – Fil rouge (gestion de tournois e-sport)

ArenaHub est une **mini-plateforme de gestion de tournois e-sport / LAN** pensée comme projet fil rouge pour un cours d’architecture / DevOps :

- gestion de **tournois** (nom, jeu, date, format),
- gestion d’**équipes** (nom, joueurs) rattachées à un tournoi,
- affichage et manipulation via un **front web** simple,
- mise en œuvre de **Docker**, **Docker Compose**, **Kubernetes** et d’une **CI minimale** avec GitHub Actions.

L’objectif n’est pas de reproduire une application de production complète, mais de disposer d’un **socle pédagogique évolutif** sur lequel expérimenter :

- conception d’API REST,
- séparation front / backend,
- containerisation, orchestration,
- CI/CD, documentation, déploiement.

---

## 1. Architecture globale

L’architecture se compose de trois grands blocs :

- **API ArenaHub** (backend – FastAPI / Python)  
  Gère le cœur métier : tournois et équipes, expose des endpoints REST.

- **Front ArenaHub** (frontend – HTML/JS + NGINX)  
  Fournit une interface web simple pour créer et visualiser les tournois et leurs équipes, ainsi qu’une vue matches si tu l’actives.

- **Base de données Postgres** (prévue dans Docker Compose)  
  Initialement non utilisée dans le code (stockage en mémoire), elle est déjà déclarée pour faciliter une évolution vers une persistance réelle.

Deux modes d’exécution sont prévus :

- **Mode développement** : via `docker-compose` (API + front + DB).
- **Mode recette** : via manifests Kubernetes dans le namespace `arenahub-recette`.

---

## 2. Contenu technique du dépôt

### 2.1 API REST (Python / FastAPI)

Dossier : `app/api/`

Fonctionnalités actuelles :

- Healthcheck et information basique :
  - `GET /health` → statut de l’API.
  - `GET /` → métadonnées simples (`service`, `ts`, message d’accueil).

- Gestion des tournois :
  - `GET /tournaments` → liste des tournois.
  - `POST /tournaments` → création d’un tournoi.
  - `GET /tournaments/{tournament_id}` → détails d’un tournoi.

- Gestion des équipes :
  - `POST /tournaments/{tournament_id}/teams` → ajout d’une équipe à un tournoi.
  - `GET /tournaments/{tournament_id}/teams` → liste des équipes d’un tournoi.

Caractéristiques techniques :

- Framework : **FastAPI** (Python).
- Modèles : **Pydantic** (`Tournament`, `Team`, etc.).
- Stockage : **en mémoire** (dictionnaires Python) – volontaire, pour laisser la place à une évolution vers Postgres.
- CORS : configuration pour autoriser les requêtes du front (par défaut `http://localhost:8081`).

### 2.2 Front (HTML + JavaScript, servi par NGINX)

Dossier : `app/front/`

Fonctionnalités actuelles :

- **Création de tournoi** via formulaire :
  - nom,
  - jeu,
  - date (optionnelle),
  - format (optionnel).

- **Liste des tournois existants** :
  - affichage du nom, du jeu, du format,
  - sélection d’un tournoi par clic.

- **Gestion des équipes du tournoi sélectionné** :
  - affichage des équipes existantes,
  - formulaire pour créer une équipe (nom + joueurs),
  - les joueurs peuvent être saisis ligne par ligne ou séparés par des virgules.

- **Zone “Debug / API”** :
  - affiche la dernière réponse JSON obtenue (utile pour débugger en cours de TP).

L’interface est volontairement simple mais propre, pour se concentrer sur l’architecture plutôt que sur du CSS complexe.

### 2.3 Docker

Fichiers principaux :

- `app/api/Dockerfile`  
  - Dockerfile **multi-stage** :
    - étape builder : installation des dépendances Python dans `/app/site-packages`,
    - étape runtime : image allégée avec utilisateur **non-root** (`arenahub`).
  - Expose le port `8000`.
  - Démarre l’API FastAPI avec `uvicorn`.

- `app/front/Dockerfile`  
  - Basé sur `nginx:alpine`,
  - copie de `index.html` dans `/usr/share/nginx/html/`,
  - expose le port `80`.

- `docker-compose.yml`  
  - Services :
    - `api` : construit depuis `app/api`, exposé sur `http://localhost:8080`.
    - `front` : construit depuis `app/front`, exposé sur `http://localhost:8081`.
    - `db` : conteneur **Postgres 16** préconfiguré (user, mot de passe, DB).
  - Volume `db_data` pour la persistance des données Postgres.

> **Note :** dans la version initiale, l’API n’utilise pas encore la DB Postgres. C’est une **évolution naturelle** à implémenter dans le cadre du fil rouge.

### 2.4 Kubernetes (mode recette)

Dossier : `k8s/`

Namespace :

- `namespace.yaml`  
  - Crée le namespace `arenahub-recette`.

ConfigMap & Secret :

- `configmap.yaml` :
  - `APP_ENV=recette`,
  - `FRONT_ORIGIN=http://localhost`.

- `secret.yaml` :
  - `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` encodés en base64,
  - pensé pour la future intégration de Postgres côté K8s.

API :

- `api-deployment.yaml` :
  - Deployment `arenahub-api`,
  - 2 replicas,
  - `resources.requests/limits` (mémoire),
  - probes HTTP (`livenessProbe` / `readinessProbe`) sur `/health`,
  - variables d’environnement injectées depuis la ConfigMap.

- `api-service.yaml` :
  - Service `ClusterIP` exposant l’API sur le port `80` → `targetPort 8000`.

Front :

- `front-deployment.yaml` :
  - Deployment `arenahub-front`, 1 replica.

- `front-service-nodeport.yaml` :
  - Service `NodePort` sur le port 80,
  - NodePort exposé (ex. 30081) pour accéder au front depuis l’extérieur du cluster.

---

## 3. Démarrage rapide

### 3.1 Prérequis

- **Docker Desktop** ou équivalent (Docker Engine + Docker Compose).
- (Optionnel) Un cluster Kubernetes local si tu veux tester les manifests :
  - Kubernetes intégré à Docker Desktop, **ou**
  - Minikube / kind / k3d, etc.
- Git (si tu utilises GitHub pour la CI).

### 3.2 Lancer en développement avec Docker Compose

Depuis la racine du projet :

```bash
docker compose up --build
````

Ou, suivant ta version :

```bash
docker-compose up --build
```

Services exposés :

* API :
  `http://localhost:8080/`
  `http://localhost:8080/health`

* Front :
  `http://localhost:8081/`

Scénario de test minimal :

1. Aller sur `http://localhost:8081/`.
2. Créer un tournoi (nom + jeu).
3. Vérifier qu’il apparaît dans la liste des tournois.
4. Sélectionner le tournoi, créer une équipe, vérifier qu’elle apparaît dans la liste.
5. Observer les réponses JSON dans la section “Debug / API”.

Pour arrêter :

```bash
# dans le terminal où compose tourne
Ctrl + C

# optionnel : supprimer les conteneurs
docker compose down
```

---

## 4. Déploiement sur Kubernetes (recette)

> Les manifests fournis sont un **point de départ**. Ils sont pensés pour être appliqués sur un cluster local (Docker Desktop, Minikube, etc.) pour des tests.

### 4.1 Création des ressources de base

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
```

### 4.2 Déploiement de l’API

```bash
kubectl apply -f k8s/api-deployment.yaml
kubectl apply -f k8s/api-service.yaml
```

### 4.3 Déploiement du front

```bash
kubectl apply -f k8s/front-deployment.yaml
kubectl apply -f k8s/front-service-nodeport.yaml
```

### 4.4 Vérifications

```bash
kubectl get all -n arenahub-recette
kubectl get events -n arenahub-recette --sort-by=.lastTimestamp
```

Accès au front via le NodePort (en supposant un cluster local) :

```text
http://<IP_du_node>:30081
```

Sur un cluster Docker Desktop, `<IP_du_node>` peut souvent être `localhost`.

---

## 5. Intégration continue (CI minimale)

Dossier : `.github/workflows/`
Fichier : `build-api.yml`

* **Nom du workflow** : `Build ArenaHub API image`
* **Déclencheurs** :

  * `push` sur `main` ou `master`,
  * `pull_request`.

Étapes principales :

1. Checkout du dépôt (`actions/checkout`).
2. Setup de Docker Buildx (`docker/setup-buildx-action`).
3. Build de l’image de l’API dans `app/api` :

   ```yaml
   working-directory: ./app/api
   run: docker build -t arenahub-api:ci .
   ```

Objectif :

* Garantir que l’API **se construit correctement** à chaque modification poussée.
* Poser les bases d’une **future CI/CD** (tests, push d’images vers un registry, déploiement automatisé, etc.).

---

## 6. Structure du projet

Aperçu simplifié :

```text
.
├─ app/
│  ├─ api/
│  │  ├─ main.py               # Code FastAPI
│  │  ├─ requirements.txt
│  │  ├─ Dockerfile
│  │  └─ .dockerignore
│  └─ front/
│     ├─ index.html            # Front ArenaHub
│     ├─ Dockerfile
│     └─ .dockerignore
├─ k8s/
│  ├─ namespace.yaml
│  ├─ configmap.yaml
│  ├─ secret.yaml
│  ├─ api-deployment.yaml
│  ├─ api-service.yaml
│  ├─ front-deployment.yaml
│  └─ front-service-nodeport.yaml
├─ docs/
│  ├─ 01_contexte_arenahub.md
│  ├─ 02_architecture_arenahub.md
│  ├─ 03_guide_exploitation.md
│  └─ 04_roadmap_fil_rouge.md
├─ .github/
│  └─ workflows/
│     └─ build-api.yml
├─ docker-compose.yml
└─ README.md
```

Les fichiers du dossier `docs/` peuvent servir de base à ton **rapport de fil rouge** (contexte, architecture, exploitation, roadmap).

---

## 7. Roadmap & idées “pour aller plus loin”

Les sections suivantes ne sont **pas encore implémentées** dans ce squelette, mais constituent des **axes d’évolution** intéressants pour ton fil rouge (à décrire dans la doc ou à implémenter progressivement).

### 7.1 Côté métier / fonctionnalités

* **Phases de poules**

  * Création de poules (groupes) avec matchs “tous contre tous”.
  * Calcul de classement par poule, qualification des meilleures équipes.

* **Statistiques**

  * Historique des tournois passés.

### 7.2 Backend & persistance

* **Migration vers Postgres**

  * Utiliser un outil de migrations (scripts SQL ou Alembic).

### 7.3 Front / UX

* **Filtrage et recherche**

  * Filtrer les tournois par jeu, statut ou mot-clé.
  * Ajouter un tri par date / format.

* **Affichage par statut**

  * Badges indiquant si le tournoi est “À venir”, “En cours”, “Terminé”.
  * Mise à jour automatique en fonction des matches joués.

* **Actualisation**

  * Rafraîchissement périodique de la liste des matches.
  * Ajout d’un bouton “Rafraîchir” pour les organisateurs.

### 7.4 Kubernetes & infra

* **Base de données dans Kubernetes**

  * Déploiement de Postgres via `StatefulSet` + `PersistentVolumeClaim`.
  * Configuration du Service pour la DB, intégration avec l’API via variables d’environnement.

* **Ingress & TLS**

  * Mise en place d’un Ingress Controller (Nginx Ingress, Traefik, …).
  * Exposition du front sur un nom de domaine (ou host local) avec routage `/api` vers l’API.
  * Gestion de certificats TLS (self-signed, Let’s Encrypt, etc.).

* **Ressources & sécurité**

  * Définition de `requests`/`limits` CPU en plus de la mémoire.
  * Utilisation de `PodSecurityContext` et `SecurityContext` plus stricts.
  * Ajout de NetworkPolicies pour limiter la communication entre pods.

### 7.5 CI/CD et supervision

* **CI plus complète**

  * Ajout d’une étape de tests (API) dans le workflow GitHub Actions.
  * Build & push d’images Docker vers un registry (Docker Hub, GitHub Container Registry).
  * Job de déploiement automatisé vers un cluster de recette.

* **Supervision**

  * Centralisation des logs (par exemple avec un stack ELK ou Loki).
  * Export de métriques (Prometheus) et dashboard de base (Grafana).
  * Quelques KPIs : nombre de tournois, matches joués, erreurs d’API, etc.

---
```
```
