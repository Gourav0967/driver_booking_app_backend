import hashlib
import hmac
import os
import secrets

from datetime import datetime, timedelta, timezone

from firebase_admin import firestore

from app.firebase import get_db
from app.utils.security import create_access_token
from google.cloud.firestore_v1 import transactional

OTP_EXPIRE_MINUTES = int(
    os.getenv("OTP_EXPIRE_MINUTES", "5")
)

OTP_HASH_SECRET = os.getenv("JWT_SECRET_KEY")


def hash_otp(phone: str, otp: str) -> str:
    message = f"{phone}:{otp}".encode("utf-8")
    return hmac.new(
        OTP_HASH_SECRET.encode("utf-8"),
        message,
        hashlib.sha256
    ).hexdigest()


def request_driver_otp(phone: str):
    db = get_db()

    drivers = list(
        db.collection("drivers")
        .where("phone", "==", phone)
        .where("isActive", "==", True)
        .limit(1)
        .stream()
    )

    if not drivers:
        return None

    otp = "123456"
    now = datetime.now(timezone.utc)

    otp_data = {
        "phone": phone,
        "otpHash": hash_otp(phone, otp),
        "expiresAt": now + timedelta(
            minutes=OTP_EXPIRE_MINUTES
        ),
        "createdAt": now,
        "consumed": False,
        "attempts": 0,
    }

    db.collection("driver_otps").document(phone).set(otp_data)

    # Development only. Never log OTPs in production.
    print(f"[DEVELOPMENT OTP] Phone: {phone}, OTP: {otp}")

    return True


def verify_driver_otp(phone: str, otp: str):
    db = get_db()

    otp_ref = db.collection("driver_otps").document(phone)
    transaction = db.transaction()

    @transactional
    def verify(transaction):
        otp_snapshot = otp_ref.get(transaction=transaction)

        if not otp_snapshot.exists:
            return None

        data = otp_snapshot.to_dict()

        if data.get("consumed"):
            return None

        if data.get("attempts", 0) >= 5:
            return None

        now = datetime.now(timezone.utc)
        expiry = data.get("expiresAt")

        if not expiry or expiry <= now:
            return None

        expected_hash = data.get("otpHash", "")
        submitted_hash = hash_otp(phone, otp)

        if not hmac.compare_digest(expected_hash, submitted_hash):
            transaction.update(
                otp_ref,
                {"attempts": data.get("attempts", 0) + 1}
            )
            return None

        driver_docs = list(
            db.collection("drivers")
            .where("phone", "==", phone)
            .where("isActive", "==", True)
            .limit(1)
            .stream(transaction=transaction)
        )

        if not driver_docs:
            return None

        driver = driver_docs[0].to_dict()
        driver_id = driver_docs[0].id

        transaction.update(
            otp_ref,
            {
                "consumed": True,
                "consumedAt": now,
            }
        )

        return {
            "id": driver_id,
            "name": driver["name"],
            "phone": phone,
        }

    driver = verify(transaction)

    if not driver:
        return None

    token = create_access_token(
        driver_id=driver["id"],
        phone=driver["phone"]
    )

    return {
        "accessToken": token,
        "driverId": driver["id"],
        "driverName": driver["name"],
    }


def get_driver_trips(driver_id: str):
    db = get_db()

    docs = (
        db.collection("bookings")
        .where("driverId", "==", driver_id)
        .stream()
    )

    trips = []

    for doc in docs:
        trip = doc.to_dict()
        trip["id"] = doc.id
        trips.append(trip)

    return trips


def update_trip_status(
    booking_id: str,
    driver_id: str,
    new_status: str
):
    db = get_db()

    allowed_transitions = {
        "driver_assigned": "on_the_way",
        "on_the_way": "arrived_at_pickup",
        "arrived_at_pickup": "trip_started",
        "trip_started": "completed",
    }

    booking_ref = db.collection("bookings").document(booking_id)
    transaction = db.transaction()

    @firestore.transactional
    def update(transaction):
        booking_snapshot = booking_ref.get(
            transaction=transaction
        )

        if not booking_snapshot.exists:
            return {"error": "Booking not found"}

        booking = booking_snapshot.to_dict()

        if booking.get("driverId") != driver_id:
            return {"error": "You are not assigned to this booking"}

        current_status = booking.get("status")
        expected_status = allowed_transitions.get(current_status)

        if expected_status != new_status:
            return {
                "error": (
                    f"Invalid transition: {current_status} "
                    f"cannot move to {new_status}"
                )
            }

        now = datetime.now(timezone.utc)

        transaction.update(
            booking_ref,
            {
                "status": new_status,
                "updatedAt": now,
            }
        )

        if new_status == "completed":
            driver_ref = db.collection("drivers").document(driver_id)

            transaction.update(
                driver_ref,
                {
                    "isAvailable": True,
                    "currentBookingId": None,
                    "updatedAt": now,
                }
            )

        return {
            "bookingId": booking_id,
            "previousStatus": current_status,
            "status": new_status,
        }

    return update(transaction)