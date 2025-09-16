from kombu import Exchange, Queue
from celery import Celery
from backend.app.core.config import get_settings

settings = get_settings()

celery = Celery(
    "pingtower",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "backend.app.services.scheduler",
        "backend.app.services.checks",
        "backend.app.services.notifier",
    ],
)

# Временная зона
celery.conf.timezone = "UTC"

# Объявляем очереди и роутинг задач
celery.conf.task_queues = (
    Queue("schedule", Exchange("schedule"), routing_key="schedule"),
    Queue("checks",   Exchange("checks"),   routing_key="checks"),
    Queue("alerts",   Exchange("alerts"),   routing_key="alerts"),
)

celery.conf.task_routes = {
    "backend.app.services.scheduler.schedule_due_checks": {"queue": "schedule", "routing_key": "schedule"},
    "backend.app.services.checks.run_check":              {"queue": "checks",   "routing_key": "checks"},
    "backend.app.services.notifier.notify_status_change": {"queue": "alerts",   "routing_key": "alerts"},
}

# Планировщик — каждые 30 секунд проверяем, что «просрочено» и ставим в очередь проверки
celery.conf.beat_schedule = {
    "schedule-due-checks": {
        "task": "backend.app.services.scheduler.schedule_due_checks",
        "schedule": 30.0,
    }
}
