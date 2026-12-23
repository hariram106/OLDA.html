from fastapi import APIRouter, BackgroundTasks, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.db import get_db
from models.models import Feedback, User
from schemas.auth import FeedbackIn, ResetRequestIn
from security.ratelimit import hit
from services import mailer

router = APIRouter(prefix="/api/support", tags=["support"])

def ip(r: Request) -> str:
    return r.client.host if r.client else "?"

@router.post("/feedback")
def feedback(b: FeedbackIn, request: Request, bg: BackgroundTasks, db: Session = Depends(get_db)):
    hit(f"ip:feedback:{ip(request)}", 5, 3600, "You have sent several messages already. Please try again later.")
    db.add(Feedback(name=b.name, contact=b.contact, message=b.message)); db.commit()
    mailer.queue(db, "New OLDA website feedback",
                 f"Name: {b.name or '(not given)'}\nContact: {b.contact or '(not given)'}\n\nMessage:\n{b.message}")
    bg.add_task(mailer.deliver)
    return {"ok": True}

@router.post("/reset-request")
def reset_request(b: ResetRequestIn, request: Request, bg: BackgroundTasks, db: Session = Depends(get_db)):
    hit(f"ip:resetreq:{ip(request)}", 10, 3600)
    hit(f"id:resetreq:{b.phone}", 3, 3600, "A request for this number was already sent. OLDA will contact you.")
    exists = db.scalar(select(User).where(User.phone == b.phone)) is not None
    mailer.queue(db, "OLDA password help requested",
                 f"Mobile: {b.phone}\nAccount exists: {'yes' if exists else 'NO (no account with this number)'}\n\n"
                 f"Call this number to confirm it is the customer, then run on the server:\n"
                 f"  python manage.py reset-password {b.phone[3:]}")
    bg.add_task(mailer.deliver)
    return {"ok": True}  # same answer whether or not the account exists
