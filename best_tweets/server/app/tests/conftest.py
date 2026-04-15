import pytest_asyncio
import httpx
from contextlib import asynccontextmanager
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from server.app.main import app
from server.app.db.database import get_session
from server.app.db.models import Base, User


TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"


engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def session():
    async with TestSessionLocal() as session:
        yield session


from fastapi.testclient import TestClient  # ← Добавьте импорт


@pytest_asyncio.fixture
async def client(session):
    async def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(session):
    await session.execute(delete(User).where(User.user_key == "test"))
    await session.commit()

    user = User(name="Test User", user_key="test")
    session.add(user)
    await session.commit()
    await session.refresh(user)
    yield user

    await session.execute(delete(User).where(User.user_key == "test"))
    await session.commit()