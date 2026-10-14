from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required

from controllers.models import Trek , User
from controllers.database import db
from controllers.user_datastore import user_datastore

from datetime import datetime

class TrekAPI(Resource):

    #get all treks
    @auth_token_required
    def get(self):
        treks=Trek.query.all()

        result=[]

        for trek in treks:
            result.append({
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
                "staff_id": trek.staff_id
            })

        return make_response(jsonify(result),200)


    #create trek

    @auth_token_required
    @roles_required('admin')
    def post(self):
        data=request.get_json()
        if not data:
            result={
                "message":"Trek details are required"
            }

            return make_response(jsonify(result),400)

        name = data.get("name")
        location = data.get("location")
        description = data.get("description")
        difficulty = data.get("difficulty")
        duration = data.get("duration")
        total_slots = data.get("total_slots")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        if not name or not location or not difficulty:

            result = {
                "message": "Name, location and difficulty are required"
            }

            return make_response(jsonify(result),400)
        
        if duration is None or total_slots is None:

            result = {
                "message": "Duration and total slots are required"
            }

            return make_response(jsonify(result),400)
        
        if not start_date or not end_date:

            result = {
                "message": "Start date and end date are required"
            }

            return make_response(jsonify(result),400)
        
        if difficulty not in ["Easy", "Moderate", "Hard"]:

            result = {
                "message": "Difficulty must be Easy, Moderate or Hard"
            }

            return make_response(jsonify(result),400)


        # Convert dates
        try:

            start_date = datetime.strptime(
                start_date,
                "%Y-%m-%d"
            ).date()

            end_date = datetime.strptime(
                end_date,
                "%Y-%m-%d"
            ).date()

        except ValueError:

            result = {
                "message": "Date must be in YYYY-MM-DD format"
            }

            return make_response(jsonify(result),400)

        if end_date < start_date:

            result = {
                "message": "End date cannot be before start date"
            }

            return make_response(jsonify(result),400)

        # Create trek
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
            status="Pending"
        )

        db.session.add(trek)
        db.session.commit()

        result = {
            "message": "Trek created successfully",
            "trek_id": trek.id
        }

        return make_response(jsonify(result),201)



class TrekDetailAPI(Resource):

    #get one trek

    @auth_token_required
    def get(self,trek_id):
        trek=Trek.query.get(trek_id)

        if not trek:
            result={
                "message":"Trek not found"
            }
            return make_response(jsonify(result),404)

        result = {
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
            "staff_id": trek.staff_id
        }

        return make_response(jsonify(result),200)

    #update trek

    @auth_token_required
    @roles_required("admin")

    def put(self,trek_id):
        trek=Trek.query.get(trek_id)

        if not trek:
            result={
                "message":"Trek not found"
            }
            return make_response(jsonify(result),404)

        data=request.get_json()

        if not data:
            result={
            "message":"Trek details are required"
            }
            return make_response(jsonify(result),400)


        name = data.get("name")
        location = data.get("location")
        description = data.get("description")
        difficulty = data.get("difficulty")
        duration = data.get("duration")
        total_slots = data.get("total_slots")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        status = data.get("status")


        if name:
            trek.name = name

        if location:
            trek.location = location

        if description:
            trek.description = description

        if difficulty:

            if difficulty not in ["Easy", "Moderate", "Hard"]:

                result = {
                    "message": "Invalid difficulty"
                }

                return make_response(jsonify(result),400)
            trek.difficulty = difficulty

        if duration:
            trek.duration = duration

        if total_slots:

            trek.total_slots = total_slots

            if trek.available_slots > total_slots:
                trek.available_slots = total_slots

        if start_date:

            try:

                trek.start_date = datetime.strptime(
                    start_date,
                    "%Y-%m-%d"
                ).date()

            except ValueError:

                result = {
                    "message": "Start date must be YYYY-MM-DD"
                }

                return make_response(jsonify(result),400)

            
        if end_date:

            try:

                trek.end_date = datetime.strptime(
                    end_date,
                    "%Y-%m-%d"
                ).date()

            except ValueError:

                result = {
                    "message": "End date must be YYYY-MM-DD"
                }

                return make_response(jsonify(result),400)
            
        if status:

            if status not in [
                "Pending",
                "Approved",
                "Open",
                "Closed",
                "Completed"
            ]:

                result = {
                    "message": "Invalid trek status"
                }

                return make_response(jsonify(result),400)

            trek.status = status

        db.session.commit()

        result = {
            "message": "Trek updated successfully"
        }

        return make_response(jsonify(result),200)

    

    @auth_token_required
    @roles_required("admin")
    def delete(self,trek_id):

        trek=Trek.query.get(trek_id)

        if not trek:
            result={
                "message":"trek not found"
            }
            return make_response(jsonify(result),404)

        
        db.session.delete(trek)
        db.session.commit()

        result={
            "message":"Trek deleted Successful"
        }
        return make_response(jsonify(result),200)


class AssignStaffAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, trek_id):

        trek = Trek.query.get(trek_id)

        if not trek:
            result = {
                "message": "Trek not found"
            }
            return make_response(jsonify(result), 404)

        data = request.get_json()

        if not data:
            result = {
                "message": "Staff details are required"
            }
            return make_response(jsonify(result), 400)

        staff_id = data.get("staff_id")

        if not staff_id:
            result = {
                "message": "Staff ID is required"
            }
            return make_response(jsonify(result), 400)

        staff =User.query.get(staff_id)

        if not staff:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        staff_role = user_datastore.find_role("staff")

        if not staff_role or staff_role not in staff.roles:
            result = {
                "message": "Selected user is not a staff member"
            }
            return make_response(jsonify(result), 400)

        trek.staff_id = staff_id

        db.session.commit()

        result = {
            "message": "Staff assigned to trek successfully",
            "trek_id": trek.id,
            "staff_id": staff.id
        }

        return make_response(jsonify(result), 200)    


