"""add machine heartbeat timestamp

Revision ID: 002
Revises: 001
Create Date: 2026-08-15 00:00:00.000000

"""

import sqlalchemy as sa

from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("machines", sa.Column("last_seen_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("machines", "last_seen_at")
