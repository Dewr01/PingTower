from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Literal, Optional
from backend.app.api.deps import get_db, get_current_user
from backend.app.db.models import Endpoint, EndpointNotification, NotificationChannel

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


class NotificationCreate(BaseModel):
    channel: Literal["email", "telegram", "slack"]
    target: Optional[str] = None
    repeat_interval_seconds: int = 600


@router.post("/{endpoint_id}")
def add_notification(endpoint_id: int, payload: NotificationCreate, db: Session = Depends(get_db),
                     user: str = Depends(get_current_user)):
    ep = db.get(Endpoint, endpoint_id)
    if not ep:
        raise HTTPException(404, "Not found")
    n = EndpointNotification(
        endpoint_id=endpoint_id,
        channel=NotificationChannel(payload.channel),
        target=payload.target,
        repeat_interval_seconds=payload.repeat_interval_seconds,
    )
    db.add(n)
    db.commit()
    return {"ok": True, "id": n.id}


@router.delete("/{notification_id}")
def delete_notification(notification_id: int, db: Session = Depends(get_db), user: str = Depends(get_current_user)):
    n = db.get(EndpointNotification, notification_id)
    if not n:
        raise HTTPException(404, "Not found")
    db.delete(n)
    db.commit()
    return {"ok": True}
