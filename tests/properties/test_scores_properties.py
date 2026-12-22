"""Propriétés des calculs de score : chaque score reste dans ses bornes.

Ces calculs sont purs et courts, ils se prêtent aussi à une vérification
symbolique avec le profil "crosshair" (voir conftest.py).
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from hyperion.modules.rag.quality.confidence_scorer import ConfidenceScorer

pytestmark = pytest.mark.unit

# Les calculs testés ici n'utilisent pas l'état de l'objet
scorer = object.__new__(ConfidenceScorer)


@given(st.text(max_size=600))
def test_response_scores_are_bounded(answer):
    """Les scores de forme d'une réponse RAG restent entre 0 et 1, même sur du texte vide."""
    assert 0 <= scorer._assess_response_length(answer) <= 1
    assert 0 <= scorer._assess_response_structure(answer) <= 1
