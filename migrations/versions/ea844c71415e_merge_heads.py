"""Merge heads

Revision ID: ea844c71415e
Revises: a1b2c3d4e5f6, abc123def456
Create Date: 2025-12-21 10:05:28.084970

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'ea844c71415e'
down_revision = ('a1b2c3d4e5f6', 'abc123def456')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
