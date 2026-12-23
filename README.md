# JobTracker API

[![CI](https://github.com/Ishay-Abakeev/taskflow-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Ishay-Abakeev/taskflow-api/actions/workflows/ci.yml)

JobTracker API is a production-style Python backend REST API for creating and managing job applications. It includes JWT authentication, PostgreSQL support, database migrations, automated tests, and a lightweight web interface served directly by FastAPI.

## Tech Stack

- Python
- FastAPI
- Pydantic
- SQLAlchemy 2.0
- PostgreSQL 16
- Alembic
- JWT and bcrypt
- Docker and Docker Compose
- pytest
- Ruff
- GitHub Actions

## Key Engineering & Security Highlights

- **Clear data boundaries:** Pydantic schemas validate API input and output separately from SQLAlchemy database models.
- **Secure passwords:** bcrypt applies a fresh salt to each password before storing the hash.
- **Stateless authentication:** Signed JWT access tokens identify the authenticated user without server-side sessions.
- **IDOR protection:** Application queries are scoped by `owner_id`; missing or inaccessible rows consistently return `404`.
- **Reliable session lifecycle:** Database sessions are yielded per request and closed in `finally`, preventing connection leaks.
- **Schema migrations:** Alembic manages repeatable PostgreSQL schema changes.
- **Isolated tests:** pytest fixtures recreate an in-memory SQLite database before every test.

## Project Structure

```text
taskflow-api/
├── app/
│   ├── routers/
│   │   ├── applications.py
│   │   └── auth.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
├── alembic/
│   ├── versions/
│   └── env.py
├── static/
│   └── index.html
├── tests/
│   └── test_applications.py
├── .github/workflows/
│   └── ci.yml
├── .env.example
├── .dockerignore
├── Dockerfile
├── alembic.ini
├── docker-compose.yml
└── requirements.txt
```

## Quickstart with Docker Compose

```bash
git clone https://github.com/Ishay-Abakeev/taskflow-api.git
cd taskflow-api
cp .env.example .env
docker compose up -d --build
```

- Web UI: [http://localhost:8000](http://localhost:8000)
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)

The Docker setup starts PostgreSQL 16 and the FastAPI container, waits for PostgreSQL health, runs Alembic migrations, and starts Uvicorn.

## Local Development & Testing

Install dependencies and configure the local database in `.env`, then run:

```bash
pip install -r requirements.txt
alembic upgrade head
python -m pytest -v
ruff check app tests
```

Start the API locally with:

```bash
uvicorn app.main:app --reload
```

## API Endpoints

| Method | Path | Auth Required | Description |
|---|---|---|---|
| `POST` | `/auth/register` | No | Register a user account |
| `POST` | `/auth/login` | No | Authenticate credentials and return a JWT |
| `POST` | `/applications/` | Yes | Create a job application |
| `GET` | `/applications/` | Yes | List the current user's applications |
| `GET` | `/applications/?status=<status>` | Yes | Filter applications by status |
| `GET` | `/applications/count` | Yes | Get the current user's application count |
| `GET` | `/applications/{app_id}` | Yes | Get one owned application |
| `PATCH` | `/applications/{app_id}` | Yes | Partially update one owned application |
| `DELETE` | `/applications/{app_id}` | Yes | Delete one owned application |
