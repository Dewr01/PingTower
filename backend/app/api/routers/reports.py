from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime
from backend.app.api.deps import get_current_user
from backend.app.db.schemas import SLAReport
from backend.app.services.reporting import sla_for_endpoint

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/endpoint/{endpoint_id}", response_model=SLAReport)
def endpoint_sla(
        endpoint_id: int,
        from_ts: str = Query(..., description="ISO формат, напр. 2025-09-15T00:00:00"),
        to_ts: str = Query(..., description="ISO формат, напр. 2025-09-16T00:00:00"),
        user: str = Depends(get_current_user),
):
    try:
        f = datetime.fromisoformat(from_ts)
        t = datetime.fromisoformat(to_ts)
    except Exception:
        raise HTTPException(400, "Use ISO format, e.g. 2025-09-15T00:00:00")
    uptime, total, up, down = sla_for_endpoint(endpoint_id, f, t)
    return SLAReport(
        endpoint_id=endpoint_id,
        from_ts=f,
        to_ts=t,
        uptime_percent=uptime,
        total_checks=total,
        up_checks=up,
        down_checks=down,
    )
