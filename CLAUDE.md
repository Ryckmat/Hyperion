# Hyperion

Plateforme d'analyse de dépôts Git : profilage, RAG (Qdrant + Ollama), graphe Neo4j, API FastAPI, CLI Click.

## Structure
- `src/hyperion/core/` : analyse Git (`git_analyzer.py`)
- `src/hyperion/cli/main.py` : CLI `hyperion` (profile, generate, ingest, server, services, status, eval, info)
- `src/hyperion/api/` : API FastAPI (`main.py`, `v2_endpoints.py`, `openai_compat.py`)
- `src/hyperion/settings.py` : seule source de configuration (variables d'environnement et `.env`)
- `src/hyperion/modules/` : `rag`, `integrations` (Neo4j), `understanding` (extraction de code), `generators`, `monitoring`
- `tests/` : `unit/`, `properties/` (Hypothesis), `integration/`, `api/`, `rag/`, et `test_docs.py` qui compare la doc au code
- `eval/` : évaluation RAG (`eval/run.py`, suites YAML dans `eval/suites/`)
- `scripts/` : déploiement, docker, setup, maintenance (`ingest_rag.py`, `ingest_code.py`)
- `modeles/` : modèles de référence versionnés, plus utilisés par le code, ne pas modifier à la main

## Commandes
```bash
pip install -e ".[all]"                  # installation dev
python3 -m pytest tests/unit -q          # tests rapides
python3 -m pytest tests/                 # suite complète, comme la CI
python3 -m black --check src/ tests/     # format (CI)
python3 -m ruff check src/ tests/        # lint (CI)
python3 -m mypy src/                     # typage (CI)
python3 -m bandit -r src/ -ll            # sécurité (CI)
```
Toujours passer par `python3 -m` : les binaires `pytest`/`ruff` du PATH peuvent venir d'un autre environnement.
La CI (`.github/workflows/ci.yml`) exécute black, ruff, mypy, bandit, pytest et gitleaks, tous bloquants : les faire passer en local avant de pousser.

## Conventions
- Python >= 3.10, lignes de 100 caractères, black + ruff (isort, bugbear, pyupgrade)
- Docstrings et messages utilisateur en français
- Configuration pytest dans `pytest.ini` uniquement ; couverture dans `[tool.coverage]` de `pyproject.toml`
- Marqueurs pytest stricts : `unit`, `integration`, `e2e`, `slow`
- Services externes (Neo4j, Qdrant, Ollama) : toujours mockés dans les tests unitaires
- Configuration via `.env` (modèle : `.env.example`) ; aucun secret en clair, gitleaks tourne en CI
- Pas de tiret cadratin dans la doc ni les messages
- Documentation dans `docs/` (Hugo) : frontmatter `title`/`toc`/`description`/`weight` sur chaque page, `_index.md` par section, liens internes sans `.md`
- Socle : `docs/_index.md` (glossaire + 8 sections), `docs/operations.md` (runbook), `docs/slo.md`, `docs/data.yaml`
- Aucune version dans le texte de la doc ni le code : les versions vont dans `docs/data.yaml`
- Une commande, option, variable ou route ajoutée se documente dans le même commit, sinon `tests/test_docs.py` échoue
