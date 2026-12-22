"""Propriétés des calculs de score : chaque score reste dans ses bornes.

Ces calculs sont purs et courts, ils se prêtent aussi à une vérification
symbolique avec le profil "crosshair" (voir conftest.py).
"""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from hyperion.modules.anomaly.patterns import DangerousPatterns
from hyperion.modules.quality.code_metrics import (
    CodeMetricsAnalyzer,
    ComplexityResult,
    PylintResult,
)
from hyperion.modules.rag.quality.confidence_scorer import ConfidenceScorer
from hyperion.modules.rag.response_optimizer import ResponseOptimizer
from hyperion.modules.security.audit_security import (
    ComplianceCheck,
    SecurityAuditor,
    SecurityVulnerability,
)

pytestmark = pytest.mark.unit

# Les calculs testés ici n'utilisent pas l'état des objets
code_metrics = object.__new__(CodeMetricsAnalyzer)
patterns = object.__new__(DangerousPatterns)
scorer = object.__new__(ConfidenceScorer)
optimizer = object.__new__(ResponseOptimizer)
auditor = object.__new__(SecurityAuditor)

severities = st.sampled_from(["critical", "high", "medium", "low", "inconnu"])


def _pylint(issue_type: str) -> PylintResult:
    return PylintResult(issue_type, "m", "o", 1, 0, "m.py", "s", "msg", "X0000")


def _vulnerability(severity: str, confidence: float) -> SecurityVulnerability:
    return SecurityVulnerability("V1", severity, "cat", "desc", confidence=confidence)


def _compliance(status: str) -> ComplianceCheck:
    return ComplianceCheck("C1", "GDPR", "desc", status, [], [])


vulnerabilities = st.lists(
    st.builds(_vulnerability, severities, st.floats(min_value=0, max_value=1)), max_size=30
)
compliance_checks = st.lists(
    st.builds(_compliance, st.sampled_from(["compliant", "non_compliant", "partial", "unknown"])),
    max_size=10,
)
issue_types = st.sampled_from(["error", "warning", "refactor", "convention", "fatal", "info"])


@given(st.lists(issue_types, max_size=30), issue_types)
def test_pylint_score_is_bounded_and_decreasing(types, extra):
    """Le score reste entre 0 et 100, et une issue de plus ne l'améliore jamais."""
    score = code_metrics._score_pylint([_pylint(t) for t in types])
    worse = code_metrics._score_pylint([_pylint(t) for t in [*types, extra]])

    assert 0 <= worse <= score <= 100


@given(st.lists(st.sampled_from("ABCDEFZ"), max_size=20))
def test_complexity_score_is_bounded(ranks):
    """La moyenne des rangs reste entre 0 et 100."""
    results = [ComplexityResult("f", "function", 1, 1, rank, "m.py") for rank in ranks]

    assert 0 <= code_metrics._score_complexity(results) <= 100


@given(
    st.integers(min_value=0, max_value=10_000),
    st.integers(min_value=0, max_value=10_000),
    st.integers(min_value=0, max_value=10_000),
)
def test_raw_metrics_score_is_bounded(loc, lloc, comments):
    """Aucune combinaison de métriques brutes ne sort de [0, 100]."""
    raw = {"raw": {"loc": loc, "lloc": lloc, "comments": comments}, "halstead": {}}

    assert 0 <= code_metrics._score_metrics(raw) <= 100


@given(st.lists(severities, max_size=30), st.lists(severities, max_size=30))
def test_anomaly_risk_score_is_bounded(findings, violations):
    """Le risque d'un fichier reste entre 0 et 1, et vaut 0 sans anomalie."""
    score = patterns._calculate_risk_score(
        [{"severity": s} for s in findings], [{"severity": s} for s in violations]
    )

    assert 0 <= score <= 1
    assert (score == 0) == (not findings and not violations)


@given(vulnerabilities, compliance_checks)
def test_audit_risk_score_is_bounded(found, checks):
    """Le risque global d'un audit reste entre 0 et 100."""
    assert 0 <= auditor.generate_risk_score(found, checks) <= 100


@given(st.integers(min_value=0, max_value=60), st.integers(min_value=0, max_value=60))
def test_length_score_is_bounded(original_words, optimized_words):
    """Le score est dans [0, 1] et n'est positif que si le texte raccourcit."""
    score = optimizer._calculate_length_score("mot " * original_words, "mot " * optimized_words)

    assert 0 <= score <= 1
    assert (score > 0) == (optimized_words < original_words)


@given(st.text(max_size=600))
def test_response_scores_are_bounded(answer):
    """Les scores de forme d'une réponse RAG restent entre 0 et 1, même sur du texte vide."""
    assert 0 <= scorer._assess_response_length(answer) <= 1
    assert 0 <= scorer._assess_response_structure(answer) <= 1
