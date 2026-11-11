from flask import Flask

from flask_security import Security

from flask_restful import Api

from flask_cors import CORS

from controllers.database import db
from controllers.config import Config
from controllers.user_datastore import user_datastore


def create_app():
    app=Flask(__name__)
    CORS(app,origins=["http://localhost:5173","http://127.0.0.1:5000"])
    app.config.from_object(Config)

    db.init_app(app)
    security = Security(app, user_datastore)

    api = Api(app, prefix='/api')

    with app.app_context():
        db.create_all()

        admin_role = user_datastore.find_or_create_role(name='admin', description='Administrator')
        user_role = user_datastore.find_or_create_role(name='user', description='Regular User')
        staff_role = user_datastore.find_or_create_role(name="staff",description="Trek Staff")

        if not user_datastore.find_user(email='admin@gmail.com'):
            user_datastore.create_user(
                name="Admin",
                email = "admin@gmail.com",
                password = "admin123",
                roles=[admin_role]
            )
        
        db.session.commit()

    return app,api



app,api= create_app()

@app.route('/')
def index():
    return {
        'message':"Welcome to the Flask Security API"
    },200

@app.route('/celery_example',methods=['GET'])
def celery_example():
    from celery_app import example_task
    example_task.delay()
    return{
        'message':"Celery task has been started"
    },200

from controllers.authentication import LoginAPI,LogoutAPI,RegisterAPI
from controllers.user_api import UserProfileAPI
from controllers.trek_crud_apis import TrekAPI,TrekDetailAPI,AssignStaffAPI
from controllers.staf_api import StaffAPI,StaffDetailAPI
from controllers.booking_api import BookingAPI
from controllers.admin_api import (AdminDashboardAPI,AdminUserAPI,AdminUserStatusAPI)
from controllers.staff_dashboard import StaffDashboardAPI
from controllers.staff_trek_api import StaffTrekAPI, StaffParticipantAPI
from controllers.models import Trek, TrekStaffAssignment
from controllers.export_api import (ExportBookingAPI,ExportStatusAPI,ExportDownloadAPI)
api.add_resource(LoginAPI ,'/login')
api.add_resource(LogoutAPI ,'/logout')
api.add_resource(RegisterAPI,'/register')
api.add_resource(TrekAPI,"/treks")
api.add_resource(TrekDetailAPI,"/treks/<int:trek_id>")
api.add_resource(StaffAPI, "/staff")
api.add_resource(StaffDetailAPI, "/staff/<int:staff_id>")
api.add_resource(AssignStaffAPI, "/treks/<int:trek_id>/assign-staff")
api.add_resource(StaffDashboardAPI, "/staff/dashboard")

api.add_resource(
    BookingAPI,
    "/bookings",
    "/bookings/<int:booking_id>",
    endpoint="booking_api"
)
api.add_resource(
    StaffTrekAPI,
    "/staff/treks/<int:trek_id>"
)

api.add_resource(
    StaffParticipantAPI,
    "/staff/treks/<int:trek_id>/participants/<int:booking_id>"
)

api.add_resource(UserProfileAPI,"/user/profile")
api.add_resource(AdminDashboardAPI,"/admin/dashboard")
api.add_resource(AdminUserAPI,"/admin/users")
api.add_resource(AdminUserStatusAPI,"/admin/users/<int:user_id>")
api.add_resource(
    ExportBookingAPI,
    "/bookings/export"
)

api.add_resource(
    ExportStatusAPI,
    "/bookings/export/status/<string:task_id>"
)

api.add_resource(
    ExportDownloadAPI,
    "/bookings/export/download/<string:task_id>"
)



if __name__=="__main__":
    app.run(debug=True)