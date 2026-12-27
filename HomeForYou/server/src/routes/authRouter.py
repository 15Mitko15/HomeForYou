from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import get_db
from src.errors import UnauthorizedError
from src.schemas.userSchema import UserCreate, UserLogin, UserRead
from src.services.jwtService import JWTService
from src.services.userService import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    user_service = UserService(db)
    return await user_service.register(user.username, user.email, user.password)


@router.post("/login")
async def login(user: UserLogin, db: AsyncSession = Depends(get_db)) -> JSONResponse:
    """Logs in a user and returns an access token."""
    user_service = UserService(db)

    db_user = await user_service.login(user.email, user.password)
    if not db_user:
        raise UnauthorizedError("Invalid email or password")

    access_token = JWTService.sign(db_user.id, db_user.username)

    return JSONResponse(
        content={"message": "Login successful"},
        headers={"Authorization": f"Bearer {access_token}"},
    )
