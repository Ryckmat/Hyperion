"""Fichiers retenus ou ignorés par l'extraction de code."""

import pytest

from hyperion.modules.understanding.code_extractor import CodeExtractor

pytestmark = pytest.mark.unit


def _extract(repo, *paths):
    for path in paths:
        file = repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("def fonction():\n    pass\n")
    return {f["path"] for f in CodeExtractor(str(repo)).extract_repo_code()["files"]}


def test_repo_location_does_not_matter(tmp_path):
    """Un dépôt rangé sous build/ ou test_x/ est analysé normalement."""
    assert _extract(tmp_path / "build" / "test_projet", "app.py") == {"app.py"}


def test_only_exact_folders_and_test_files_are_skipped(tmp_path):
    """Les noms qui contiennent seulement "build" ou "dist" sont gardés."""
    kept = {"builder.py", "distributed/cache.py", "src/app.py"}
    skipped = {"build/app.py", "tests/conftest.py", "src/test_app.py", ".venv/lib/x.py"}

    assert _extract(tmp_path / "depot", *kept, *skipped) == kept
