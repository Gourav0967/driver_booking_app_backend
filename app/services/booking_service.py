import secrets
import string
import uuid
from google.cloud.firestore_v1.base_query import FieldFilter
from datetime import datetime, timezone
from firebase_admin import firestore

from google.cloud.firestore_v1 import transactional

from app.firebase import get_db
from app.models.booking_model import BookingCreate


def generate_reference()-> str:
    return "DRV-"+"".join(secrets.choice(string.ascii_uppercase +string.digits)for _ in range(8))

def generate_tracking_token()-> str:
    return secrets.token_urlsafe(32)

def create_booking(booking_data:BookingCreate):
    db = get_db();
    booking_id = str(uuid.uuid4())
    reference= generate_reference()
    tracking_token= generate_tracking_token()
    created_at = datetime.now(timezone.utc)
    pickup_at = booking_data.pickupAt
    
    if pickup_at.tzinfo is None:
        pickup_at = pickup_at.replace(tzinfo=timezone.utc)

    booking_document = {
        "id":booking_id,
        "reference": reference,
        "tracking_token": tracking_token,
        "guest_name": booking_data.guestName,
        "guest_phone": booking_data.guestPhone,
        "pickup": booking_data.pickup.model_dump(),
        "drop":booking_data.drop.model_dump(),
        "pickup_at": pickup_at,
        "status": "driver_assigned",
        "driverId":None,
        "createdAt": created_at,
        "updatedAt": created_at
    }

    driver_ref = db.collection('drivers')
    booking_ref = db.collection('bookings')

    transaction = db.transaction()

    @transactional
    def assign_driver(transaction):
        availabel_drivers = (driver_ref.where(filter=FieldFilter("isActive", "==", True))
    .where(filter=FieldFilter("isAvailable", "==", True))).limit(1).stream(transaction=transaction)
        driver_docs = list(availabel_drivers)
        if not driver_docs:
            return None
        driver_doc = driver_docs[0]

        driver_id = driver_doc.id
        driver_data = driver_doc.to_dict()

        booking_document['driverId'] = driver_id
        transaction.update(
            driver_ref.document(driver_id),
            {
                "isAvailable":False,
                "currentBookingId": booking_id,
                "updatedAt": created_at
            }
        )
        transaction.set(
            booking_ref.document(booking_id),
            booking_document
        )
        return {
            'id':driver_id,
            'name': driver_data['name'],
            'phone': driver_data['phone'],
            'vehicleNumber':driver_data['vehicleNumber']
        }
    assigned_driver = assign_driver(transaction)

    if assigned_driver is None:
        return
    return {
        'id':booking_id,
        'reference': reference,
        'trackingToken':tracking_token,
        'status':"driver_assigned",
        'driver': assigned_driver,
        'createdAt': created_at
    }