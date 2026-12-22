"""Propriétés de la validation des identifiants."""

import string

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from hyperion.modules.security.auth_manager import AuthManager

pytestmark = pytest.mark.unit

USERNAME_CHARS = string.ascii_letters + string.digits + "_-"

# Les validateurs testés ici n'utilisent pas l'état du gestionnaire
manager = object.__new__(AuthManager)


@given(st.text(alphabet=USERNAME_CHARS, min_size=3, max_size=20))
def test_valid_username_is_accepted(username):
    """Trois caractères autorisés ou plus suffisent."""
    assert manager._validate_username(username)


@given(st.text(alphabet=USERNAME_CHARS + "\n\r\t @.é", max_size=12))
@example("bob\n")
def test_accepted_username_only_has_allowed_chars(username):
    """Un nom accepté ne contient que des caractères autorisés."""
    if manager._validate_username(username):
        assert len(username) >= 3
        assert set(username) <= set(USERNAME_CHARS)


@given(
    st.from_regex(r"[a-z0-9._%+-]{1,8}@[a-z0-9-]{1,8}\.[a-z]{2,4}", fullmatch=True),
    st.sampled_from(["", "\n", " ", "\t", "\r\n"]),
)
@example("bob@example.com", "\n")
def test_email_with_trailing_whitespace_is_rejected(email, trailing):
    """Une adresse correcte est acceptée, sauf si un blanc la suit."""
    assert manager._validate_email(email + trailing) == (trailing == "")
