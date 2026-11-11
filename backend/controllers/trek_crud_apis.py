
from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required

from controllers.models import Trek, User, TrekStaffAssignment, Booking
from controllers.database import db
from controllers.user_datastore import user_datastore
from controllers.redis_cache import (get_cached_treks,set_cached_treks,clear_trek_cache)

from datetime import datetime


def trek_data(trek):
    assignments = TrekStaffAssignment.query.filter_by(
        trek_id=trek.id
    ).all()

    return {
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "description": trek.description,
        "difficulty": trek.difficulty,
        "duration": trek.duration,
        "total_slots": trek.total_slots,
        "available_slots": trek.available_slots,
        "start_date": str(trek.start_date),
        "end_date": str(trek.end_date),
        "status": trek.status,
        "staff_id": trek.staff_id,
        "staff_ids": [a.staff_id for a in assignments]
    }


class TrekAPI(Resource):

    @auth_token_required
    def get(self):
        cached = get_cached_treks()

        if cached is not None:
            print("Treks loaded from Redis")
            return make_response(jsonify(cached), 200)

        treks = Trek.query.all()
        data = [trek_data(trek) for trek in treks]

        set_cached_treks(data)

        print("Treks loaded from SQLite")
        return make_response(jsonify(data), 200)

    @auth_token_required
    @roles_required("admin")
    def post(self):
        data = request.get_json(silent=True) or {}

        name = data.get("name")
        location = data.get("location")
        description = data.get("description")
        difficulty = data.get("difficulty")
        duration = data.get("duration")
        total_slots = data.get("total_slots")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        if not name or not location or not difficulty:
            return {"message": "Name, location and difficulty are required"}, 400

        if duration is None or total_slots is None:
            return {"message": "Duration and total slots are required"}, 400

        if not start_date or not end_date:
            return {"message": "Start date and end date are required"}, 400

        if difficulty not in ["Easy", "Moderate", "Hard"]:
            return {"message": "Invalid difficulty"}, 400

        try:
            start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return {"message": "Date must be YYYY-MM-DD"}, 400

        if end_date < start_date:
            return {"message": "End date cannot be before start date"}, 400

        trek = Trek(
            name=name,
            location=location,
            description=description,
            difficulty=difficulty,
            duration=duration,
            total_slots=total_slots,
            available_slots=total_slots,
            start_date=start_date,
            end_date=end_date,
            status="Open"
        )

        db.session.add(trek)
        db.session.commit()
        clear_trek_cache()

        return {
            "message": "Trek created successfully",
            "trek_id": trek.id
        }, 201


class TrekDetailAPI(Resource):

    @auth_token_required
    def get(self, trek_id):
        trek = Trek.query.get(trek_id)

        if not trek:
            return {"message": "Trek not found"}, 404

        return make_response(jsonify(trek_data(trek)), 200)

    @auth_token_required
    @roles_required("admin")
    def put(self, trek_id):
        trek = Trek.query.get(trek_id)

        if not trek:
            return {"message": "Trek not found"}, 404

        data = request.get_json(silent=True) or {}

        if not data:
            return {"message": "Trek details are required"}, 400

        if data.get("name"):
            trek.name = data["name"]

        if data.get("location"):
            trek.location = data["location"]

        if data.get("description"):
            trek.description = data["description"]

        if data.get("difficulty"):
            if data["difficulty"] not in ["Easy", "Moderate", "Hard"]:
                return {"message": "Invalid difficulty"}, 400
            trek.difficulty = data["difficulty"]

        if data.get("duration"):
            trek.duration = data["duration"]

        if data.get("total_slots"):
            new_total = int(data["total_slots"])
            booked = trek.total_slots - trek.available_slots

            if new_total < booked:
                return {"message": "Slots cannot be less than booked slots"}, 400

            trek.total_slots = new_total
            trek.available_slots = new_total - booked

        if data.get("start_date"):
            try:
                trek.start_date = datetime.strptime(
                    data["start_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                return {"message": "Invalid start date"}, 400

        if data.get("end_date"):
            try:
                trek.end_date = datetime.strptime(
                    data["end_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                return {"message": "Invalid end date"}, 400

        if trek.end_date < trek.start_date:
            return {"message": "End date cannot be before start date"}, 400

        if "status" in data:
            if data["status"] not in ["Open", "Closed"]:
                return {"message": "Status must be Open or Closed"}, 400
            trek.status = data["status"]

        db.session.commit()
        clear_trek_cache()

        return {"message": "Trek updated successfully"}, 200

    @auth_token_required
    @roles_required("admin")
    def delete(self, trek_id):
        trek = Trek.query.get(trek_id)

        if not trek:
            return {"message": "Trek not found"}, 404

        # Remove staff assignments
        TrekStaffAssignment.query.filter_by(
            trek_id=trek_id
        ).delete()

        db.session.delete(trek)
        db.session.commit()
        clear_trek_cache()

        return {"message": "Trek deleted successfully"}, 200


class AssignStaffAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, trek_id):
        trek = Trek.query.get(trek_id)

        if not trek:
            return {"message": "Trek not found"}, 404

        data = request.get_json(silent=True) or {}
        staff_id = data.get("staff_id")

        if not staff_id:
            return {"message": "Staff ID is required"}, 400

        staff = User.query.get(staff_id)

        if not staff:
            return {"message": "Staff not found"}, 404

        staff_role = user_datastore.find_role("staff")

        if not staff_role or staff_role not in staff.roles:
            return {"message": "Selected user is not staff"}, 400

        if not staff.active:
            return {"message": "Staff is inactive"}, 400

        existing = TrekStaffAssignment.query.filter_by(
            trek_id=trek_id,
            staff_id=staff.id
        ).first()

        if existing:
            return {
                "message": "Staff already assigned",
                "staff_ids": [
                    a.staff_id for a in TrekStaffAssignment.query.filter_by(
                        trek_id=trek_id
                    ).all()
                ]
            }, 200

        count = TrekStaffAssignment.query.filter_by(
            trek_id=trek_id
        ).count()

        if count >= 2:
            return {"message": "Maximum 2 staff allowed per trek"}, 400

        assignment = TrekStaffAssignment(
            trek_id=trek_id,
            staff_id=staff.id
        )

        db.session.add(assignment)

        # Keep old staff_id for compatibility
        if trek.staff_id is None:
            trek.staff_id = staff.id

        db.session.commit()
        clear_trek_cache()

        return {
            "message": "Staff assigned successfully",
            "trek_id": trek_id,
            "staff_id": staff.id
        }, 200

    @auth_token_required
    @roles_required("admin")
    def delete(self, trek_id):
        trek = Trek.query.get(trek_id)

        if not trek:
            return {"message": "Trek not found"}, 404

        data = request.get_json(silent=True) or {}
        staff_id = data.get("staff_id")

        if not staff_id:
            return {"message": "Staff ID is required"}, 400

        assignment = TrekStaffAssignment.query.filter_by(
            trek_id=trek_id,
            staff_id=staff_id
        ).first()

        if not assignment:
            return {"message": "Assignment not found"}, 404

        db.session.delete(assignment)
        db.session.flush()

        # Update legacy staff_id after removing staff
        remaining = TrekStaffAssignment.query.filter_by(
            trek_id=trek_id
        ).first()

        trek.staff_id = remaining.staff_id if remaining else None

        db.session.commit()
        clear_trek_cache()

        return {"message": "Staff removed successfully"}, 200
 


