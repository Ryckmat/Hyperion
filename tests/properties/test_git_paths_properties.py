"""Propriétés de la normalisation des chemins Git."""

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from hyperion.core.git_analyzer import GitAnalyzer

pytestmark = pytest.mark.unit

# La normalisation ne dépend pas du dépôt : on évite d'en ouvrir un par exemple
analyzer = object.__new__(GitAnalyzer)

components = st.text(alphabet="abcXYZ019._-éà", min_size=1, max_size=8).filter(
    lambda name: name not in {".", ".."}
)
some_components = st.lists(components, min_size=1, max_size=3)
maybe_components = st.lists(components, max_size=3)


@given(some_components)
@example([".gitignore"])
@example([".github", "workflows", "ci.yml"])
def test_plain_path_is_unchanged(parts):
    """Un chemin sans renommage ressort à l'identique, fichiers cachés compris."""
    path = "/".join(parts)

    assert analyzer._normalize_path(path) == path


@given(some_components)
def test_leading_dot_slash_is_removed(parts):
    """Le préfixe "./" est retiré sans toucher au nom du fichier."""
    path = "/".join(parts)

    assert analyzer._normalize_path(f"./{path}") == path


@given(maybe_components, maybe_components, maybe_components, some_components)
@example(["src"], ["v1"], [], ["a.py"])
@example([], ["old"], [], ["a.py"])
@example(["src"], [], ["new"], ["a.py"])
def test_partial_rename_gives_new_path(prefix, old, new, suffix):
    """La forme "a/{old => new}/b" donne le nouveau chemin, même si un côté est vide."""
    rename = f"{{{'/'.join(old)} => {'/'.join(new)}}}"
    path = "/".join([*prefix, rename, *suffix])

    assert analyzer._normalize_path(path) == "/".join([*prefix, *new, *suffix])


@given(some_components, some_components)
def test_full_rename_gives_new_path(old, new):
    """La forme "old => new" donne le nouveau chemin."""
    path = f"{'/'.join(old)} => {'/'.join(new)}"

    assert analyzer._normalize_path(path) == "/".join(new)
