"""
Configuration d'Hyperion, validée par pydantic-settings.

Seul point d'entrée de la configuration : chaque champ se règle par la variable
d'environnement du même nom en majuscules, ou dans le fichier `.env`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration principale d'Hyperion avec validation typée."""

    # ============================================================================
    # Chemins projet
    # ============================================================================

    @property
    def project_root(self) -> Path:
        """Racine du projet (3 niveaux au-dessus de ce fichier)."""
        return Path(__file__).parent.parent.parent

    @property
    def config_dir(self) -> Path:
        """Dossier de configuration."""
        return self.project_root / "config"

    @property
    def templates_dir(self) -> Path:
        """Dossier des templates."""
        return self.project_root / "templates"

    @property
    def data_dir(self) -> Path:
        """Dossier des données."""
        return self.project_root / "data"

    @property
    def output_dir(self) -> Path:
        """Dossier de sortie des docs."""
        return self.project_root / "docs" / "generated"

    # ============================================================================
    # Neo4j Configuration
    # ============================================================================

    neo4j_uri: str = Field(default="bolt://localhost:7687", description="URI de connexion Neo4j")
    neo4j_user: str = Field(default="neo4j", description="Utilisateur Neo4j")
    neo4j_password: str = Field(default="", description="Mot de passe Neo4j")
    neo4j_database: str = Field(default="neo4j", description="Base de données Neo4j")

    # ============================================================================
    # Qdrant et embeddings
    # ============================================================================

    qdrant_host: str = Field(default="localhost", description="Hôte Qdrant")
    qdrant_port: int = Field(default=6333, description="Port Qdrant")
    qdrant_collection: str = Field(default="hyperion_repos", description="Collection Qdrant")

    embedding_model: str = Field(
        default="BAAI/bge-large-en-v1.5", description="Modèle d'embeddings"
    )
    embedding_device: str = Field(
        default="auto", description="Device des embeddings (auto, cuda, cpu, mps)"
    )
    embedding_dim: int = Field(default=1024, description="Dimension des embeddings")

    # ============================================================================
    # LLM (Ollama)
    # ============================================================================

    ollama_base_url: str = Field(
        default="http://localhost:11434", description="URL de base d'Ollama"
    )
    ollama_model: str = Field(default="llama3.2:1b", description="Modèle Ollama")
    llm_temperature: float = Field(default=0.0, description="Température du LLM", ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=128, description="Nombre maximum de tokens", ge=1, le=8192)
    llm_top_k: int = Field(default=1, description="Nombre de chunks transmis au LLM", ge=1)

    # ============================================================================
    # Validation des réponses RAG
    # ============================================================================

    enable_response_validation: bool = Field(default=True, description="Valider les réponses RAG")
    validation_mode: Literal["flag", "reject"] = Field(
        default="flag", description="Signaler ou remplacer une réponse douteuse"
    )
    confidence_threshold: float = Field(
        default=0.7, description="Confiance minimale d'une réponse acceptée", ge=0.0, le=1.0
    )
    auto_reject_threshold: float = Field(
        default=0.3, description="Confiance sous laquelle une réponse est rejetée", ge=0.0, le=1.0
    )
    hallucination_detection_strict: bool = Field(
        default=False, description="Rejeter dès qu'une hallucination est suspectée"
    )
    enable_quality_logging: bool = Field(default=True, description="Journaliser chaque validation")

    # ============================================================================
    # Monitoring Configuration
    # ============================================================================

    log_level: str = Field(default="INFO", description="Niveau de logging")
    enable_metrics: bool = Field(default=True, description="Activer les métriques Prometheus")
    hyperion_env: str = Field(default="development", description="Environnement noté dans les logs")
    hyperion_dev: bool = Field(default=False, description="Logs lisibles au lieu du JSON")

    # ============================================================================
    # API Configuration
    # ============================================================================

    api_host: str = Field(default="localhost", description="Hôte de l'API")
    api_port: int = Field(default=8000, description="Port de l'API")
    api_cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="Origines CORS autorisées",
    )

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v):
        """Valide le niveau de logging."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"log_level doit être l'un de: {valid_levels}")
        return v.upper()

    @field_validator("embedding_device")
    @classmethod
    def validate_device(cls, v):
        """Valide le device pour les embeddings."""
        valid_devices = ["auto", "cuda", "cpu", "mps"]
        if v.lower() not in valid_devices:
            raise ValueError(f"embedding_device doit être l'un de: {valid_devices}")
        return v.lower()

    def load_filters(self) -> dict:
        """Charge les filtres depuis config/filters.yaml."""
        filters_path = self.config_dir / "filters.yaml"
        if filters_path.exists():
            filters: dict = yaml.safe_load(filters_path.read_text())
            return filters

        # Filtres par défaut
        return {
            "ignore_extensions": [
                ".pem",
                ".crt",
                ".cer",
                ".der",
                ".ai",
                ".psd",
                ".png",
                ".jpg",
                ".jpeg",
                ".gif",
                ".svg",
                ".ico",
                ".pdf",
                ".lock",
                ".min.js",
                ".map",
                ".ttf",
                ".otf",
                ".woff",
                ".woff2",
                ".gz",
                ".zip",
                ".7z",
                ".tar",
                ".bz2",
                ".exe",
                ".dll",
                ".so",
                ".dylib",
            ],
            "ignore_prefixes": [
                "requests/packages/",
                "ext/",
                "docs/_build/",
                "docs/_static/",
                "docs/_themes/",
                ".git/",
                ".github/",
                ".gitlab/",
                "node_modules/",
                "vendor/",
                "site-packages/",
                "dist-packages/",
            ],
            "ignore_files": [
                "HISTORY.rst",
                "HISTORY.md",
                "CHANGELOG",
                "CHANGELOG.md",
                "README",
                "README.md",
            ],
        }

    def ensure_directories(self) -> None:
        """Crée les dossiers nécessaires s'ils n'existent pas."""
        for directory in [self.data_dir, self.output_dir, self.config_dir]:
            directory.mkdir(parents=True, exist_ok=True)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Tolère les variables inconnues du .env
    )


# ============================================================================
# Instance globale des paramètres
# ============================================================================

settings = Settings()

# Créer les dossiers au chargement
settings.ensure_directories()

# Charger les filtres
FILTERS = settings.load_filters()


# ============================================================================
# Raccourcis importés par les modules
# ============================================================================

PROJECT_ROOT = settings.project_root
CONFIG_DIR = settings.config_dir
TEMPLATES_DIR = settings.templates_dir
DATA_DIR = settings.data_dir
OUTPUT_DIR = settings.output_dir

NEO4J_URI = settings.neo4j_uri
NEO4J_USER = settings.neo4j_user
NEO4J_PASSWORD = settings.neo4j_password
NEO4J_DATABASE = settings.neo4j_database
