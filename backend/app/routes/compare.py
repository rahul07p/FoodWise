from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import (
    PlatformListing,
    Restaurant,
    FoodItem,
    Location
)

router = APIRouter(
    prefix="/api",
    tags=["Price Comparison"]
)


@router.get("/compare")
def compare_prices(
    locality: str = Query(..., min_length=1),
    food_item: str = Query(..., min_length=1)
):
    with Session(engine) as session:

        statement = (
            select(
                Restaurant.id.label("restaurant_id"),
                Restaurant.name.label("restaurant"),
                Location.locality.label("locality"),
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
                Location.locality.ilike(f"%{locality.strip()}%"),
                FoodItem.name.ilike(f"%{food_item.strip()}%"),
                PlatformListing.is_available.is_(True)
            )
            .order_by(
                Restaurant.name,
                PlatformListing.price
            )
        )

        results = session.execute(statement).all()

        if not results:
            raise HTTPException(
                status_code=404,
                detail="No matching food items found in this locality."
            )

        grouped_prices = {}

        for row in results:
            group_key = (
                row.restaurant_id,
                row.food_item
            )

            if group_key not in grouped_prices:
                grouped_prices[group_key] = {
                    "restaurant": row.restaurant,
                    "locality": row.locality,
                    "food_item": row.food_item,
                    "platforms": []
                }

            grouped_prices[group_key]["platforms"].append({
                "platform": row.platform,
                "item_name": row.platform_item_name,
                "price": float(row.price),
                "last_checked": (
                    row.last_checked.isoformat()
                    if row.last_checked else None
                )
            })

        comparisons = []

        for restaurant in grouped_prices.values():
            platform_prices = restaurant["platforms"]

            cheapest = min(
                platform_prices,
                key=lambda item: item["price"]
            )

            most_expensive = max(
                platform_prices,
                key=lambda item: item["price"]
            )

            restaurant["cheapest_platform"] = cheapest["platform"]

            restaurant["savings"] = round(
                most_expensive["price"] - cheapest["price"],
                2
            )

            restaurant["data_status"] = "SAMPLE DATA - NOT LIVE"

            comparisons.append(restaurant)

        return {
            "count": len(comparisons),
            "data_status": "SAMPLE DATA - NOT LIVE",
            "comparisons": comparisons
        }