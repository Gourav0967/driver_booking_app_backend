from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class LocationUpdate(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy: Optional[float] = Field(default=None, ge=0)


class DriverLocation(BaseModel):
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    recordedAt: datetime


class TrackingResponse(BaseModel):
    bookingId: str
    reference: str
    status: str
    pickup: dict
    drop: dict
    driver: Optional[dict] = None
    location: Optional[DriverLocation] = None