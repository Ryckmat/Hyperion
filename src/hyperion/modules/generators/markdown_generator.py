"""Générateur de documentation Markdown depuis profils Hyperion."""

from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

from hyperion.settings import OUTPUT_DIR, TEMPLATES_DIR


class MarkdownGenerator:
    """
    Génère de la documentation Markdown depuis des profils YAML Hyperion.

    Utilise les templates Jinja2 pour créer :
    - index.md : Vue d'ensemble du projet
    - registre.md : Documentation technique détaillée

    Example:
        >>> generator = MarkdownGenerator()
        >>> docs = generator.generate("data/repositories/requests/profile.yaml")
        >>> print(docs["index.md"][:100])
    """

    def __init__(self, templates_dir: str | None = None):
        """
        Initialise le générateur Markdown.

        Args:
            templates_dir: Dossier contenant les templates Jinja2
                          (défaut: config.TEMPLATES_DIR / "markdown")
        """
        if templates_dir:
            self.templates_dir = Path(templates_dir)
        else:
            self.templates_dir = TEMPLATES_DIR / "markdown"

        if not self.templates_dir.exists():
            raise FileNotFoundError(f"Dossier templates introuvable : {self.templates_dir}")

        # Configurer Jinja2
        self.env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def generate(
        self,
        profile_path: str,
        output_dir: str | None = None,
        formats: list[str] | None = None,
    ) -> dict[str, str]:
        """
        Génère la documentation Markdown depuis un profil YAML.

        Args:
            profile_path: Chemin vers le fichier profile.yaml
            output_dir: Dossier de sortie (défaut: OUTPUT_DIR/{service})
            formats: Liste des formats à générer (défaut: ["index", "registre"])

        Returns:
            Dictionnaire {filename: content}
        """
        # Charger le profil
        profile = self._load_profile(profile_path)
        service = profile["service"]

        # Formats par défaut
        if formats is None:
            formats = ["index", "registre"]

        # Générer chaque format
        docs = {}
        for fmt in formats:
            template_file = f"{fmt}.md.j2"

            try:
                template = self.env.get_template(template_file)
                content = template.render(**profile)
                docs[f"{fmt}.md"] = content
            except Exception as e:
                print(f"⚠️  Template {template_file} non trouvé ou erreur : {e}")
                continue

        # Sauvegarder si output_dir spécifié
        output_path = Path(output_dir) if output_dir else OUTPUT_DIR / service

        output_path.mkdir(parents=True, exist_ok=True)

        for filename, content in docs.items():
            file_path = output_path / filename
            file_path.write_text(content, encoding="utf-8")

        return docs

    def _load_profile(self, profile_path: str) -> dict:
        """Charge un profil YAML."""
        path = Path(profile_path)
        if not path.exists():
            raise FileNotFoundError(f"Profil introuvable : {profile_path}")

        with open(path, encoding="utf-8") as f:
            profile: dict = yaml.safe_load(f)
            return profile
