"""support open reusable survey links

Revision ID: 202604010002
Revises: 202604010001
Create Date: 2026-04-01 22:55:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "202604010002"
down_revision = "202604010001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "survey_links",
        sa.Column("link_type", sa.String(length=30), nullable=False, server_default="unique"),
    )
    op.alter_column("survey_links", "customer_id", existing_type=sa.String(length=36), nullable=True)
    op.drop_constraint("uq_survey_response_link", "survey_responses", type_="unique")
    op.alter_column("survey_responses", "customer_id", existing_type=sa.String(length=36), nullable=True)


def downgrade() -> None:
    op.alter_column("survey_responses", "customer_id", existing_type=sa.String(length=36), nullable=False)
    op.create_unique_constraint("uq_survey_response_link", "survey_responses", ["survey_link_id"])
    op.alter_column("survey_links", "customer_id", existing_type=sa.String(length=36), nullable=False)
    op.drop_column("survey_links", "link_type")
