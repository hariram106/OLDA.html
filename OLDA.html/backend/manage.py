"""Owner tools. Run inside the backend folder:
  python manage.py list-users                   show all customers (name, mobile, date)
  python manage.py reset-password 9876543210    set a new password (you type it, hidden)
  python manage.py send-pending                 send any owner emails still waiting
"""
import getpass, sys
from sqlalchemy import select
from database.db import Base, SessionLocal, engine
from models.models import User
from schemas.auth import norm_phone, strong
from security.passwords import hash_pw
from services import mailer

Base.metadata.create_all(engine)
cmd = sys.argv[1] if len(sys.argv) > 1 else ""
db = SessionLocal()
if cmd == "list-users":
    for u in db.scalars(select(User).order_by(User.id)):
        print(f"{u.id:>4}  {u.name:<30} {u.phone}  {u.created_at:%Y-%m-%d %H:%M}")
elif cmd == "reset-password" and len(sys.argv) > 2:
    u = db.scalar(select(User).where(User.phone == norm_phone(sys.argv[2])))
    if not u:
        sys.exit("No account with that number.")
    u.password_hash = hash_pw(strong(getpass.getpass("New password: ")))
    from models.models import SessionRow
    from sqlalchemy import delete
    db.execute(delete(SessionRow).where(SessionRow.user_id == u.id)); db.commit()
    print("Password changed. Tell the customer the new password, and ask them to change it.")
elif cmd == "send-pending":
    print("Sent:", mailer.deliver())
else:
    print(__doc__)
