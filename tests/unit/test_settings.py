"""La configuration vient d'un seul endroit : `hyperion.settings`."""

import importlib

import pytest
from pydantic import ValidationError

from hyperion import settings as settings_module
from hyperion.modules.integrations import neo4j_code_ingester
from hyperion.modules.rag import config
from hyperion.settings import Settings

pytestmark = pytest.mark.unit


def test_env_file_is_read(tmp_path):
    """Les variables RAG et Neo4j du fichier .env sont prises en compte."""
    env_file = tmp_path / ".env"
    env_file.write_text("OLLAMA_MODEL=modele-du-env\nLLM_TOP_K=7\nVARIABLE_INCONNUE=1\n")

    loaded = Settings(_env_file=env_file)

    assert loaded.ollama_model == "modele-du-env"
    assert loaded.llm_top_k == 7


def test_rag_config_follows_settings(monkeypatch):
    """Le RAG utilise les valeurs de settings, pas ses propres défauts."""
    monkeypatch.setattr(settings_module.settings, "ollama_model", "autre-modele")
    monkeypatch.setattr(settings_module.settings, "embedding_device", "cpu")
    try:
        reloaded = importlib.reload(config)
        assert reloaded.OLLAMA_MODEL == "autre-modele"
        assert reloaded.EMBEDDING_DEVICE == "cpu"
    finally:
        monkeypatch.undo()
        importlib.reload(config)


def test_code_ingester_uses_configured_neo4j(monkeypatch):
    """L'API v2 se connecte au Neo4j configuré, comme le reste du projet."""
    calls = []

    class FakeDriver:
        def verify_connectivity(self):
            pass

        def close(self):
            pass

    def fake_driver(uri, auth):
        calls.append((uri, auth))
        return FakeDriver()

    monkeypatch.setattr(neo4j_code_ingester.GraphDatabase, "driver", fake_driver)
    monkeypatch.setattr(neo4j_code_ingester, "NEO4J_URI", "bolt://neo4j:7687")
    monkeypatch.setattr(neo4j_code_ingester, "NEO4J_PASSWORD", "test")

    neo4j_code_ingester.Neo4jCodeIngester().close()

    assert calls == [("bolt://neo4j:7687", (neo4j_code_ingester.NEO4J_USER, "test"))]


@pytest.mark.parametrize("field, value", [("validation_mode", "autre"), ("log_level", "BAVARD")])
def test_invalid_values_are_rejected(field, value):
    """Une valeur hors liste est refusée au chargement."""
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **{field: value})
