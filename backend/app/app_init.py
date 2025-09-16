from sqlalchemy import text
from backend.app.db.session import engine
from backend.app.db.base import Base
from backend.app.db import models
from backend.app.services.clickhouse import ensure_schema
from backend.app.core.security import get_password_hash
from sqlalchemy.orm import Session


def init_db():
    Base.metadata.create_all(bind=engine)
    ensure_schema()
    # bootstrap default admin if not exists (dev convenience)
    with Session(engine) as db:
        admin = db.query(models.User).filter(models.User.email == 'admin@pingtower.local').first()
        if not admin:
            db.add(models.User(email='admin@pingtower.local', full_name='Admin', hashed_password=get_password_hash('admin')))
            db.commit()
