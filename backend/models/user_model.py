# ============================================================
# user_model.py
# This defines what information a user must provide
# when registering. Think of it as a "form" definition.
# ============================================================

from pydantic import BaseModel, EmailStr, validator
from datetime import datetime


class RegisterRequest(BaseModel):
    """
    This is what Flutter sends to us when someone registers.
    All 4 fields are required.
    """
    full_name: str       # Example: "Sadia Shakoor"
    email: EmailStr      # Example: "sadia@gmail.com" (auto-validates format)
    password: str        # Example: "mypassword123"
    confirm_password: str  # Must match password
    
    # This runs automatically to validate full_name
    @validator('full_name')
    def name_must_not_be_empty(cls, value):
        # Remove extra spaces
        value = value.strip()
        # Name must not be empty
        if not value:
            raise ValueError('Full name cannot be empty')
        # Name must be at least 2 characters
        if len(value) < 2:
            raise ValueError('Full name must be at least 2 characters')
        return value
    
    # This runs automatically to validate password
    @validator('password')
    def password_must_be_strong(cls, value):
        # Password must be at least 8 characters (requirement FR-REG03)
        if len(value) < 8:
            raise ValueError('Password must be at least 8 characters')
        return value
    
    # This runs automatically to check passwords match
    @validator('confirm_password')
    def passwords_must_match(cls, value, values):
        # values['password'] is the password field we already validated
        if 'password' in values and value != values['password']:
            raise ValueError('Passwords do not match')
        return value


class RegisterResponse(BaseModel):
    """
    This is what we send BACK to Flutter after registration.
    """
    success: bool         # True or False
    message: str          # Human-readable message
    user_id: str = ""     # Firebase user ID (empty if failed)


class UserProfile(BaseModel):
    """
    This is the user data we store in Firestore database.
    """
    uid: str              # Firebase user ID
    full_name: str        # Caregiver's name
    email: str            # Caregiver's email
    role: str = "caregiver"  # Always "caregiver" for now
    created_at: str       # When they registered
    is_email_verified: bool = False  # Email not verified yet