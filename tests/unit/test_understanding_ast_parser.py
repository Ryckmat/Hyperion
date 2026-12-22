"""Tests unitaires du comptage de lignes de l'analyseur AST."""

import pytest

from hyperion.modules.understanding.ast_parser import PythonASTParser

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        pytest.param('"""Doc."""\nx = 1\ny = 2', (2, 1, 0), id="docstring sur une ligne"),
        pytest.param('"""Doc.\n\nSuite.\n"""\nx = 1', (1, 3, 1), id="docstring multiligne"),
        pytest.param("'''Un \"\"\" dedans.'''\nx = 1", (1, 1, 0), id="guillemets mélangés"),
        pytest.param('x = """\n# texte\n"""\ny = 1', (4, 0, 0), id="chaîne affectée"),
        pytest.param('x = f"""\n# {1}\n"""\ny = 1', (4, 0, 0), id="f-string affectée"),
        pytest.param('def f():\n    """Doc."""\n    return 1', (2, 1, 0), id="docstring indentée"),
        pytest.param('def f(): """Doc."""\nx = 1', (2, 0, 0), id="docstring après du code"),
        pytest.param("# note\nx = 1  # fin\n\ny = 2", (2, 1, 1), id="commentaires"),
        pytest.param('x = (\n"a"\n# note\n"b")', (3, 1, 0), id="commentaire entre chaînes"),
        pytest.param("", (0, 0, 1), id="fichier vide"),
    ],
)
def test_line_counts(tmp_path, content, expected):
    """Docstrings et commentaires sont séparés du code, sans perdre de ligne."""
    file = tmp_path / "module.py"
    file.write_text(content, encoding="utf-8")

    result = PythonASTParser().parse_file(file)
    counts = (result.lines_of_code, result.lines_of_comments, result.lines_blank)

    assert counts == expected
    assert sum(counts) == len(content.split("\n"))
