"""L'évaluation RAG interroge le moteur avec sa vraie signature."""

import asyncio
import sys

import pytest
from click.testing import CliRunner

from hyperion.cli.main import cli
from hyperion.modules.rag.query import RAGQueryEngine

pytestmark = pytest.mark.unit

QUESTION = {"id": "t1", "question": "Combien de commits ?", "min_confidence": 0.5}


@pytest.fixture
def runner_module(project_root, monkeypatch):
    """Module eval.run, importé depuis la racine du projet."""
    monkeypatch.syspath_prepend(str(project_root))
    import eval.run as module

    return module


@pytest.fixture
def engine(monkeypatch):
    """Moteur RAG dont seule la méthode query est simulée, signature comprise."""
    fake = object.__new__(RAGQueryEngine)
    fake.asked = []
    original = RAGQueryEngine.query

    def query(self, question, repo_filter=None, top_k=1):
        self.asked.append((question, repo_filter))
        return {
            "answer": "42 commits",
            "sources": [],
            "quality": {"confidence": 0.9, "hallucination_detected": False},
        }

    assert original.__code__.co_varnames[1:4] == query.__code__.co_varnames[1:4]
    monkeypatch.setattr(RAGQueryEngine, "query", query)
    return fake


def test_execute_test_reads_quality(runner_module, engine):
    """La confiance vient du bloc quality de la réponse."""
    evaluator = runner_module.RAGEvaluator(repo="demo")
    evaluator.rag_engine = engine

    result = asyncio.run(evaluator.execute_test(QUESTION))

    assert result.error is None
    assert result.success
    assert result.confidence_score == 0.9
    assert engine.asked == [("Combien de commits ?", "demo")]


def test_engine_error_fails_the_test(runner_module, engine, monkeypatch):
    """Une panne de Qdrant ou d'Ollama compte comme un échec, pas comme une réponse."""
    failure = {"answer": "Erreur : Qdrant injoignable", "sources": [], "performance": "error"}
    monkeypatch.setattr(RAGQueryEngine, "query", lambda *_args, **_kwargs: failure)
    evaluator = runner_module.RAGEvaluator()
    evaluator.rag_engine = engine

    result = asyncio.run(evaluator.execute_test(QUESTION))

    assert not result.success
    assert "Qdrant" in result.error


def test_cli_eval_loads_the_runner_from_anywhere(tmp_path, monkeypatch):
    """La commande installée trouve eval/, quel que soit le dossier courant."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", list(sys.path))

    result = CliRunner().invoke(cli, ["eval", "--suite", "absente.yaml"])

    assert result.exit_code == 1
    assert "Suite non trouvée" in result.output
