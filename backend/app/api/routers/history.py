from fastapi import APIRouter, Depends, Query
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from backend.app.api.deps import get_current_user
from backend.app.db.schemas import HistoryRow
from backend.app.services.clickhouse import get_client

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("/{endpoint_id}", response_model=List[HistoryRow])
def get_history(
        endpoint_id: int,
        limit: int = Query(200, ge=1, le=5000),
        since_minutes: Optional[int] = Query(None, ge=1, le=60 * 24 * 30),
        user: str = Depends(get_current_user),
):
    client = get_client()
    where = f"WHERE endpoint_id = {int(endpoint_id)}"
    if since_minutes:
        from_ts = datetime.now(tz=timezone.utc) - timedelta(minutes=since_minutes)
        where += f" AND timestamp >= toDateTime('{from_ts.strftime('%Y-%m-%d %H:%M:%S')}')"

    rows = client.execute(f"""
        SELECT endpoint_id, ok, status_code, response_time_ms, timestamp, error_message
        FROM checks
        {where}
        ORDER BY timestamp DESC
        LIMIT {int(limit)}
    """)

    result = [
        HistoryRow(
            endpoint_id=int(r[0]),
            ok=bool(r[1]),
            status_code=(int(r[2]) if r[2] is not None else None),
            response_time_ms=(float(r[3]) if r[3] is not None else None),
            timestamp=r[4],
            error_message=(str(r[5]) if r[5] is not None else None),
        )
        for r in rows
    ]
    return result
