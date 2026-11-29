"""Pytest configuration and shared test fixtures."""

import asyncio
from decimal import Decimal
import os
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Set test environment
os.environ["APP_ENV"] = "test"
os.environ["USE_SQLITE_FALLBACK"] = "True"

from moolya.db.base import Base
from moolya.db.session import get_db_session
from moolya.main import app
from moolya.schemas.product import NormalizedProductOffer

# Isolated in-memory SQLite database for test execution
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def prepare_database():
    """Create all tables before each test and drop them afterwards."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db_session():
    """Dependency override providing test database session."""
    async with TestingSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


app.dependency_overrides[get_db_session] = override_get_db_session


@pytest.fixture
async def async_client():
    """Async HTTP test client for FastAPI."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.fixture
def sample_phone_offers() -> list[NormalizedProductOffer]:
    """Sample smartphone offers for entity resolution and ranking tests."""
    return [
        NormalizedProductOffer(
            provider="demo_marketplace",
            provider_product_id="OP-NCE4-8-128",
            title="OnePlus Nord CE 4 5G (8GB RAM, 128GB Storage)",
            brand="OnePlus",
            model="Nord CE 4 5G",
            category="smartphone",
            variant_attributes={"ram": "8GB", "storage": "128GB"},
            price=Decimal("24999.00"),
            currency="INR",
            shipping_cost=Decimal("0.00"),
            rating=4.4,
            review_count=1200,
            product_url="https://demo.example.com/p1",
            data_source="demo_catalog",
            gtin="8901234567890",
            attribute_evidence={
                "battery": {"value": "5500mAh", "source": "official_spec_sheet"},
                "camera": {"value": "50MP Sony LYT-600 OIS", "source": "official_spec_sheet"},
                "processor": {"value": "Snapdragon 7 Gen 3", "source": "official_spec_sheet"},
            },
        ),
        NormalizedProductOffer(
            provider="partner_store",
            provider_product_id="PARTNER-OP-NCE4-8-128",
            title="OnePlus Nord CE 4 (8GB, 128GB)",
            brand="OnePlus",
            model="Nord CE 4 5G",
            category="smartphone",
            variant_attributes={"ram": "8GB", "storage": "128GB"},
            price=Decimal("24499.00"),
            currency="INR",
            shipping_cost=Decimal("100.00"),
            rating=4.3,
            review_count=450,
            product_url="https://partner.example.com/p1",
            data_source="demo_catalog",
            gtin="8901234567890",
            attribute_evidence={
                "battery": {"value": "5500mAh", "source": "partner_api"},
                "camera": {"value": "50MP Sony LYT-600 OIS", "source": "partner_api"},
            },
        ),
        NormalizedProductOffer(
            provider="demo_marketplace",
            provider_product_id="OP-NCE4-8-256",
            title="OnePlus Nord CE 4 5G (8GB RAM, 256GB Storage)",
            brand="OnePlus",
            model="Nord CE 4 5G",
            category="smartphone",
            variant_attributes={"ram": "8GB", "storage": "256GB"},
            price=Decimal("26999.00"),
            currency="INR",
            shipping_cost=Decimal("0.00"),
            rating=4.5,
            review_count=600,
            product_url="https://demo.example.com/p2",
            data_source="demo_catalog",
            gtin="8901234567891",
            attribute_evidence={
                "battery": {"value": "5500mAh", "source": "official_spec_sheet"},
                "camera": {"value": "50MP Sony LYT-600 OIS", "source": "official_spec_sheet"},
            },
        ),
        NormalizedProductOffer(
            provider="demo_marketplace",
            provider_product_id="SAM-M35-8-128",
            title="Samsung Galaxy M35 5G (8GB RAM, 128GB)",
            brand="Samsung",
            model="Galaxy M35 5G",
            category="smartphone",
            variant_attributes={"ram": "8GB", "storage": "128GB"},
            price=Decimal("21499.00"),
            currency="INR",
            shipping_cost=None,  # Unknown shipping
            rating=4.2,
            review_count=1800,
            product_url="https://demo.example.com/sam1",
            data_source="demo_catalog",
            gtin="8806095678901",
            attribute_evidence={
                "battery": {"value": "6000mAh", "source": "official_spec_sheet"},
                "camera": {"value": "50MP OIS", "source": "official_spec_sheet"},
                "processor": {"value": "Exynos 1380", "source": "official_spec_sheet"},
            },
        ),
    ]
