import os

from flask import send_file
from flask_restful import Resource
from flask_security import auth_token_required, current_user
from celery.result import AsyncResult

from celery_app import celery
from controllers.export_tasks import export_bookings


class ExportBookingAPI(Resource):

    @auth_token_required
    def post(self):
        task = export_bookings.delay(current_user.id)

        return {
            "message": "CSV export started",
            "task_id": task.id
        }, 202


class ExportStatusAPI(Resource):

    @auth_token_required
    def get(self, task_id):
        task = AsyncResult(task_id, app=celery)

        if task.state == "FAILURE":
            return {"status": "FAILURE"}, 500

        if not task.ready():
            return {"status": "PENDING"}, 200

        expected_filename = f"bookings_user_{current_user.id}.csv"

        if task.result != expected_filename:
            return {"message": "Access denied"}, 403

        return {
            "status": "SUCCESS",
            "download_url": f"/api/bookings/export/download/{task_id}"
        }, 200


class ExportDownloadAPI(Resource):

    @auth_token_required
    def get(self, task_id):
        task = AsyncResult(task_id, app=celery)

        expected_filename = f"bookings_user_{current_user.id}.csv"

        if not task.successful() or task.result != expected_filename:
            return {"message": "File unavailable"}, 404

        from flask import current_app

        path = os.path.join(
            current_app.instance_path,
            "exports",
            expected_filename
        )

        if not os.path.isfile(path):
            return {"message": "File not found"}, 404

        return send_file(
            path,
            as_attachment=True,
            download_name="my_booking_history.csv",
            mimetype="text/csv"
        )