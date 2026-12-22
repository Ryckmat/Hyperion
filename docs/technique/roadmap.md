---
title: "Évolutions"
toc: true
description: "Améliorations envisagées pour Hyperion, par ordre de priorité."
weight: 8
---

Rien de ce qui suit n'existe dans le code. L'ordre est celui des priorités.

## 1. Fiabiliser l'existant

- Unicité des fichiers par dépôt dans Neo4j, pour charger plusieurs dépôts dans une base.
- Extraction des fonctions `async`.
- Historique de conversation transmis au modèle.
- Délai maximal sur les appels au LLM.
- Endpoint pour lire les métriques Prometheus déjà comptées.

## 2. Améliorer le RAG

- **Recherche hybride** : ajouter une recherche par mots (BM25) à la recherche vectorielle, utile pour les noms exacts de fonctions.
- **Reclassement** : trier les chunks selon leur type, le code avant les métriques.
- **Vérification des citations** : relier chaque affirmation à une source.

Chaque étape se mesure avec `hyperion eval`, avant et après.

## 3. Étendre l'analyse

- Appels entre fonctions dans le graphe, pour une analyse d'impact plus fine.
- Comparaison de plusieurs dépôts et de leurs dépendances communes.
- Prédiction de risque par apprentissage automatique. Une première version a été retirée faute d'être branchée sur la CLI et l'API ; elle reste dans l'historique Git.
