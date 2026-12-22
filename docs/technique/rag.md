---
title: "RAG"
toc: true
description: "Indexer un dépôt, choisir le modèle, comprendre la validation et évaluer les réponses."
weight: 5
---

## Indexer

Il faut un profil et Qdrant démarré.

```bash
hyperion profile /chemin/vers/depot
python3 scripts/maintenance/ingest_rag.py --repo mon-projet --repo-path /chemin/vers/depot
```

Sans `--repo-path`, le code est cherché dans `~/Documents`, `/tmp`, `data/` et le dossier courant, sous le nom du dépôt. S'il n'est pas trouvé, seul le profil est indexé.

Pour mettre à jour un dépôt, ajouter `--clear` : sans cette option, d'anciens chunks peuvent rester si le dépôt a rétréci.

**Ce qui est indexé** : présentation, détails techniques, métriques, contributeurs, hotspots et extensions du profil, puis fonctions, classes et fichiers Python. Les tests, les environnements virtuels et les dossiers `build` et `dist` sont ignorés.

Les noms et adresses e-mail des dix premiers contributeurs font partie de l'index. Ils restent sur la machine.

## Répondre

1. La question est transformée en vecteur.
2. Qdrant renvoie les `LLM_TOP_K` chunks les plus proches, limités au dépôt demandé.
3. Ollama répond à partir de ces chunks.
4. La réponse est validée, puis renvoyée avec ses sources.

Le nom du dépôt respecte la casse : `Hyperion` et `hyperion` sont deux filtres différents.

## Choisir le modèle

Les défauts privilégient la vitesse : petit modèle, réponse courte, un seul chunk. Trois réglages améliorent les réponses, au prix du temps de calcul :

| Réglage | Effet |
|---|---|
| `LLM_TOP_K` à 5 | Plus de contexte, premier réglage à essayer |
| `LLM_MAX_TOKENS` à 512 ou plus | Réponses moins tronquées |
| `OLLAMA_MODEL` plus grand | Meilleur raisonnement, plus de mémoire |

Des modèles classés par taille sont listés dans `docs/data.yaml`. Télécharger le modèle avant de changer la variable, puis redémarrer l'API :

```bash
ollama pull <modele>
```

`./scripts/deploy/hyperion_master.sh --setup-model` fait ce réglage par menu et met à jour `.env`.

## Validation

Chaque réponse reçoit un score de confiance entre 0 et 1 et une recherche d'hallucination. Le résultat est dans le bloc `quality` de la réponse :

| Champ | Sens |
|---|---|
| `confidence` | Score de confiance |
| `grade` | `EXCELLENT`, `GOOD`, `FAIR`, `POOR` ou `UNACCEPTABLE` |
| `action` | `accept`, `flag` ou `reject` |
| `hallucination_detected`, `hallucination_severity` | Résultat de la détection |
| `recommendations` | Trois conseils au plus |
| `answer_modified` | Vrai si la réponse a été remplacée |

La réponse n'est remplacée que si l'action est `reject` et que `VALIDATION_MODE` vaut `reject`. Le score est une heuristique : il aide à trier, il ne prouve pas qu'une réponse est juste.

Les résultats alimentent `/api/quality/metrics`, `/api/quality/trends` et `/api/quality/alerts`, décrits dans [API](../api).

## Évaluer

```bash
hyperion eval --repo Hyperion
```

La suite `eval/suites/core.yaml` pose des questions sur Hyperion lui-même : indexer ce dépôt avant de la lancer. Un test réussit si la confiance, la longueur et les mots attendus sont au rendez-vous. Une panne de Qdrant ou d'Ollama compte comme un échec.

Pour comparer deux rapports :

```bash
python3 eval/run.py compare eval/reports/avant.json eval/reports/apres.json
```

Les seuils sont dans [objectifs de service](../slo).

## Open WebUI

Le profil Docker `full` lance Open WebUI, branché sur l'API par les endpoints compatibles OpenAI. Le modèle à choisir s'appelle `hyperion-rag`. Il interroge tous les dépôts indexés à la fois.

Pour limiter les questions à un dépôt, installer la fonction `config/openwebui_hyperion_function.py` dans Open WebUI et régler `DEFAULT_REPO` dans son interface.
