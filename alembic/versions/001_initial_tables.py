"""initial_tables

Revision ID: 001_initial_tables
Revises: 
Create Date: 2026-11-28 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial_tables'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. shopping_sessions
    op.create_table(
        'shopping_sessions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('last_active_at', sa.DateTime(), nullable=False),
        sa.Column('preferred_language', sa.String(length=16), nullable=False),
        sa.Column('preferred_currency', sa.String(length=8), nullable=False),
        sa.Column('client_metadata', sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # 2. search_requests
    op.create_table(
        'search_requests',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=True),
        sa.Column('raw_query', sa.Text(), nullable=False),
        sa.Column('normalized_query', sa.String(length=255), nullable=True),
        sa.Column('detected_category', sa.String(length=64), nullable=True),
        sa.Column('extracted_intent', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['shopping_sessions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_search_requests_detected_category'), 'search_requests', ['detected_category'], unique=False)
    op.create_index(op.f('ix_search_requests_session_id'), 'search_requests', ['session_id'], unique=False)

    # 3. interaction_metadata
    op.create_table(
        'interaction_metadata',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=True),
        sa.Column('search_id', sa.String(length=64), nullable=True),
        sa.Column('interaction_type', sa.String(length=64), nullable=False),
        sa.Column('latency_ms', sa.Float(), nullable=True),
        sa.Column('details', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_interaction_metadata_search_id'), 'interaction_metadata', ['search_id'], unique=False)
    op.create_index(op.f('ix_interaction_metadata_session_id'), 'interaction_metadata', ['session_id'], unique=False)

    # 4. product_identifiers
    op.create_table(
        'product_identifiers',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('entity_id', sa.String(length=64), nullable=False),
        sa.Column('brand', sa.String(length=128), nullable=False),
        sa.Column('model', sa.String(length=128), nullable=False),
        sa.Column('gtin', sa.String(length=64), nullable=True),
        sa.Column('ean', sa.String(length=64), nullable=True),
        sa.Column('mpn', sa.String(length=64), nullable=True),
        sa.Column('variant_signature', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_brand_model_sig', 'product_identifiers', ['brand', 'model', 'variant_signature'], unique=False)
    op.create_index(op.f('ix_product_identifiers_brand'), 'product_identifiers', ['brand'], unique=False)
    op.create_index(op.f('ix_product_identifiers_ean'), 'product_identifiers', ['ean'], unique=False)
    op.create_index(op.f('ix_product_identifiers_entity_id'), 'product_identifiers', ['entity_id'], unique=False)
    op.create_index(op.f('ix_product_identifiers_gtin'), 'product_identifiers', ['gtin'], unique=False)

    # 5. recommendation_records
    op.create_table(
        'recommendation_records',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('search_id', sa.String(length=64), nullable=False),
        sa.Column('entity_id', sa.String(length=64), nullable=False),
        sa.Column('rank_position', sa.Integer(), nullable=False),
        sa.Column('overall_score', sa.Float(), nullable=False),
        sa.Column('effective_price', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('merchant_provider', sa.String(length=64), nullable=False),
        sa.Column('match_reasons', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['search_id'], ['search_requests.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_recommendation_records_entity_id'), 'recommendation_records', ['entity_id'], unique=False)
    op.create_index(op.f('ix_recommendation_records_search_id'), 'recommendation_records', ['search_id'], unique=False)

    # 6. outbound_clicks
    op.create_table(
        'outbound_clicks',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('session_id', sa.String(length=36), nullable=True),
        sa.Column('search_id', sa.String(length=64), nullable=True),
        sa.Column('entity_id', sa.String(length=64), nullable=False),
        sa.Column('provider', sa.String(length=64), nullable=False),
        sa.Column('provider_product_id', sa.String(length=128), nullable=False),
        sa.Column('redirect_url', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_outbound_clicks_search_id'), 'outbound_clicks', ['search_id'], unique=False)
    op.create_index(op.f('ix_outbound_clicks_session_id'), 'outbound_clicks', ['session_id'], unique=False)

    # 7. demand_signals
    op.create_table(
        'demand_signals',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('category', sa.String(length=64), nullable=False),
        sa.Column('budget_max', sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column('requested_features', sa.JSON(), nullable=False),
        sa.Column('language', sa.String(length=16), nullable=False),
        sa.Column('query_frequency', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_demand_signals_category'), 'demand_signals', ['category'], unique=False)

    # 8. action_briefs
    op.create_table(
        'action_briefs',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('search_id', sa.String(length=64), nullable=False),
        sa.Column('summary_action', sa.Text(), nullable=False),
        sa.Column('key_insights', sa.JSON(), nullable=False),
        sa.Column('clarifications_needed', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_action_briefs_search_id'), 'action_briefs', ['search_id'], unique=False)


def downgrade() -> None:
    op.drop_table('action_briefs')
    op.drop_table('demand_signals')
    op.drop_table('outbound_clicks')
    op.drop_table('recommendation_records')
    op.drop_table('product_identifiers')
    op.drop_table('interaction_metadata')
    op.drop_table('search_requests')
    op.drop_table('shopping_sessions')
