---
title: "Objectifs de service"
toc: true
description: "Indicateurs, objectifs et seuils d'Hyperion, alignés sur la suite d'évaluation RAG."
weight: 3
---

## Principes

- Un **SLI** est une mesure, un **SLO** est l'objectif fixé sur cette mesure.
- Hyperion tourne en local : les objectifs couvrent les heures d'utilisation, sans astreinte.
- Ces seuils se comparent à la main. Seules les alertes du dernier tableau sont automatiques.

## Qualité et latence du chat

Seuils de `eval/suites/core.yaml`, mesurés par `hyperion eval`.

| SLI | SLO | Critique |
|---|---|---|
| `latency_ms` | 5000 au plus | au-delà de 10000 |
| `confidence_score` | 0.7 au moins | sous 0.5 |
| `hallucination_rate` | 0.2 au plus | au-delà de 0.5 |

`GET /api/quality/metrics` donne les mêmes mesures sur l'usage réel. Il exprime les taux en pourcentage.

## Disponibilité

| SLI | Mesure | SLO |
|---|---|---|
| API | `GET /api/health` répond 200 | 99 % |
| Graphe de code | `/api/v2/*` hors erreur 5xx | 99 % |
| Chat | `POST /api/chat` sans `"performance": "error"` | 98 % |

Aucun outil ne calcule encore ces taux : les relever dans les logs, qui contiennent le code et la durée de chaque requête.

## Alertes automatiques

Calculées après chaque réponse sur la dernière heure, et lisibles par `GET /api/quality/alerts`.

| Alerte | Seuil | Réponses minimum |
|---|---|---|
| `HIGH_HALLUCINATION_RATE` | plus de 25 % | 5 |
| `HIGH_REJECTION_RATE` | plus de 15 % | 5 |
| `LOW_CONFIDENCE` | confiance moyenne sous 0.6 | 5 |
| `SLOW_VALIDATION` | validation au-delà d'une seconde | 3 |

## Qualité du code

Tous ces contrôles sont bloquants en CI.

| Contrôle | Objectif |
|---|---|
| Tests | 100 % réussis |
| black, ruff et mypy | 0 erreur |
| bandit | 0 alerte de gravité moyenne ou haute |
| gitleaks | 0 secret |

## Réaction

| Situation | Action |
|---|---|
| SLO manqué | Regarder `/api/quality/trends`, puis lancer une évaluation |
| Seuil critique | Appliquer le [runbook](operations) |
| Dépassement répété | Changer de modèle, augmenter `LLM_TOP_K` ou réindexer |
