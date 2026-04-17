"""add respondent phone to survey responses

Revision ID: 202604030002
Revises: 202604030001
Create Date: 2026-04-03 13:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "202604030002"
down_revision = "202604030001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("survey_responses") as batch_op:
        batch_op.add_column(sa.Column("respondent_phone", sa.String(length=40), nullable=True))
        batch_op.create_index(
            "ix_survey_responses_respondent_phone",
            ["respondent_phone"],
            unique=False,
        )


def downgrade() -> None:
    with op.batch_alter_table("survey_responses") as batch_op:
        batch_op.drop_index("ix_survey_responses_respondent_phone")
        batch_op.drop_column("respondent_phone")
