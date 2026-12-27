import time
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient

from src.config import settings
from tests.conftest import Account

SECRET = settings.jwt_secret.get_secret_value()


def listing(neighborhood_id: int, /, **changes: Any) -> dict[str, Any]:
    return {
        "description": "Two rooms near the park",
        "price": 120_000,
        "area": 65,
        "neighborhood_id": neighborhood_id,
        **changes,
    }


def token(secret: str = SECRET, algorithm: str = "HS256", **claims: Any) -> str:
    payload = {"sub": "1", "exp": int(time.time()) + 60, **claims}
    return jwt.encode(payload, secret, algorithm=algorithm)


def test_created_listing_belongs_to_the_logged_in_user(
    client: TestClient, bob: Account, alice: Account, neighborhood_id: int
) -> None:
    response = client.post(
        "/property/add", json=listing(neighborhood_id), headers=alice.headers
    )

    assert response.status_code == 201
    created = response.json()
    assert created == listing(neighborhood_id, id=created["id"], user_id=alice.id)
    assert created["user_id"] != bob.id
    assert client.get("/property/").json() == [created]
    assert client.get(f"/property/{created['id']}").json() == created


def test_user_cannot_create_a_listing_for_someone_else(
    client: TestClient, alice: Account, bob: Account, neighborhood_id: int
) -> None:
    response = client.post(
        "/property/add",
        json=listing(neighborhood_id, user_id=bob.id),
        headers=alice.headers,
    )

    assert response.json()["user_id"] == alice.id


@pytest.mark.parametrize(
    ("authorization", "message"),
    [
        pytest.param(None, "Not authenticated", id="missing"),
        pytest.param(token(), "Not authenticated", id="no Bearer prefix"),
        pytest.param("Bearer not.a.token", "Invalid token", id="unreadable"),
        pytest.param(f"Bearer {token(exp=1)}", "Token has expired", id="expired"),
        pytest.param(f"Bearer {token('x' * 32)}", "Invalid token", id="forged"),
        pytest.param(
            f"Bearer {token('', algorithm='none')}", "Invalid token", id="unsigned"
        ),
        pytest.param(
            f"Bearer {jwt.encode({'sub': '1'}, SECRET, algorithm='HS256')}",
            "Invalid token",
            id="never expires",
        ),
        pytest.param(f"Bearer {token(sub='999')}", "Invalid token", id="unknown user"),
    ],
)
def test_creating_a_listing_needs_a_valid_token(
    client: TestClient,
    alice: Account,
    neighborhood_id: int,
    authorization: str | None,
    message: str,
) -> None:
    assert alice.id == 1  # the user that the tokens above point to
    headers = {"Authorization": authorization} if authorization else {}

    response = client.post(
        "/property/add", json=listing(neighborhood_id), headers=headers
    )

    assert response.status_code == 401
    assert response.json() == {"detail": message}
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert client.get("/property/").json() == []


@pytest.mark.parametrize(
    "changes",
    [
        {"price": -5},
        {"price": 0},
        {"price": 1_000_000_001},
        {"area": 0},
        {"area": 1_000_001},
        {"description": "   "},
        {"description": "x" * 2001},
        {"neighborhood_id": 999},
        {"neighborhood_id": 2**31},
    ],
)
def test_invalid_listing_is_rejected(
    client: TestClient, alice: Account, neighborhood_id: int, changes: dict[str, Any]
) -> None:
    response = client.post(
        "/property/add",
        json=listing(neighborhood_id, **changes),
        headers=alice.headers,
    )

    assert response.status_code == 422
    assert client.get("/property/").json() == []


@pytest.mark.parametrize("path", ["/property/", "/neighborhoods/", "/cities/"])
def test_empty_lists_are_not_errors(client: TestClient, path: str) -> None:
    response = client.get(path)

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(("property_id", "status"), [(999, 404), (2**31, 422)])
def test_unknown_listing(client: TestClient, property_id: int, status: int) -> None:
    assert client.get(f"/property/{property_id}").status_code == status
