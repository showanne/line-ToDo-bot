"""Add example module table

Revision ID: 5f4c1a2d8e91
Revises: 3c1b3d7f7f21
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa


revision = "5f4c1a2d8e91"
down_revision = "3c1b3d7f7f21"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    if "example_items" not in inspector.get_table_names():
        op.create_table(
            "example_items",
            sa.Column("id", sa.Integer(), primary_key=True, index=True),
            sa.Column("user_id", sa.String(), nullable=False, index=True),
            sa.Column("title", sa.String(), nullable=False),
            sa.Column("note", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )


def downgrade():
    op.drop_table("example_items")
