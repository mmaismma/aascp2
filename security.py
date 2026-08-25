import os
from datetime import datetime, timezone

import jwt


class AuthenticationError(ValueError):
    pass


JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-secret-change-me-32-bytes-min")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_AUDIENCE = os.getenv("JWT_AUDIENCE")
JWT_ISSUER = os.getenv("JWT_ISSUER")


def extract_bearer_token(auth_header: str | None) -> str:
    if not auth_header:
        raise AuthenticationError("Missing Authorization header.")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise AuthenticationError("Authorization header must use bearer token format.")
    return parts[1]


def verify_jwt(token: str) -> dict:
    options = {"require": ["exp", "iat", "sub"]}
    kwargs = {"algorithms": [JWT_ALGORITHM], "options": options}
    if JWT_AUDIENCE:
        kwargs["audience"] = JWT_AUDIENCE
    if JWT_ISSUER:
        kwargs["issuer"] = JWT_ISSUER

    try:
        claims = jwt.decode(token, JWT_SECRET, **kwargs)
    except jwt.InvalidTokenError as error:
        raise AuthenticationError("Invalid or expired JWT.") from error

    exp = claims.get("exp")
    if isinstance(exp, (int, float)):
        if datetime.fromtimestamp(exp, tz=timezone.utc) <= datetime.now(timezone.utc):
            raise AuthenticationError("Invalid or expired JWT.")
    return claims
