from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required, utils

from controllers.models import User, Role, StaffProfile
from controllers.user_datastore import user_datastore
from controllers.database import db



class StaffAPI(Resource):

    # GET ALL STAFF
    @auth_token_required
    @roles_required("admin")
    def get(self):

        staff_role = user_datastore.find_role("staff")

        if not staff_role:
            result = {
                "message": "Staff role not found"
            }
            return make_response(jsonify(result), 404)

        staff_users = User.query.filter(User.roles.any(id=staff_role.id)).all()

        result = []

        for staff in staff_users:

            staff_profile = StaffProfile.query.filter_by(user_id=staff.id).first()

            result.append({
                "id": staff.id,
                "name": staff.name,
                "email": staff.email,
                "phone": staff.phone,
                "active": staff.active,
                "experience": staff_profile.experience if staff_profile else 0,
                "specialization": staff_profile.specialization if staff_profile else None
            })

        return make_response(jsonify(result), 200)


    # CREATE STAFF
    @auth_token_required
    @roles_required("admin")
    def post(self):

        data = request.get_json()

        if not data:
            result = {
                "message": "Staff details are required"
            }
            return make_response(jsonify(result), 400)

        name = data.get("name")
        email = data.get("email")
        password = data.get("password")
        phone = data.get("phone")
        experience = data.get("experience", 0)
        specialization = data.get("specialization")

        if not name or not email or not password:
            result = {
                "message": "Name, email and password are required"
            }
            return make_response(jsonify(result), 400)

        # Check if user already exists
        existing_user = user_datastore.find_user(email=email)

        if existing_user:
            result = {
                "message": "User with this email already exists"
            }
            return make_response(jsonify(result), 400)

        # Find staff role
        staff_role = user_datastore.find_role("staff")

        if not staff_role:
            result = {
                "message": "Staff role not found"
            }
            return make_response(jsonify(result), 404)

        # Create User
        staff_user = user_datastore.create_user(
            name=name,
            email=email,
            password=utils.hash_password(password),
            phone=phone,
            roles=[staff_role]
        )

        db.session.commit()

        # Create StaffProfile
        staff_profile = StaffProfile(
            user_id=staff_user.id,
            experience=experience,
            specialization=specialization
        )

        db.session.add(staff_profile)

        db.session.commit()

        result = {
            "message": "Staff created successfully",
            "staff_id": staff_user.id
        }

        return make_response(jsonify(result), 201)


class StaffDetailAPI(Resource):

    # GET STAFF BY ID
    @auth_token_required
    @roles_required("admin")
    def get(self, staff_id):

        staff = User.query.get(staff_id)

        if not staff:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        # Check that this user is actually a staff member
        staff_role = user_datastore.find_role("staff")

        if not staff_role or staff_role not in staff.roles:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        staff_profile = StaffProfile.query.filter_by(
            user_id=staff.id
        ).first()

        result = {
            "id": staff.id,
            "name": staff.name,
            "email": staff.email,
            "phone": staff.phone,
            "active": staff.active,
            "experience": staff_profile.experience if staff_profile else 0,
            "specialization": staff_profile.specialization if staff_profile else None
        }

        return make_response(jsonify(result), 200)


    # UPDATE STAFF
    @auth_token_required
    @roles_required("admin")
    def put(self, staff_id):

        staff = User.query.get(staff_id)

        if not staff:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        # Check that this user is actually a staff member
        staff_role = user_datastore.find_role("staff")

        if not staff_role or staff_role not in staff.roles:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        data = request.get_json()

        if not data:
            result = {
                "message": "Staff details are required"
            }
            return make_response(jsonify(result), 400)

        name = data.get("name")
        email = data.get("email")
        phone = data.get("phone")
        password = data.get("password")
        experience = data.get("experience")
        specialization = data.get("specialization")
        active = data.get("active")

        # Update User fields
        if name:
            staff.name = name

        if email:
            # Check whether another user already has this email
            existing_user = User.query.filter(
                User.email == email,
                User.id != staff.id
            ).first()

            if existing_user:
                result = {
                    "message": "Email already exists"
                }
                return make_response(jsonify(result), 400)

            staff.email = email

        if phone:
            staff.phone = phone

        if password:
            staff.password = utils.hash_password(password)

        if active is not None:
            staff.active = active

        # Get StaffProfile
        staff_profile = StaffProfile.query.filter_by(
            user_id=staff.id
        ).first()

        # If profile does not exist, create it
        if not staff_profile:
            staff_profile = StaffProfile(
                user_id=staff.id
            )
            db.session.add(staff_profile)

        # Update StaffProfile fields
        if experience is not None:
            staff_profile.experience = experience

        if specialization:
            staff_profile.specialization = specialization

        db.session.commit()

        result = {
            "message": "Staff updated successfully"
        }

        return make_response(jsonify(result), 200)


    # DELETE STAFF
    @auth_token_required
    @roles_required("admin")
    def delete(self, staff_id):

        staff = User.query.get(staff_id)

        if not staff:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        # Check that this user is actually a staff member
        staff_role = user_datastore.find_role("staff")

        if not staff_role or staff_role not in staff.roles:
            result = {
                "message": "Staff not found"
            }
            return make_response(jsonify(result), 404)

        staff_profile = StaffProfile.query.filter_by(
            user_id=staff.id
        ).first()

        # Delete StaffProfile first
        if staff_profile:
            db.session.delete(staff_profile)

        # Remove roles
        staff.roles = []

        # Delete User
        db.session.delete(staff)

        db.session.commit()

        result = {
            "message": "Staff deleted successfully"
        }

        return make_response(jsonify(result), 200)


