from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import (
    Restaurant,
    Location,
    FoodItem,
    PlatformListing
)

router = APIRouter(
    prefix="/api",
    tags=["Restaurants"]
)


# Get restaurants by locality or pincode
@router.get("/restaurants")
def get_restaurants(
    locality: str | None = Query(default=None),
    pincode: str | None = Query(default=None)
):
    with Session(engine) as session:

        statement = (
            select(Restaurant, Location)
            .join(
                Location,
                Restaurant.location_id == Location.id
            )
        )

        if locality:
            statement = statement.where(
                Location.locality.ilike(f"%{locality.strip()}%")
            )

        if pincode:
            statement = statement.where(
                Location.pincode == pincode.strip()
            )

        statement = statement.order_by(Restaurant.name)

        results = session.execute(statement).all()

        return {
            "count": len(results),
            "restaurants": [
                {
                    "id": restaurant.id,
                    "name": restaurant.name,
                    "address": restaurant.address,
                    "locality": location.locality,
                    "pincode": location.pincode
                }
                for restaurant, location in results
            ],
            "data_status": "SAMPLE DATA - NOT LIVE"
        }


# Get complete menu of a restaurant
@router.get("/restaurants/{restaurant_id}/menu")
def get_restaurant_menu(restaurant_id: int):

    with Session(engine) as session:

        restaurant = session.get(Restaurant, restaurant_id)

        if not restaurant:
            raise HTTPException(
                status_code=404,
                detail="Restaurant not found."
            )

        statement = (
            select(
                FoodItem.id.label("food_item_id"),
                FoodItem.name.label("food_item"),
                FoodItem.category,
                PlatformListing.platform,
                PlatformListing.platform_item_name,
                PlatformListing.price,
                PlatformListing.last_checked
            )
            .join(
                PlatformListing,
                FoodItem.id == PlatformListing.food_item_id
            )
            .where(
                PlatformListing.restaurant_id == restaurant_id,
                PlatformListing.is_available.is_(True)
            )
            .order_by(FoodItem.name)
        )

        results = session.execute(statement).all()

        menu = {}

        for row in results:

            food_id = row.food_item_id

            if food_id not in menu:
                menu[food_id] = {
                    "food_item_id": food_id,
                    "food_item": row.food_item,
                    "category": row.category,
                    "platforms": []
                }

            menu[food_id]["platforms"].append({
                "platform": row.platform,
                "item_name": row.platform_item_name,
                "price": float(row.price),
                "last_checked": (
                    row.last_checked.isoformat()
                    if row.last_checked else None
                )
            })

        menu_items = []

        for item in menu.values():

            platform_prices = item["platforms"]

            cheapest = min(
                platform_prices,
                key=lambda x: x["price"]
            )

            item["cheapest_platform"] = cheapest["platform"]

            if len(platform_prices) >= 2:
                highest = max(
                    platform_prices,
                    key=lambda x: x["price"]
                )

                item["savings"] = round(
                    highest["price"] - cheapest["price"],
                    2
                )
            else:
                item["savings"] = None

            menu_items.append(item)

        return {
            "restaurant": {
                "id": restaurant.id,
                "name": restaurant.name,
                "address": restaurant.address,
                "locality": restaurant.location.locality,
                "pincode": restaurant.location.pincode
            },
            "menu_count": len(menu_items),
            "menu": menu_items,
            "data_status": "SAMPLE DATA - NOT LIVE"
        }