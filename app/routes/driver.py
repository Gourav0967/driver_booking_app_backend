from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.tracking import LocationUpdate
from app.services.tracking_service import save_driver_location
from app.models.driver import OTPRequest, VerifyOtp,TripStatusUpdate
from app.services.driver_service import (
    request_driver_otp,
    verify_driver_otp,
    get_driver_trips,
    update_trip_status,
)
from app.utils.security import decode_access_token

router = APIRouter(
    prefix="/driver",
    tags=["Driver"]
)

bearer_scheme = HTTPBearer()


def get_current_driver(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    payload = decode_access_token(credentials.credentials)

    if not payload or not payload.get("driver_id"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token"
        )

    return {
        "driverId": payload["driver_id"],
        "phone": payload.get("phone")
    }


@router.post("/otp/request")
def request_otp(payload: OTPRequest):
    result = request_driver_otp(payload.phone)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No active driver registered with this phone number"
        )

    return {
        "message": "OTP generated. Check backend terminal in development."
    }


@router.post("/otp/verify")
def verify_otp(payload: VerifyOtp):
    result = verify_driver_otp(payload.phone, payload.otp)

    if not result:
        raise HTTPException(
            status_code=401,
            detail="Invalid, expired or already-used OTP"
        )

    return result


@router.get("/trips")
def my_trips(driver=Depends(get_current_driver)):
    return {
        "driverId": driver["driverId"],
        "trips": get_driver_trips(driver["driverId"])
    }


@router.post("/trips/{booking_id}/status")
def change_trip_status(
    booking_id: str,
    payload: TripStatusUpdate,
    driver=Depends(get_current_driver)
):
    new_status = payload.status
    if not new_status:
        raise HTTPException(
            status_code=422,
            detail="Status is required"
        )

    result = update_trip_status(
        booking_id=booking_id,
        driver_id=driver["driverId"],
        new_status=new_status
    )

    if "error" in result:
        message = result["error"]
        code = 404 if message == "Booking not found" else 400
        raise HTTPException(status_code=code, detail=message)

    return result
@router.post("/trips/{booking_id}/location")
def update_driver_location(
    booking_id: str,
    payload: LocationUpdate,
    driver=Depends(get_current_driver)
):
    result = save_driver_location(
        booking_id=booking_id,
        driver_id=driver["driverId"],
        latitude=payload.latitude,
        longitude=payload.longitude,
        accuracy=payload.accuracy,
    )

    if "error" in result:
        message = result["error"]

        if message == "Booking not found":
            code = 404
        elif message == "Driver not found":
            code = 404
        else:
            code = 403

        raise HTTPException(
            status_code=code,
            detail=message
        )

    return result