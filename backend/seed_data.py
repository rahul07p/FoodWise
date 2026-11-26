from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import (
    Location,
    Restaurant,
    FoodItem,
    PlatformListing,
    PriceHistory
)


def get_or_create_location(session, locality, pincode):
    location = session.scalar(
        select(Location).where(
            Location.locality == locality,
            Location.pincode == pincode
        )
    )

    if not location:
        location = Location(
            locality=locality,
            pincode=pincode,
            city="Chennai"
        )
        session.add(location)
        session.flush()

    return location


def get_or_create_restaurant(session, name, location):
    restaurant = session.scalar(
        select(Restaurant).where(
            Restaurant.name == name,
            Restaurant.location_id == location.id
        )
    )

    if not restaurant:
        restaurant = Restaurant(
            name=name,
            location_id=location.id
        )
        session.add(restaurant)
        session.flush()

    return restaurant


def get_or_create_food_item(session, name, category):
    food_item = session.scalar(
        select(FoodItem).where(
            FoodItem.name == name
        )
    )

    if not food_item:
        food_item = FoodItem(
            name=name,
            category=category
        )
        session.add(food_item)
        session.flush()

    return food_item


def add_listing(session, restaurant, food_item,
                platform, item_name, price):

    listing = session.scalar(
        select(PlatformListing).where(
            PlatformListing.restaurant_id == restaurant.id,
            PlatformListing.food_item_id == food_item.id,
            PlatformListing.platform == platform
        )
    )

    if not listing:
        listing = PlatformListing(
            restaurant_id=restaurant.id,
            food_item_id=food_item.id,
            platform=platform,
            platform_item_name=item_name,
            price=Decimal(str(price)),
            is_available=True
        )

        session.add(listing)
        session.flush()

        history = PriceHistory(
            listing_id=listing.id,
            price=Decimal(str(price)),
            source_type="sample_data"
        )

        session.add(history)


def seed_database():

    with Session(engine) as session:

        # Chennai locations
        velachery = get_or_create_location(
            session, "Velachery", "600042"
        )

        anna_nagar = get_or_create_location(
            session, "Anna Nagar", "600040"
        )

        # Restaurants
        restaurant1 = get_or_create_restaurant(
            session, "FoodWise Demo Restaurant 1", velachery
        )

        restaurant2 = get_or_create_restaurant(
            session, "FoodWise Demo Restaurant 2", anna_nagar
        )

        # Standard food items
        fried_rice = get_or_create_food_item(
            session, "Veg Fried Rice", "Chinese"
        )

        biryani = get_or_create_food_item(
            session, "Chicken Biryani", "Biryani"
        )

        # Restaurant 1 listings
        add_listing(
            session, restaurant1, fried_rice,
            "Swiggy", "Veg Fried Rice", 180
        )

        add_listing(
            session, restaurant1, fried_rice,
            "Zomato", "Vegetable Fried Rice", 165
        )

        # Restaurant 2 listings
        add_listing(
            session, restaurant2, biryani,
            "Swiggy", "Chicken Biryani", 220
        )

        add_listing(
            session, restaurant2, biryani,
            "Zomato", "Chicken Dum Biryani", 200
        )

        session.commit()

    print("FoodWise sample data inserted successfully!")


if __name__ == "__main__":
    seed_database()