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


@pytest.fixture(autouse=True)
def reset_db():
    # Reset tables before every test for full isolation
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_count_empty():
    response = client.get("/applications/count")
    assert response.status_code == 200
    assert response.json() == {"total": 0}


def test_get_missing_application_returns_404():
    response = client.get("/applications/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Application not found"}


def test_create_and_count_application():
    response = client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["company"] == "Mobileye"
    assert data["status"] == "applied"

    count_res = client.get("/applications/count")
    assert count_res.json() == {"total": 1}


def test_update_application_partial():
    client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
    )

    response = client.patch("/applications/1", json={"status": "hr_call"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "hr_call"
    assert data["company"] == "Mobileye"


def test_delete_application():
    client.post(
        "/applications/",
        json={"company": "Mobileye", "role": "Backend Engineer"},
    )

    delete_res = client.delete("/applications/1")
    assert delete_res.status_code == 204

    get_res = client.get("/applications/1")
    assert get_res.status_code == 404