#!/usr/bin/env python3
"""Remplit le graphe de code Neo4j interrogé par l'API /api/v2."""

import argparse
import sys
from pathlib import Path

from hyperion.modules.integrations.neo4j_code_ingester import Neo4jCodeIngester


def main():
    """Ingère les fichiers, fonctions, classes et imports d'un dépôt Python."""
    parser = argparse.ArgumentParser(description="Ingestion du code source dans Neo4j")
    parser.add_argument("repo_path", type=Path, help="Chemin du dépôt à analyser")
    parser.add_argument("--name", help="Nom du dépôt (défaut : nom du dossier)")
    parser.add_argument("--clear", action="store_true", help="Supprimer d'abord ses données")
    args = parser.parse_args()

    if not args.repo_path.is_dir():
        parser.error(f"dépôt introuvable : {args.repo_path}")

    repo_name = args.name or args.repo_path.resolve().name

    try:
        with Neo4jCodeIngester() as ingester:
            if args.clear:
                ingester.clear_repo(repo_name)
            ingester.ingest_repo_code(args.repo_path, repo_name)
    except Exception as e:
        print(f"❌ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
