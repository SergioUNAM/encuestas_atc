"""initial schema

Revision ID: 202604010001
Revises:
Create Date: 2026-04-01 00:01:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "202604010001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255)),
        sa.Column("phone", sa.String(length=50)),
        sa.Column("external_ref", sa.String(length=100)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "roles",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("code", sa.String(length=50), nullable=False, unique=True),
        sa.Column("name", sa.String(length=100), nullable=False),
    )
    op.create_index("ix_roles_code", "roles", ["code"], unique=True)
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("role_id", sa.String(length=36), sa.ForeignKey("roles.id"), nullable=False),
        sa.Column("supervisor_id", sa.String(length=36), sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role_id", "users", ["role_id"], unique=False)
    op.create_table(
        "survey_templates",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("version", sa.Integer(), server_default="1", nullable=False),
        sa.Column("scoring_config", sa.JSON(), server_default="{}", nullable=False),
        sa.Column("created_by_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "survey_questions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("template_id", sa.String(length=36), sa.ForeignKey("survey_templates.id", ondelete="CASCADE"), nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("helper_text", sa.Text()),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("is_required", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("options", sa.JSON()),
        sa.Column("min_value", sa.Integer()),
        sa.Column("max_value", sa.Integer()),
    )
    op.create_table(
        "survey_links",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("token", sa.String(length=128), nullable=False, unique=True),
        sa.Column("status", sa.String(length=30), server_default="pending", nullable=False),
        sa.Column("interaction_reference", sa.String(length=100)),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("customer_id", sa.String(length=36), sa.ForeignKey("customers.id"), nullable=False),
        sa.Column("template_id", sa.String(length=36), sa.ForeignKey("survey_templates.id"), nullable=False),
        sa.Column("created_by_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_survey_links_token", "survey_links", ["token"], unique=True)
    op.create_table(
        "survey_responses",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("survey_link_id", sa.String(length=36), sa.ForeignKey("survey_links.id"), nullable=False),
        sa.Column("template_id", sa.String(length=36), sa.ForeignKey("survey_templates.id"), nullable=False),
        sa.Column("customer_id", sa.String(length=36), sa.ForeignKey("customers.id"), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("csat_score", sa.Float()),
        sa.Column("nps_score", sa.Float()),
        sa.Column("response_metadata", sa.JSON(), server_default="{}", nullable=False),
        sa.UniqueConstraint("survey_link_id", name="uq_survey_response_link"),
    )
    op.create_index("ix_survey_responses_customer_id", "survey_responses", ["customer_id"], unique=False)
    op.create_index("ix_survey_responses_survey_link_id", "survey_responses", ["survey_link_id"], unique=False)
    op.create_index("ix_survey_responses_template_id", "survey_responses", ["template_id"], unique=False)
    op.create_table(
        "survey_answers",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("response_id", sa.String(length=36), sa.ForeignKey("survey_responses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("question_id", sa.String(length=36), sa.ForeignKey("survey_questions.id"), nullable=False),
        sa.Column("value", sa.JSON(), server_default="{}", nullable=False),
    )
    op.create_index("ix_survey_answers_question_id", "survey_answers", ["question_id"], unique=False)
    op.create_index("ix_survey_answers_response_id", "survey_answers", ["response_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_survey_answers_response_id", table_name="survey_answers")
    op.drop_index("ix_survey_answers_question_id", table_name="survey_answers")
    op.drop_table("survey_answers")
    op.drop_index("ix_survey_responses_template_id", table_name="survey_responses")
    op.drop_index("ix_survey_responses_survey_link_id", table_name="survey_responses")
    op.drop_index("ix_survey_responses_customer_id", table_name="survey_responses")
    op.drop_table("survey_responses")
    op.drop_index("ix_survey_links_token", table_name="survey_links")
    op.drop_table("survey_links")
    op.drop_table("survey_questions")
    op.drop_table("survey_templates")
    op.drop_index("ix_users_role_id", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    op.drop_index("ix_roles_code", table_name="roles")
    op.drop_table("roles")
    op.drop_table("customers")
