"""Add metadata tables with JSONB support

Revision ID: 002
Revises: 001
Create Date: 2024-01-01 00:00:00.000000

"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add metadata tables with JSONB support."""
    # Create bl_objects table for metadata
    op.create_table(
        "bl_objects",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("sha256", sa.Text(), nullable=False),
        sa.Column("mime", sa.Text(), nullable=True),
        sa.Column("size", sa.BigInteger(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("creator_urn", sa.Text(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("jsonld", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_bl_objects_sha256", "bl_objects", ["sha256"], unique=False)
    op.create_index(
        "bl_objects_jsonld_gin",
        "bl_objects",
        ["jsonld"],
        unique=False,
        postgresql_using="gin",
    )

    # Create bl_commits table for metadata
    op.create_table(
        "bl_commits",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("created", sa.DateTime(timezone=True), nullable=True),
        sa.Column("creator_urn", sa.Text(), nullable=True),
        sa.Column("jsonld", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "bl_commits_jsonld_gin",
        "bl_commits",
        ["jsonld"],
        unique=False,
        postgresql_using="gin",
    )

    # Create bl_agents table for FOAF agents
    op.create_table(
        "bl_agents",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=True),
        sa.Column("homepage", sa.Text(), nullable=True),
        sa.Column("jsonld", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_bl_agents_type", "bl_agents", ["type"], unique=False)
    op.create_index(
        "bl_agents_jsonld_gin",
        "bl_agents",
        ["jsonld"],
        unique=False,
        postgresql_using="gin",
    )


def downgrade() -> None:
    """Remove metadata tables."""
    op.drop_table("bl_agents")
    op.drop_table("bl_commits")
    op.drop_table("bl_objects")
