"""Verify Supabase Auth access tokens (JWTs) locally against the project's public keys.

No secret lives in our code: Supabase publishes the public signing keys at the JWKS URL.
Only asymmetric algorithms are accepted; "none" and shared-secret tokens are rejected.
"""

from functools import lru_cache

import jwt
from django.conf import settings


class TokenError(Exception):
    """The token cannot be trusted. The message is safe to show to the caller."""


@lru_cache(maxsize=1)
def _jwks_client(url):
    return jwt.PyJWKClient(url, cache_keys=True, lifespan=3600)


def _signing_key(token):
    return _jwks_client(settings.SUPABASE_JWKS_URL).get_signing_key_from_jwt(token).key


def verify_access_token(token):
    """Return the verified claims, or raise TokenError."""
    if not settings.SUPABASE_JWT_ISSUER:
        raise TokenError("Authentication is not configured.")
    try:
        algorithm = jwt.get_unverified_header(token).get("alg")
    except jwt.PyJWTError as exc:
        raise TokenError("Malformed token.") from exc
    if algorithm not in settings.SUPABASE_JWT_ALGORITHMS:
        raise TokenError("Unsupported token signing algorithm.")
    try:
        claims = jwt.decode(
            token,
            _signing_key(token),
            algorithms=[algorithm],
            audience=settings.SUPABASE_JWT_AUDIENCE,
            issuer=settings.SUPABASE_JWT_ISSUER,
            leeway=10,
            options={"require": ["exp", "sub", "iss", "aud"]},
        )
    except jwt.PyJWTError as exc:
        raise TokenError("Invalid or expired token.") from exc
    if claims.get("is_anonymous"):
        raise TokenError("Anonymous sign-ins are not allowed.")
    return claims
