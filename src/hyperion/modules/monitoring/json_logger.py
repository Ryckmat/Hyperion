"""Logs de l'API : JSON sur la console et dans `logs/`, ou texte lisible en développement."""

import logging
import os
from datetime import datetime
from pathlib import Path

import structlog
from structlog.stdlib import BoundLogger, ProcessorFormatter
from structlog.typing import EventDict, Processor

from hyperion.__version__ import __version__
from hyperion.settings import settings

LOG_DIR = Path("logs")


def add_service_metadata(_logger: object, _method: str, event_dict: EventDict) -> EventDict:
    """Ajoute à chaque log le service, sa version et le processus qui l'a écrit."""
    event_dict.update(
        service="hyperion",
        version=__version__,
        environment=settings.hyperion_env,
        hostname=os.getenv("HOSTNAME", "unknown"),
        pid=os.getpid(),
    )
    return event_dict


def configure_logging() -> None:
    """Dirige les logs de tous les modules `hyperion` vers la console et un fichier du jour."""
    # Commun aux logs de structlog et à ceux du module logging standard
    shared: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]
    renderers: list[Processor]
    if settings.log_level == "DEBUG" or settings.hyperion_dev:
        renderers = [structlog.dev.ConsoleRenderer(colors=False)]
    else:
        renderers = [
            add_service_metadata,
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ]

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            *shared,
            ProcessorFormatter.wrap_for_formatter,
        ],
        wrapper_class=BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logger = logging.getLogger("hyperion")
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    formatter = ProcessorFormatter(
        foreign_pre_chain=shared,
        processors=[ProcessorFormatter.remove_processors_meta, *renderers],
    )
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    file_error = None
    try:
        LOG_DIR.mkdir(exist_ok=True)
        path = LOG_DIR / f"hyperion_{datetime.now():%Y%m%d}.log"
        handlers.append(logging.FileHandler(path, encoding="utf-8"))
    except OSError as error:
        file_error = error

    logger.setLevel(settings.log_level)
    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    if file_error:
        logger.warning("Logs limités à la console, fichier impossible à ouvrir : %s", file_error)


def get_logger(name: str = "hyperion") -> BoundLogger:
    """Renvoie un logger qui accepte des champs nommés : `logger.info("message", champ=1)`."""
    logger: BoundLogger = structlog.stdlib.get_logger(name)
    return logger


configure_logging()
