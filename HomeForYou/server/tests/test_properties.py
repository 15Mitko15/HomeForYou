import time
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood
from tests.conftest import Account, RunInDb, listing

SECRET = settings.jwt_secret.get_secret_value()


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
    assert client.get("/property/").json()["items"] == [created]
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
    assert client.get("/property/").json()["total"] == 0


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
    assert client.get("/property/").json()["total"] == 0


@pytest.mark.parametrize("path", ["/neighborhoods/", "/cities/"])
def test_empty_lists_are_not_errors(client: TestClient, path: str) -> None:
    response = client.get(path)

    assert response.status_code == 200
    assert response.json() == []


def test_cities_and_neighborhoods(client: TestClient, run_in_db: RunInDb[None]) -> None:
    async def add(session: AsyncSession) -> None:
        varna = City(name="Varna", neighborhoods=[Neighborhood(name="Levski")])
        session.add(varna)
        await session.flush()
        sofia = City(
            name="Sofia",
            neighborhoods=[Neighborhood(name="Vitosha"), Neighborhood(name="Lozenec")],
        )
        session.add(sofia)
        await session.commit()

    run_in_db(add)

    def names(path: str) -> list[str]:
        return [item["name"] for item in client.get(path).json()]

    assert names("/cities/") == ["Sofia", "Varna"]
    assert names("/neighborhoods/") == ["Levski", "Lozenec", "Vitosha"]
    assert names("/cities/Sofia/neighborhoods") == ["Lozenec", "Vitosha"]
    assert client.get("/cities/Nowhere/neighborhoods").status_code == 404

    levski = client.get("/neighborhoods/").json()[0]
    city = client.get(f"/neighborhoods/{levski['id']}/city").json()
    assert city == {"id": levski["city_id"], "name": "Varna"}
    assert client.get("/neighborhoods/999/city").status_code == 404


@pytest.mark.parametrize(("property_id", "status"), [(999, 404), (2**31, 422)])
def test_unknown_listing(client: TestClient, property_id: int, status: int) -> None:
    assert client.get(f"/property/{property_id}").status_code == status
