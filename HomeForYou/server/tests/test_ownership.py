"""Who may change what."""

import pytest
from fastapi.testclient import TestClient

from tests.conftest import Account, listing


@pytest.fixture
def bobs_listing(client: TestClient, bob: Account, neighborhood_id: int) -> int:
    response = client.post(
        "/property/add", json=listing(neighborhood_id), headers=bob.headers
    )
    return int(response.json()["id"])


def test_owner_can_edit_a_listing(
    client: TestClient, bob: Account, bobs_listing: int, neighborhood_id: int
) -> None:
    changed = listing(neighborhood_id, price=99_000, description="Price dropped")

    response = client.put(
        f"/property/{bobs_listing}", json=changed, headers=bob.headers
    )

    expected = {**changed, "id": bobs_listing, "user_id": bob.id}
    assert response.status_code == 200
    assert response.json() == expected
    assert client.get(f"/property/{bobs_listing}").json() == expected


def test_owner_can_delete_a_listing_that_others_favorited(
    client: TestClient, alice: Account, bob: Account, bobs_listing: int
) -> None:
    client.put(f"/users/me/favorites/{bobs_listing}", headers=alice.headers)

    response = client.delete(f"/property/{bobs_listing}", headers=bob.headers)

    assert response.status_code == 204
    assert client.get(f"/property/{bobs_listing}").status_code == 404
    assert client.get("/users/me/favorites/", headers=alice.headers).json() == []


@pytest.mark.parametrize("method", ["PUT", "DELETE"])
def test_user_cannot_change_someone_elses_listing(
    client: TestClient,
    alice: Account,
    bobs_listing: int,
    neighborhood_id: int,
    method: str,
) -> None:
    before = client.get(f"/property/{bobs_listing}").json()

    response = client.request(
        method,
        f"/property/{bobs_listing}",
        # The user_id is an attempt to take the listing over.
        json=listing(neighborhood_id, price=1, user_id=alice.id),
        headers=alice.headers,
    )

    assert response.status_code == 403
    assert client.get(f"/property/{bobs_listing}").json() == before


@pytest.mark.parametrize("method", ["PUT", "DELETE"])
def test_changing_an_unknown_listing(
    client: TestClient, alice: Account, neighborhood_id: int, method: str
) -> None:
    response = client.request(
        method, "/property/999", json=listing(neighborhood_id), headers=alice.headers
    )

    assert response.status_code == 404


@pytest.mark.parametrize("changes", [{"price": 0}, {"neighborhood_id": 999}])
def test_invalid_edit_is_rejected(
    client: TestClient,
    bob: Account,
    bobs_listing: int,
    neighborhood_id: int,
    changes: dict[str, int],
) -> None:
    before = client.get(f"/property/{bobs_listing}").json()

    response = client.put(
        f"/property/{bobs_listing}",
        json=listing(neighborhood_id, **changes),
        headers=bob.headers,
    )

    assert response.status_code == 422
    assert client.get(f"/property/{bobs_listing}").json() == before


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/property/add"),
        ("PUT", "/property/1"),
        ("DELETE", "/property/1"),
        ("GET", "/users/me/favorites/"),
        ("PUT", "/users/me/favorites/1"),
        ("DELETE", "/users/me/favorites/1"),
    ],
)
def test_private_routes_need_a_login(
    client: TestClient, neighborhood_id: int, method: str, path: str
) -> None:
    response = client.request(method, path, json=listing(neighborhood_id))

    assert response.status_code == 401


def test_favorites_are_private_and_can_be_repeated(
    client: TestClient, alice: Account, bob: Account, bobs_listing: int
) -> None:
    path = f"/users/me/favorites/{bobs_listing}"

    def favorites(account: Account) -> list[int]:
        response = client.get("/users/me/favorites/", headers=account.headers)
        return [item["id"] for item in response.json()]

    for _ in range(2):
        assert client.put(path, headers=alice.headers).status_code == 204
    assert favorites(alice) == [bobs_listing]
    assert favorites(bob) == []

    client.delete(path, headers=bob.headers)
    assert favorites(alice) == [bobs_listing]

    for _ in range(2):
        assert client.delete(path, headers=alice.headers).status_code == 204
    assert favorites(alice) == []


def test_unknown_listing_cannot_be_a_favorite(
    client: TestClient, alice: Account
) -> None:
    response = client.put("/users/me/favorites/999", headers=alice.headers)

    assert response.status_code == 404
