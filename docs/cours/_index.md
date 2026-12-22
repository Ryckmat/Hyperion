---
title: "Cours"
toc: true
description: "Analyser un premier dépôt avec Hyperion, du profil au chat, en six étapes."
weight: 4
---

Ce parcours part d'une [installation](../technique/installation) terminée. Les étapes 1 à 3 fonctionnent sans service externe. Remplacer `/chemin/vers/depot` par un dépôt Git de la machine.

## 1. Analyser l'historique

```bash
hyperion profile /chemin/vers/depot --name mon-projet
```

Le résultat est dans `data/repositories/mon-projet/profile.yaml`. Ouvrir ce fichier et regarder :

- `hotspots_top10` : les fichiers les plus modifiés, à relire et à tester en priorité ;
- `contributors_top10` : les personnes à qui poser des questions ;
- `changes_ratio` : la part des tests et de la documentation dans les modifications.

Un hotspot n'est pas un défaut. Un fichier de verrouillage ou de configuration peut y figurer : `config/filters.yaml` permet de l'exclure.

## 2. Générer des pages lisibles

```bash
hyperion generate data/repositories/mon-projet/profile.yaml
```

Hyperion écrit `index.md`, qui résume le projet, et `registre.md`, une fiche courte. Le dossier de sortie s'affiche à la fin.

## 3. Utiliser l'API et le dashboard

```bash
python3 scripts/dev/run_dashboard.py
```

- `http://localhost:3000` : dashboard
- `http://localhost:8000/docs` : essayer chaque endpoint

```bash
curl -s "http://localhost:8000/api/repos/mon-projet/hotspots?limit=5"
```

Arrêter avec Ctrl+C avant l'étape suivante, qui utilise le même port.

## 4. Explorer le code

Cette étape demande Neo4j. Démarrer tous les services :

```bash
./scripts/docker/hyperion-docker.sh --profile full
hyperion status
```

Charger le profil, puis le code Python :

```bash
hyperion ingest data/repositories/mon-projet/profile.yaml
python3 scripts/maintenance/ingest_code.py /chemin/vers/depot --name mon-projet
```

Chercher une fonction, puis mesurer l'effet d'une modification :

```bash
curl -s "http://localhost:8000/api/v2/repos/mon-projet/search?query=main&type=function"

curl -s -X POST http://localhost:8000/api/v2/impact/analyze \
  -H "Content-Type: application/json" \
  -d '{"repo": "mon-projet", "file": "app/main.py", "changes": ["signature de main"]}'
```

Le [graphe](../technique/graphe) s'interroge aussi en Cypher.

## 5. Poser des questions

Cette étape demande Qdrant et Ollama. Télécharger le modèle, puis indexer le dépôt :

```bash
docker exec -it hyperion-ollama ollama pull <modele>
python3 scripts/maintenance/ingest_rag.py --repo mon-projet --repo-path /chemin/vers/depot
```

`<modele>` est la valeur de `OLLAMA_MODEL`, affichée par `hyperion info`.

```bash
curl -s -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Qui connaît le mieux ce projet ?", "repo": "mon-projet"}'
```

Le chat répond bien aux questions dont la réponse tient dans le profil ou dans une fonction : contributeurs, hotspots, rôle d'une classe. Il répond mal à celles qui demandent de lire tout le projet.

Lire le bloc `quality` avant de se fier à une réponse : une `action` à `flag` ou `reject` demande de vérifier les `sources`.

## 6. Mesurer et régler

```bash
curl -s "http://localhost:8000/api/quality/metrics?hours=24"
```

Si trop de réponses sont signalées, augmenter `LLM_TOP_K`, puis essayer un modèle plus grand. Le [RAG](../technique/rag) explique chaque réglage, et `hyperion eval` compare avant et après.

## Pour continuer

- [Commandes](../technique/cli) : toutes les options
- [API](../api) : tous les endpoints
- [Exploitation](../operations) : que faire en cas de panne
