# HomeForYou

A property listing app. Users register, post properties in a city and neighbourhood, and browse what others have listed. The backend is a typed FastAPI service on PostgreSQL. The frontend is React with TypeScript.

## Stack

| Part | Tech |
|---|---|
| API | Python, FastAPI, Pydantic |
| Data | PostgreSQL, async SQLAlchemy (asyncpg), Alembic migrations |
| Auth | JWT (HS256, 1 hour expiry), bcrypt password hashing |
| Frontend | React 19, TypeScript, Vite, MUI, React Hook Form, Zod |
| Code quality | mypy, pylint, black, isort, ESLint |

## Features

- Registration and login with hashed passwords and signed JWTs
- Create a property listing with description, price, area and neighbourhood
- Browse all listings or open one by id
- Look up cities, the neighbourhoods in each city and the city of a neighbourhood
- Request validation on both sides, with Pydantic on the API and Zod on the client

## Data model

```
cities 1 ── * neighborhoods 1 ── * properties * ── 1 users
                                       │                │
                                       └── * favorites * ┘
```

City names and usernames and emails are unique. Every property belongs to one neighbourhood and one owner, enforced with foreign keys. Schema changes go through Alembic migrations in `server/migrations`.

## Project structure

```
HomeForYou/
├── server/
│   ├── main.py            FastAPI app, CORS and router registration
│   ├── migrations/        Alembic migrations
│   └── src/
│       ├── routes/        HTTP layer, one router per resource
│       ├── services/      business logic and database access
│       ├── models/        SQLAlchemy models
│       ├── schemas/       Pydantic request and response models
│       └── middlewares/   shared error handling
└── client/
    └── src/
        ├── pages/         login, register, home, create property
        ├── services/      typed API clients
        ├── contexts/      current user, cities, neighbourhoods, properties
        └── schemas/       Zod form schemas
```

Routes stay thin and call a service, and services own all database access. This keeps the HTTP code separate from the logic underneath it.

## API

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Log in and receive a JWT |
| GET | `/property/` | List all properties |
| GET | `/property/{id}` | Get one property |
| POST | `/property/add` | Create a property for the logged-in user (needs a token) |
| GET | `/cities/` | List cities |
| GET | `/neighborhoods/` | List neighbourhoods |
| GET | `/neighborhoods/{id}/city` | Get the city of a neighbourhood |

With the server running, interactive docs are at `http://localhost:8000/docs`.

## Running locally

You need Python 3.12+, Node 20+ and PostgreSQL 17.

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

## What I would add next

- pytest coverage for auth and property creation
- Endpoints to add and remove favourites (the table already exists)
- Filtering listings by city, price and area
- Docker Compose for the database and API
