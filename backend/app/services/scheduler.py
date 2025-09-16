from datetime import datetime, timezone
from sqlalchemy import select
from backend.app.core.celery_app import celery
from backend.app.db.session import SessionLocal
from backend.app.db.models import Endpoint
from backend.app.services.checks import run_check


@celery.task(name="backend.app.services.scheduler.schedule_due_checks")
def schedule_due_checks():
    now = datetime.now(tz=timezone.utc)
    with SessionLocal() as db:
        endpoints = db.execute(select(Endpoint)).scalars().all()
        for ep in endpoints:
            # due, если ни разу не проверяли или интервал истёк
            due = (not ep.last_check_at) or ((now - ep.last_check_at).total_seconds() >= ep.check_interval_seconds)
            if due:
                # отправляем конкретную проверку в очередь checks
                run_check.apply_async(args=[ep.id], queue="checks", routing_key="checks")
