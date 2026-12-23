import hashlib, os, secrets
from datetime import timedelta
from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.db import get_db
from models.models import SessionRow, User, now

COOKIE = "olda_session"
TTL_LONG = timedelta(days=30)   # "Remember me"
TTL_SHORT = timedelta(days=1)   # browser-session cookie
SECURE = os.getenv("COOKIE_SECURE", "0") == "1"  # set to 1 when the site runs on HTTPS

def _h(t: str) -> str:
    return hashlib.sha256(t.encode()).hexdigest()

def create(db: Session, user_id: int, response: Response, remember: bool = False):
    ttl = TTL_LONG if remember else TTL_SHORT
    tok = secrets.token_urlsafe(32)
    db.add(SessionRow(token_hash=_h(tok), user_id=user_id, expires_at=now() + ttl))
    db.commit()
    response.set_cookie(COOKIE, tok, max_age=int(ttl.total_seconds()) if remember else None,
                        httponly=True, secure=SECURE, samesite="lax", path="/")

def destroy(db: Session, request: Request):
    tok = request.cookies.get(COOKIE)
    if tok:
        row = db.get(SessionRow, _h(tok))
        if row:
            db.delete(row); db.commit()

def current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    tok = request.cookies.get(COOKIE)
    if not tok:
        return None
    row = db.get(SessionRow, _h(tok))
    if not row or row.expires_at < now():
        return None
    return db.get(User, row.user_id)

def require_user(u: User | None = Depends(current_user)) -> User:
    if not u:
        raise HTTPException(401, "Please sign in first.")
    return u
