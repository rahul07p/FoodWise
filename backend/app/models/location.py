from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Location(Base):
    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    locality: Mapped[str] = mapped_column(String(100), nullable=False)
    pincode: Mapped[str] = mapped_column(String(6), nullable=False, index=True)
    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="Chennai"
    )

    restaurants = relationship(
        "Restaurant",
        back_populates="location"
    )