"""Assign ownership to new embed tokens. Legacy tokens had no recorded owner."""

import sqlalchemy as sa
from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("embed_tokens", sa.Column("auth0_user_id", sa.String(128), nullable=True))
    # Existing tokens were publicly visible to all authenticated accounts and cannot be attributed.
    op.execute("UPDATE embed_tokens SET is_active = false WHERE auth0_user_id IS NULL")
    op.create_check_constraint("ck_embed_token_active_owner", "embed_tokens", "NOT is_active OR auth0_user_id IS NOT NULL")
    op.create_index("ix_embed_tokens_auth0_user_id", "embed_tokens", ["auth0_user_id"])


def downgrade() -> None:
    op.drop_index("ix_embed_tokens_auth0_user_id", table_name="embed_tokens")
    op.drop_constraint("ck_embed_token_active_owner", "embed_tokens", type_="check")
    op.drop_column("embed_tokens", "auth0_user_id")
