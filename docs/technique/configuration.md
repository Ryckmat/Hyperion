---
title: "Configuration"
toc: true
description: "Toutes les variables d'environnement lues par Hyperion, avec leur valeur par défaut."
weight: 2
---

## Principe

`src/hyperion/settings.py` est le seul endroit où la configuration est lue. Chaque variable se règle dans l'environnement ou dans un fichier `.env` placé dans le dossier où Hyperion est lancé. L'environnement l'emporte sur `.env`.

Une valeur invalide arrête le programme au démarrage avec un message explicite. Une variable inconnue est ignorée.

## Neo4j

| Variable | Défaut | Rôle |
|---|---|---|
| `NEO4J_URI` | `bolt://localhost:7687` | Adresse du serveur |
| `NEO4J_USER` | `neo4j` | Utilisateur |
| `NEO4J_PASSWORD` | vide | Mot de passe, à renseigner |
| `NEO4J_DATABASE` | `neo4j` | Base utilisée |

## Qdrant et embeddings

| Variable | Défaut | Rôle |
|---|---|---|
| `QDRANT_HOST` | `localhost` | Hôte |
| `QDRANT_PORT` | `6333` | Port HTTP |
| `QDRANT_COLLECTION` | `hyperion_repos` | Collection des chunks |
| `EMBEDDING_MODEL` | voir `docs/data.yaml` | Modèle d'embeddings |
| `EMBEDDING_DEVICE` | `auto` | `auto`, `cuda`, `cpu` ou `mps` |
| `EMBEDDING_DIM` | `1024` | Dimension des vecteurs, à accorder au modèle |

`auto` choisit le GPU s'il est disponible, et le CPU sinon. Changer de modèle d'embeddings impose de réindexer tous les dépôts dans une nouvelle collection.

## LLM

| Variable | Défaut | Rôle |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Adresse d'Ollama |
| `OLLAMA_MODEL` | voir `docs/data.yaml` | Modèle de réponse |
| `LLM_TEMPERATURE` | `0.0` | 0 pour des réponses stables, 2 au maximum |
| `LLM_MAX_TOKENS` | `128` | Longueur maximale d'une réponse, 8192 au plus |
| `LLM_TOP_K` | `1` | Nombre de chunks transmis au modèle |

Les défauts visent la vitesse. Pour des réponses plus complètes, voir [RAG](rag).

## Validation des réponses

| Variable | Défaut | Rôle |
|---|---|---|
| `ENABLE_RESPONSE_VALIDATION` | `true` | Contrôler chaque réponse |
| `VALIDATION_MODE` | `flag` | `flag` signale une réponse douteuse, `reject` remplace une réponse rejetée |
| `CONFIDENCE_THRESHOLD` | `0.7` | Sous ce score, la réponse est signalée |
| `AUTO_REJECT_THRESHOLD` | `0.3` | Sous ce score, la réponse est rejetée |
| `HALLUCINATION_DETECTION_STRICT` | `false` | Rejeter dès qu'une hallucination est détectée |
| `ENABLE_QUALITY_LOGGING` | `true` | Journaliser chaque validation |

## API et logs

| Variable | Défaut | Rôle |
|---|---|---|
| `API_HOST` | `localhost` | Hôte contacté par `hyperion status` |
| `API_PORT` | `8000` | Port contacté par `hyperion status` |
| `API_CORS_ORIGINS` | `["http://localhost:3000", "http://localhost:5173"]` | Origines autorisées, en JSON |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL` |
| `HYPERION_ENV` | `development` | Environnement noté dans les logs |
| `HYPERION_DEV` | `false` | Logs lisibles au lieu du JSON |
| `ENABLE_METRICS` | `true` | Compter les requêtes au format Prometheus |

`hyperion server` ne lit pas `API_HOST` ni `API_PORT` : utiliser ses options `--host` et `--port`.

## Filtres d'analyse

`config/filters.yaml` liste les extensions, préfixes et fichiers exclus du calcul des hotspots et des métriques. S'il est absent, les valeurs de `src/hyperion/settings.py` s'appliquent.

## Docker

`docker-compose.yml` lit deux variables de plus :

| Variable | Rôle |
|---|---|
| `REPOSITORIES_DIR` | Dossier de l'hôte monté dans `/mnt/repositories`, qui contient les dépôts à analyser |
| `NEO4J_PASSWORD` | Mot de passe donné au conteneur Neo4j et à l'API |
