---
title: "Graphe Neo4j"
toc: true
description: "Nœuds et relations créés dans Neo4j, avec des requêtes prêtes à l'emploi."
weight: 6
---

Deux graphes cohabitent dans la même base. Ils se remplissent séparément.

## Graphe du profil

Rempli par `hyperion ingest`, lu par `/api/neo4j/repos/{repo_name}`.

```
(:Repo)-[:HAS_CONTRIBUTOR]->(:Contributor)
(:Repo)-[:HAS_HOTSPOT]->(:Hotspot)
(:Repo)-[:HAS_DIRECTORY]->(:Directory)
(:Repo)-[:HAS_EXTENSION]->(:Extension)
```

`Repo` porte aussi les métriques du profil : `commits`, `avg_commits_per_year`, `ratio_code`, `ratio_tests`, `ratio_docs`.

## Graphe de code

Rempli par `scripts/maintenance/ingest_code.py`, lu par tous les endpoints `/api/v2`.

```
(:File)-[:CONTAINS]->(:Function)
(:File)-[:CONTAINS]->(:Class)
(:Class)-[:HAS_METHOD]->(:Function:Method)
(:File)-[:IMPORTS]->(:Module)
```

| Nœud | Propriétés utiles |
|---|---|
| `File` | `path`, `repo`, `size_lines`, `summary` |
| `Function` | `name`, `repo`, `file`, `line_start`, `signature`, `args`, `docstring` |
| `Class` | `name`, `repo`, `file`, `line_start`, `methods`, `bases` |
| `Module` | `name` |

## Requêtes

À exécuter dans le navigateur Neo4j, sur `http://localhost:7474`.

Contributeurs principaux :

```cypher
MATCH (r:Repo {name: 'mon-projet'})-[h:HAS_CONTRIBUTOR]->(c)
RETURN c.name, h.commits ORDER BY h.commits DESC LIMIT 10
```

Fonctions d'un fichier :

```cypher
MATCH (:File {repo: 'mon-projet', path: 'app/main.py'})-[:CONTAINS]->(f:Function)
RETURN f.name, f.line_start ORDER BY f.line_start
```

Fichiers qui importent un module :

```cypher
MATCH (f:File {repo: 'mon-projet'})-[:IMPORTS]->(m:Module)
WHERE m.name STARTS WITH 'requests'
RETURN f.path, m.name
```

Fichiers qui contiennent le plus de fonctions :

```cypher
MATCH (f:File {repo: 'mon-projet'})-[:CONTAINS]->(fn:Function)
RETURN f.path, count(fn) AS fonctions ORDER BY fonctions DESC LIMIT 10
```

## Supprimer un dépôt

`hyperion ingest --clear` remplace le graphe du profil, `ingest_code.py --clear` celui du code. Chacun laisse l'autre intact.

## Limites

- Le graphe ne contient pas les appels entre fonctions : l'analyse d'impact s'appuie sur le fichier modifié et sur les imports.
- La contrainte d'unicité de `File` porte sur `path`, sans le nom du dépôt. Charger deux dépôts qui ont un fichier au même chemin relatif, `setup.py` par exemple, fait échouer le second. Utiliser une base par dépôt en attendant la correction.
- `Hotspot` est identifié par son chemin : deux dépôts partagent le nœud d'un chemin commun.
