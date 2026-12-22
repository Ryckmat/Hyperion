---
title: "Développement"
toc: true
description: "Installer l'environnement, lancer les tests, écrire des tests de propriétés et proposer une modification."
weight: 7
---

## Installer

```bash
pip install -e ".[all]"
pre-commit install      # facultatif
```

## Vérifier

```bash
python3 -m black --check src/ tests/
python3 -m ruff check src/ tests/
python3 -m pytest tests/
python3 -m mypy src/
python3 -m bandit -r src/ -ll
```

Passer par `python3 -m` : un `pytest` ou un `ruff` du PATH peut venir d'un autre environnement. La CI exécute ces cinq contrôles et gitleaks. Tous sont bloquants.

bandit cherche des failles de sécurité. S'il se trompe, ajouter `# nosec` avec le code de la règle et la raison sur la ligne signalée.

## Tests

| Dossier | Contenu |
|---|---|
| `tests/unit/` | Tests courts, sans service externe |
| `tests/api/` | Endpoints, avec moteur RAG simulé |
| `tests/rag/` | Validation qualité, indexation et réponse avec Qdrant en mémoire |
| `tests/properties/` | Tests de propriétés |
| `tests/integration/` | Validation qualité de bout en bout, ignorés en partie si l'API est arrêtée |
| `tests/test_docs.py` | Concordance de la documentation avec le code |

Neo4j, Qdrant et Ollama sont toujours simulés dans les tests unitaires.

## Tests de propriétés

Un test classique vérifie un exemple. Un test de propriété énonce une règle, et Hypothesis cherche un contre-exemple parmi des centaines d'entrées générées, puis le réduit au plus simple.

```python
@given(st.text(max_size=600))
def test_response_scores_are_bounded(answer):
    assert 0 <= scorer._assess_response_length(answer) <= 1
```

À utiliser pour les fonctions pures : scores bornés, normalisation, validation d'entrées. Quand Hypothesis trouve un bug, ajouter le cas avec `@example(...)` pour le rejouer à chaque fois.

```bash
python3 -m pytest tests/properties                                     # inclus dans la CI
python3 -m pytest tests/properties --hypothesis-profile=approfondi     # recherche longue
```

CrossHair explore les chemins du code avec un solveur au lieu de tirer des valeurs au hasard. Il est hors CI :

```bash
pip install -e ".[verification]"
python3 -m pytest tests/properties/test_scores_properties.py --hypothesis-profile=crosshair
```

Un test réussi signifie qu'aucun contre-exemple n'a été trouvé, pas que la propriété est prouvée.

## Documentation

`tests/test_docs.py` échoue si la documentation cite une commande, une option, un endpoint, une variable ou un fichier qui n'existe pas, ou si l'un d'eux manque dans sa page de référence. Mettre à jour la page dans le même commit que le code.

Règles d'écriture : frontmatter `title`, `toc`, `description` et `weight` sur chaque page, liens internes sans `.md`, aucune version dans le texte. Les versions vont dans `docs/data.yaml`.

## Proposer une modification

1. Partir de `main` et créer une branche préfixée par `feat/`, `fix/` ou `docs/`.
2. Écrire le test avec le code.
3. Lancer les vérifications ci-dessus.
4. Nommer le commit selon Conventional Commits : `fix(rag): respect de top_k`.
5. Ouvrir une pull request vers `main`.

Aucun secret dans le dépôt : ils vont dans `.env`, ignoré par Git.
