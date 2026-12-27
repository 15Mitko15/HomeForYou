"""Service for creating and verifying access tokens."""

from datetime import datetime, timezone

import jwt

from src.config import settings
from src.errors import UnauthorizedError

ALGORITHM = "HS256"


class JWTService:
    """Handles JWT creation and verification"""

    @staticmethod
    def sign(user_id: int, username: str) -> str:
        """Creates a token that identifies the user and expires."""
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user_id),
            "username": username,
            "iat": now,
            "exp": now + settings.jwt_lifetime,
        }
        return jwt.encode(
            payload, settings.jwt_secret.get_secret_value(), algorithm=ALGORITHM
        )

    @staticmethod
    def verify(token: str) -> int:
        """Returns the ID of the user the token belongs to."""
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret.get_secret_value(),
                algorithms=[ALGORITHM],
                options={"require": ["sub", "exp"]},
            )
            return int(payload["sub"])
        except jwt.ExpiredSignatureError as e:
            raise UnauthorizedError("Token has expired") from e
        except (jwt.InvalidTokenError, ValueError) as e:
            raise UnauthorizedError("Invalid token") from e
