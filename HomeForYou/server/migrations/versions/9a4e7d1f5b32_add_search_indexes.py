"""Add search indexes

Revision ID: 9a4e7d1f5b32
Revises: 3f8d2b6c9e17
Create Date: 2026-12-27

"""

from typing import Sequence, Union

from alembic import op

revision: str = "9a4e7d1f5b32"
down_revision: Union[str, None] = "3f8d2b6c9e17"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_properties_neighborhood_id_price",
        "properties",
        ["neighborhood_id", "price"],
    )
    op.create_index("ix_properties_price", "properties", ["price"])
    op.create_index("ix_properties_area", "properties", ["area"])
    op.create_index("ix_favorites_property_id", "favorites", ["property_id"])


def downgrade() -> None:
    op.drop_index("ix_favorites_property_id", "favorites")
    op.drop_index("ix_properties_area", "properties")
    op.drop_index("ix_properties_price", "properties")
    op.drop_index("ix_properties_neighborhood_id_price", "properties")
