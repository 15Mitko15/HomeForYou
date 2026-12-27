"""Make favorites unique and delete them with their property

Revision ID: 3f8d2b6c9e17
Revises: 7c1e5a9b3d24
Create Date: 2026-12-27

"""

from typing import Sequence, Union

from alembic import op

revision: str = "3f8d2b6c9e17"
down_revision: Union[str, None] = "7c1e5a9b3d24"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Keep the oldest of any duplicates, or the constraint cannot be created.
    op.execute("""
        DELETE FROM favorites AS newer
        USING favorites AS older
        WHERE newer.user_id = older.user_id
          AND newer.property_id = older.property_id
          AND newer.id > older.id
        """)
    op.create_unique_constraint(
        "uq_favorites_user_id_property_id", "favorites", ["user_id", "property_id"]
    )
    op.drop_constraint("favorites_property_id_fkey", "favorites", type_="foreignkey")
    op.create_foreign_key(
        "favorites_property_id_fkey",
        "favorites",
        "properties",
        ["property_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("favorites_property_id_fkey", "favorites", type_="foreignkey")
    op.create_foreign_key(
        "favorites_property_id_fkey",
        "favorites",
        "properties",
        ["property_id"],
        ["id"],
    )
    op.drop_constraint("uq_favorites_user_id_property_id", "favorites", type_="unique")
