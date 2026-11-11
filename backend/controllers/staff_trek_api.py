
from flask import request
from flask_restful import Resource
from flask_security import auth_token_required, roles_required, current_user

from controllers.database import db
from controllers.models import Trek, Booking, TrekStaffAssignment
from controllers.redis_cache import clear_trek_cache


def get_assigned_trek(trek_id):
    trek = Trek.query.get(trek_id)

    if not trek:
        return None, ({"message": "Trek not found"}, 404)

    assignment = TrekStaffAssignment.query.filter_by(
        trek_id=trek_id,
        staff_id=current_user.id
    ).first()

    if not assignment:
        return None, ({"message": "Access denied"}, 403)

    return trek, None


class StaffTrekAPI(Resource):

    @auth_token_required
    @roles_required("staff")
    def get(self, trek_id):

        trek, error = get_assigned_trek(trek_id)

        if error:
            return error

        bookings = Booking.query.filter_by(
            trek_id=trek.id
        ).all()

        participants = []

        for booking in bookings:
            participants.append({
                "booking_id": booking.id,
                "user_id": booking.user_id,
                "name": booking.user.name,
                "email": booking.user.email,
                "phone": booking.user.phone,
                "booking_status": booking.status,
                "payment_status": booking.payment_status
            })

        return {
            "id": trek.id,
            "name": trek.name,
            "location": trek.location,
            "difficulty": trek.difficulty,
            "duration": trek.duration,
            "description": trek.description,
            "start_date": str(trek.start_date),
            "end_date": str(trek.end_date),
            "status": trek.status,
            "total_slots": trek.total_slots,
            "available_slots": trek.available_slots,
            "participants": participants
        }, 200

    @auth_token_required
    @roles_required("staff")
    def put(self, trek_id):

        trek, error = get_assigned_trek(trek_id)

        if error:
            return error

        data = request.get_json(silent=True) or {}

        if "total_slots" in data:

            try:
                new_total = int(data["total_slots"])
            except (ValueError, TypeError):
                return {"message": "Invalid slot count"}, 400

            booked = trek.total_slots - trek.available_slots

            if new_total < booked:
                return {
                    "message": "Total slots cannot be less than booked slots"
                }, 400

            if new_total < 1:
                return {"message": "Slots must be at least 1"}, 400

            trek.total_slots = new_total
            trek.available_slots = new_total - booked

        if "status" in data:

            new_status = str(data["status"]).lower()
            current_status = trek.status.lower()

            allowed = {
                "open": ["started"],
                "started": ["completed"],
                "completed": []
            }

            if new_status not in allowed.get(current_status, []):
                return {
                    "message": "Invalid trek status transition"
                }, 400

            trek.status = new_status.capitalize()

        db.session.commit()
        clear_trek_cache()

        return {"message": "Trek updated successfully"}, 200


class StaffParticipantAPI(Resource):

    @auth_token_required
    @roles_required("staff")
    def put(self, trek_id, booking_id):

        trek, error = get_assigned_trek(trek_id)

        if error:
            return error

        booking = Booking.query.filter_by(
            id=booking_id,
            trek_id=trek.id
        ).first()

        if not booking:
            return {"message": "Participant booking not found"}, 404

        data = request.get_json(silent=True) or {}

        new_status = data.get("status")

        if new_status not in ["booked", "cancelled"]:
            return {"message": "Invalid booking status"}, 400

        if booking.status.lower() == new_status:
            return {"message": "No changes required"}, 200

        if new_status == "cancelled":

            if booking.status.lower() != "booked":
                return {
                    "message": "Only active bookings can be cancelled"
                }, 400

            if trek.status.lower() != "open":
                return {
                    "message": "Cannot cancel bookings after trek has started"
                }, 400

            booking.status = "Cancelled"
            trek.available_slots += 1

        else:
            return {
                "message": "Cancelled bookings cannot be restored here"
            }, 400

        db.session.commit()
        clear_trek_cache()

        return {"message": "Participant updated successfully"}, 200

