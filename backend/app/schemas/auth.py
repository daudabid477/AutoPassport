from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

PHONE_PATTERN = r"^\+?\d{10,15}$"  # e.g. 03001234567 or +923001234567


def _check_bcrypt_limit(password: str) -> str:
    # Field(max_length=72) counts characters; bcrypt's limit is 72 BYTES
    # (an emoji or Urdu letter takes 2-4 bytes each).
    if len(password.encode("utf-8")) > 72:
        raise ValueError("password must be at most 72 bytes")
    return password


class RegisterIn(BaseModel):
    # Unknown fields (e.g. "role": "admin") are silently dropped.
    model_config = ConfigDict(extra="ignore")

    full_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    phone: str = Field(pattern=PHONE_PATTERN)

    @field_validator("full_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("full_name cannot be blank")
        return v

    @field_validator("email")
    @classmethod
    def lower_email(cls, v: str) -> str:
        return v.lower()

    @field_validator("password")
    @classmethod
    def password_bytes(cls, v: str) -> str:
        return _check_bcrypt_limit(v)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)

    @field_validator("email")
    @classmethod
    def lower_email(cls, v: str) -> str:
        return v.lower()


class ChangePasswordIn(BaseModel):
    old_password: str = Field(min_length=1, max_length=200)
    new_password: str = Field(min_length=8, max_length=72)

    @field_validator("new_password")
    @classmethod
    def password_bytes(cls, v: str) -> str:
        return _check_bcrypt_limit(v)


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    phone: str  # decrypted for the API response; encrypted in the database
