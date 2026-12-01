"""Initialize migration history

Revision ID: cf187ac7efee
Revises: 
Create Date: 2026-12-01 14:15:46.383623

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = 'cf187ac7efee'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
