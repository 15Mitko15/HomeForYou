from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

BCRYPT_MAX_BYTES = 72


def fits_bcrypt(password: str) -> str:
    """bcrypt cannot hash more than 72 bytes, and some characters take several."""
    if len(password.encode()) > BCRYPT_MAX_BYTES:
        raise ValueError(f"Password must be at most {BCRYPT_MAX_BYTES} bytes")
    return password


class UserCreate(BaseModel):
    username: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50)
    ]
    email: Annotated[EmailStr, Field(max_length=100)]
    password: Annotated[str, Field(min_length=8), AfterValidator(fits_bcrypt)]


class UserLogin(BaseModel):
    # No minimum length: accounts from before the password rules must still work.
    email: EmailStr
    password: Annotated[str, AfterValidator(fits_bcrypt)]


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
