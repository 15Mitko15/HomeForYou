from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.citiesModel import City
from src.models.neighborhoodsModel import Neighborhood
from src.models.propertiesModel import Property
from tests.conftest import Account, RunInDb


@pytest.fixture(autouse=True)
def listings(run_in_db: RunInDb[None], alice: Account) -> None:
    """City 1 has neighborhoods 1 and 2, city 2 has neighborhood 3."""

    async def add(session: AsyncSession) -> None:
        session.add_all([City(id=1, name="Sofia"), City(id=2, name="Varna")])
        await session.flush()
        session.add_all(
            Neighborhood(id=number, name=name, city_id=city_id)
            for number, name, city_id in [
                (1, "Lozenec", 1),
                (2, "Mladost", 1),
                (3, "Chayka", 2),
            ]
        )
        await session.flush()
        session.add_all(
            Property(
                id=number,
                description=f"Listing {number}",
                price=price,
                area=area,
                neighborhood_id=neighborhood_id,
                user_id=alice.id,
            )
            for number, price, area, neighborhood_id in [
                (1, 100, 40, 1),
                (2, 200, 60, 2),
                (3, 300, 80, 3),
                (4, 400, 100, 1),
            ]
        )
        await session.commit()

    run_in_db(add)


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({}, [4, 3, 2, 1]),
        ({"city_id": 1}, [4, 2, 1]),
        ({"neighborhood_id": 1}, [4, 1]),
        ({"city_id": 2, "neighborhood_id": 1}, []),
        ({"min_price": 200}, [4, 3, 2]),
        ({"max_price": 200}, [2, 1]),
        ({"min_area": 60, "max_area": 80}, [3, 2]),
        ({"city_id": 1, "max_price": 300, "min_area": 50}, [2]),
        ({"city_id": 999}, []),
    ],
)
def test_filters(
    client: TestClient, params: dict[str, int], expected: list[int]
) -> None:
    body = client.get("/property/", params=params).json()

    assert [item["id"] for item in body["items"]] == expected
    assert body["total"] == len(expected)


@pytest.mark.parametrize(("page", "expected"), [(1, [4, 3, 2]), (2, [1]), (3, [])])
def test_pages(client: TestClient, page: int, expected: list[int]) -> None:
    body: dict[str, Any] = client.get(
        "/property/", params={"page": page, "page_size": 3}
    ).json()

    assert [item["id"] for item in body.pop("items")] == expected
    assert body == {"total": 4, "total_is_exact": True, "page": page, "page_size": 3}


@pytest.mark.parametrize(("limit", "exact"), [(3, False), (4, True)])
def test_count_stops_at_the_limit(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, limit: int, exact: bool
) -> None:
    monkeypatch.setattr("src.services.propertyService.MAX_RESULTS", limit)
    monkeypatch.setattr("src.routes.propertyRouter.MAX_RESULTS", limit)

    body = client.get("/property/").json()

    assert (body["total"], body["total_is_exact"]) == (limit, exact)


@pytest.mark.parametrize(
    "params",
    [
        {"page": 0},
        {"page_size": 0},
        {"page_size": 101},
        {"page": 101, "page_size": 100},
        {"max_price": "cheap"},
        {"min_price": -1},
        {"city_id": 2**31},
        {"max_prize": 100},
    ],
)
def test_invalid_search_is_rejected(client: TestClient, params: dict[str, Any]) -> None:
    assert client.get("/property/", params=params).status_code == 422
