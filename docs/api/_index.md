---
title: "API"
toc: true
description: "Référence de tous les endpoints REST d'Hyperion."
weight: 6
---

Lancer l'API avec `hyperion server`. Elle écoute sur `http://localhost:8000`, et la documentation interactive est sur `/docs`.

L'API n'a pas d'authentification. Une erreur renvoie `{"detail": "..."}` avec le code HTTP correspondant : 404 pour un dépôt inconnu, 422 pour un paramètre mal formé, 500 quand un service externe ne répond pas.

## Dépôts

Ces endpoints lisent les profils de `data/repositories/`, sans service externe.

| Endpoint | Réponse |
|---|---|
| `GET /` | Nom, version et liste des endpoints |
| `GET /api/repos` | Dépôts analysés |
| `GET /api/repos/{repo_name}` | Profil complet |
| `GET /api/repos/{repo_name}/contributors` | Contributeurs, 10 au plus, `limit` pour réduire |
| `GET /api/repos/{repo_name}/hotspots` | Hotspots, 10 au plus, `limit` pour réduire |
| `GET /api/repos/{repo_name}/metrics` | Métriques du profil |
| `GET /api/neo4j/repos/{repo_name}` | Compteurs du graphe du profil, avec Neo4j |

```bash
curl -s "http://localhost:8000/api/repos/mon-projet/hotspots?limit=5"
```

## Chat

`POST /api/chat` pose une question au RAG. Il faut Qdrant, Ollama et un dépôt indexé.

```bash
curl -s -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Qui contribue le plus ?", "repo": "mon-projet"}'
```

| Champ envoyé | Rôle |
|---|---|
| `question` | Obligatoire |
| `repo` | Limiter la recherche à un dépôt |
| `history` | Échanges précédents, renvoyés complétés mais pas transmis au modèle |

La réponse contient `answer`, `sources`, `processing_time`, `history` et, si la validation est active, `quality` (voir [RAG](../technique/rag)).

Si Qdrant ou Ollama ne répond pas, le code reste 200 : `performance` vaut alors `error` et `answer` contient le message d'erreur.

### Format OpenAI

| Endpoint | Rôle |
|---|---|
| `GET /v1/models` | Annonce le modèle `hyperion-rag` |
| `POST /v1/chat/completions` | Répond au dernier message de l'utilisateur, sources ajoutées au texte |

`stream` et `temperature` sont acceptés mais sans effet.

## Qualité des réponses

| Endpoint | Paramètres | Réponse |
|---|---|---|
| `GET /api/quality/metrics` | `hours` (24, 168 au plus), `repo` | Confiance moyenne, taux d'acceptation, de rejet et d'hallucination |
| `GET /api/quality/trends` | `days` (7, 30 au plus), `repo` | Une valeur par jour |
| `GET /api/quality/alerts` | `resolved` | Alertes en cours |
| `GET /api/quality/stats` | aucun | Taille et contenu de la base SQLite |

## Code

Ces endpoints lisent le graphe de code. Le remplir d'abord avec `scripts/maintenance/ingest_code.py`.

| Endpoint | Réponse |
|---|---|
| `GET /api/v2/repos/{repo_name}/functions` | Fonctions, `limit` (50) |
| `GET /api/v2/repos/{repo_name}/classes` | Classes, `limit` (30) |
| `GET /api/v2/repos/{repo_name}/stats` | Nombre de fonctions, classes, fichiers et méthodes |
| `GET /api/v2/repos/{repo_name}/search` | Recherche par nom ou fichier : `query`, `type` (`function` ou `class`), `limit` (10) |
| `POST /api/v2/understanding/search` | Même recherche, avec `repo`, `query` et `type` dans le corps |
| `GET /api/v2/understanding/{repo_name}/explore` | Dix fonctions publiques les plus documentées, ou celles liées à `pattern` si ce texte contient `session` ou `auth` |
| `POST /api/v2/impact/analyze` | Éléments touchés par la modification d'un fichier |
| `POST /api/v2/anomaly/scan` | Anomalies du dépôt |

```bash
curl -s "http://localhost:8000/api/v2/repos/mon-projet/search?query=login&type=function"
```

### Impact

```bash
curl -s -X POST http://localhost:8000/api/v2/impact/analyze \
  -H "Content-Type: application/json" \
  -d '{"repo": "mon-projet", "file": "app/main.py", "changes": ["signature de main"]}'
```

Les trois champs sont obligatoires. La réponse liste les fonctions et classes du fichier, et cinq fichiers au plus qui l'importent. `risk_level` vaut `MEDIUM` au-delà de trois fonctions, `LOW` sinon. `changes` est renvoyé tel quel et `depth` est sans effet.

### Anomalies

```bash
curl -s -X POST http://localhost:8000/api/v2/anomaly/scan \
  -H "Content-Type: application/json" \
  -d '{"repo": "mon-projet", "types": ["complexity", "size"]}'
```

| Type | Anomalie signalée |
|---|---|
| `complexity` | Fonction à plus de 5 arguments |
| `size` | Fichier à plus de 15 fonctions |

Les classes sans docstring sont cherchées dans tous les cas. Les autres types sont acceptés mais ne cherchent rien.

## Santé

| Endpoint | Réponse |
|---|---|
| `GET /api/health` | État de l'API, de Neo4j et du RAG |
| `GET /api/v2/health` | État du graphe de code et du RAG |

`/api/health` renvoie toujours `healthy` si l'API répond : lire les champs `neo4j` et `rag` pour les services. `rag` indique que le moteur est chargé, pas que Qdrant et Ollama répondent. Pour cela, utiliser `hyperion status`.

`/api/v2/health` cherche le dépôt `requests` : `no data` signifie que ce dépôt n'est pas chargé, pas que Neo4j est en panne.
