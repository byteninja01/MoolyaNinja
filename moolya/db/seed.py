"""Database seed script to populate sample entities, demo session, and demand signals."""

import asyncio
from datetime import datetime
from decimal import Decimal
from moolya.core.logging import logger, setup_logging
from moolya.db.models import DemandSignal, ProductIdentifier, ShoppingSession
from moolya.db.session import AsyncSessionLocal, init_db


async def seed() -> None:
    """Initialize database and seed initial demo entities and metadata."""
    setup_logging()
    logger.info("Initializing database schema...")
    await init_db()

    async with AsyncSessionLocal() as session:
        # Check if already seeded
        from sqlalchemy import select

        existing = await session.execute(select(ShoppingSession).limit(1))
        if existing.scalar_one_or_none():
            logger.info("Database is already seeded. Skipping.")
            return

        logger.info("Seeding initial demo data...")

        # 1. Demo Shopping Session
        demo_session = ShoppingSession(
            id="demo-session-001",
            preferred_language="hi-IN",
            preferred_currency="INR",
            client_metadata={"device": "desktop", "browser": "Chrome", "channel": "web"},
        )
        session.add(demo_session)

        # 2. Sample Product Identifiers
        identifiers = [
            ProductIdentifier(
                entity_id="ent_op_nce4_128",
                brand="OnePlus",
                model="Nord CE 4 5G",
                gtin="8901234567890",
                ean="8901234567890",
                mpn="CPH2613",
                variant_signature="ram:8gb;storage:128gb",
            ),
            ProductIdentifier(
                entity_id="ent_sam_m35_8_128",
                brand="Samsung",
                model="Galaxy M35 5G",
                gtin="8806095678901",
                ean="8806095678901",
                mpn="SM-M356B",
                variant_signature="ram:8gb;storage:128gb",
            ),
            ProductIdentifier(
                entity_id="ent_moto_e50f_128",
                brand="Motorola",
                model="Edge 50 Fusion",
                gtin="8400234567893",
                ean="8400234567893",
                mpn="XT2429-1",
                variant_signature="ram:8gb;storage:128gb",
            ),
        ]
        session.add_all(identifiers)

        # 3. Initial Demand Signals
        signals = [
            DemandSignal(
                category="smartphone",
                budget_max=Decimal("25000.00"),
                requested_features=["camera", "battery", "gaming"],
                language="hi-IN",
                query_frequency=12,
            ),
            DemandSignal(
                category="laptop",
                budget_max=Decimal("50000.00"),
                requested_features=["gaming", "high_ram", "ssd"],
                language="en-IN",
                query_frequency=8,
            ),
        ]
        session.add_all(signals)

        await session.commit()
        logger.info("Successfully seeded demo data into database.")


if __name__ == "__main__":
    asyncio.run(seed())
