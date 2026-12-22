---
title: "Commandes"
toc: true
description: "Référence de la commande hyperion et des scripts du dépôt."
weight: 3
---

## Commande hyperion

Lancer les commandes depuis la racine du projet : les chemins par défaut sont relatifs au dossier courant.

### profile

Analyse l'historique Git d'un dépôt et écrit `profile.yaml`.

```bash
hyperion profile /chemin/vers/depot
hyperion profile /chemin/vers/depot --name mon-projet --output data/repositories/
```

| Option | Défaut | Effet |
|---|---|---|
| `--output`, `-o` | `data/repositories/` | Dossier de sortie |
| `--name`, `-n` | nom du dépôt | Nom du sous-dossier créé |

L'API et le RAG lisent `data/repositories/` : avec une autre sortie, ils ne verront pas le profil.

### generate

Écrit `index.md` et `registre.md` à partir d'un profil, avec les modèles de `templates/markdown/`.

```bash
hyperion generate data/repositories/mon-projet/profile.yaml
```

| Option | Défaut | Effet |
|---|---|---|
| `--output`, `-o` | `output/` | Dossier de sortie |
| `--format`, `-f` | `markdown` | Seul format disponible |

### ingest

Charge un profil dans Neo4j.

```bash
hyperion ingest data/repositories/mon-projet/profile.yaml --clear
```

| Option | Défaut | Effet |
|---|---|---|
| `--clear` | non | Supprimer d'abord les données de ce dépôt |
| `--uri` | `NEO4J_URI` | Adresse du serveur |
| `--user` | `NEO4J_USER` | Utilisateur |
| `--password` | `NEO4J_PASSWORD` | Mot de passe, à laisser dans `.env` de préférence |
| `--database` | `NEO4J_DATABASE` | Base utilisée |

### server

Lance l'API. La documentation interactive est sur `http://localhost:8000/docs`.

```bash
hyperion server --host 0.0.0.0 --port 8000
```

| Option | Défaut | Effet |
|---|---|---|
| `--host` | `localhost` | Interface d'écoute |
| `--port` | `8000` | Port |
| `--reload` | non | Recharger à chaque modification du code |

### services

Lance `docker compose up` depuis le dossier courant.

```bash
hyperion services --profile full --detach
```

| Option | Défaut | Effet |
|---|---|---|
| `--profile` | `minimal` | `minimal` : Qdrant, Ollama et l'API. `full` : ajoute Neo4j, le dashboard et Open WebUI |
| `--detach`, `-d` | non | Rendre la main |

### status

Teste l'API, Qdrant, Ollama et Neo4j.

```bash
hyperion status --format compact
```

| Option | Défaut | Effet |
|---|---|---|
| `--format` | `detailed` | `detailed` ajoute les adresses, `compact` les masque |

### eval

Pose les questions d'une suite au RAG et écrit un rapport. Voir [RAG](rag).

```bash
hyperion eval --repo mon-projet --format json --format html
```

| Option | Défaut | Effet |
|---|---|---|
| `--suite` | `eval/suites/core.yaml` | Suite à exécuter |
| `--repo` | `Hyperion` | Dépôt indexé interrogé, avec ses majuscules |
| `--format` | `json` et `markdown` | `json`, `markdown` ou `html`, option répétable |
| `--output` | `eval/reports` | Dossier des rapports |

### info

Affiche les chemins, la configuration et les filtres actifs.

```bash
hyperion info
```

## Scripts Python

| Script | Rôle |
|---|---|
| `scripts/maintenance/ingest_rag.py` | Indexer les profils, et le code avec `--repo-path`, dans Qdrant |
| `scripts/maintenance/ingest_code.py` | Charger le code d'un dépôt dans Neo4j pour l'API v2 |
| `scripts/dev/run_api.py` | Lancer l'API en rechargement automatique sur le port 8000 |
| `scripts/dev/run_dashboard.py` | Lancer l'API et le dashboard |
| `scripts/dev/test_rag.py` | Discuter avec le RAG dans le terminal |

```bash
python3 scripts/maintenance/ingest_rag.py                     # tous les profils
python3 scripts/maintenance/ingest_rag.py --repo mon-projet --repo-path /chemin/vers/depot --clear
python3 scripts/maintenance/ingest_code.py /chemin/vers/depot --name mon-projet --clear
```

## Scripts shell

| Script | Rôle |
|---|---|
| `scripts/docker/hyperion-docker.sh` | Piloter les conteneurs, voir [déploiement](../deployment) |
| `scripts/docker/analyze-repo.sh` | Enchaîner profil, graphe de code et index RAG dans les conteneurs |
| `scripts/docker/test-standalone.sh` | Vérifier une image construite |
| `scripts/deploy/hyperion_master.sh` | Enchaîner les mêmes étapes sans conteneur pour l'API |
| `scripts/setup/setup_hyperion.sh` | Installer les services, par menu |
| `scripts/setup/setup_rag.sh` | Installer seulement Qdrant et Ollama |
