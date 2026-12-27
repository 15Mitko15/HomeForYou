"""Shared FastAPI dependencies"""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.errors import UnauthorizedError
from src.models.usersModel import User
from src.services.jwtService import JWTService
from src.services.userService import UserService

# auto_error is off so that a missing token gets the same 401 as an invalid one.
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Returns the user the bearer token belongs to, or responds with 401."""
    if credentials is None:
        raise UnauthorizedError("Not authenticated")

    user = await UserService(db).find_by_id(JWTService.verify(credentials.credentials))
    if user is None:
        raise UnauthorizedError("Invalid token")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
