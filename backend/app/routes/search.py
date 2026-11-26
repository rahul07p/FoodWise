from fastapi import APIRouter, Query
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.database import engine
from app.models import (
    PlatformListing,
    Restaurant,
    FoodItem,
    Location
)

router = APIRouter(prefix="/api", tags=["Search"])


@router.get("/search")
def search_food(
    q: str = Query(..., min_length=2),
    locality: str | None = None,
    pincode: str | None = None
):
    with Session(engine) as session:

        statement = (
            select(
                Restaurant.name.label("restaurant"),
                Location.locality,
                Location.pincode,
                FoodItem.name.label("food_item"),
                PlatformListing.platform,
                PlatformListing.platform_item_name,
                PlatformListing.price,
                PlatformListing.last_checked
            )
            .join(
                Restaurant,
                PlatformListing.restaurant_id == Restaurant.id
            )
            .join(
                Location,
                Restaurant.location_id == Location.id
            )
            .join(
                FoodItem,
                PlatformListing.food_item_id == FoodItem.id
            )
            .where(
                or_(
                    Restaurant.name.ilike(f"%{q}%"),
                    FoodItem.name.ilike(f"%{q}%"),
                    PlatformListing.platform_item_name.ilike(f"%{q}%")
                ),
                PlatformListing.is_available.is_(True)
            )
        )

        if locality:
            statement = statement.where(
                Location.locality.ilike(locality)
            )

        if pincode:
            statement = statement.where(
                Location.pincode == pincode
            )

        statement = statement.order_by(
            Restaurant.name,
            FoodItem.name,
            PlatformListing.platform
        ).limit(50)

        results = session.execute(statement).all()

        return {
            "query": q,
            "locality_filter": locality,
            "pincode_filter": pincode,
            "count": len(results),
            "data_status": "SAMPLE DATA - NOT LIVE",
            "results": [
                {
                    "restaurant": row.restaurant,
                    "locality": row.locality,
                    "pincode": row.pincode,
                    "food_item": row.food_item,
                    "platform": row.platform,
                    "platform_item_name": row.platform_item_name,
                    "price": float(row.price),
                    "last_checked": (
                        row.last_checked.isoformat()
                        if row.last_checked else None
                    )
                }
                for row in results
            ]
        }