"""Indexation puis question RAG, avec Qdrant en mémoire et des modèles simulés."""

import hashlib

import numpy as np
import pytest
import yaml
from qdrant_client import QdrantClient

from hyperion.modules.rag import ingestion, query

pytestmark = pytest.mark.integration

DIM = 16
PROFILE = {
    "service": "demo",
    "repositories": [{"main_language": "python", "license": "MIT", "url": "https://exemple"}],
    "git_summary": {
        "commits": 42,
        "contributors": 1,
        "contributors_top10": [{"name": "Ada", "email": "ada@exemple", "commits": 42}],
        "hotspots_top10": [{"path": "app.py", "changes": 12}],
        "by_extension": [{"ext": ".py", "files": 1, "changes": 12}],
    },
    "metrics": {},
    "tech": {},
}


class FakeEmbeddings:
    """Vecteurs déterministes : un même texte donne toujours le même vecteur."""

    def __init__(self, *_args, **_kwargs):
        pass

    def encode(self, texts, **_kwargs):
        single = isinstance(texts, str)
        rows = []
        for text in [texts] if single else texts:
            seed = int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)
            rows.append(np.random.default_rng(seed).normal(size=DIM))
        return rows[0] if single else np.array(rows)


class FakeLLM:
    """LLM qui garde les prompts reçus."""

    prompts: list[str] = []

    def __init__(self, **_kwargs):
        pass

    def invoke(self, prompt):
        self.prompts.append(prompt)
        return "42 commits."


@pytest.fixture
def rag(tmp_path, monkeypatch):
    """Dossier de profils temporaire et services externes simulés."""
    client = QdrantClient(":memory:")
    for module in (ingestion, query):
        monkeypatch.setattr(module, "QdrantClient", lambda **_kwargs: client)
        monkeypatch.setattr(module, "SentenceTransformer", FakeEmbeddings)
    monkeypatch.setattr(ingestion, "EMBEDDING_DIM", DIM)
    monkeypatch.setattr(ingestion, "REPOS_DIR", tmp_path)
    monkeypatch.setattr(query, "OllamaLLM", FakeLLM)
    monkeypatch.setattr(query.settings, "enable_response_validation", False)
    FakeLLM.prompts = []

    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "profile.yaml").write_text(yaml.safe_dump(PROFILE))
    return tmp_path


def test_profile_is_indexed_then_queried(rag):
    """Les chunks du profil indexé reviennent comme sources de la réponse."""
    ingester = ingestion.RAGIngester()
    count = ingester.ingest_repo("demo")

    assert count == ingester.get_stats()["total_points"] > 0

    result = query.RAGQueryEngine().query("Combien de commits ?", repo_filter="demo", top_k=3)

    assert result["answer"] == "42 commits."
    assert len(result["sources"]) == 3
    assert {source["repo"] for source in result["sources"]} == {"demo"}
    assert query.RAGQueryEngine().query("Question", repo_filter="autre")["sources"] == []


def test_source_code_is_indexed_when_path_is_given(rag, sample_repo):
    """Avec un chemin explicite, les fonctions du code sont indexées en plus du profil."""
    ingester = ingestion.RAGIngester()
    without_code = ingester.ingest_repo("demo")
    with_code = ingester.ingest_repo("demo", sample_repo)

    points, _ = ingester.qdrant_client.scroll(ingester.collection_name, limit=100)
    functions = " ".join(p.payload["text"] for p in points if p.payload["section"] == "functions")
    assert with_code > without_code
    assert "get_data" in functions


def test_clear_repo_removes_only_its_points(rag):
    """clear_repo vide le dépôt demandé."""
    ingester = ingestion.RAGIngester()
    ingester.ingest_repo("demo")
    ingester.clear_repo("demo")

    assert ingester.get_stats()["total_points"] == 0
