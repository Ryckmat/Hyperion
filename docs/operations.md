---
title: "Exploitation"
toc: true
description: "Runbook Hyperion : démarrage, contrôles, diagnostic, incidents, maintenance et reprise."
weight: 2
---

## Démarrage et arrêt

```bash
./scripts/docker/hyperion-docker.sh --profile full                            # démarrer
./scripts/docker/hyperion-docker.sh --profile full --action status            # état
./scripts/docker/hyperion-docker.sh --action restart --service hyperion-api   # redémarrer l'API
./scripts/docker/hyperion-docker.sh --profile full --action down              # arrêter
```

L'API seule, avec des services déjà lancés :

```bash
hyperion server --host 0.0.0.0 --port 8000
```

L'API n'a pas d'authentification : `0.0.0.0` l'ouvre à tout le réseau local.

## Contrôles

| Contrôle | Commande | Attendu |
|---|---|---|
| Tous les services | `hyperion status` | Quatre lignes en OK |
| API | `curl -s localhost:8000/api/health` | `"status":"healthy"` et `"neo4j":"ok"` |
| Alertes qualité | `curl -s localhost:8000/api/quality/alerts` | Liste vide |
| Index du chat | `curl -s localhost:6333/collections/hyperion_repos` | `points_count` supérieur à 0 |
| Modèle | `curl -s localhost:11434/api/tags` | Valeur de `OLLAMA_MODEL` présente |

## Diagnostic

Commencer par `hyperion status` : un service arrêté explique la plupart des erreurs de l'API.

```bash
./scripts/docker/hyperion-docker.sh --action logs --follow --service hyperion-api
tail -f logs/hyperion_*.log
```

Chaque réponse porte un en-tête `X-Request-ID`. Il figure dans le champ `request_id` de tous les logs de la requête :

```bash
grep "<identifiant>" logs/hyperion_*.log
```

## Incidents

**`/api/v2/*` en 500**

1. Si `hyperion status` signale Neo4j indisponible, lancer `./scripts/docker/hyperion-docker.sh --profile full --action restart --service neo4j`.
2. Vérifier `NEO4J_URI`, `NEO4J_USER` et `NEO4J_PASSWORD` dans `.env`.
3. Neo4j garde le mot de passe de son premier démarrage : changer `.env` ensuite ne suffit pas.

**`/api/v2/*` répond sans résultat**

Le graphe de code est vide : `python3 scripts/maintenance/ingest_code.py /chemin/vers/depot --name <depot>`.

**Chat lent ou bloqué**

1. Vérifier que le modèle est présent, sinon `docker exec -it hyperion-ollama ollama pull <modele>`.
2. Redémarrer l'API. Un appel au LLM n'a pas de délai maximal.
3. Si cela revient, choisir un modèle plus petit dans `.env`.

**Chat hors sujet ou sans source**

1. Vérifier que l'index contient des points, avec le contrôle ci-dessus.
2. Vérifier le nom du dépôt, casse comprise.
3. Réindexer : `python3 scripts/maintenance/ingest_rag.py --repo <depot> --repo-path /chemin/vers/depot --clear`.

**Alerte qualité**

1. Situer la baisse : `curl -s "localhost:8000/api/quality/trends?days=7"`.
2. Lancer `hyperion eval --repo <depot>` et comparer aux [objectifs](slo).

## Maintenance

| Quand | Action |
|---|---|
| Après des commits sur un dépôt suivi | Relancer profil, ingestion et indexation |
| Chaque semaine | `hyperion eval --repo <depot>` |
| Chaque mois | `find logs/ -name "*.log" -mtime +30 -delete` |

## Sauvegarde et reprise

Profils, index et graphes se reconstruisent depuis les dépôts Git. À sauvegarder :

- `.env`, qui contient le mot de passe Neo4j ;
- `data/quality_metrics.db`, pour garder l'historique de qualité.

Pour reprendre : restaurer ces fichiers, démarrer les services, puis refaire le workflow de l'[accueil](./) pour chaque dépôt.
