---
title: "Installation"
toc: true
description: "Installer Hyperion en local ou avec Docker, et vérifier que tout répond."
weight: 1
---

## Prérequis

- Python et Git. Version de Python : voir `docs/data.yaml`.
- Docker, pour lancer Qdrant, Ollama et Neo4j sans les installer.
- Un GPU est facultatif : les embeddings passent sur CPU s'il n'y en a pas.

## Installer le projet

```bash
git clone https://github.com/Ryckmat/Hyperion.git
cd Hyperion
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env
```

Renseigner `NEO4J_PASSWORD` dans `.env`. Les autres variables ont une valeur par défaut, voir [configuration](configuration).

Pour développer, remplacer `pip install -e .` par `pip install -e ".[all]"`.

`pip` installe PyTorch, qui pèse plusieurs gigaoctets avec CUDA. Sans GPU, installer d'abord la version CPU :

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

## Lancer les services

L'analyse Git, la génération de documentation et l'API de base fonctionnent sans service externe. Le chat demande Qdrant et Ollama, le graphe demande Neo4j.

```bash
./scripts/docker/hyperion-docker.sh --profile full
```

Le détail des profils et des ports est dans [déploiement](../deployment).

## Vérifier

```bash
hyperion info       # chemins et configuration lus
hyperion status     # API, Qdrant, Ollama et Neo4j
```

Suite conseillée : le [cours](../cours), qui analyse un premier dépôt pas à pas.
