"""Favorite model"""

from sqlalchemy import ForeignKey, Index, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class Favorite(Base):
    """Favorite model"""

    __tablename__ = "favorites"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "property_id", name="uq_favorites_user_id_property_id"
        ),
        # Without it, deleting a property scans every favorite.
        Index("ix_favorites_property_id", "property_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    property_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False
    )

    user = relationship("User", back_populates="favorites")
    property = relationship("Property", back_populates="favorites")
