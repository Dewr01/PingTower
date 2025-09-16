from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal
from datetime import datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]

    class Config:
        from_attributes = True


class EndpointCreate(BaseModel):
    name: str
    url: Optional[str] = None
    hostname: Optional[str] = None
    port: Optional[int] = None
    check_type: Literal["HTTP", "PING", "TCP"]
    check_interval_seconds: int = 60
    timeout_seconds: int = 10
    expected_status_code: Optional[int] = None
    keyword: Optional[str] = None


class EndpointUpdate(EndpointCreate):
    pass


class EndpointOut(BaseModel):
    id: int
    name: str
    url: Optional[str]
    hostname: Optional[str]
    port: Optional[int]
    check_type: str
    check_interval_seconds: int
    timeout_seconds: int
    expected_status_code: Optional[int]
    keyword: Optional[str]
    last_check_at: Optional[datetime]
    last_status_up: Optional[bool]

    class Config:
        from_attributes = True


class HistoryRow(BaseModel):
    endpoint_id: int
    ok: bool
    status_code: int | None
    response_time_ms: float | None
    timestamp: datetime
    error_message: Optional[str] = None


class SLAReport(BaseModel):
    endpoint_id: int
    from_ts: datetime
    to_ts: datetime
    uptime_percent: float
    total_checks: int
    up_checks: int
    down_checks: int
