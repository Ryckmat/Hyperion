# ============================================================================
# Image de l'API Hyperion
# ============================================================================

FROM python:3.11-slim

# Métadonnées
LABEL maintainer="Matthieu Ryckman <contact@ryckmat.dev>"
LABEL description="Hyperion Git Repository Profiler & Knowledge Graph Platform with RAG"

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    HYPERION_HOME=/app

# Dépendances système
RUN apt-get update && apt-get install -y \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Répertoire de travail
WORKDIR /app

# Copier les fichiers de configuration Python
COPY pyproject.toml requirements.txt README.md ./

# Installation des dépendances Python
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY src/ ./src/
COPY config/ ./config/
COPY templates/ ./templates/
COPY scripts/ ./scripts/

# Installation du package Hyperion
RUN pip install -e .

# Créer les répertoires de données
RUN mkdir -p /app/data/repositories /app/logs

# Dépôts montés depuis l'hôte : leur propriétaire peut différer de l'utilisateur du conteneur
RUN git config --system --add safe.directory '*'

# Créer utilisateur non-root, avec l'UID habituel de l'hôte pour écrire dans data/ et logs/
RUN groupadd -g 1000 hyperion && useradd -u 1000 -g hyperion -d /app hyperion && \
    chown -R hyperion:hyperion /app

USER hyperion

# Sanity check
RUN hyperion --help

# Port exposé
EXPOSE 8000

# Point d'entrée par défaut
CMD ["python", "scripts/dev/run_api.py"]
