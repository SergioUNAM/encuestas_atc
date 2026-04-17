"""introduce surveys as business entity

Revision ID: 202604010003
Revises: 202604010002
Create Date: 2026-04-02 00:30:00.000000
"""

from __future__ import annotations

from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision = "202604010003"
down_revision = "202604010002"
branch_labels = None
depends_on = None


survey_templates = sa.table(
    "survey_templates",
    sa.column("id", sa.String(length=36)),
    sa.column("name", sa.String(length=255)),
    sa.column("description", sa.Text()),
    sa.column("is_active", sa.Boolean()),
    sa.column("created_by_id", sa.String(length=36)),
    sa.column("created_at", sa.DateTime(timezone=True)),
    sa.column("survey_id", sa.String(length=36)),
    sa.column("status", sa.String(length=30)),
    sa.column("published_at", sa.DateTime(timezone=True)),
)

surveys = sa.table(
    "surveys",
    sa.column("id", sa.String(length=36)),
    sa.column("code", sa.String(length=120)),
    sa.column("name", sa.String(length=255)),
    sa.column("description", sa.Text()),
    sa.column("category", sa.String(length=100)),
    sa.column("is_active", sa.Boolean()),
    sa.column("created_by_id", sa.String(length=36)),
    sa.column("created_at", sa.DateTime(timezone=True)),
    sa.column("updated_at", sa.DateTime(timezone=True)),
)


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if "surveys" not in inspector.get_table_names():
        op.create_table(
            "surveys",
            sa.Column("id", sa.String(length=36), primary_key=True),
            sa.Column("code", sa.String(length=120), nullable=False),
            sa.Column("name", sa.String(length=255), nullable=False),
            sa.Column("description", sa.Text()),
            sa.Column("category", sa.String(length=100)),
            sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
            sa.Column("created_by_id", sa.String(length=36), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
    if "ix_surveys_code" not in {index["name"] for index in inspector.get_indexes("surveys")}:
        op.create_index("ix_surveys_code", "surveys", ["code"], unique=True)

    existing_columns = {column["name"] for column in inspector.get_columns("survey_templates")}
    if "survey_id" not in existing_columns:
        op.add_column("survey_templates", sa.Column("survey_id", sa.String(length=36), nullable=True))
    if "status" not in existing_columns:
        op.add_column("survey_templates", sa.Column("status", sa.String(length=30), nullable=False, server_default="published"))
    if "published_at" not in existing_columns:
        op.add_column("survey_templates", sa.Column("published_at", sa.DateTime(timezone=True), nullable=True))

    existing_indexes = {index["name"] for index in inspector.get_indexes("survey_templates")}
    if "ix_survey_templates_survey_id" not in existing_indexes:
        op.create_index("ix_survey_templates_survey_id", "survey_templates", ["survey_id"], unique=False)

    existing_fks = {fk["name"] for fk in inspector.get_foreign_keys("survey_templates")}
    if "fk_survey_templates_survey_id" not in existing_fks:
        op.create_foreign_key("fk_survey_templates_survey_id", "survey_templates", "surveys", ["survey_id"], ["id"])

    rows = bind.execute(
        sa.select(
            survey_templates.c.id,
            survey_templates.c.survey_id,
            survey_templates.c.name,
            survey_templates.c.description,
            survey_templates.c.is_active,
            survey_templates.c.created_by_id,
            survey_templates.c.created_at,
        )
    ).fetchall()

    for row in rows:
        if row.survey_id:
            continue
        survey_id = str(uuid4())
        code = f"survey-{row.id[:8]}"
        bind.execute(
            surveys.insert().values(
                id=survey_id,
                code=code,
                name=row.name,
                description=row.description,
                category=None,
                is_active=row.is_active,
                created_by_id=row.created_by_id,
                created_at=row.created_at,
                updated_at=row.created_at,
            )
        )
        bind.execute(
            survey_templates.update()
            .where(survey_templates.c.id == row.id)
            .values(
                survey_id=survey_id,
                status="published" if row.is_active else "draft",
                published_at=row.created_at if row.is_active else None,
            )
        )

    op.alter_column("survey_templates", "survey_id", existing_type=sa.String(length=36), nullable=False)


def downgrade() -> None:
    op.drop_constraint("fk_survey_templates_survey_id", "survey_templates", type_="foreignkey")
    op.drop_index("ix_survey_templates_survey_id", table_name="survey_templates")
    op.drop_column("survey_templates", "published_at")
    op.drop_column("survey_templates", "status")
    op.drop_column("survey_templates", "survey_id")
    op.drop_index("ix_surveys_code", table_name="surveys")
    op.drop_table("surveys")
