---
title: "Déploiement"
toc: true
description: "Lancer Hyperion et ses services avec Docker, ou avec le script sans conteneur pour l'API."
weight: 7
---

## Avec Docker

```bash
cp .env.example .env                                     # renseigner NEO4J_PASSWORD
./scripts/docker/hyperion-docker.sh --action setup       # télécharger le modèle
./scripts/docker/hyperion-docker.sh --profile full       # démarrer
```

| Profil | Services |
|---|---|
| `core` | Qdrant, Ollama et l'API |
| `full` | `core`, Neo4j, dashboard et Open WebUI |

| Service | Port |
|---|---|
| API | 8000 |
| Qdrant | 6333 et 6334 |
| Ollama | 11434 |
| Neo4j | 7474 pour le navigateur, 7687 pour le pilote |
| Dashboard | 3000 |
| Open WebUI | 3001 |

Ces ports sont ouverts sur toutes les interfaces, et l'API, le dashboard et Open WebUI n'ont pas d'authentification. Sur un réseau partagé, les fermer avec un pare-feu.

### Options du script

| Option | Effet |
|---|---|
| `--action` | `up` (défaut), `down`, `restart`, `logs`, `status`, `build` ou `setup` |
| `--profile` | `core` (défaut) ou `full` |
| `--service` | Cibler un service de `docker-compose.yml` |
| `--build` | Reconstruire les images avant de démarrer |
| `--follow` | Suivre les logs, avec `--action logs` |

### Réglages

Dans les conteneurs, l'API lit de `.env` : `NEO4J_PASSWORD`, `OLLAMA_MODEL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS` et `LLM_TOP_K`. Les autres valeurs sont fixées dans `docker-compose.yml`. `LLM_TOP_K` y vaut 5 par défaut, au lieu de 1 hors Docker.

Pour utiliser un GPU, activer le bloc `deploy` du service `ollama` dans ce fichier.

Si `NEO4J_PASSWORD` est absent, un mot de passe connu de tous est utilisé : le définir avant le premier démarrage.

### Analyser un dépôt

`REPOSITORIES_DIR` désigne le dossier qui contient les dépôts. L'API le voit sous `/mnt/repositories`, en lecture seule. Le définir dans `.env`, puis :

```bash
./scripts/docker/analyze-repo.sh /chemin/vers/depot
```

| Option | Effet |
|---|---|
| `--modules` | `v1` (profil), `v2` (code), `rag` (chat) ou `all`, séparés par des virgules |
| `--skip-start` | Ne pas démarrer les services |

Le script démarre le profil `full` si l'API ne répond pas. Le module `v2` a besoin de Neo4j.

Le conteneur écrit dans `data/` et `logs/` avec l'UID 1000. Si l'utilisateur de la machine en a un autre, donner à cet UID le droit d'écrire dans ces deux dossiers.

## Sans conteneur pour l'API

`scripts/deploy/hyperion_master.sh` enchaîne profil, ingestion, indexation et démarrage de l'API, avec les services installés sur la machine. Il utilise `sudo` pour les démarrer.

```bash
./scripts/deploy/hyperion_master.sh --auto --repo /chemin/vers/depot
```

| Option | Effet |
|---|---|
| `--auto` | Ne poser aucune question |
| `--repo` | Dépôt à analyser |
| `--modules` | `v1` (profil), `v2` (code), `rag` (chat) ou `all` |
| `--setup-model` | Choisir le modèle et l'écrire dans `.env` |
| `--skip-verification` | Ne pas vérifier les services |
| `--no-dashboard` | Ne lancer ni l'API ni le dashboard |
| `--no-openwebui` | Ne pas lancer Open WebUI |

`./scripts/setup/setup_hyperion.sh` installe ces services, par menu.
