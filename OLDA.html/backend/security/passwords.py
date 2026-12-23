from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError

_ph = PasswordHasher()
_DUMMY = _ph.hash("dummy-password-1")  # keeps timing similar when the account does not exist

def hash_pw(p: str) -> str:
    return _ph.hash(p)

def check_pw(stored: str | None, p: str) -> bool:
    try:
        return _ph.verify(stored or _DUMMY, p) and stored is not None
    except (VerifyMismatchError, InvalidHashError):
        return False
