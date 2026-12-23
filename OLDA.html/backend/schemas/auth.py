import re
from pydantic import BaseModel, Field, field_validator

PHONE = re.compile(r"^(?:\+?91)?([6-9]\d{9})$")
CTRL = re.compile(r"[\x00-\x1f\x7f]")

def norm_phone(v: str) -> str:
    m = PHONE.match(re.sub(r"[\s-]", "", v.strip()))
    if not m:
        raise ValueError("Enter a valid 10-digit mobile number")
    return "+91" + m.group(1)

def strong(v: str) -> str:
    if not (8 <= len(v) <= 128 and re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
        raise ValueError("Password must be 8 or more characters with letters and numbers")
    return v

def one_line(v: str) -> str:
    return CTRL.sub(" ", v).strip()

class SignupIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    phone: str
    password: str
    remember: bool = False
    _p = field_validator("phone")(norm_phone)
    _s = field_validator("password")(strong)
    @field_validator("name")
    @classmethod
    def _n(cls, v):
        v = one_line(v)
        if not v:
            raise ValueError("Enter your name")
        return v

class LoginIn(BaseModel):
    phone: str
    password: str = Field(min_length=1, max_length=128)
    remember: bool = False
    _p = field_validator("phone")(norm_phone)

class ResetRequestIn(BaseModel):
    phone: str
    _p = field_validator("phone")(norm_phone)

class FeedbackIn(BaseModel):
    name: str = Field(default="", max_length=80)
    contact: str = Field(default="", max_length=120)
    message: str = Field(min_length=10, max_length=2000)
    _a = field_validator("name", "contact")(one_line)
    @field_validator("message")
    @classmethod
    def _m(cls, v):
        v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", v).strip()
        if len(v) < 10:
            raise ValueError("Please write at least 10 characters")
        return v

class DeleteIn(BaseModel):
    confirm: str = Field(pattern=r"^DELETE$")
