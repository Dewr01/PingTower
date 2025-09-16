from datetime import datetime, timezone, timedelta
import smtplib
from email.mime.text import MIMEText
import httpx
from sqlalchemy import select, and_
from backend.app.core.celery_app import celery
from backend.app.core.config import get_settings
from backend.app.db.session import SessionLocal
from backend.app.db.models import Endpoint, EndpointNotification, NotificationChannel


def _send_email(subject: str, body: str, target_email: str):
    s = get_settings()
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = s.smtp_from
    msg["To"] = target_email
    with smtplib.SMTP(s.smtp_host, s.smtp_port) as server:
        if s.smtp_user and s.smtp_password:
            server.starttls()
            server.login(s.smtp_user, s.smtp_password)
        server.sendmail(s.smtp_from, [target_email], msg.as_string())


def _send_telegram(text: str, chat_id: str | None = None):
    s = get_settings()
    token = s.telegram_bot_token
    chat = chat_id or s.telegram_chat_id
    if not (token and chat):
        return
    try:
        httpx.post(f"https://api.telegram.org/bot{token}/sendMessage",
                   json={"chat_id": chat, "text": text}, timeout=10)
    except Exception as e:
        print("Telegram error:", e)


def _send_slack(text: str, webhook_url: str | None = None):
    s = get_settings()
    url = webhook_url or s.slack_webhook_url
    if not url:
        return
    try:
        httpx.post(url, json={"text": text}, timeout=10)
    except Exception as e:
        print("Slack error:", e)


@celery.task(name="backend.app.services.notifier.notify_status_change")
def notify_status_change(endpoint_id: int, up: bool):
    now = datetime.now(tz=timezone.utc)
    with SessionLocal() as db:
        ep = db.get(Endpoint, endpoint_id)
        if not ep:
            return

        subject = f"[PingTower] {ep.name}: {'UP' if up else 'DOWN'}"
        body = f"Endpoint: {ep.name}\nType: {ep.check_type}\nURL/Host: {ep.url or ep.hostname}\nStatus: {'UP' if up else 'DOWN'}\nTime: {now.isoformat()}"

        # выбираем каналы оповещения по этому endpoint
        q = select(EndpointNotification).where(EndpointNotification.endpoint_id == endpoint_id)
        channels = db.execute(q).scalars().all()

        for ch in channels:
            should_send = True
            if not up and ch.last_alert_sent_at:
                # rate limit повторных DOWN нотификаций
                elapsed = (now - ch.last_alert_sent_at).total_seconds()
                if elapsed < ch.repeat_interval_seconds:
                    should_send = False
            if not should_send:
                continue

            if ch.channel == NotificationChannel.email and ch.target:
                _send_email(subject, body, ch.target)
            elif ch.channel == NotificationChannel.telegram:
                _send_telegram(body, ch.target)
            elif ch.channel == NotificationChannel.slack:
                _send_slack(body, ch.target)

            ch.last_alert_sent_at = now
            db.add(ch)

        db.commit()
