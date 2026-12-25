from pydantic import BaseModel, Field

class OTPRequest(BaseModel):
    phone: str= Field(min_length=10,max_length=15,pattern=r"^\+?[0-9]{10,15}$")

class VerifyOtp(BaseModel):
    phone:str
    otp: str = Field(pattern=r"^[0-9]{6}$")

class OTPVerifyResponse(BaseModel):
    accessToke: str
    token_type: str ="bearer"
    driverId: str
    driverName: str

class TripStatusUpdate(BaseModel):
    status:str