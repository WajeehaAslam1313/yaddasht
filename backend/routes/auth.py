# ============================================================
# auth.py
# This file handles all authentication routes (URLs).
# Routes are like "doors" — Flutter knocks on a door,
# and this file answers and does the work.
# ============================================================

from fastapi import APIRouter, HTTPException
from firebase_admin import auth, exceptions as firebase_exceptions
from datetime import datetime, timezone

# Import our models and services
try:
    from models.user_model import RegisterRequest, RegisterResponse, UserProfile
except ModuleNotFoundError:
    from backend.models.user_model import RegisterRequest, RegisterResponse, UserProfile

try:
    from services.firebase_service import get_firestore_client, get_auth_client
except ModuleNotFoundError:
    from backend.services.firebase_service import get_firestore_client, get_auth_client

# Create a router — this groups all auth-related routes together
router = APIRouter(
    prefix="/auth",   # All routes here start with /auth
    tags=["Authentication"]  # For documentation grouping
)


@router.post("/register", response_model=RegisterResponse)
async def register_caregiver(request: RegisterRequest):
    """
    POST /auth/register
    
    Flutter sends: { full_name, email, password, confirm_password }
    We return:     { success, message, user_id }
    
    Steps:
    1. Data is automatically validated by RegisterRequest model
    2. Try to create Firebase account
    3. Send verification email
    4. Save user info to Firestore
    5. Return success or error
    """
    
    # ── STEP 1: Get Firebase Auth client ──────────────────────
    firebase_auth = get_auth_client()
    db = get_firestore_client()
    
    # ── STEP 2: Try to create the Firebase account ────────────
    try:
        # This creates the account in Firebase Authentication
        # Firebase automatically checks if email already exists
        user_record = firebase_auth.create_user(
            email=request.email,
            password=request.password,
            display_name=request.full_name,
            email_verified=False  # Not verified yet — email will be sent
        )
        
        print(f"✅ Firebase account created for: {request.email}")
        
    except firebase_exceptions.AlreadyExistsError:
        # This error means the email is already registered
        # (Requirement FR-REG06)
        raise HTTPException(
            status_code=400,
            detail="This email is already registered."
        )
    
    except firebase_exceptions.InvalidArgumentError as e:
        # Invalid email format or weak password
        raise HTTPException(
            status_code=400,
            detail=f"Invalid input: {str(e)}"
        )
    
    except Exception as e:
        # Something unexpected went wrong
        print(f"❌ Unexpected error creating user: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Something went wrong. Please try again."
        )
    
    # ── STEP 3: Send verification email ───────────────────────
    try:
        # Generate a verification link for this user
        # Firebase will send the email to the user
        verification_link = firebase_auth.generate_email_verification_link(
            request.email
        )
        
        # NOTE: In production, you would send this link via email
        # using SendGrid or Gmail API. For now, Firebase handles it
        # through the client SDK on Flutter side.
        print(f"📧 Verification link generated for: {request.email}")
        
    except Exception as e:
        # If email fails, still continue — user can request resend
        print(f"⚠️ Could not generate verification link: {str(e)}")
    
    # ── STEP 4: Save user profile to Firestore ────────────────
    try:
        # Create the user profile data
        user_profile = {
            "uid": user_record.uid,
            "full_name": request.full_name.strip(),
            "email": request.email,
            "role": "caregiver",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "is_email_verified": False,
            "patient_ids": [],        # Will be filled when patient is added
            "active_patient_id": ""   # Will be set after patient profile setup
        }
        
        # Save to Firestore: users → {user_id} → user data
        # This is like a table: users is the table, uid is the row ID
        db.collection("users").document(user_record.uid).set(user_profile)
        
        print(f"✅ User profile saved to Firestore for uid: {user_record.uid}")
        
    except Exception as e:
        # If Firestore save fails, delete the Firebase Auth account
        # so we don't have orphaned accounts
        print(f"❌ Firestore save failed: {str(e)}")
        try:
            firebase_auth.delete_user(user_record.uid)
            print("🗑️ Cleaned up Firebase Auth account due to Firestore error")
        except:
            pass
        
        raise HTTPException(
            status_code=500,
            detail="Could not save your profile. Please try again."
        )
    
    # ── STEP 5: Return success response ───────────────────────
    return RegisterResponse(
        success=True,
        message="Account created successfully! Please check your email to verify your account.",
        user_id=user_record.uid
    )


@router.get("/health")
async def health_check():
    """
    GET /auth/health
    Simple check to see if the server is running.
    Open this in browser: http://localhost:8000/auth/health
    """
    return {
        "status": "running",
        "message": "ForgetMeNot backend is alive! 🧠"
    }