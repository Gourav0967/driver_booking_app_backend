from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
class Location(BaseModel):
    lat : float = Field(ge=-90,le=90)
    lng: float = Field(ge=-180,le=180)
    label: str = Field(min_length=2, max_length= 200)

class BookingCreate(BaseModel):
    guestName: str = Field(min_length= 3, max_length= 100)
    guestPhone: str = Field(min_length= 10, max_lenght= 15,pattern=r"^\+?[1-9]\d{1,14}$")
    pickup: Location
    drop: Location
    pickupAt: datetime

class DriverResponse(BaseModel):
    id: str
    name: str
    phone: str
    vehicleNumber: str

class BookingResponse(BaseModel):
    id: str
    reference:str
    trackingToken: str
    status: str
    driver: DriverResponse 
    createdAt: datetime

    model_config= ConfigDict(populate_by_name=True)