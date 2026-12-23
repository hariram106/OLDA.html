from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from database.db import get_db
from models.models import SessionRow, User
from schemas.auth import DeleteIn, LoginIn, SignupIn
from security import sessions
from security.passwords import check_pw, hash_pw
from security.ratelimit import hit
from services import mailer

router = APIRouter(prefix="/api/auth", tags=["auth"])

def ip(r: Request) -> str:
    return r.client.host if r.client else "?"

def me(u: User):
    return {"id": u.id, "name": u.name, "phone": u.phone}

@router.post("/signup")
def signup(b: SignupIn, request: Request, response: Response, bg: BackgroundTasks, db: Session = Depends(get_db)):
    hit(f"ip:signup:{ip(request)}", 10, 3600)
    taken = "An account with this mobile number already exists. Please sign in."
    if db.scalar(select(User).where(User.phone == b.phone)):
        raise HTTPException(409, taken)
    u = User(name=b.name, phone=b.phone, password_hash=hash_pw(b.password))
    db.add(u)
    try:
        db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409, taken)
    mailer.queue(db, "New OLDA website account",
                 f"A new customer created an account.\n\nName: {u.name}\nMobile: {u.phone}\n"
                 f"Created: {u.created_at:%d %b %Y, %H:%M} UTC\n\nPassword: chosen by the customer. It is not included in emails, for the customer's safety.\nTo help a customer who forgot it, run: python manage.py reset-password {u.phone[3:]}")
    bg.add_task(mailer.deliver)
    sessions.create(db, u.id, response, b.remember)
    return me(u)

@router.post("/login")
def login(b: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    hit(f"ip:login:{ip(request)}", 20, 600)
    hit(f"id:login:{b.phone}", 8, 900)
    u = db.scalar(select(User).where(User.phone == b.phone))
    if not (check_pw(u.password_hash if u else None, b.password) and u):
        raise HTTPException(401, "Wrong mobile number or password.")
    sessions.create(db, u.id, response, b.remember)
    return me(u)

@router.get("/me")
def whoami(u: User = Depends(sessions.require_user)):
    return me(u)

@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    sessions.destroy(db, request)
    response.delete_cookie(sessions.COOKIE, path="/")
    return {"ok": True}

@router.delete("/account")
def delete_account(b: DeleteIn, response: Response, u: User = Depends(sessions.require_user),
                   db: Session = Depends(get_db)):
    db.execute(delete(SessionRow).where(SessionRow.user_id == u.id))
    db.delete(u); db.commit()
    response.delete_cookie(sessions.COOKIE, path="/")
    return {"ok": True}
