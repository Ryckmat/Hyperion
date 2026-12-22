"""Profils Hypothesis pour les tests de propriétés.

Sans option, Hypothesis utilise son profil par défaut (ou son profil "ci" en CI).

    python3 -m pytest tests/properties --hypothesis-profile=approfondi
    python3 -m pytest tests/properties/test_scores_properties.py --hypothesis-profile=crosshair
"""

from importlib.util import find_spec

from hypothesis import HealthCheck, settings

# Recherche longue, à lancer à la main après une modification sensible
settings.register_profile("approfondi", max_examples=5000, deadline=None)

# Exécution symbolique (CrossHair + Z3). Hypothesis refuse un backend absent :
# le profil n'existe que si l'extra "verification" est installé, donc pas en CI
if find_spec("hypothesis_crosshair_provider"):
    settings.register_profile(
        "crosshair",
        backend="crosshair",
        max_examples=50,
        deadline=None,
        suppress_health_check=list(HealthCheck),
    )
