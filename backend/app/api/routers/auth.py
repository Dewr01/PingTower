from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from backend.app.db.models import User
from backend.app.db.session import SessionLocal
from backend.app.core.security import verify_password, create_access_token
from backend.app.api.deps import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/token")
def login(response: Response, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    token = create_access_token(str(user.id))
    response.set_cookie(
        "pt_access", token,
        max_age=120*60, httponly=True, samesite="lax", secure=False  # secure=True в проде из-за HTTPS
    )
    return {"access_token": token, "token_type": "bearer"}
