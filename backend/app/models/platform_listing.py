from sqlalchemy import (
    ForeignKey,
    String,
    Numeric,
    DateTime,
    Boolean,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class PlatformListing(Base):
    __tablename__ = "platform_listings"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id"),
        nullable=False
    )

    food_item_id: Mapped[int] = mapped_column(
        ForeignKey("food_items.id"),
        nullable=False
    )

    platform: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    platform_item_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    is_available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    source_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    last_checked: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    food_item = relationship(
        "FoodItem",
        back_populates="listings"
    )