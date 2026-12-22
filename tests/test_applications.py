import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# Isolated in-memory SQLite database for tests
TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def register_and_get_headers(email: str, password: str = "secret123") -> dict:
    client.post("/auth/register", json={"email": email, "password": password})
    login_res = client.post(
        "/auth/login", json={"email": email, "password": password}
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_requires_authentication():
    res = client.get("/applications/")
    assert res.status_code == 401


def test_count_empty():
    headers = register_and_get_headers("a@example.com")
    response = client.get("/applications/count", headers=headers)
    assert response.status_code == 200
    assert response.json() == {"total": 0}


def test_get_missing_application_returns_404():
    headers = register_and_get_headers("a@example.com")
    response = client.get("/applications/999", headers=headers)
    assert response.status_code == 404
    assert response.json() == {"detail": "Application not found"}


def test_create_and_count_application():
    headers = register_and_get_headers("a@example.com")
    response = client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["company"] == "Mobileye"
    assert data["status"] == "applied"

    count_res = client.get("/applications/count", headers=headers)
    assert count_res.json() == {"total": 1}


def test_update_application_partial():
    headers = register_and_get_headers("a@example.com")
    client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
        headers=headers,
    )

    response = client.patch(
        "/applications/1", json={"status": "hr_call"}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "hr_call"
    assert data["company"] == "Mobileye"


def test_delete_application():
    headers = register_and_get_headers("a@example.com")
    client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
        headers=headers,
    )

    delete_res = client.delete("/applications/1", headers=headers)
    assert delete_res.status_code == 204

    get_res = client.get("/applications/1", headers=headers)
    assert get_res.status_code == 404


def test_user_cannot_access_other_users_application():
    headers_a = register_and_get_headers("alice@example.com")
    headers_b = register_and_get_headers("bob@example.com")

    client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
        headers=headers_a,
    )

    # Bob must not see, count, or delete Alice's application
    assert client.get("/applications/1", headers=headers_b).status_code == 404
    assert client.get("/applications/count", headers=headers_b).json() == {"total": 0}
    assert client.delete("/applications/1", headers=headers_b).status_code == 404