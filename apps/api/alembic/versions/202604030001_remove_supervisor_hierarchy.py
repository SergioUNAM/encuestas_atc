"""remove supervisor hierarchy from users

Revision ID: 202604030001
Revises: 202604010003
Create Date: 2026-04-03 12:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "202604030001"
down_revision = "202604010003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("supervisor_id")


def downgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column(
                "supervisor_id",
                sa.String(length=36),
                sa.ForeignKey("users.id"),
                nullable=True,
            )
        )
