
from celery import Celery
from celery.schedules import crontab
import time


celery = Celery(
    "tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1"
)

celery.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=False,

    beat_schedule={

        # Daily reminder at 9 AM
        "daily-trek-reminder": {
            "task": "controllers.reminder_tasks.send_trek_reminders",
            "schedule": crontab(hour=9, minute=0)
        },

        # Monthly report on 1st day at 9 AM
        "monthly-admin-report": {
            "task": "controllers.report_tasks.send_monthly_report",
            "schedule": crontab(
                day_of_month=1,
                hour=9,
                minute=0
            )
        }
    }
)


@celery.task
def example_task():
    time.sleep(20)
    print("Task Completed")
    return "Task Completed"


# Register all background tasks
import controllers.export_tasks
import controllers.reminder_tasks
import controllers.report_tasks

