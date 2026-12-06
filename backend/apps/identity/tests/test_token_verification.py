import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from apps.identity import supabase_auth
from apps.identity.supabase_auth import TokenError, verify_access_token

ISSUER = "https://test-project.supabase.co/auth/v1"


@pytest.fixture
def private_key(settings, monkeypatch):
    settings.SUPABASE_JWT_ISSUER = ISSUER
    key = ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setattr(supabase_auth, "_signing_key", lambda token: key.public_key())
    return key


def make_token(key, algorithm="ES256", **overrides):
    now = int(time.time())
    payload = {
        "sub": "user-123",
        "iss": ISSUER,
        "aud": "authenticated",
        "iat": now,
        "exp": now + 3600,
        "role": "authenticated",
    }
    payload.update(overrides)
    return jwt.encode(payload, key, algorithm=algorithm, headers={"kid": "test-key"})


def test_valid_token_is_accepted(private_key):
    claims = verify_access_token(make_token(private_key))
    assert claims["sub"] == "user-123"


def test_expired_token_is_rejected(private_key):
    with pytest.raises(TokenError):
        verify_access_token(make_token(private_key, exp=int(time.time()) - 300))


def test_wrong_audience_is_rejected(private_key):
    with pytest.raises(TokenError):
        verify_access_token(make_token(private_key, aud="something-else"))


def test_wrong_issuer_is_rejected(private_key):
    with pytest.raises(TokenError):
        verify_access_token(make_token(private_key, iss="https://evil.example.com/auth/v1"))


def test_token_signed_with_another_key_is_rejected(private_key):
    attacker_key = ec.generate_private_key(ec.SECP256R1())
    with pytest.raises(TokenError):
        verify_access_token(make_token(attacker_key))


def test_shared_secret_token_is_rejected(private_key):
    token = make_token("x" * 48, algorithm="HS256")
    with pytest.raises(TokenError):
        verify_access_token(token)


def test_unsigned_token_is_rejected(private_key):
    token = make_token(None, algorithm="none")
    with pytest.raises(TokenError):
        verify_access_token(token)


def test_anonymous_token_is_rejected(private_key):
    with pytest.raises(TokenError):
        verify_access_token(make_token(private_key, is_anonymous=True))


def test_garbage_is_rejected(private_key):
    with pytest.raises(TokenError):
        verify_access_token("not-a-token")


def test_unconfigured_auth_rejects_everything(settings):
    settings.SUPABASE_JWT_ISSUER = ""
    with pytest.raises(TokenError):
        verify_access_token("anything")
