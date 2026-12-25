from fastapi import APIRouter, HTTPException

from app.services.tracking_service import get_guest_tracking

router = APIRouter(
    prefix="/track",
    tags=["Guest Tracking"]
)


@router.get("/{token}")
def track_booking(token: str):
    result = get_guest_tracking(token)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid tracking token or booking not found"
        )

    return result