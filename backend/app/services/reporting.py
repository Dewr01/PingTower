from datetime import datetime, timezone
from backend.app.services.clickhouse import get_client


def sla_for_endpoint(endpoint_id: int, from_ts: datetime, to_ts: datetime) -> tuple[float, int, int, int]:
    client = get_client()
    rows = client.execute(
        """SELECT count(), sum(ok) FROM checks
            WHERE endpoint_id = %(endpoint_id)s AND timestamp >= %(from_ts)s AND timestamp < %(to_ts)s""",
        {"endpoint_id": endpoint_id, "from_ts": from_ts, "to_ts": to_ts}
    )
    total, up = rows[0] if rows else (0, 0)
    down = total - (up or 0)
    uptime = (up / total * 100.0) if total else 0.0
    return uptime, total, up or 0, down
