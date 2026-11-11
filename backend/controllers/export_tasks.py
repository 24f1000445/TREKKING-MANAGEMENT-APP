
import csv
import os
import sys
from pathlib import Path

from celery_app import celery


@celery.task
def export_bookings(user_id):

    # Fix Flask app import for Celery worker
    backend_path = Path(__file__).resolve().parent.parent
    if str(backend_path) not in sys.path:
        sys.path.insert(0, str(backend_path))

    from app import app
    from controllers.models import Booking

    with app.app_context():

        # Create exports folder
        folder = os.path.join(app.instance_path, "exports")
        os.makedirs(folder, exist_ok=True)

        # CSV file for logged-in user
        filename = f"bookings_user_{user_id}.csv"
        path = os.path.join(folder, filename)

        # Fetch user's bookings
        bookings = Booking.query.filter_by(
            user_id=user_id
        ).all()

        # Generate CSV
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)

            writer.writerow([
                "User ID",
                "Booking ID",
                "Trek Name",
                "Location",
                "Start Date",
                "End Date",
                "Booking Date",
                "Status"
            ])

            for booking in bookings:
                writer.writerow([
                    booking.user_id,
                    booking.id,
                    booking.trek.name,
                    booking.trek.location,
                    str(booking.trek.start_date),
                    str(booking.trek.end_date),
                    str(booking.booking_date),
                    booking.status
                ])

        return filename
