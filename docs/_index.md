---
title: "Hyperion"
toc: true
description: "Plateforme locale d'analyse de dépôts Git : profil, graphe Neo4j, chat RAG sur Qdrant et Ollama, API REST et CLI."
weight: 1
---

## Glossaire

- **Profil** : fichier `profile.yaml` produit par l'analyse d'un dépôt (commits, contributeurs, hotspots, métriques).
- **Hotspot** : fichier qui cumule le plus de lignes modifiées sur l'historique.
- **RAG** : Retrieval Augmented Generation, réponse d'un LLM appuyée sur des extraits du dépôt.
- **Chunk** : extrait de profil ou de code indexé dans Qdrant.
- **Embedding** : vecteur numérique d'un chunk, qui sert à trouver les plus proches d'une question.
- **Graphe du profil** : nœuds `Repo`, `Contributor`, `Hotspot`, `Directory` et `Extension` dans Neo4j.
- **Graphe de code** : nœuds `File`, `Function`, `Class` et `Module` dans Neo4j.
- **Analyse d'impact** : fonctions, classes et fichiers liés à un fichier que l'on veut modifier.
- **Anomalie** : fonction à trop d'arguments, fichier à trop de fonctions ou classe sans docstring.
- **Validation qualité** : contrôle automatique d'une réponse du chat (confiance, hallucination).

## 1. Introduction

Hyperion analyse un dépôt Git et le rend interrogeable. Il répond à trois besoins :

- **Comprendre l'historique** : qui travaille sur quoi, quels fichiers bougent le plus.
- **Comprendre le code Python** : quelles fonctions et classes existent, quels fichiers dépendent d'un module.
- **Poser des questions en langage naturel** : un chat répond à partir du profil et du code indexés.

Tout tourne en local. Le LLM est servi par Ollama et les embeddings sont calculés sur la machine.

| Service | Rôle | Nécessaire pour |
|---|---|---|
| Qdrant | Index des chunks | Le chat |
| Ollama | Réponses du LLM | Le chat |
| Neo4j | Graphes du profil et du code | `hyperion ingest` et `/api/v2` |

Sans ces services, `hyperion profile`, `hyperion generate` et la lecture des profils par l'API fonctionnent.

## 2. Architecture fonctionnelle

| Besoin | Moyen |
|---|---|
| Découvrir un projet | Chat, dashboard ou pages Markdown générées |
| Préparer une modification | `POST /api/v2/impact/analyze` |
| Repérer la dette technique | `POST /api/v2/anomaly/scan` |
| Savoir où renforcer les tests | Hotspots du profil |

Chaque réponse du chat passe par la validation qualité. Selon `VALIDATION_MODE`, une réponse douteuse est signalée ou remplacée.

## 3. Architecture technique

| Composant | Technologie | Emplacement |
|---|---|---|
| CLI | Click | `src/hyperion/cli/main.py` |
| API | FastAPI | `src/hyperion/api/` |
| Analyse Git | Commande `git` | `src/hyperion/core/` |
| RAG | Qdrant, sentence-transformers, Ollama | `src/hyperion/modules/rag/` |
| Graphe | Neo4j | `src/hyperion/modules/integrations/` |
| Dashboard | Page statique | `frontend/index.html` |

Le détail des modules, les flux et les limites sont dans [architecture](technique/architecture).

## 4. Workflow détaillé

```bash
# 1. Analyser l'historique
hyperion profile /chemin/vers/depot --name mon-projet

# 2. Générer des pages Markdown (facultatif)
hyperion generate data/repositories/mon-projet/profile.yaml

# 3. Charger le profil puis le code dans Neo4j
hyperion ingest data/repositories/mon-projet/profile.yaml
python3 scripts/maintenance/ingest_code.py /chemin/vers/depot --name mon-projet

# 4. Indexer pour le chat
python3 scripts/maintenance/ingest_rag.py --repo mon-projet --repo-path /chemin/vers/depot

# 5. Interroger
hyperion server
curl -s -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Quels sont les hotspots ?", "repo": "mon-projet"}'
```

Utiliser le même nom à chaque étape, casse comprise. Le [cours](cours) reprend ce parcours pas à pas.

## 5. Administration et monitoring

| Besoin | Moyen |
|---|---|
| État des services | `hyperion status` |
| Santé de l'API | `GET /api/health` |
| Qualité des réponses | `GET /api/quality/metrics`, `/api/quality/trends`, `/api/quality/alerts` |
| Logs | JSON sur la console et dans `logs/` |

Les objectifs et seuils sont dans [objectifs de service](slo).

## 6. Procédures d'exploitation

Démarrage, contrôles, incidents et sauvegarde sont dans le [runbook](operations). L'installation avec Docker est dans [déploiement](deployment).

## 7. Problèmes connus

| Symptôme | Cause | Solution |
|---|---|---|
| `/api/v2/*` ou `/api/neo4j/*` en 500 | Neo4j injoignable ou mot de passe absent | Démarrer Neo4j, vérifier `NEO4J_PASSWORD` dans `.env` |
| `/api/v2/*` répond sans résultat | Graphe de code vide | Lancer `scripts/maintenance/ingest_code.py` |
| Le chat ne trouve rien | Dépôt non indexé, ou nom écrit avec une autre casse | Lancer `scripts/maintenance/ingest_rag.py`, vérifier le nom |
| Réponses courtes ou incomplètes | Réglages par défaut choisis pour la vitesse | Augmenter `LLM_TOP_K` et `LLM_MAX_TOKENS`, voir [RAG](technique/rag) |
| Chat bloqué | Aucun délai maximal sur les appels au LLM | Redémarrer l'API, choisir un modèle plus petit |
| Premier appel très lent | Chargement du modèle d'embeddings | Normal, les appels suivants sont rapides |

## 8. Annexes

- [Cours](cours) : premier dépôt analysé pas à pas
- [Documentation technique](technique) : installation, configuration, commandes, développement
- [API](api) : tous les endpoints
- [Déploiement](deployment) : Docker et script sans conteneur
- [Exploitation](operations) : runbook
- [Objectifs de service](slo)
- Versions des composants : `docs/data.yaml`
- Historique du projet : `CHANGELOG.md`
