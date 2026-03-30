# ============================================================
# user_model.py
# Data models for Register, Login, Forgot Password
# ============================================================

from pydantic import BaseModel, EmailStr, validator


# ── REGISTER ─────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    confirm_password: str

    @validator('full_name')
    def name_not_empty(cls, v):
        v = v.strip()
        if not v or len(v) < 2:
            raise ValueError('Full name must be at least 2 characters')
        return v

    @validator('password')
    def password_strong(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v


class RegisterResponse(BaseModel):
    success: bool
    message: str
    user_id: str = ""


# ── LOGIN ─────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    """What Flutter sends when logging in"""
    email: EmailStr
    password: str

    @validator('email')
    def email_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Email is required')
        return v

    @validator('password')
    def password_not_empty(cls, v):
        if not v:
            raise ValueError('Password is required')
        return v


class LoginResponse(BaseModel):
    """What we send back after login attempt"""
    success: bool
    message: str
    user_id: str = ""
    token: str = ""               # Firebase ID token
    has_patient_profile: bool = False  # True if patient already set up
    full_name: str = ""


# ── FORGOT PASSWORD ───────────────────────────────────────────
class ForgotPasswordRequest(BaseModel):
    """What Flutter sends for password reset"""
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    """What we send back after reset email request"""
    success: bool
    message: str


# ── USER PROFILE (stored in Firestore) ───────────────────────
class UserProfile(BaseModel):
    uid: str
    full_name: str
    email: str
    role: str = "caregiver"
    created_at: str
    is_email_verified: bool = False