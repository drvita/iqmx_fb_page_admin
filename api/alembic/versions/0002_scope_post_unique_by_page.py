"""Scope social_posts uniqueness by (page_id, external_post_id).

Revision ID: 0002_scope_post_unique_by_page
Revises: 0001_initial_schema
Create Date: 2026-12-28 00:05:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002_scope_post_unique_by_page"
down_revision: str | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("social_posts") as batch_op:
        batch_op.drop_index("ix_social_posts_external_post_id")
        batch_op.create_index(
            "ix_social_posts_external_post_id",
            ["external_post_id"],
            unique=False,
        )
        batch_op.create_unique_constraint(
            "uq_social_posts_page_external_id",
            ["page_id", "external_post_id"],
        )


def downgrade() -> None:
    with op.batch_alter_table("social_posts") as batch_op:
        batch_op.drop_constraint("uq_social_posts_page_external_id", type_="unique")
        batch_op.drop_index("ix_social_posts_external_post_id")
        batch_op.create_index(
            "ix_social_posts_external_post_id",
            ["external_post_id"],
            unique=True,
        )
