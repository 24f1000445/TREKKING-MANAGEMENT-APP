
from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required

from controllers.models import User, Role, Trek, Booking
from controllers.database import db
from controllers.user_datastore import user_datastore


# ==============================
# ADMIN DASHBOARD
# ==============================

class AdminDashboardAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        # Total treks
        total_treks = Trek.query.count()

        # Total trekkers
        trekker_role = user_datastore.find_role("user")

        if trekker_role:
            total_users = User.query.filter(
                User.roles.any(id=trekker_role.id)
            ).count()
        else:
            total_users = 0

        # Total staff
        staff_role = user_datastore.find_role("staff")

        if staff_role:
            total_staff = User.query.filter(
                User.roles.any(id=staff_role.id)
            ).count()
        else:
            total_staff = 0

        # Total bookings
        total_bookings = Booking.query.count()

        result = {
            "total_treks": total_treks,
            "total_users": total_users,
            "total_staff": total_staff,
            "total_bookings": total_bookings
        }

        return make_response(jsonify(result), 200)


# ==============================
# MANAGE USERS - GET ALL USERS
# ==============================

class AdminUserAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def get(self):

        role = request.args.get("role")
        search = request.args.get("search")

        query = User.query

        # Filter by role
        if role:

            if role not in ["user", "staff"]:
                result = {
                    "message": "Role must be user or staff"
                }
                return make_response(jsonify(result), 400)

            selected_role = user_datastore.find_role(role)

            if not selected_role:
                result = {
                    "message": "Role not found"
                }
                return make_response(jsonify(result), 404)

            query = query.filter(
                User.roles.any(id=selected_role.id)
            )

        # Search by name or email
        if search:

            query = query.filter(
                (User.name.ilike("%" + search + "%")) |
                (User.email.ilike("%" + search + "%"))
            )

        users = query.all()

        result = []

        for user in users:

            user_roles = [role.name for role in user.roles]

            # Do not show admin
            if "admin" in user_roles:
                continue

            # Count bookings of each user
            total_bookings = Booking.query.filter_by(
                user_id=user.id
            ).count()

            result.append({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "roles": user_roles,
                "active": user.active,
                "total_bookings": total_bookings
            })

        return make_response(jsonify(result), 200)


# ==============================
# ACTIVATE / DEACTIVATE USER
# ==============================

class AdminUserStatusAPI(Resource):

    @auth_token_required
    @roles_required("admin")
    def put(self, user_id):

        user = User.query.get(user_id)

        if not user:
            result = {
                "message": "User not found"
            }
            return make_response(jsonify(result), 404)

        user_roles = [role.name for role in user.roles]

        # Admin account cannot be changed
        if "admin" in user_roles:
            result = {
                "message": "Admin account cannot be deactivated"
            }
            return make_response(jsonify(result), 400)

        data = request.get_json(silent=True)

        if not data:
            result = {
                "message": "Status details are required"
            }
            return make_response(jsonify(result), 400)

        active = data.get("active")

        if active is None:
            result = {
                "message": "Active status is required"
            }
            return make_response(jsonify(result), 400)

        if not isinstance(active, bool):
            result = {
                "message": "Active must be true or false"
            }
            return make_response(jsonify(result), 400)

        # Update user status
        user.active = active

        db.session.commit()

        if active:
            message = "User activated successfully"
        else:
            message = "User deactivated successfully"

        result = {
            "message": message,
            "user_id": user.id,
            "active": user.active
        }

        return make_response(jsonify(result), 200)
