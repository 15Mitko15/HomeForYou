"""Property model"""

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class Property(Base):
    """Property model"""

    __tablename__ = "properties"
    __table_args__ = (
        CheckConstraint("price > 0", name="ck_properties_price_positive"),
        CheckConstraint("area > 0", name="ck_properties_area_positive"),
        # Chosen by measuring. See docs/search-benchmark.md.
        Index("ix_properties_neighborhood_id_price", "neighborhood_id", "price"),
        Index("ix_properties_price", "price"),
        Index("ix_properties_area", "area"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    description: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    area: Mapped[int] = mapped_column(Integer, nullable=False)
    neighborhood_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("neighborhoods.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    neighborhood = relationship("Neighborhood", back_populates="properties")
    favorites = relationship(
        "Favorite", back_populates="property", passive_deletes="all"
    )
    owner = relationship("User", back_populates="properties")
