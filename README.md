# Hyperion

[![CI](https://github.com/Ryckmat/Hyperion/actions/workflows/ci.yml/badge.svg)](https://github.com/Ryckmat/Hyperion/actions/workflows/ci.yml)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Plateforme locale d'analyse de dépôts Git : profil de l'historique, graphe Neo4j, chat RAG sur Qdrant et Ollama avec validation des réponses, API REST et CLI. Le LLM et les embeddings tournent sur la machine.

## Démarrage rapide

```bash
git clone https://github.com/Ryckmat/Hyperion.git && cd Hyperion
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

hyperion profile /chemin/vers/depot --name mon-projet             # analyser l'historique
hyperion generate data/repositories/mon-projet/profile.yaml       # écrire des pages Markdown
hyperion server                                                   # API sur http://localhost:8000/docs
```

Le chat et le graphe demandent des services supplémentaires :

```bash
cp .env.example .env                                              # renseigner NEO4J_PASSWORD
./scripts/docker/hyperion-docker.sh --action setup                # télécharger le modèle
./scripts/docker/hyperion-docker.sh --profile full                # démarrer
```

La suite est dans le [cours](docs/cours/_index.md).

## Développement

```bash
pip install -e ".[all]"
python3 -m pytest tests/
python3 -m black --check src/ tests/
python3 -m ruff check src/ tests/
python3 -m mypy src/
python3 -m bandit -r src/ -ll
```

La CI exécute ces cinq contrôles et gitleaks. Tous sont bloquants.

## Documentation

| Page | Contenu |
|---|---|
| [Accueil](docs/_index.md) | Présentation, workflow, problèmes connus |
| [Cours](docs/cours/_index.md) | Premier dépôt analysé pas à pas |
| [Technique](docs/technique/_index.md) | Installation, configuration, commandes, architecture, développement |
| [API](docs/api/_index.md) | Tous les endpoints |
| [Déploiement](docs/deployment/_index.md) | Docker et script sans conteneur |
| [Exploitation](docs/operations.md) | Contrôles, incidents, sauvegarde |
| [Objectifs de service](docs/slo.md) | Indicateurs et seuils |
| [Versions](docs/data.yaml) | Versions et valeurs de référence |

Historique du projet : [CHANGELOG.md](CHANGELOG.md).

## Licence

Voir [LICENSE](LICENSE).
