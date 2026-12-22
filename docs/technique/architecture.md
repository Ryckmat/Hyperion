---
title: "Architecture"
toc: true
description: "Modules d'Hyperion, flux de données et limites connues du code."
weight: 4
---

## Flux de données

```
Dépôt Git ──► hyperion profile ──► data/repositories/<depot>/profile.yaml
    │                                   │
    │              ┌────────────────────┼─────────────────────┐
    │              ▼                    ▼                     ▼
    │      hyperion generate     hyperion ingest        ingest_rag.py
    │      (pages Markdown)      (Neo4j : profil)       (Qdrant : profil
    │                                                    et code)
    └──► ingest_code.py ──► Neo4j : graphe de code
                                        │                     │
                                        └──────────┬──────────┘
                                                   ▼
                                         API FastAPI, port 8000
                                   (dashboard, Open WebUI, curl)
```

## Modules

| Chemin | Rôle |
|---|---|
| `src/hyperion/cli/main.py` | Commande `hyperion` |
| `src/hyperion/api/main.py` | Application FastAPI, dépôts, chat et suivi qualité |
| `src/hyperion/api/v2_endpoints.py` | Recherche, impact et anomalies sur le graphe de code |
| `src/hyperion/api/openai_compat.py` | Endpoints compatibles OpenAI, pour Open WebUI |
| `src/hyperion/settings.py` | Configuration |
| `src/hyperion/core/git_analyzer.py` | Calcul du profil |
| `src/hyperion/utils/git_utils.py` | Appels à la commande `git` |
| `src/hyperion/modules/generators/` | Pages Markdown à partir du profil |
| `src/hyperion/modules/integrations/` | Écriture dans Neo4j : profil et code |
| `src/hyperion/modules/understanding/code_extractor.py` | Extraction des fonctions, classes et imports Python |
| `src/hyperion/modules/rag/` | Indexation, réponse et validation qualité |
| `src/hyperion/modules/monitoring/` | Logs JSON, identifiants de requête et en-têtes HTTP |

Hors du package : `eval/` évalue le RAG, `frontend/index.html` est le dashboard, `templates/markdown/` contient les modèles Jinja2.

## Profil

`profile.yaml` contient :

| Clé | Contenu |
|---|---|
| `service`, `owner`, `repositories`, `tech` | Nom, adresse, langage, licence, branche et CI détectés |
| `git_summary` | Commits, dates, contributeurs, hotspots, extensions et répertoires |
| `metrics` | Commits par an, répartition des lignes modifiées entre code, tests et docs |

Un hotspot est classé par nombre de lignes ajoutées et supprimées sur tout l'historique. Les contributeurs sont dédupliqués par adresse e-mail.

## API

Chaque requête reçoit un `X-Request-ID` et un `X-Correlation-ID`, repris de la requête s'ils sont fournis. Les réponses portent aussi `X-Response-Time` et les en-têtes de sécurité usuels.

L'API n'a pas d'authentification : ne pas l'exposer hors de la machine ou d'un réseau de confiance.

Le moteur RAG se charge au premier appel qui en a besoin, `/api/health` compris. Ce premier appel peut prendre plusieurs dizaines de secondes.

## Données écrites

| Emplacement | Contenu |
|---|---|
| `data/repositories/` | Profils |
| `data/quality_metrics.db` | Historique SQLite de la validation des réponses |
| `logs/` | Logs JSON de l'API, un fichier par jour de démarrage |
| `output/` | Pages Markdown générées |
| `eval/reports/` | Rapports d'évaluation |

## Limites connues

- Seul le code Python est extrait, et les fonctions `async` ne le sont pas encore.
- L'historique envoyé au chat est renvoyé dans la réponse, mais pas transmis au modèle.
- Les métriques Prometheus sont comptées en mémoire, sans endpoint pour les lire.
- Dans Neo4j, l'unicité porte sur le chemin seul : deux dépôts qui ont un fichier au même chemin entrent en conflit, voir [graphe](graphe).
