import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.main import app
from app.db.session import Base, get_db

TEST_DB_URL = "sqlite+aiosqlite:///./test_ecoquest.db"

test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        from app.models import user, team, zone, cleanup  # noqa
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_register_and_login(client):
    # Регистрация
    resp = await client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "password": "secret123",
        "telegram": "@testuser",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "testuser"
    assert data["total_points"] == 0

    # Логин
    resp = await client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "secret123",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_create_team(client):
    # Создаём пользователя
    await client.post("/api/v1/auth/register", json={
        "username": "teamowner",
        "password": "pass1234",
    })
    login = await client.post("/api/v1/auth/login", json={
        "username": "teamowner",
        "password": "pass1234",
    })
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Создаём команду
    resp = await client.post("/api/v1/teams", json={
        "name": "ЭкоБишкек",
        "emoji": "🌿",
        "district": "Первомайский",
        "max_members": 10,
    }, headers=headers)
    assert resp.status_code == 201
    assert resp.json()["name"] == "ЭкоБишкек"


@pytest.mark.asyncio
async def test_stats_endpoint(client):
    resp = await client.get("/api/v1/leaderboard/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "pixels_cleaned" in data
    assert "active_teams" in data
    assert "trash_kg_total" in data
