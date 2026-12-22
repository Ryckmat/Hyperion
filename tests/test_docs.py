"""La documentation versionnée concorde avec le code.

Chaque commande, option, endpoint, variable ou fichier cité doit exister, et les pages de
référence (commandes, API, configuration) doivent être complètes.
"""

import json
import re
import shlex
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import click
import pytest
import yaml

from hyperion.cli.main import cli
from hyperion.settings import Settings

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CLI_PAGE = DOCS / "technique/cli.md"
API_PAGE = DOCS / "api/_index.md"
CONFIG_PAGE = DOCS / "technique/configuration.md"
FRONTMATTER = {"title", "toc", "description", "weight"}

# Dossiers du dépôt dont les chemins cités doivent exister, hors fichiers générés
CHECKED_FOLDERS = "src|scripts|docs|tests|eval|config|frontend|templates|modeles"
GENERATED = ("eval/reports",)


def _tracked(*patterns):
    """Fichiers suivis par Git : les brouillons locaux ne sont pas contrôlés."""
    command = ["git", "-C", str(ROOT), "ls-files", "-z", "--", *patterns]
    try:
        output = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [ROOT / name for name in output.split("\0") if name and (ROOT / name).exists()]


HUGO_PAGES = _tracked("docs/*.md")
PAGES = [*HUGO_PAGES, *_tracked("README.md", "CLAUDE.md")]


def _name(page):
    return str(page.relative_to(ROOT))


each_page = pytest.mark.parametrize("page", PAGES, ids=_name)
each_hugo_page = pytest.mark.parametrize("page", HUGO_PAGES, ids=_name)


@pytest.fixture(scope="module")
def sources():
    """Texte du code, des scripts et de la configuration."""
    files = _tracked("src/*.py", "scripts/*", "eval/*.py", "config/*", "docker-compose.yml")
    files += _tracked("tests/conftest.py")
    return "\n".join(f.read_text(encoding="utf-8") for f in files)


@pytest.fixture(scope="module")
def openapi():
    """Schéma OpenAPI de l'application."""
    from hyperion.api.main import app

    return app.openapi()


def _blocks(text):
    """Contenu des blocs de code, lignes coupées par une barre oblique recollées."""
    blocks = re.findall(r"^ *```\w*\n(.*?)^ *```", text, flags=re.S | re.M)
    return [re.sub(r"\\\n\s*", " ", block) for block in blocks]


def _inline(text):
    """Code cité dans le texte, hors blocs."""
    return re.findall(r"`([^`\n]+)`", re.sub(r"^ *```.*?^ *```", "", text, flags=re.S | re.M))


def _commands(text):
    """Commandes de la page, découpées en arguments."""
    lines = [line for block in _blocks(text) for line in block.splitlines()]
    for line in [*lines, *_inline(text)]:
        try:
            words = shlex.split(line, comments=True)
        except ValueError:
            continue
        if words:
            yield words


def _options(words):
    return {word.split("=")[0] for word in words if re.match(r"--?[a-z]", word)}


def _click_options(command):
    options = [p for p in command.params if isinstance(p, click.Option)]
    return {name for option in options for name in option.opts}


