from datetime import timedelta
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient

from src.config import settings

ANN = {"username": "ann", "email": "ann@example.com", "password": "correct-horse"}


def test_register_returns_the_user_without_the_password(client: TestClient) -> None:
    response = client.post("/auth/register", json=ANN)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "username": "ann",
        "email": "ann@example.com",
    }


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"username": "other"}, "Email already exists."),
        ({"email": "other@example.com"}, "Username already exists."),
    ],
)
def test_duplicate_registration_is_a_conflict(
    client: TestClient, change: dict[str, str], message: str
) -> None:
    client.post("/auth/register", json=ANN)

    response = client.post("/auth/register", json=ANN | change)

    assert response.status_code == 409
    assert response.json() == {"detail": message}


@pytest.mark.parametrize(
    "change",
    [
        {"username": "ab"},
        {"username": "  a  "},
        {"username": "x" * 51},
        {"email": "not-an-email"},
        {"password": "short"},
        {"password": "x" * 73},
        # 37 characters, but 74 bytes. bcrypt can only hash 72.
        {"password": "я" * 37},
    ],
)
def test_invalid_registration_is_rejected(
    client: TestClient, change: dict[str, str]
) -> None:
    assert client.post("/auth/register", json=ANN | change).status_code == 422


def test_login_returns_a_token_that_identifies_the_user_and_expires(
    client: TestClient,
) -> None:
    user_id = client.post("/auth/register", json=ANN).json()["id"]

    response = client.post(
        "/auth/login", json={"email": ANN["email"], "password": ANN["password"]}
    )

    assert response.status_code == 200
    scheme, token = response.headers["Authorization"].split()
    claims: dict[str, Any] = jwt.decode(
        token, settings.jwt_secret.get_secret_value(), algorithms=["HS256"]
    )
    assert scheme == "Bearer"
    assert (claims["sub"], claims["username"]) == (str(user_id), "ann")
    assert claims["exp"] - claims["iat"] == timedelta(hours=1).total_seconds()


@pytest.mark.parametrize(
    "credentials",
    [
        {"email": ANN["email"], "password": "wrong-password"},
        {"email": "nobody@example.com", "password": ANN["password"]},
    ],
)
def test_wrong_credentials_get_the_same_answer(
    client: TestClient, credentials: dict[str, str]
) -> None:
    client.post("/auth/register", json=ANN)

    response = client.post("/auth/login", json=credentials)

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}
    assert "Authorization" not in response.headers
