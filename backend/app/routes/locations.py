from fastapi import APIRouter
from sqlalchemy.orm import Session

from app.database import engine
from app.models.location import Location

router = APIRouter(
    prefix="/api",
    tags=["Locations"]
)


@router.get("/locations")
def get_locations():

    with Session(engine) as session:

        locations = (
            session.query(Location)
            .order_by(Location.locality)
            .all()
        )

        return {
            "count": len(locations),
            "locations": [
                {
                    "id": location.id,
                    "locality": location.locality,
                    "pincode": location.pincode,
                    "city": location.city
                }
                for location in locations
            ]
        }