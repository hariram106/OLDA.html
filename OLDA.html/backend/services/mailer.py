"""Emails to the business owner. Messages are saved in the database first (Outbox),
then sent. If email is not set up yet they wait and go out as soon as it is."""
import logging, os, smtplib, threading
from email.message import EmailMessage
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.db import SessionLocal
from models.models import Outbox

log = logging.getLogger("olda")
OWNER = os.getenv("OWNER_EMAIL", "oldainnovation83@gmail.com")
_lock = threading.Lock()

def queue(db: Session, subject: str, body: str):
    db.add(Outbox(subject=subject, body=body)); db.commit()

def _send(subject: str, body: str):
    host = os.getenv("SMTP_HOST")
    if not host:
        raise RuntimeError("Email is not set up yet (SMTP_HOST is missing)")
    user = os.getenv("SMTP_USER", "")
    m = EmailMessage()
    m["Subject"], m["From"], m["To"] = subject, os.getenv("SMTP_FROM", user or OWNER), OWNER
    m.set_content(body)
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=20) as s:
        s.starttls()
        if user:
            s.login(user, os.getenv("SMTP_PASS", ""))
        s.send_message(m)

def deliver() -> int:
    """Send everything waiting. Returns how many were sent."""
    if not _lock.acquire(blocking=False):
        return 0
    sent = 0
    try:
        db = SessionLocal()
        try:
            for row in list(db.scalars(select(Outbox).where(Outbox.sent.is_(False)).order_by(Outbox.id).limit(50))):
                try:
                    _send(row.subject, row.body)
                except Exception as e:
                    row.tries += 1; db.commit()
                    log.warning("Owner email not sent (%s). It stays saved and will be retried.", e)
                    break
                row.sent = True; db.commit(); sent += 1
        finally:
            db.close()
    finally:
        _lock.release()
    return sent
