"""Logs de l'API : format, identifiants de requête, niveau et fichier du jour."""

import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from hyperion.modules.monitoring import json_logger
from hyperion.modules.monitoring.middleware import RequestLoggingMiddleware

pytestmark = pytest.mark.unit


@pytest.fixture
def configure(tmp_path, monkeypatch):
    """Configure les logs dans un dossier temporaire et renvoie de quoi les relire."""
    monkeypatch.setattr(json_logger, "LOG_DIR", tmp_path / "logs")

    def _configure(**values):
        for name, value in {"log_level": "INFO", "hyperion_dev": False, **values}.items():
            monkeypatch.setattr(json_logger.settings, name, value)
        json_logger.configure_logging()
        return lambda: next((tmp_path / "logs").glob("hyperion_*.log")).read_text(encoding="utf-8")

    yield _configure

    logger = logging.getLogger("hyperion")
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()
    logger.setLevel(logging.NOTSET)


def test_request_logs_are_json_with_request_id(configure):
    """Les logs d'une requête portent son identifiant, y compris ceux du module logging."""
    read = configure()
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/")
    def endpoint():
        logging.getLogger("hyperion.modules.rag").warning("depuis %s", "un module")
        return {}

    response = TestClient(app).get("/", headers={"X-Request-ID": "abc"})
    entries = {entry["event"]: entry for entry in map(json.loads, read().splitlines())}

    assert response.headers["X-Request-ID"] == "abc"
    assert set(entries) == {"Request started", "depuis un module", "Request completed"}
    assert {entry["request_id"] for entry in entries.values()} == {"abc"}
    assert entries["Request completed"]["status_code"] == 200
    assert entries["depuis un module"]["logger"] == "hyperion.modules.rag"


def test_exception_is_logged(configure):
    """La trace d'une erreur figure dans le log."""
    read = configure()
    try:
        raise ValueError("cause")
    except ValueError:
        json_logger.get_logger("hyperion.api").error("échec", exc_info=True)

    assert "ValueError: cause" in json.loads(read())["exception"]


def test_log_level_is_respected(configure):
    """LOG_LEVEL filtre les messages moins graves."""
    read = configure(log_level="WARNING")
    logger = json_logger.get_logger("hyperion.api")
    logger.info("ignoré")
    logger.warning("gardé")

    assert [json.loads(line)["event"] for line in read().splitlines()] == ["gardé"]


def test_development_mode_is_readable(configure):
    """HYPERION_DEV remplace le JSON par du texte."""
    read = configure(hyperion_dev=True)
    json_logger.get_logger("hyperion.api").info("bonjour", repo="demo")

    assert "bonjour" in read()
    assert "repo=demo" in read()


def test_unwritable_folder_does_not_stop_the_api(configure, tmp_path, capsys):
    """Sans fichier possible, les logs restent sur la console."""
    (tmp_path / "logs").write_text("un fichier à la place du dossier")
    configure()

    assert "Logs limités à la console" in capsys.readouterr().err
