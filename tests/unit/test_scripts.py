"""Les scripts Python conservés se chargent et affichent leur aide."""

import subprocess
import sys

import pytest

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("script", ["ingest_rag.py", "ingest_code.py"])
def test_maintenance_script_help(project_root, script):
    """`--help` réussit : les imports du script existent."""
    path = project_root / "scripts" / "maintenance" / script
    result = subprocess.run(
        [sys.executable, str(path), "--help"], capture_output=True, text=True, timeout=300
    )

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("script", ["run_api.py", "run_dashboard.py", "test_rag.py"])
def test_dev_script_loads(project_root, script):
    """Le script s'importe sans lancer de serveur."""
    path = project_root / "scripts" / "dev" / script
    code = f"import runpy; runpy.run_path({str(path)!r}, run_name='chargement')"
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=300
    )

    assert result.returncode == 0, result.stderr
