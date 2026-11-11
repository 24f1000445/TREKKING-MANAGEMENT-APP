from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, current_user,roles_required

from controllers.models import Booking, Trek,User,Role
from controllers.database import db
from controllers.models import TrekStaffAssignment
from controllers.redis_cache import clear_trek_cache



class BookingAPI(Resource):

    @auth_token_required
    def post(self):

        data = request.get_json()

        if not data:
            result = {
                "message": "Booking details are required"
            }
            return make_response(jsonify(result), 400)

        trek_id = data.get("trek_id")

        if not trek_id:
            result = {
                "message": "Trek ID is required"
            }
            return make_response(jsonify(result), 400)

        # Find trek
        trek = Trek.query.get(trek_id)

        if not trek:
            result = {
                "message": "Trek not found"
            }
            return make_response(jsonify(result), 404)

        # Check whether trek is open
        if trek.status != "Open":
            result = {
                "message": "This trek is not open for booking"
            }
            return make_response(jsonify(result), 400)

        # Check available slots
        if trek.available_slots <= 0:
            result = {
                "message": "No slots available for this trek"
            }
            return make_response(jsonify(result), 400)

        # Check duplicate booking
        existing_booking = Booking.query.filter_by(
            user_id=current_user.id,
            trek_id=trek_id
        ).first()

        if existing_booking:
            result = {
                "message": "You have already booked this trek"
            }
            return make_response(jsonify(result), 400)

        # Create booking
        booking = Booking(
            user_id=current_user.id,
            trek_id=trek_id,
            status="Booked",
            payment_status="Pending"
        )

        db.session.add(booking)

        # Reduce available slots
        trek.available_slots = trek.available_slots - 1

        db.session.commit()
        clear_trek_cache()

        result = {
            "message": "Trek booked successfully",
            "booking_id": booking.id,
            "trek_id": trek.id,
            "user_id": current_user.id,
            "status": booking.status,
            "payment_status": booking.payment_status
        }

        return make_response(jsonify(result), 201)


    @auth_token_required
    def get(self):

        bookings = Booking.query.filter_by(user_id=current_user.id).all()

        result = []

        for booking in bookings:

            result.append({
                "booking_id": booking.id,
                "trek_id": booking.trek_id,
                "trek_name": booking.trek.name,
                "location": booking.trek.location,
                "start_date": str(booking.trek.start_date),
                "end_date": str(booking.trek.end_date),
                "booking_date": str(booking.booking_date),
                "status": booking.status,
                "payment_status": booking.payment_status
            })

        return make_response(jsonify(result), 200)


    @auth_token_required
    def put(self, booking_id):

        booking = Booking.query.get(booking_id)

        if not booking:
            result = {
                "message": "Booking not found"
            }
            return make_response(jsonify(result), 404)

        # Check whether this booking belongs to logged-in user
        if booking.user_id != current_user.id:
            result = {
                "message": "You can only cancel your own booking"
            }
            return make_response(jsonify(result), 403)

        # Check whether booking is already cancelled
        if booking.status == "Cancelled":
            result = {
                "message": "Booking is already cancelled"
            }
            return make_response(jsonify(result), 400)

        # Check whether booking is completed
        if booking.status == "Completed":
            result = {
                "message": "Completed booking cannot be cancelled"
            }
            return make_response(jsonify(result), 400)

        #Change booking status
        booking.status = "Cancelled"

        # Restore one available slot
        trek = booking.trek

        if trek.available_slots < trek.total_slots:
            trek.available_slots = trek.available_slots + 1

        db.session.commit()
        clear_trek_cache()

        result = {
            "message": "Booking cancelled successfully",
            "booking_id": booking.id,
            "status": booking.status,
            "available_slots": trek.available_slots
        }

        return make_response(jsonify(result), 200)



class StaffParticipantsAPI(Resource):

    @auth_token_required
    @roles_required("staff")
    def get(self, trek_id):

        trek = Trek.query.get(trek_id)

        if not trek:
            return make_response(jsonify({
                "message": "Trek not found"
            }), 404)

        # Check that this trek is assigned to logged-in staff
        assignment = TrekStaffAssignment.query.filter_by(
            trek_id=trek_id,
            staff_id=current_user.id).first()

        if not assignment:
            return make_response(jsonify({
                "message": "You are not assigned to this trek"
            }), 403)

        bookings = Booking.query.filter_by(trek_id=trek_id,status="Booked").all()

        result = []

        for booking in bookings:

            user = User.query.get(booking.user_id)

            result.append({
                "user_id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "booking_id": booking.id,
                "booking_date": booking.booking_date.isoformat(),
                "booking_status": booking.status
            })

        return make_response(jsonify({
            "trek_id": trek.id,
            "trek_name": trek.name,
            "participants": result
        }), 200)