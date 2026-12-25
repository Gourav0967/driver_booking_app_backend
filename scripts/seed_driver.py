from datetime import datetime, timezone

from app.firebase import get_db


def seed_drivers():
    db = get_db()
    drivers_ref = db.collection("drivers")

    drivers = [
        {
            "id": "driver_001",
            "name": "Rahul Sharma",
            "phone": "+919000000001",
            "vehicleNumber": "MH12AB1234",
        },
        {
            "id": "driver_002",
            "name": "Amit Patil",
            "phone": "+919000000002",
            "vehicleNumber": "MH12CD5678",
        },
    ]

    for driver in drivers:
        driver_id = driver["id"]
        doc_ref = drivers_ref.document(driver_id)

        # Do not reset availability when the seed script runs again.
        if doc_ref.get().exists:
            print(f"Already exists: {driver_id}")
            continue

        driver["isAvailable"] = True
        driver["isActive"] = True
        driver["currentBookingId"] = None
        driver["createdAt"] = datetime.now(timezone.utc)
        driver["updatedAt"] = datetime.now(timezone.utc)

        doc_ref.set(driver)

        print(f"Created driver: {driver['name']}")

    print("Driver seeding completed.")


if __name__ == "__main__":
    seed_drivers()