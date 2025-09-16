from datetime import datetime, timezone
from typing import Optional
import socket
import httpx
from ping3 import ping
from sqlalchemy.orm import Session
from backend.app.core.celery_app import celery
from backend.app.db.session import SessionLocal
from backend.app.db.models import Endpoint, CheckType
from backend.app.services.clickhouse import get_client
from backend.app.services.notifier import notify_status_change
from backend.app.services.ws_events import publish_status_update


def _tcp_check(host: str, port: int, timeout: int) -> tuple[bool, Optional[float], Optional[int], Optional[str]]:
    start = datetime.now(tz=timezone.utc)
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
        elapsed_ms = (datetime.now(tz=timezone.utc) - start).total_seconds() * 1000.0
        return True, elapsed_ms, None, None
    except Exception as e:
        return False, None, None, str(e)


def _icmp_check(host: str, timeout: int) -> tuple[bool, Optional[float], Optional[int], Optional[str]]:
    try:
        rtt = ping(dest_addr=host, timeout=timeout, unit="ms")
        if rtt is None:
            return False, None, None, "timeout"
        return True, float(rtt), None, None
    except Exception as e:
        return False, None, None, str(e)


def _http_check(url: str, timeout: int) -> tuple[bool, Optional[float], Optional[int], Optional[str]]:
    try:
        r = httpx.get(url, timeout=timeout, follow_redirects=True)
        ok = 200 <= r.status_code < 400
        rt_ms = r.elapsed.total_seconds() * 1000.0
        return ok, rt_ms, r.status_code, None if ok else f"http status {r.status_code}"
    except Exception as e:
        return False, None, None, str(e)


@celery.task(name="backend.app.services.checks.run_check")
def run_check(endpoint_id: int):
    """
    Выполняет одну проверку, пишет результат в ClickHouse, обновляет last_status_up/last_check_at,
    публикует событие по WebSocket и при смене статуса отправляет уведомление.
    """
    with SessionLocal() as db:
        ep: Endpoint | None = db.get(Endpoint, endpoint_id)
        if not ep:
            return

        timeout = getattr(ep, "timeout_seconds", 5) or 5

        ok: bool
        response_ms: Optional[float]
        status_code: Optional[int]
        error_msg: Optional[str]

        if ep.check_type == CheckType.HTTP:
            ok, response_ms, status_code, error_msg = _http_check(ep.url, timeout)
        elif ep.check_type == CheckType.ICMP:
            ok, response_ms, status_code, error_msg = _icmp_check(ep.hostname, timeout)
        elif ep.check_type == CheckType.TCP:
            ok, response_ms, status_code, error_msg = _tcp_check(ep.hostname, ep.port, timeout)
        else:
            ok, response_ms, status_code, error_msg = False, None, None, "unknown check type"

        # сохраняем строку в ClickHouse
        ch = get_client()
        ch.execute(
            "INSERT INTO checks (endpoint_id, ok, status_code, response_time_ms, timestamp, error_message) VALUES",
            [(int(ep.id), int(bool(ok)), status_code, response_ms, datetime.now(tz=timezone.utc), error_msg)],
        )

        # обновляем агрегаты в Postgres
        prev_up = ep.last_status_up
        ep.last_status_up = bool(ok)
        ep.last_check_at = datetime.now(tz=timezone.utc)
        db.add(ep)
        db.commit()

        # событие в браузер
        publish_status_update({
            "endpoint_id": ep.id,
            "up": bool(ok),
            "response_time_ms": response_ms,
            "status_code": status_code,
        })

        # если статус поменялся — уведомляем
        if prev_up is not None and prev_up != bool(ok):
            notify_status_change.apply_async(args=[ep.id, bool(ok)], queue="alerts", routing_key="alerts")
