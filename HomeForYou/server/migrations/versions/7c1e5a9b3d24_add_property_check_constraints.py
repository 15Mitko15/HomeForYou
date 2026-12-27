"""Add property check constraints

Revision ID: 7c1e5a9b3d24
Revises: cecd66d7f128
Create Date: 2026-12-27

"""

from typing import Sequence, Union

from alembic import op

revision: str = "7c1e5a9b3d24"
down_revision: Union[str, None] = "cecd66d7f128"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_properties_price_positive", "properties", "price > 0"
    )
    op.create_check_constraint("ck_properties_area_positive", "properties", "area > 0")


def downgrade() -> None:
    op.drop_constraint("ck_properties_area_positive", "properties", type_="check")
    op.drop_constraint("ck_properties_price_positive", "properties", type_="check")
