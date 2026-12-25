from fastapi import FastAPI,HTTPException
from datetime import datetime,timezone
from app.firebase import get_db
from app.routes.booking import router as booking_router
from app.routes.driver import router as driver_router
from app.routes.tracking import router as tracking_router
app = FastAPI(
    title="Driver Booking API",
    description="Driver Booking and Live Tracking Application",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Driver Booking API is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy"
    }

app.include_router(booking_router)
app.include_router(driver_router)
app.include_router(tracking_router)