"""Initial PulseBoard AI schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-28 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("external_id", sa.String(length=128), nullable=False),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("password_hash", sa.String(length=255), nullable=True),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("provider", "external_id", name="uq_users_provider_external_id"),
    )
    op.create_index("ix_users_external_id", "users", ["external_id"], unique=False)

    op.create_table(
        "social_pages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("platform", sa.String(length=32), nullable=False),
        sa.Column("external_page_id", sa.String(length=128), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=128), nullable=True),
        sa.Column("access_token", sa.Text(), nullable=True),
        sa.Column("followers", sa.Integer(), nullable=False),
        sa.Column("followers_change", sa.Float(), nullable=False),
        sa.Column("reach", sa.Integer(), nullable=False),
        sa.Column("reach_change", sa.Float(), nullable=False),
        sa.Column("engagement", sa.Integer(), nullable=False),
        sa.Column("engagement_change", sa.Float(), nullable=False),
        sa.Column("new_posts_count", sa.Integer(), nullable=False),
        sa.Column("new_posts_change", sa.Integer(), nullable=False),
        sa.Column("last_sync_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "platform",
            "external_page_id",
            name="uq_social_pages_user_platform_ext",
        ),
    )
    op.create_index("ix_social_pages_user_id", "social_pages", ["user_id"], unique=False)
    op.create_index(
        "ix_social_pages_external_page_id",
        "social_pages",
        ["external_page_id"],
        unique=False,
    )

    op.create_table(
        "social_posts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("page_id", sa.Integer(), nullable=False),
        sa.Column("external_post_id", sa.String(length=191), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("created_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_published", sa.Boolean(), nullable=False),
        sa.Column("full_picture", sa.Text(), nullable=True),
        sa.Column("reactions_count", sa.Integer(), nullable=False),
        sa.Column("comments_count", sa.Integer(), nullable=False),
        sa.Column("shares_count", sa.Integer(), nullable=False),
        sa.Column("ai_observations", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["page_id"], ["social_pages.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_social_posts_page_id", "social_posts", ["page_id"], unique=False)
    op.create_index(
        "ix_social_posts_external_post_id",
        "social_posts",
        ["external_post_id"],
        unique=True,
    )

    op.create_table(
        "metric_alerts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("page_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=191), nullable=False),
        sa.Column("alert_type", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("metric", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["page_id"], ["social_pages.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_metric_alerts_page_id", "metric_alerts", ["page_id"], unique=False)

    op.create_table(
        "ai_reports",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("page_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("executive_summary", sa.Text(), nullable=False),
        sa.Column("key_findings", sa.JSON(), nullable=False),
        sa.Column("recommendations", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["page_id"], ["social_pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_reports_page_id", "ai_reports", ["page_id"], unique=False)
    op.create_index("ix_ai_reports_user_id", "ai_reports", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_ai_reports_user_id", table_name="ai_reports")
    op.drop_index("ix_ai_reports_page_id", table_name="ai_reports")
    op.drop_table("ai_reports")

    op.drop_index("ix_metric_alerts_page_id", table_name="metric_alerts")
    op.drop_table("metric_alerts")

    op.drop_index("ix_social_posts_external_post_id", table_name="social_posts")
    op.drop_index("ix_social_posts_page_id", table_name="social_posts")
    op.drop_table("social_posts")

    op.drop_index("ix_social_pages_external_page_id", table_name="social_pages")
    op.drop_index("ix_social_pages_user_id", table_name="social_pages")
    op.drop_table("social_pages")

    op.drop_index("ix_users_external_id", table_name="users")
    op.drop_table("users")
