"""SQLAlchemy 2 database models for Moolya AI.

Defines the 8 core tables:
1. shopping_sessions
2. search_requests
3. interaction_metadata
4. product_identifiers
5. recommendation_records
6. outbound_clicks
7. demand_signals
8. action_briefs

Follows strict data minimisation: No permanent storage of retailer catalogs.
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional
import uuid

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from moolya.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def generate_uuid() -> str:
    return str(uuid.uuid4())


class ShoppingSession(Base):
    """Tracks anonymous or authenticated customer interaction session."""

    __tablename__ = "shopping_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    last_active_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(16), default="en-IN", nullable=False)
    preferred_currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    client_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    search_requests: Mapped[List["SearchRequest"]] = relationship(
        "SearchRequest", back_populates="session", cascade="all, delete-orphan"
    )


class SearchRequest(Base):
    """Records user search queries and parsed intent."""

    __tablename__ = "search_requests"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=generate_uuid)
    session_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("shopping_sessions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    raw_query: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_query: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    detected_category: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    extracted_intent: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    session: Mapped[Optional["ShoppingSession"]] = relationship("ShoppingSession", back_populates="search_requests")
    recommendations: Mapped[List["RecommendationRecord"]] = relationship(
        "RecommendationRecord", back_populates="search_request", cascade="all, delete-orphan"
    )


class InteractionMetadata(Base):
    """Audits system interactions, latency, and operational telemetry."""

    __tablename__ = "interaction_metadata"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    search_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    interaction_type: Mapped[str] = mapped_column(String(64), nullable=False)  # intent, search, compare, feedback
    latency_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    details: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class ProductIdentifier(Base):
    """Stores resolved entity identifiers for cross-marketplace matching."""

    __tablename__ = "product_identifiers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    brand: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    gtin: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    ean: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    mpn: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    variant_signature: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    __table_args__ = (
        Index("idx_brand_model_sig", "brand", "model", "variant_signature"),
    )


class RecommendationRecord(Base):
    """Stores personalized recommendation records for a search."""

    __tablename__ = "recommendation_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    search_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("search_requests.id", ondelete="CASCADE"), nullable=False, index=True
    )
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    rank_position: Mapped[int] = mapped_column(Integer, nullable=False)
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    effective_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    merchant_provider: Mapped[str] = mapped_column(String(64), nullable=False)
    match_reasons: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    search_request: Mapped["SearchRequest"] = relationship("SearchRequest", back_populates="recommendations")


class OutboundClick(Base):
    """Tracks merchant redirection clicks for attribution and transparency."""

    __tablename__ = "outbound_clicks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    search_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    provider_product_id: Mapped[str] = mapped_column(String(128), nullable=False)
    redirect_url: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class DemandSignal(Base):
    """Aggregates anonymised demand signals to understand customer search trends."""

    __tablename__ = "demand_signals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    category: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    budget_max: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    requested_features: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    language: Mapped[str] = mapped_column(String(16), default="en-IN", nullable=False)
    query_frequency: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)


class ActionBrief(Base):
    """Synthesised actionable decision brief delivered to the customer."""

    __tablename__ = "action_briefs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    search_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    summary_action: Mapped[str] = mapped_column(Text, nullable=False)
    key_insights: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    clarifications_needed: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
