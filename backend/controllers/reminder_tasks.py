
from datetime import date, timedelta
from pathlib import Path
import sys

from celery_app import celery


@celery.task
def send_trek_reminders():

    # Make backend folder available to Celery
    backend_path = str(Path(__file__).resolve().parent.parent)

    if backend_path not in sys.path:
        sys.path.insert(0, backend_path)

    from app import app
    from controllers.models import Trek, Booking
    from mail import send_email

    tomorrow = date.today() + timedelta(days=1)

    sent = 0
    failed = 0

    with app.app_context():

        treks = Trek.query.filter_by(
            start_date=tomorrow
        ).all()

        for trek in treks:

            if trek.status.lower() not in ["open", "started"]:
                continue

            bookings = Booking.query.filter_by(
                trek_id=trek.id
            ).all()

            for booking in bookings:

                if booking.status.lower() != "booked":
                    continue

                user = booking.user

                if not user or not user.email:
                    continue

                subject = f"TrekMate Reminder - {trek.name}"

                body = f"""
Hello {user.name},

Your trek is starting tomorrow!

Trek: {trek.name}
Location: {trek.location}
Start Date: {trek.start_date}
End Date: {trek.end_date}

Please be prepared and arrive on time.

Regards,
TrekMate Team
"""

                if send_email(user.email, subject, body):
                    sent += 1
                else:
                    failed += 1

    print(f"Daily reminders: {sent} sent, {failed} failed")

    return {
        "sent": sent,
        "failed": failed
    }
