import secrets

from datetime import datetime, timezone

from google.cloud.firestore_v1 import transactional

from app.firebase import get_db


ACTIVE_STATUSES = {
    "on_the_way",
    "arrived_at_pickup",
    "trip_started",
}


def save_driver_location(
    booking_id: str,
    driver_id: str,
    latitude: float,
    longitude: float,
    accuracy: float | None = None,
):
    db = get_db()

    booking_ref = db.collection("bookings").document(booking_id)
    driver_ref = db.collection("drivers").document(driver_id)
    location_ref = (
        db.collection("driver_locations").document(booking_id)
    )

    transaction = db.transaction()

    @transactional
    def save(transaction):
        booking_snapshot = booking_ref.get(
            transaction=transaction
        )

        if not booking_snapshot.exists:
            return {"error": "Booking not found"}

        booking = booking_snapshot.to_dict()

        if booking.get("driverId") != driver_id:
            return {"error": "You are not assigned to this booking"}

        if booking.get("status") not in ACTIVE_STATUSES:
            return {
                "error": "Location sharing is allowed only during an active trip"
            }

        driver_snapshot = driver_ref.get(
            transaction=transaction
        )

        if not driver_snapshot.exists:
            return {"error": "Driver not found"}

        recorded_at = datetime.now(timezone.utc)

        location_data = {
            "bookingId": booking_id,
            "driverId": driver_id,
            "latitude": latitude,
            "longitude": longitude,
            "accuracy": accuracy,
            "recordedAt": recorded_at,
        }

        transaction.set(location_ref, location_data)

        transaction.update(
            booking_ref,
            {
                "latestLocation": location_data,
                "locationUpdatedAt": recorded_at,
                "updatedAt": recorded_at,
            }
        )

        return {
            "message": "Location updated successfully",
            "bookingId": booking_id,
            "latitude": latitude,
            "longitude": longitude,
            "recordedAt": recorded_at,
        }

    return save(transaction)


def get_guest_tracking(token: str):
    db = get_db()

    booking_docs = list(
        db.collection("bookings")
        .where("tracking_token", "==", token)
        .limit(1)
        .stream()
    )

    if not booking_docs:
        return None

    booking_doc = booking_docs[0]
    booking = booking_doc.to_dict()

    driver_data = None
    driver_id = booking.get("driverId")

    if driver_id:
        driver_snapshot = (
            db.collection("drivers")
            .document(driver_id)
            .get()
        )

        if driver_snapshot.exists:
            driver = driver_snapshot.to_dict()
            driver_data = {
                "name": driver.get("name"),
                "phone": driver.get("phone"),
                "vehicleNumber": driver.get("vehicleNumber"),
            }

    location = booking.get("latestLocation")

    return {
        "bookingId": booking_doc.id,
        "reference": booking.get("reference"),
        "status": booking.get("status"),
        "pickup": booking.get("pickup"),
        "drop": booking.get("drop"),
        "driver": driver_data,
        "location": location,
    }