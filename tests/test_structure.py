"""Tests de base pour vérifier la structure."""

import re

from hyperion.__version__ import __version__


def test_version():
    """Test version Hyperion."""
    assert __version__ == "3.0.0-dev", f"Version is {__version__!r}"


def test_project_structure(project_root):
    """Test structure du projet."""
    # Vérifier dossiers principaux
    assert (project_root / "src" / "hyperion").exists()
    assert (project_root / "templates").exists()
    assert (project_root / "config").exists()
    assert (project_root / "data").exists()
    assert (project_root / "docs").exists()
    assert (project_root / "tests").exists()
    assert (project_root / "scripts").exists()

    # Vérifier fichiers racine
    assert (project_root / "README.md").exists()
    assert (project_root / "CHANGELOG.md").exists()
    assert (project_root / "docs" / "_index.md").exists()
    assert (project_root / "pyproject.toml").exists()
    assert (project_root / "requirements.txt").exists()
    assert (project_root / ".gitignore").exists()


def test_requirements_match_pyproject(project_root):
    """Les fichiers requirements listent les mêmes dépendances que pyproject.toml."""
    pyproject = (project_root / "pyproject.toml").read_text(encoding="utf-8")

    def declared(key):
        block = re.search(rf"^{key} = \[\n(.*?)^\]", pyproject, re.M | re.S)
        assert block, key
        return set(re.findall(r'"([^"]+)"', block.group(1)))

    def listed(name):
        lines = (project_root / name).read_text(encoding="utf-8").splitlines()
        return {line.strip() for line in lines if line.strip() and not line.startswith("#")}

    assert listed("requirements.txt") == declared("dependencies")
    assert listed("requirements-dev.txt") == declared("dev")


def test_config_exists(project_root):
    """Test fichier config/filters.yaml."""
    filters = project_root / "config" / "filters.yaml"
    assert filters.exists()


def test_templates_exist(templates_dir):
    """Test templates Jinja2."""
    assert (templates_dir / "markdown" / "index.md.j2").exists()
    assert (templates_dir / "markdown" / "registre.md.j2").exists()


def test_cli_imports():
    """Test imports CLI."""
    from hyperion.cli import main

    assert hasattr(main, "cli")


def test_settings_imports():
    """Test imports settings."""
    from hyperion import settings

    assert hasattr(settings, "PROJECT_ROOT")
    assert hasattr(settings, "FILTERS")
    assert hasattr(settings, "NEO4J_URI")
