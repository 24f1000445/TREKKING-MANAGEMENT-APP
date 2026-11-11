from controllers.database import db
from flask_security import UserMixin,RoleMixin
from datetime import datetime




class Role(db.Model,RoleMixin):
    __tablename__="roles"

    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(50),unique=True,nullable=False)
    description=db.Column(db.String(200))



class User(db.Model,UserMixin):
    __tablename__='users'

    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(120),unique=True,nullable=False)
    password=db.Column(db.String(255),nullable=False)
    phone=db.Column(db.String(20))
    active=db.Column(db.Boolean,default=True)

    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    fs_token_uniquifier = db.Column(db.String(255),unique=True,nullable=True)

    
    roles = db.relationship(
        "Role",
        secondary="user_roles",
        backref="users"
    )
    bookings=db.relationship("Booking",backref="user",lazy=True)




class UserRoles(db.Model):
    __tablename__ = "user_roles"

    id = db.Column(db.Integer,primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('users.id'))
    role_id = db.Column(db.Integer,db.ForeignKey('roles.id'))



class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100),nullable=False)
    location = db.Column(db.String(100),nullable=False)
    description = db.Column(db.Text)
    difficulty = db.Column(db.String(20),nullable=False)
    duration = db.Column(db.Integer,nullable=False)
    total_slots = db.Column(db.Integer,nullable=False)
    available_slots = db.Column(db.Integer,nullable=False)
    start_date = db.Column(db.Date,nullable=False)
    end_date = db.Column(db.Date,nullable=False)
    status = db.Column(db.String(20),default="pending")
    staff_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=True)
    staff = db.relationship("User",foreign_keys=[staff_id],backref="assigned_treks")
    bookings = db.relationship("Booking",backref="trek",lazy=True)




class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer,primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    trek_id = db.Column(db.Integer,db.ForeignKey("treks.id"),nullable=False)
    booking_date = db.Column(db.DateTime,default=datetime.utcnow)
    status = db.Column(db.String(20),default="booked")
    payment_status = db.Column(db.String(20),default="pending")

    # Prevent same user from booking same trek twice
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "trek_id",
            name="unique_user_trek"
        ),
    )




class StaffProfile(db.Model):
    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer,primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey("users.id"),unique=True,nullable=False)

    experience = db.Column(db.Integer, default=0)
    specialization = db.Column(db.String(100))

    user = db.relationship(
        "User",backref=db.backref("staff_profile",uselist=False))


class TrekStaffAssignment(db.Model):
    __tablename__ = "trek_staff_assignments"

    id = db.Column(db.Integer, primary_key=True)

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint(
            "trek_id",
            "staff_id",
            name="unique_trek_staff"
        ),
    )
