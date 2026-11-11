
from flask_restful import Resource
from flask import jsonify, make_response
from flask_security import auth_token_required, roles_required, current_user

from controllers.models import Trek, Booking, TrekStaffAssignment


class StaffDashboardAPI(Resource):

    @auth_token_required
    @roles_required("staff")
    def get(self):

        # Get treks assigned to this staff member
        assigned_treks = Trek.query.join(
            TrekStaffAssignment,
            Trek.id == TrekStaffAssignment.trek_id
        ).filter(
            TrekStaffAssignment.staff_id == current_user.id
        ).all()

        total_treks = len(assigned_treks)
        open_treks = 0
        completed_treks = 0
        total_participants = 0

        result_treks = []

        for trek in assigned_treks:

            if trek.status.lower() == "open":
                open_treks += 1

            if trek.status.lower() == "completed":
                completed_treks += 1

            participants = Booking.query.filter(
                Booking.trek_id == trek.id,
                Booking.status.ilike("booked")
            ).count()

            total_participants += participants

            result_treks.append({
                "id": trek.id,
                "name": trek.name,
                "location": trek.location,
                "description": trek.description,
                "difficulty": trek.difficulty,
                "duration": trek.duration,
                "start_date": str(trek.start_date),
                "end_date": str(trek.end_date),
                "total_slots": trek.total_slots,
                "available_slots": trek.available_slots,
                "status": trek.status,
                "participants": participants
            })

        result = {
            "total_treks": total_treks,
            "open_treks": open_treks,
            "completed_treks": completed_treks,
            "total_participants": total_participants,
            "treks": result_treks
        }

        return make_response(jsonify(result), 200)
