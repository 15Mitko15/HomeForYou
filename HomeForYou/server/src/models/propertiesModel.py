"""Property model"""

from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from src.database import Base


class Property(Base):
    """Property model"""

    __tablename__ = "properties"
    __table_args__ = (
        CheckConstraint("price > 0", name="ck_properties_price_positive"),
        CheckConstraint("area > 0", name="ck_properties_area_positive"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    description = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    area = Column(Integer, nullable=False)
    neighborhood_id = Column(Integer, ForeignKey("neighborhoods.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    neighborhood = relationship("Neighborhood", back_populates="properties")
    favorites = relationship("Favorite", back_populates="property")
    owner = relationship("User", back_populates="properties")
