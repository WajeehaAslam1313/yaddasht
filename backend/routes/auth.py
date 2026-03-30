# ============================================================
# auth.py
# Handles: Register, Login, Forgot Password
# ============================================================

from fastapi import APIRouter, HTTPException
from firebase_admin import auth, exceptions as firebase_exceptions
from datetime import datetime, timezone

try:
    from models.user_model import (
        RegisterRequest, RegisterResponse,
        LoginRequest, LoginResponse,
        ForgotPasswordRequest, ForgotPasswordResponse
    )
except ModuleNotFoundError:
    from backend.models.user_model import (
        RegisterRequest, RegisterResponse,
        LoginRequest, LoginResponse,
        ForgotPasswordRequest, ForgotPasswordResponse
    )

try:
    from services.firebase_service import get_firestore_client, get_auth_client
except ModuleNotFoundError:
    from backend.services.firebase_service import get_firestore_client, get_auth_client

import requests
import os
from dotenv import load_dotenv
load_dotenv()

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ============================================================
# REGISTER (already existed — keeping it)
# ============================================================
@router.post("/register", response_model=RegisterResponse)
async def register_caregiver(request: RegisterRequest):
    firebase_auth = get_auth_client()
    db = get_firestore_client()

    try:
        user_record = firebase_auth.create_user(
            email=request.email,
            password=request.password,
            display_name=request.full_name,
            email_verified=False
        )
        print(f"✅ Firebase account created for: {request.email}")

    except firebase_exceptions.AlreadyExistsError:
        raise HTTPException(status_code=400,
                            detail="This email is already registered.")
    except Exception as e:
        print(f"❌ Error creating user: {str(e)}")
        raise HTTPException(status_code=500,
                            detail="Something went wrong. Please try again.")

    try:
        firebase_auth.generate_email_verification_link(request.email)
        print(f"📧 Verification link generated for: {request.email}")
    except Exception as e:
        print(f"⚠️ Could not generate verification link: {str(e)}")

    try:
        user_profile = {
            "uid": user_record.uid,
            "full_name": request.full_name.strip(),
            "email": request.email,
            "role": "caregiver",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "is_email_verified": False,
            "patient_ids": [],
            "active_patient_id": ""
        }
        db.collection("users").document(user_record.uid).set(user_profile)
        print(f"✅ User profile saved to Firestore")

    except Exception as e:
        print(f"❌ Firestore save failed: {str(e)}")
        try:
            firebase_auth.delete_user(user_record.uid)
        except:
            pass
        raise HTTPException(status_code=500,
                            detail="Could not save your profile. Please try again.")

    return RegisterResponse(
        success=True,
        message="Account created! Please verify your email.",
        user_id=user_record.uid
    )


