# HomeForYou

[![CI](https://github.com/15Mitko15/HomeForYou/actions/workflows/ci.yml/badge.svg)](https://github.com/15Mitko15/HomeForYou/actions/workflows/ci.yml)

A property listing app. Users register, post properties in a city and neighbourhood, and browse what others have listed. The backend is a typed FastAPI service on PostgreSQL. The frontend is React with TypeScript.

| Listings | Post a property |
|---|---|
| ![Home page with listings](screenshots/home.png) | ![Form for posting a property](screenshots/create-listing.png) |

## Quick start

You need Docker. This starts the database, API and frontend, and adds seed data:

```bash
docker compose up --build
```

Open <http://localhost:5173> and log in as `demo@example.com` with the password `demo-password`, or register your own account. `docker compose down -v` stops everything and deletes the data.

The credentials in `docker-compose.yml` are public, so every port is bound to `127.0.0.1`. Don't use that file for a real deployment.

## Stack

| Part | Tech |
|---|---|
| API | Python, FastAPI, Pydantic |
| Data | PostgreSQL, async SQLAlchemy (asyncpg), Alembic migrations |
| Auth | JWT (HS256, 1 hour expiry), bcrypt password hashing |
| Frontend | React 19, TypeScript, Vite, MUI, React Hook Form |
| Tests | pytest and Testcontainers, against a real PostgreSQL |
| Code quality | mypy, pylint, black, isort, ESLint, GitHub Actions |

## Features

- Registration and login with hashed passwords and signed JWTs
- Create a property listing with description, price, area and neighbourhood, then edit or delete it. Only the owner can.
- Search by city, neighbourhood, price and area, with pages. The search is in the URL, so it can be shared.
- Save favourites, which only you can see
- Look up cities, the neighbourhoods in each city and the city of a neighbourhood
- Request validation on both sides, with Pydantic on the API and React Hook Form on the client

## Data model

```
cities 1 ── * neighborhoods 1 ── * properties * ── 1 users
                                       │                │
                                       └── * favorites * ┘
```

City names, usernames and emails are unique, and a user can favourite a property only once. Deleting a property deletes its favourites. Every property belongs to one neighbourhood and one owner, enforced with foreign keys. Schema changes go through Alembic migrations in `server/migrations`.

## Project structure

```
HomeForYou/
├── server/
│   ├── main.py            FastAPI app, CORS and router registration
│   ├── seed.py            cities, neighbourhoods and optional demo data
│   ├── migrations/        Alembic migrations
│   ├── tests/             pytest tests
│   ├── benchmarks/        search benchmark with a million listings
│   └── src/
│       ├── routes/        HTTP layer, one router per resource
│       ├── services/      business logic and database access
│       ├── models/        SQLAlchemy models
│       ├── schemas/       Pydantic request and response models
│       └── dependencies.py  the logged-in user, from the token
└── client/
    └── src/
        ├── pages/         login, register, home, favourites, create and edit property
        ├── services/      typed API clients
        ├── contexts/      current user, cities, neighbourhoods, favourites
        └── schemas/       types for requests and responses
```

Routes stay thin and call a service, and services own all database access. This keeps the HTTP code separate from the logic underneath it.

## Design

**Who owns a listing.** The API takes the owner from the verified token, never from the request body. A `user_id` in the body is ignored, so nobody can post as someone else. `get_current_user` also loads the user from the database, so a token for an account that no longer exists stops working.

**Changing a listing.** One function, `_get_owned_property`, finds the listing for both edit and delete. It answers 404 if the listing is missing and 403 if it belongs to someone else. It also locks the row, so a listing can't be deleted halfway through an edit.

**Favourites are private by design.** The routes are under `/users/me`, so there is no user ID in the URL to tamper with. Adding or removing the same favourite twice is safe, because the unique constraint does the work.

**Tokens.** They last one hour, and there are no refresh tokens, so you log in again after that. The server refuses to start without a `JWT_SECRET` of at least 32 characters. An empty default would let anyone forge a token.

**Where the token lives.** The browser keeps it in `localStorage`, which is simple and survives a refresh. The trade-off is that a cross-site scripting bug could read it. An `HttpOnly` cookie would prevent that, but needs CSRF protection.

**Validation happens twice.** Pydantic rejects bad input with a clear message, and `CHECK` constraints in PostgreSQL reject it even if the API has a bug.

**Conflicts are left to the database.** Registration doesn't look up the email first, because two requests could both pass that check. It inserts the user and turns the unique constraint error into a 409.

**Search stays fast with a million listings.** I measured first, and the slow part wasn't fetching a page but counting the matches, which scanned the whole table every time. So the count now stops at 10,000, and three indexes cover the filters. Searches that took 38 to 125 ms now take under 5 ms. The indexes make adding listings slower, which suits an app that is searched far more often than it is written to. The numbers, query plans and trade-offs are in [docs/search-benchmark.md](docs/search-benchmark.md).

**Known limits.** You can page through the first 10,000 results only, and the total above that shows as "10,000+". There is no rate limit on login.

## API

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Log in and receive a JWT |
| GET | `/property/` | Search properties, with `city_id`, `neighborhood_id`, `min_price`, `max_price`, `min_area`, `max_area`, `page` and `page_size` |
| GET | `/property/{id}` | Get one property |
| POST | `/property/add` | Create a property (token) |
| PUT | `/property/{id}` | Edit your own property (token) |
| DELETE | `/property/{id}` | Delete your own property (token) |
| GET | `/users/me/favorites/` | List your favourites (token) |
| PUT | `/users/me/favorites/{id}` | Add a favourite (token) |
| DELETE | `/users/me/favorites/{id}` | Remove a favourite (token) |
| GET | `/cities/` | List cities |
| GET | `/neighborhoods/` | List neighbourhoods |
| GET | `/neighborhoods/{id}/city` | Get the city of a neighbourhood |

With the server running, interactive docs are at `http://localhost:8000/docs`.

## Running without Docker

You need Python 3.12+, Node 20.19+ and PostgreSQL 17.

**Backend**

```bash
cd HomeForYou/server
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt    # requirements.txt alone is enough to run the app
cp .env.example .env              # then fill in DB_URL and JWT_SECRET, both are required
alembic upgrade head
python seed.py                    # adds cities and neighbourhoods, safe to run again
uvicorn main:app --reload
```

**Frontend**

```bash
cd HomeForYou/client
npm install
npm run dev
```

The app runs at `http://localhost:5173` and talks to the API on port 8000.

## Tests

```bash
cd HomeForYou/server
pytest
```

Docker must be running, because the tests start a throwaway PostgreSQL and build it with the real migrations. They never touch your own database. They cover expired, forged and missing tokens, posting as another user, changing someone else's listing, private favourites, search filters, duplicate registration, invalid input and the database constraints.

To repeat the search benchmark, run `python -m benchmarks.search`. It takes about a minute.

GitHub Actions runs the tests, mypy, the linters and the frontend build on every push and pull request.

## What I would add next

- Photos for listings
- A rate limit on login
