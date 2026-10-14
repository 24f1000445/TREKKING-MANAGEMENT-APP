from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, current_user, utils

from controllers.models import User
from controllers.database import db


class UserProfileAPI(Resource):

    # GET USER PROFILE
    @auth_token_required
    def get(self):

        user = User.query.get(current_user.id)

        if not user:
            result = {
                "message": "User not found"
            }
            return make_response(jsonify(result), 404)

        result = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "active": user.active,
            "roles": [role.name for role in user.roles]
        }

        return make_response(jsonify(result), 200)


    # UPDATE USER PROFILE
    @auth_token_required
    def put(self):

        user = User.query.get(current_user.id)

        if not user:
            result = {
                "message": "User not found"
            }
            return make_response(jsonify(result), 404)

        data = request.get_json()

        if not data:
            result = {
                "message": "Profile details are required"
            }
            return make_response(jsonify(result), 400)

        name = data.get("name")
        email = data.get("email")
        phone = data.get("phone")
        password = data.get("password")

        # Name validation
        if name is not None:

            if not name.strip():
                result = {
                    "message": "Name cannot be empty"
                }
                return make_response(jsonify(result), 400)

            user.name = name

        # Email validation
        if email is not None:

            if not email.strip():
                result = {
                    "message": "Email cannot be empty"
                }
                return make_response(jsonify(result), 400)

            # Check whether another user already has this email
            existing_user = User.query.filter(User.email == email,User.id != user.id).first()

            if existing_user:
                result = {
                    "message": "Email already exists"
                }
                return make_response(jsonify(result), 400)

            user.email = email

        # Phone validation
        if phone is not None:

            if not phone.strip():
                result = {
                    "message": "Phone cannot be empty"
                }
                return make_response(jsonify(result), 400)

            user.phone = phone

        # Password validation
        if password is not None:
            if len(password) < 6:
                result = {
                    "message": "Password must contain at least 6 characters"
                }
                return make_response(jsonify(result), 400)
            user.password = utils.hash_password(password)
        db.session.commit()

        result = {
            "message": "Profile updated successfully",
            "user_details": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "active": user.active
            }
        }
        return make_response(jsonify(result), 200)