# ============================================================
# LOGIN
# We use Firebase REST API to sign in because
# firebase-admin SDK is for server use only (no sign-in).
# Firebase REST API lets us sign in with email/password.
# ============================================================
@router.post("/login", response_model=LoginResponse)
async def login_caregiver(request: LoginRequest):
    """
    POST /auth/login

    Steps:
    1. Call Firebase REST API to sign in with email/password
    2. Get the user's ID token back
    3. Verify the token using Admin SDK
    4. Check if email is verified
    5. Check if patient profile exists in Firestore
    6. Return token + user info to Flutter
    """

    # Firebase Web API Key — get this from Firebase Console
    # Project Settings → General → Web API Key
    FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY", "")

    if not FIREBASE_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Server configuration error. API key missing."
        )

    # ── STEP 1: Sign in using Firebase REST API ──────────────
    firebase_url = (
        f"https://identitytoolkit.googleapis.com/v1/"
        f"accounts:signInWithPassword?key={FIREBASE_API_KEY}"
    )

    try:
        response = requests.post(
            firebase_url,
            json={
                "email": request.email,
                "password": request.password,
                "returnSecureToken": True
            },
            timeout=10
        )

        response_data = response.json()

        # If Firebase returns an error
        if response.status_code != 200:
            error_msg = response_data.get("error", {}).get("message", "")
            print(f"❌ Firebase login error: {error_msg}")

            # Map Firebase error codes to friendly messages
            if error_msg in ["EMAIL_NOT_FOUND", "INVALID_EMAIL"]:
                raise HTTPException(
                    status_code=401,
                    detail="No account found with this email."
                )
            elif error_msg in ["WRONG_PASSWORD", "INVALID_LOGIN_CREDENTIALS"]:
                raise HTTPException(
                    status_code=401,
                    detail="Incorrect password. Please try again."
                )
            elif error_msg == "USER_DISABLED":
                raise HTTPException(
                    status_code=401,
                    detail="This account has been disabled."
                )
            elif error_msg == "TOO_MANY_ATTEMPTS_TRY_LATER":
                raise HTTPException(
                    status_code=429,
                    detail="Too many failed attempts. Try again later."
                )
            else:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid email or password."
                )

        # Get the ID token from response
        id_token = response_data.get("idToken")
        print(f"✅ Firebase login successful for: {request.email}")

    except HTTPException:
        raise  # Re-raise HTTP exceptions we already created
    except Exception as e:
        print(f"❌ Login request failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Login failed. Please try again."
        )

    # ── STEP 2: Verify token + check email verification ──────
    firebase_auth = get_auth_client()
    db = get_firestore_client()

    try:
        decoded_token = firebase_auth.verify_id_token(id_token)
        uid = decoded_token["uid"]

        # Get full user record to check email verification
        user_record = firebase_auth.get_user(uid)

        # Check if email is verified (FR-LOGIN04)
        if not user_record.email_verified:
            return LoginResponse(
                success=False,
                message="email_not_verified",
                user_id=uid,
                token="",
                has_patient_profile=False,
                full_name=""
            )

        print(f"✅ Email verified for uid: {uid}")

    except Exception as e:
        print(f"❌ Token verification failed: {str(e)}")
        raise HTTPException(
            status_code=401,
            detail="Authentication failed. Please try again."
        )

    # ── STEP 3: Check if patient profile exists ───────────────
    try:
        user_doc = db.collection("users").document(uid).get()
        user_data = user_doc.to_dict() if user_doc.exists else {}

        # Check if caregiver has already set up a patient profile
        patient_ids = user_data.get("patient_ids", [])
        has_patient_profile = len(patient_ids) > 0

        full_name = user_data.get("full_name", "")

        # Update email_verified status in Firestore
        db.collection("users").document(uid).update({
            "is_email_verified": True
        })

        print(f"✅ Patient profile check: {has_patient_profile}")

    except Exception as e:
        print(f"⚠️ Firestore check failed: {str(e)}")
        has_patient_profile = False
        full_name = ""

    # ── STEP 4: Return success ────────────────────────────────
    return LoginResponse(
        success=True,
        message="Login successful!",
        user_id=uid,
        token=id_token,
        has_patient_profile=has_patient_profile,
        full_name=full_name
    )


# ============================================================
# FORGOT PASSWORD
# ============================================================
@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(request: ForgotPasswordRequest):
    """
    POST /auth/forgot-password
    Sends a password reset email to the user.
    """
    FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY", "")

    firebase_url = (
        f"https://identitytoolkit.googleapis.com/v1/"
        f"accounts:sendOobCode?key={FIREBASE_API_KEY}"
    )

    try:
        response = requests.post(
            firebase_url,
            json={
                "requestType": "PASSWORD_RESET",
                "email": request.email
            },
            timeout=10
        )

        # Always return success even if email not found
        # (security best practice — don't reveal if email exists)
        print(f"📧 Password reset email sent to: {request.email}")

        return ForgotPasswordResponse(
            success=True,
            message="If this email is registered, a reset link has been sent."
        )

    except Exception as e:
        print(f"❌ Password reset failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Could not send reset email. Try again."
        )


# ============================================================
# HEALTH CHECK
# ============================================================
@router.get("/health")
async def health_check():
    return {
        "status": "running",
        "message": "yaddasht backend is alive! 🧠"
    }