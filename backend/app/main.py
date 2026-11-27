from fastapi.middleware.cors import CORSMiddleware
from app.routes.restaurants import router as restaurants_router
from app.routes.compare import router as compare_router
from app.routes.locations import router as locations_router
from app.routes.search import router as search_router
from fastapi import FastAPI
from sqlalchemy import text
from app.database import engine

app = FastAPI(
    title="FoodWise API",
    description="Food Price Intelligence Platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(compare_router)
app.include_router(search_router)
app.include_router(locations_router)
app.include_router(restaurants_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to FoodWise API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "application": "FoodWise"
    }


@app.get("/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "Connected",
            "database": "PostgreSQL",
            "message": "FoodWise database connection successful"
        }

    except Exception as error:
        return {
            "status": "Error",
            "message": str(error)
        }