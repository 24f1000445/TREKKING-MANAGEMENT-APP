
from datetime import datetime, date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import sys
from html import escape

from celery_app import celery


@celery.task
def send_monthly_report():

    backend_path = str(Path(__file__).resolve().parent.parent)

    if backend_path not in sys.path:
        sys.path.insert(0, backend_path)

    from app import app
    from controllers.models import Trek, Booking, User
    from mail import send_email

    # Previous calendar month (India time)
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    first_day = today.replace(day=1)
    last_month_end = first_day - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)

    with app.app_context():

        # Completed treks conducted last month
        treks = Trek.query.filter(
            Trek.end_date >= last_month_start,
            Trek.end_date <= last_month_end,
            db_func_lower(Trek.status) == "completed"
        ).all()

        total_treks = len(treks)

        trek_ids = [trek.id for trek in treks]

        # Participants in those completed treks
        bookings = Booking.query.filter(
            Booking.trek_id.in_(trek_ids),
            db_func_lower(Booking.status) != "cancelled"
        ).all() if trek_ids else []

        # Unique participating users
        total_users = len(set(b.user_id for b in bookings))

        # Count bookings for each trek
        participation = {}

        for booking in bookings:
            participation[booking.trek_id] = (
                participation.get(booking.trek_id, 0) + 1
            )

        popular_treks = sorted(
            treks,
            key=lambda trek: participation.get(trek.id, 0),
            reverse=True
        )[:5]

        rows = ""

        for trek in popular_treks:
            count = participation.get(trek.id, 0)

            rows += f"""
            <tr>
                <td>{escape(trek.name)}</td>
                <td>{escape(trek.location)}</td>
                <td>{count}</td>
            </tr>
            """

        if not rows:
            rows = """
            <tr>
                <td colspan="3">No completed treks last month</td>
            </tr>
            """

        month_name = last_month_start.strftime("%B %Y")

        html = f"""
        <html>
        <body style="font-family:Arial,sans-serif;color:#222;">

            <h2 style="color:#073B3A;">
                TrekMate - Monthly Activity Report
            </h2>

            <p><b>Reporting Month:</b> {month_name}</p>

            <h3>Activity Summary</h3>

            <p><b>Treks Conducted:</b> {total_treks}</p>
            <p><b>Users Participated:</b> {total_users}</p>

            <h3>Popular Treks</h3>

            <table border="1" cellpadding="10"
                   cellspacing="0"
                   style="border-collapse:collapse;">
                <tr style="background-color:#073B3A;color:white;">
                    <th>Trek Name</th>
                    <th>Location</th>
                    <th>Participants</th>
                </tr>
                {rows}
            </table>

            <p>Regards,<br>TrekMate Team</p>

        </body>
        </html>
        """

        # Find pre-existing admin by role
        admin = User.query.filter(
            User.roles.any(name="admin")
        ).first()

        if not admin:
            return {"status": "FAILED", "reason": "Admin not found"}

        success = send_email(
            admin.email,
            f"TrekMate Monthly Report - {month_name}",
            html,
            html=True
        )

        return {
            "status": "SUCCESS" if success else "FAILED",
            "month": month_name,
            "treks": total_treks,
            "participants": total_users,
            "email_sent": success
        }


def db_func_lower(column):
    from sqlalchemy import func
    return func.lower(column)
