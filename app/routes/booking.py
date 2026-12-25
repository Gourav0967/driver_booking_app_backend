from fastapi import status, HTTPException, APIRouter

from app.models.booking_model import BookingCreate, BookingResponse
from app.services.booking_service import create_booking

router = APIRouter(
    prefix='/bookings',
    tags=['Bookings']
)

@router.post("",response_model= BookingResponse, status_code= status.HTTP_201_CREATED)
def book_driver(payload: BookingCreate):
    try:
        result = create_booking(payload)
        if result is None:
            raise HTTPException(status_code= status.HTTP_409_CONFLICT, detail="No Drivers Available")
        return result
    except HTTPException: raise
    except Exception as error:
        raise HTTPException(status_code= status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"could not create booking {str(error)}")