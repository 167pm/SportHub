"""Начальная схема данных.

Внимание: downgrade удаляет все таблицы вместе с данными.
"""
from alembic import op

from app import models  # noqa: F401
from app.db import Base

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    Base.metadata.create_all(op.get_bind())


def downgrade():
    Base.metadata.drop_all(op.get_bind())