def _sections(text, level):
    """Associe chaque titre du niveau demandé à son contenu."""
    parts = re.split(rf"^{'#' * level} (.+)$", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


def _rows(text):
    """Cellules de chaque ligne de tableau."""
    lines = [line for line in text.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]


def _match_endpoint(path, openapi):
    """Modèle d'endpoint qui correspond à un chemin concret ou à lui-même."""
    if path in openapi["paths"]:
        return path
    for template in openapi["paths"]:
        if re.fullmatch(re.sub(r"\{\w+\}", "[^/{}]+", template), path):
            return template
    return None


def test_pages_are_found():
    """Sans page suivie par Git, les autres tests ne vérifieraient rien."""
    if not (ROOT / ".git").exists():
        pytest.skip("Dépôt Git absent")
    assert {CLI_PAGE, API_PAGE, CONFIG_PAGE} <= set(HUGO_PAGES)


# --- Forme ---


@each_hugo_page
def test_frontmatter(page):
    """Chaque page porte les quatre clés attendues par Hugo."""
    _, header, _ = page.read_text(encoding="utf-8").split("---\n", 2)
    assert set(yaml.safe_load(header)) == FRONTMATTER


def test_each_section_has_an_index():
    """Chaque dossier de la documentation a son `_index.md`."""
    assert [p for p in {page.parent for page in HUGO_PAGES} if not (p / "_index.md").exists()] == []


@each_page
def test_no_em_dash(page):
    """Le tiret cadratin est proscrit."""
    assert "\u2014" not in page.read_text(encoding="utf-8")


@each_hugo_page
def test_no_version_in_text(page):
    """Les versions sont dans docs/data.yaml, jamais dans le texte."""
    text = re.sub(r"\d+\.\d+\.\d+\.\d+", "", page.read_text(encoding="utf-8"))  # adresses IP
    versions = r"\bv?\d+\.\d+\.\d+|\bv\d+\.\d+|[a-z]\d+\.\d+|\b(?:python|neo4j|node) \d"
    assert re.findall(versions, text, flags=re.I) == []


@each_page
def test_internal_links(page):
    """Chaque lien interne mène à une page ou à un fichier."""
    broken = []
    for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
        path = target.split("#")[0]
        if not path or "://" in path:
            continue
        base = page.parent / path
        if page in HUGO_PAGES:
            found = Path(f"{base}.md").exists() or (base / "_index.md").exists()
        else:
            found = base.exists()
        if not found:
            broken.append(target)
    assert broken == []


# --- Commandes, options, fichiers et variables cités ---


@each_page
def test_hyperion_commands(page):
    """Les commandes `hyperion` citées existent, avec leurs options."""
    errors = []
    for words in _commands(page.read_text(encoding="utf-8")):
        if words[0] != "hyperion" or len(words) == 1:
            continue
        command = cli.commands.get(words[1])
        if command is None:
            errors.append(f"commande inconnue : {' '.join(words)}")
        elif unknown := _options(words[2:]) - _click_options(command):
            errors.append(f"option inconnue de {words[1]} : {unknown}")
    assert errors == []


@each_page
def test_script_commands(page):
    """Les scripts cités existent et connaissent les options utilisées."""
    errors = []
    for words in _commands(page.read_text(encoding="utf-8")):
        script = next(
            (w for w in words[:2] if re.search(r"^(\./)?(scripts|eval)/.+\.\w+$", w)), None
        )
        if script is None:
            continue
        if not (ROOT / script).is_file():
            errors.append(f"script inconnu : {script}")
            continue
        code = (ROOT / script).read_text(encoding="utf-8")
        missing = {o for o in _options(words) if not re.search(rf"{o}(?![\w-])", code)}
        if missing:
            errors.append(f"option inconnue de {script} : {missing}")
    assert errors == []


@each_page
def test_inline_options_and_names(page, sources):
    """Les options et noms en capitales cités dans le texte figurent dans le code."""
    names = {name.upper() for name in Settings.model_fields}
    unknown = set()
    for code in _inline(page.read_text(encoding="utf-8")):
        for word in re.findall(r"(?<![\w-])--[a-z][a-z-]+|\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b", code):
            if word not in names and not re.search(rf"{word}(?![\w-])", sources):
                unknown.add(word)
    assert unknown - {"--check"} == set()


@each_page
def test_cited_files_exist(page):
    """Les chemins du dépôt cités existent."""
    text = page.read_text(encoding="utf-8")
    code = "\n".join([*_blocks(text), *_inline(text)])
    paths = re.findall(rf"(?<![\w./-])(?:\./)?((?:{CHECKED_FOLDERS})/[\w./-]*)(?![\w<*])", code)
    missing = {p for p in paths if not p.startswith(GENERATED) and not (ROOT / p).exists()}
    assert missing == set()


# --- API ---


@each_page
def test_cited_endpoints(page, openapi):
    """Les endpoints cités existent, avec la bonne méthode."""
    text = page.read_text(encoding="utf-8")
    errors = []
    for code in [*_blocks(text), *_inline(text)]:
        for method, path in re.findall(
            r"(?:\b(GET|POST) |(?<![\w.}/]))(/(?:api|v1)/[\w/{}-]*)", code
        ):
            template = _match_endpoint(path.rstrip("/"), openapi)
            family = any(p.startswith(path) for p in openapi["paths"])  # `/api/v2/*`
            if template is None and not family:
                errors.append(f"endpoint inconnu : {path}")
            elif template and method and method.lower() not in openapi["paths"][template]:
                errors.append(f"méthode inconnue : {method} {path}")
    assert errors == []


@each_page
def test_curl_examples(page, openapi):
    """Les exemples curl visent un endpoint réel, avec des paramètres et un corps valides."""
    errors = []
    for words in _commands(page.read_text(encoding="utf-8")):
        url = next((w for w in words if re.search(r"localhost:8000/", w)), None)
        if words[0] != "curl" or url is None:
            continue
        parts = urlsplit(url if "://" in url else f"http://{url}")
        method = words[words.index("-X") + 1].lower() if "-X" in words else "get"
        operation = openapi["paths"].get(_match_endpoint(parts.path, openapi), {}).get(method)
        if operation is None:
            errors.append(f"appel inconnu : {method} {parts.path}")
            continue
        known = {p["name"] for p in operation.get("parameters", [])}
        if unknown := set(parse_qs(parts.query)) - known:
            errors.append(f"paramètre inconnu de {parts.path} : {unknown}")
        if "-d" in words:
            body = json.loads(words[words.index("-d") + 1])
            reference = operation["requestBody"]["content"]["application/json"]["schema"]["$ref"]
            schema = openapi["components"]["schemas"][reference.split("/")[-1]]
            if not set(schema.get("required", [])) <= set(body) <= set(schema["properties"]):
                errors.append(f"corps invalide pour {parts.path} : {sorted(body)}")
    assert errors == []


# --- Pages de référence complètes ---


def test_api_page_lists_every_endpoint(openapi):
    """La page API cite chaque endpoint avec sa méthode."""
    cited = set(_inline(API_PAGE.read_text(encoding="utf-8")))
    expected = {f"{m.upper()} {path}" for path, item in openapi["paths"].items() for m in item}
    assert expected - cited == set()


def test_cli_page_lists_every_command_and_option():
    """La page des commandes décrit chaque commande et toutes ses options."""
    commands = _sections(
        _sections(CLI_PAGE.read_text(encoding="utf-8"), 2)["Commande hyperion"], level=3
    )
    assert set(commands) == set(cli.commands)
    for name, command in cli.commands.items():
        cited = {o for row in _rows(commands[name]) for o in re.findall(r"`(--?[a-z-]+)`", row[0])}
        assert cited == _click_options(command), name


def test_configuration_page_lists_every_setting():
    """La page de configuration donne chaque variable et sa valeur par défaut."""
    rows = {
        r[0].strip("`"): r[1] for r in _rows(CONFIG_PAGE.read_text(encoding="utf-8")) if len(r) == 3
    }
    in_data = yaml.safe_load((DOCS / "data.yaml").read_text(encoding="utf-8"))["defauts"]
    documented, expected = {}, {}
    for field, info in Settings.model_fields.items():
        if not isinstance(info.default, str | int | float | list):
            continue
        name = field.upper()
        expected[name] = info.default
        cell = rows.get(name, "absente")
        if cell == "voir `docs/data.yaml`":
            documented[name] = in_data[name]
        elif cell == "vide":
            documented[name] = ""
        elif isinstance(info.default, str):
            documented[name] = cell.strip("`")
        else:
            documented[name] = yaml.safe_load(cell.strip("`"))
    assert documented == expected


# --- docs/data.yaml ---


@pytest.fixture(scope="module")
def data():
    """Contenu de docs/data.yaml."""
    return yaml.safe_load((DOCS / "data.yaml").read_text(encoding="utf-8"))


def test_data_project(data):
    """Version, nom et Python requis viennent du paquet."""
    from hyperion.__version__ import __version__

    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert data["projet"]["version"] == __version__
    assert f'name = "{data["projet"]["nom"]}"' in pyproject
    assert f'requires-python = "{data["projet"]["python_requis"]}"' in pyproject


def test_data_docker(data):
    """Images et ports viennent de docker-compose.yml et du Dockerfile."""
    services = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))["services"]
    images = {name: service["image"] for name, service in services.items() if "image" in service}
    images["api"] = re.search(r"^FROM (\S+)", (ROOT / "Dockerfile").read_text(), re.M).group(1)
    ports = {n: [int(p.split(":")[0]) for p in s["ports"]] for n, s in services.items()}

    assert data["images"] == images
    assert data["ports"] == ports


def test_data_models_and_thresholds(data):
    """Valeurs par défaut, modèles proposés et seuils viennent du code et de la suite."""
    for name, value in data["defauts"].items():
        assert Settings.model_fields[name.lower()].default == value

    script = (ROOT / "scripts/deploy/hyperion_master.sh").read_text(encoding="utf-8")
    choices = re.findall(r'MODEL="(\S+)"\s+TOKENS="(\d+)"\s+TEMP="([\d.]+)"', script)
    models = [(m["nom"], m["max_tokens"], m["temperature"]) for m in data["modeles_llm"]]
    assert models == [(name, int(tokens), float(temp)) for name, tokens, temp in choices]

    suite = yaml.safe_load((ROOT / "eval/suites/core.yaml").read_text(encoding="utf-8"))
    assert data["seuils_evaluation"] == {
        m["name"]: {"alerte": m["threshold"], "critique": m["critical_threshold"]}
        for m in suite["metrics"]
    }
