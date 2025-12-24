"""
Pytest configuration and fixtures
"""

import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Use in-memory SQLite for tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    yield engine
    await engine.dispose()


@pytest.fixture
async def test_db(test_engine):
    """Create test database session"""
    from app.database import Base
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def test_client(test_db):
    """Create test HTTP client"""
    from main import app
    from app.database import get_db
    
    # Override database dependency
    async def override_get_db():
        yield test_db
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_user_data():
    """Sample user data for tests"""
    return {
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
    }


@pytest.fixture
def sample_research_query():
    """Sample research query"""
    return {
        "query": "What are the benefits of microservices architecture?",
        "options": {
            "include_web": True,
            "include_wikipedia": True,
        }
    }


@pytest.fixture
def sample_planning_query():
    """Sample planning query"""
    return {
        "query": "Create a plan for building a REST API in Python",
        "options": {
            "deadline": "2 weeks",
            "team_size": 2,
        }
    }


@pytest.fixture
def sample_decision_query():
    """Sample decision query"""
    return {
        "query": "Should I use PostgreSQL or MongoDB for my application?",
        "options": {
            "criteria": ["scalability", "ease of use", "cost"],
        }
    }


@pytest.fixture
def sample_coding_query():
    """Sample coding query"""
    return {
        "query": "Write a function to validate email addresses in Python",
        "options": {
            "language": "python",
            "include_tests": True,
        }
    }
