from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from backend.app.api.deps import get_db, get_current_user
from backend.app.db import models
from backend.app.db.schemas import EndpointCreate, EndpointUpdate, EndpointOut
from backend.app.services.checks import run_check

router = APIRouter(prefix="/api/endpoints", tags=["endpoints"])


@router.post("", response_model=EndpointOut)
def create_endpoint(payload: EndpointCreate, db: Session = Depends(get_db), user: str = Depends(get_current_user)):
    ep = models.Endpoint(
        name=payload.name,
        url=payload.url,
        hostname=payload.hostname,
        port=payload.port,
        check_type=models.CheckType(payload.check_type),
        check_interval_seconds=payload.check_interval_seconds,
        timeout_seconds=payload.timeout_seconds,
        expected_status_code=payload.expected_status_code,
        keyword=payload.keyword
    )
    db.add(ep)
    db.commit()
    db.refresh(ep)
    return ep


@router.get("", response_model=List[EndpointOut])
def list_endpoints(db: Session = Depends(get_db), user: str = Depends(get_current_user)):
    return db.query(models.Endpoint).order_by(models.Endpoint.id).all()


@router.get("/{endpoint_id}", response_model=EndpointOut)
def get_endpoint(endpoint_id: int, db: Session = Depends(get_db), user: str = Depends(get_current_user)):
    ep = db.get(models.Endpoint, endpoint_id)
    if not ep:
        raise HTTPException(404, "Not found")
    return ep


@router.put("/{endpoint_id}", response_model=EndpointOut)
def update_endpoint(endpoint_id: int, payload: EndpointUpdate, db: Session = Depends(get_db),
                    user: str = Depends(get_current_user)):
    ep = db.get(models.Endpoint, endpoint_id)
    if not ep:
        raise HTTPException(404, "Not found")
    for field, value in payload.model_dump().items():
        setattr(ep, field, value)
    db.add(ep)
    db.commit()
    db.refresh(ep)
    return ep


@router.delete("/{endpoint_id}")
def delete_endpoint(endpoint_id: int, db: Session = Depends(get_db), user: str = Depends(get_current_user)):
    ep = db.get(models.Endpoint, endpoint_id)
    if not ep:
        raise HTTPException(404, "Not found")
    db.delete(ep)
    db.commit()
    return {"ok": True}


@router.post("/{endpoint_id}/check-now")
def check_now(endpoint_id: int, db: Session = Depends(get_db), user: str = Depends(get_current_user)):
    ep = db.get(models.Endpoint, endpoint_id)
    if not ep:
        raise HTTPException(404, "Not found")
    run_check.delay(endpoint_id)
    return {"queued": True}
