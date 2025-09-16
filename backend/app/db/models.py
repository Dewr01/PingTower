from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, ForeignKey, Interval
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime, timedelta, timezone
import enum
from backend.app.db.base import Base


class RoleEnum(str, enum.Enum):
    admin = "admin"
    user = "user"


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True, nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    role: Mapped[RoleEnum] = mapped_column(Enum(RoleEnum), default=RoleEnum.user)


class CheckType(str, enum.Enum):
    HTTP = "HTTP"
    PING = "PING"
    TCP = "TCP"
    ICMP = "ICMP"


class Endpoint(Base):
    __tablename__ = "endpoints"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str | None] = mapped_column(String(2048), nullable=True)  # for HTTP
    hostname: Mapped[str | None] = mapped_column(String(255), nullable=True)  # for PING/TCP
    port: Mapped[int | None] = mapped_column(Integer, nullable=True)  # for TCP
    check_type: Mapped[CheckType] = mapped_column(Enum(CheckType), nullable=False)
    check_interval_seconds: Mapped[int] = mapped_column(Integer, default=60)
    timeout_seconds: Mapped[int] = mapped_column(Integer, default=10)
    expected_status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)  # HTTP only
    keyword: Mapped[str | None] = mapped_column(String(255), nullable=True)  # HTTP only
    last_check_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_status_up: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(tz=timezone.utc))


class NotificationChannel(str, enum.Enum):
    email = "email"
    telegram = "telegram"
    slack = "slack"


class EndpointNotification(Base):
    __tablename__ = "endpoint_notifications"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    endpoint_id: Mapped[int] = mapped_column(ForeignKey("endpoints.id", ondelete="CASCADE"))
    channel: Mapped[NotificationChannel] = mapped_column(Enum(NotificationChannel), nullable=False)
    target: Mapped[str | None] = mapped_column(String(255), nullable=True)  # e.g. email, chat_id, webhook url
    repeat_interval_seconds: Mapped[int] = mapped_column(Integer, default=600)  # 10 minutes
    last_alert_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
