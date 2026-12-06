from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from .supabase_auth import TokenError, verify_access_token


class SupabaseJWTAuthentication(BaseAuthentication):
    """Authenticate requests carrying 'Authorization: Bearer <Supabase access token>'.

    A valid token alone is not enough: its subject must be linked to a user in our
    database (done explicitly by an administrator, never by trusting the email claim).
    """

    def authenticate(self, request):
        parts = get_authorization_header(request).split()
        if not parts or parts[0].lower() != b"bearer":
            return None
        if len(parts) != 2:
            raise AuthenticationFailed("Invalid Authorization header.")
        try:
            token = parts[1].decode()
        except UnicodeDecodeError as exc:
            raise AuthenticationFailed("Invalid token.") from exc
        try:
            claims = verify_access_token(token)
        except TokenError as exc:
            raise AuthenticationFailed(str(exc)) from exc
        user = get_user_model().objects.filter(auth_subject=claims["sub"], is_active=True).first()
        if user is None:
            raise AuthenticationFailed("No account is linked to this login.")
        return (user, claims)

    def authenticate_header(self, request):
        return "Bearer"
