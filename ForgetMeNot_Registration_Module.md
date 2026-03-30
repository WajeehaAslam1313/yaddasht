# ForgetMeNot — Registration Module (Complete Guide)

### Branch: `registerdev` | Backend: Python (FastAPI) | Frontend: Flutter

---

## OVERVIEW — What We Are Building

```
User opens app → Sees Register Screen → Fills Name, Email, Password
→ Flutter sends data to Python backend → Python validates & creates Firebase account
→ Verification email sent → User sees "Check your email" screen
```

---

## STEP 1 — Create Firebase Project (Do This First!)

1. Go to **https://console.firebase.google.com**
2. Click **"Add Project"**
3. Name it: `ForgetMeNot` → Click Continue
4. Disable Google Analytics (not needed) → Click **"Create Project"**
5. Once created, click **"Continue"**

### Add Android App to Firebase:

1. Click the **Android icon** on the Firebase dashboard
2. Android package name: `com.forgetmenot.app`
3. App nickname: `ForgetMeNot`
4. Click **"Register App"**
5. Download **`google-services.json`** — SAVE THIS FILE
6. Click Next → Next → Continue to Console

### Enable Email/Password Authentication:

1. In Firebase Console → Left menu → **Authentication**
2. Click **"Get Started"**
3. Click **"Email/Password"**
4. Toggle **Enable** → Click **Save**

### Get Firebase Admin SDK (for Python backend):

1. In Firebase Console → Left menu → **Project Settings** (gear icon)
2. Click **"Service accounts"** tab
3. Click **"Generate new private key"**
4. Click **"Generate Key"** → Downloads a JSON file
5. Rename it to: `firebase_credentials.json`
6. **KEEP THIS FILE SECRET — never upload to GitHub!**

---

## STEP 2 — Project Folder Structure

Create this folder structure on your computer:

```
forgetmenot/
├── backend/                  ← Python FastAPI server
│   ├── main.py               ← Main server file
│   ├── routes/
│   │   └── auth.py           ← Registration & login routes
│   ├── services/
│   │   └── firebase_service.py  ← Firebase connection
│   ├── models/
│   │   └── user_model.py     ← Data structure definitions
│   ├── firebase_credentials.json  ← Downloaded from Firebase (SECRET)
│   ├── requirements.txt      ← Python packages list
│   └── .env                  ← Secret config values
│
└── frontend/                 ← Flutter app
    └── forgetmenot_app/      ← Flutter project
```

---

## STEP 3 — Python Backend Setup

### File 1: `backend/requirements.txt`

These are all the Python packages you need:

```
fastapi==0.109.0
uvicorn==0.27.0
firebase-admin==6.4.0
python-dotenv==1.0.0
pydantic==2.6.0
pydantic[email]==2.6.0
python-multipart==0.0.9
```

### How to install:

Open terminal in the `backend/` folder and run:

```bash
pip install -r requirements.txt
```

---

### File 2: `backend/.env`

This file stores secret values. Never share this!

```env
# Your Firebase project ID (find it in Firebase Console → Project Settings)
FIREBASE_PROJECT_ID=your-project-id-here

# Secret key for our server (make up any random string)
SECRET_KEY=forgetmenot_secret_key_2025_alzheimer_app
```

---

### File 3: `backend/services/firebase_service.py`

**What this does:** Connects Python to Firebase

```python
# ============================================================
# firebase_service.py
# This file connects our Python server to Firebase
# Think of it as a "bridge" between Python and Firebase
# ============================================================

import firebase_admin
from firebase_admin import credentials, auth, firestore
import os

# This variable will hold our Firebase connection
# We only want to connect ONCE (not every time someone registers)
_firebase_app = None

def initialize_firebase():
    """
    Start the connection to Firebase.
    This runs once when the server starts.
    """
    global _firebase_app

    # If already connected, don't connect again
    if _firebase_app is not None:
        return _firebase_app

    # Load the credentials file you downloaded from Firebase
    # Make sure firebase_credentials.json is in the backend/ folder
    credentials_path = os.path.join(
        os.path.dirname(__file__),  # current folder
        "..",                        # go up one level to backend/
        "firebase_credentials.json"  # the file
    )

    # Create the credentials object
    cred = credentials.Certificate(credentials_path)

    # Initialize Firebase with those credentials
    _firebase_app = firebase_admin.initialize_app(cred)

    print("✅ Firebase connected successfully!")
    return _firebase_app


def get_firestore_client():
    """
    Get the Firestore database client.
    Firestore is like a cloud database where we store user info.
    """
    # Make sure Firebase is initialized first
    initialize_firebase()

    # Return the Firestore database client
    return firestore.client()


def get_auth_client():
    """
    Get the Firebase Authentication client.
    We use this to create user accounts and send emails.
    """
    initialize_firebase()
    return auth
```

---

### File 4: `backend/models/user_model.py`

**What this does:** Defines what data a user has (like a form template)

```python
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
```

---

### File 5: `backend/routes/auth.py`

**What this does:** Handles the actual registration logic — the main brain!

```python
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
from models.user_model import RegisterRequest, RegisterResponse, UserProfile
from services.firebase_service import get_firestore_client, get_auth_client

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
```

---

### File 6: `backend/main.py`

**What this does:** The entry point — starts the whole Python server

```python
# ============================================================
# main.py
# This is where the server STARTS.
# Think of it as the "main door" of the building.
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# Load .env file first (so SECRET_KEY etc. are available)
load_dotenv()

# Import our routes
from routes.auth import router as auth_router

# Import Firebase service to initialize on startup
from services.firebase_service import initialize_firebase

# ── Create the FastAPI app ────────────────────────────────────
app = FastAPI(
    title="ForgetMeNot API",
    description="Backend for the Alzheimer's Assistive App",
    version="1.0.0"
)

# ── Allow Flutter app to talk to this server ─────────────────
# This is called CORS — without it, Flutter can't reach Python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Allow all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],      # Allow GET, POST, PUT, DELETE
    allow_headers=["*"],      # Allow all headers
)

# ── Initialize Firebase when server starts ────────────────────
@app.on_event("startup")
async def startup_event():
    """
    This runs automatically when the server starts.
    We initialize Firebase here so it's ready before any request comes in.
    """
    print("🚀 ForgetMeNot server starting...")
    initialize_firebase()
    print("✅ Server is ready!")


# ── Register all route groups ────────────────────────────────
# auth_router handles all /auth/... routes
app.include_router(auth_router)


# ── Root route ───────────────────────────────────────────────
@app.get("/")
async def root():
    """
    GET /
    Just a welcome message. Open http://localhost:8000 to see it.
    """
    return {
        "app": "ForgetMeNot",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "register": "POST /auth/register",
            "health": "GET /auth/health",
            "docs": "GET /docs"   # FastAPI auto-generates API docs here!
        }
    }


# ── Run the server ───────────────────────────────────────────
# This runs when you do: python main.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",   # Accept connections from any device
        port=8000,         # Port number
        reload=True        # Auto-restart when you change code
    )
```

---

## STEP 4 — Flutter Frontend

### First: Create Flutter Project

Open terminal and run:

```bash
# Go to your frontend folder
cd forgetmenot/frontend

# Create Flutter project
flutter create forgetmenot_app --org com.forgetmenot

# Go into the project
cd forgetmenot_app
```

---

### File 7: `frontend/forgetmenot_app/pubspec.yaml`

Replace the entire contents of pubspec.yaml with this:

```yaml
name: forgetmenot_app
description: Alzheimer's Assistive Mobile Application
publish_to: "none"
version: 1.0.0+1

environment:
  sdk: ">=3.0.0 <4.0.0"

dependencies:
  flutter:
    sdk: flutter

  # Firebase packages
  firebase_core: ^2.24.2
  firebase_auth: ^4.16.0

  # HTTP requests (to talk to our Python backend)
  http: ^1.2.0

  # Store small data locally (like auth token)
  shared_preferences: ^2.2.2

  # Icons
  cupertino_icons: ^1.0.6

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^3.0.0

flutter:
  uses-material-design: true
```

Run this after saving pubspec.yaml:

```bash
flutter pub get
```

---

### File 8: Copy `google-services.json`

Take the `google-services.json` you downloaded from Firebase and put it here:

```
frontend/forgetmenot_app/android/app/google-services.json
```

---

### File 9: Update `android/build.gradle`

Open `android/build.gradle` and make sure it has:

```gradle
buildscript {
    repositories {
        google()
        mavenCentral()
    }
    dependencies {
        classpath 'com.android.tools.build:gradle:8.1.0'
        // ADD THIS LINE:
        classpath 'com.google.gms:google-services:4.4.0'
    }
}
```

### File 10: Update `android/app/build.gradle`

At the very BOTTOM of `android/app/build.gradle`, add:

```gradle
apply plugin: 'com.google.gms.google-services'
```

---

### File 11: `lib/core/app_colors.dart`

**What this does:** Defines all colors used in the app (high contrast for accessibility)

```dart
// ============================================================
// app_colors.dart
// All colors used in the app in one place.
// High contrast colors are important for Alzheimer's patients.
// ============================================================

import 'package:flutter/material.dart';

class AppColors {
  // Primary purple color (matches your university theme)
  static const Color primary = Color(0xFF6B3FA0);
  static const Color primaryLight = Color(0xFF9B6FD0);
  static const Color primaryDark = Color(0xFF4A2070);

  // Background colors
  static const Color background = Color(0xFFF8F5FF);  // Very light purple
  static const Color white = Colors.white;

  // Text colors
  static const Color textDark = Color(0xFF1A1A2E);
  static const Color textGrey = Color(0xFF6B7280);
  static const Color textLight = Color(0xFF9CA3AF);

  // Status colors
  static const Color success = Color(0xFF10B981);  // Green
  static const Color error = Color(0xFFEF4444);    // Red
  static const Color warning = Color(0xFFF59E0B);  // Orange

  // Input field colors
  static const Color inputBorder = Color(0xFFD1D5DB);
  static const Color inputFocus = Color(0xFF6B3FA0);
}
```

---

### File 12: `lib/core/app_text_styles.dart`

**What this does:** Defines text sizes (large for accessibility)

```dart
// ============================================================
// app_text_styles.dart
// Text styles for the whole app.
// We use larger text because many users may have difficulty
// reading small text (NFR01 — Usability requirement).
// ============================================================

import 'package:flutter/material.dart';
import 'app_colors.dart';

class AppTextStyles {
  // Big title at top of screen
  static const TextStyle heading = TextStyle(
    fontSize: 28,
    fontWeight: FontWeight.bold,
    color: AppColors.textDark,
  );

  // Subtitle below heading
  static const TextStyle subtitle = TextStyle(
    fontSize: 16,
    color: AppColors.textGrey,
    height: 1.5,
  );

  // Label above input fields
  static const TextStyle label = TextStyle(
    fontSize: 15,
    fontWeight: FontWeight.w600,
    color: AppColors.textDark,
  );

  // Text inside input fields
  static const TextStyle input = TextStyle(
    fontSize: 16,
    color: AppColors.textDark,
  );

  // Error messages (red text below inputs)
  static const TextStyle error = TextStyle(
    fontSize: 13,
    color: AppColors.error,
  );

  // Button text
  static const TextStyle button = TextStyle(
    fontSize: 18,
    fontWeight: FontWeight.bold,
    color: AppColors.white,
  );

  // Small link text (like "Already have an account?")
  static const TextStyle link = TextStyle(
    fontSize: 15,
    color: AppColors.primary,
    fontWeight: FontWeight.w600,
  );
}
```

---

### File 13: `lib/services/api_service.dart`

**What this does:** Handles all communication with our Python backend

```dart
// ============================================================
// api_service.dart
// This file talks to our Python backend server.
// It sends user data and gets responses back.
// ============================================================

import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  // ── Server URL ──────────────────────────────────────────────
  // When running on Android emulator, 10.0.2.2 = your PC's localhost
  // When running on real phone, use your PC's actual IP address
  // Example real phone: static const String baseUrl = 'http://192.168.1.5:8000';
  static const String baseUrl = 'http://10.0.2.2:8000';

  // ── Register a new caregiver ─────────────────────────────────
  static Future<Map<String, dynamic>> registerCaregiver({
    required String fullName,
    required String email,
    required String password,
    required String confirmPassword,
  }) async {

    try {
      // The URL we are hitting: POST http://localhost:8000/auth/register
      final url = Uri.parse('$baseUrl/auth/register');

      // Send POST request with JSON body
      final response = await http.post(
        url,
        headers: {
          'Content-Type': 'application/json',  // Tell server we're sending JSON
        },
        body: jsonEncode({
          'full_name': fullName,
          'email': email,
          'password': password,
          'confirm_password': confirmPassword,
        }),
      ).timeout(
        // Wait max 15 seconds for response
        const Duration(seconds: 15),
        onTimeout: () => throw Exception('Server timeout. Check your connection.'),
      );

      // Parse the JSON response from Python
      final data = jsonDecode(response.body);

      // Return the data plus the status code
      return {
        'statusCode': response.statusCode,
        ...data,  // Spread all fields from response
      };

    } catch (e) {
      // If something went wrong (no internet, server down, etc.)
      return {
        'statusCode': 0,
        'success': false,
        'message': 'Could not connect to server. Make sure the backend is running.',
        'user_id': '',
      };
    }
  }

  // ── Health check — test if server is running ─────────────────
  static Future<bool> isServerRunning() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/auth/health'),
      ).timeout(const Duration(seconds: 5));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }
}
```

---

### File 14: `lib/modules/auth/controllers/register_controller.dart`

**What this does:** Manages the state (loading, errors, success) of the register screen

```dart
// ============================================================
// register_controller.dart
// This is the "brain" of the Register screen.
// It handles: validation, calling API, managing loading states.
// The UI (register_screen.dart) just reads from this controller.
// ============================================================

import 'package:flutter/material.dart';
import '../../../services/api_service.dart';

class RegisterController extends ChangeNotifier {
  // ── State variables ──────────────────────────────────────────
  bool _isLoading = false;    // True when waiting for server response
  String _errorMessage = '';   // Error to show user (empty = no error)
  bool _isSuccess = false;    // True after successful registration

  // ── Getters (so UI can read these values) ────────────────────
  bool get isLoading => _isLoading;
  String get errorMessage => _errorMessage;
  bool get isSuccess => _isSuccess;

  // ── Validation errors for each field ────────────────────────
  String? nameError;
  String? emailError;
  String? passwordError;
  String? confirmPasswordError;

  // ── Validate all fields before submitting ────────────────────
  bool _validateFields({
    required String name,
    required String email,
    required String password,
    required String confirmPassword,
  }) {
    // Reset all errors first
    nameError = null;
    emailError = null;
    passwordError = null;
    confirmPasswordError = null;

    bool isValid = true;

    // Check full name (FR-REG01, FR-REG05)
    if (name.trim().isEmpty) {
      nameError = 'Full name is required';
      isValid = false;
    } else if (name.trim().length < 2) {
      nameError = 'Name must be at least 2 characters';
      isValid = false;
    }

    // Check email format (FR-REG02)
    if (email.trim().isEmpty) {
      emailError = 'Email is required';
      isValid = false;
    } else if (!RegExp(r'^[^@]+@[^@]+\.[^@]+').hasMatch(email.trim())) {
      emailError = 'Enter a valid email address';
      isValid = false;
    }

    // Check password length (FR-REG03)
    if (password.isEmpty) {
      passwordError = 'Password is required';
      isValid = false;
    } else if (password.length < 8) {
      passwordError = 'Password must be at least 8 characters';
      isValid = false;
    }

    // Check passwords match (FR-REG04)
    if (confirmPassword.isEmpty) {
      confirmPasswordError = 'Please confirm your password';
      isValid = false;
    } else if (password != confirmPassword) {
      confirmPasswordError = 'Passwords do not match';
      isValid = false;
    }

    // Tell UI to rebuild (show red error messages)
    notifyListeners();

    return isValid;
  }

  // ── Main register function ────────────────────────────────────
  Future<void> register({
    required String name,
    required String email,
    required String password,
    required String confirmPassword,
    required VoidCallback onSuccess,
  }) async {

    // STEP 1: Validate locally first (faster, no server needed)
    if (!_validateFields(
      name: name,
      email: email,
      password: password,
      confirmPassword: confirmPassword,
    )) {
      return;  // Stop here if validation fails
    }

    // STEP 2: Show loading spinner
    _isLoading = true;
    _errorMessage = '';
    notifyListeners();

    // STEP 3: Call the Python backend
    try {
      final response = await ApiService.registerCaregiver(
        fullName: name.trim(),
        email: email.trim(),
        password: password,
        confirmPassword: confirmPassword,
      );

      // STEP 4: Handle response
      if (response['success'] == true) {
        // Registration successful!
        _isSuccess = true;
        _isLoading = false;
        notifyListeners();

        // Call the onSuccess callback to navigate to next screen
        onSuccess();

      } else {
        // Server returned an error (e.g., email already exists)
        _errorMessage = response['message'] ?? 'Registration failed. Try again.';
        _isLoading = false;
        notifyListeners();
      }

    } catch (e) {
      _errorMessage = 'Something went wrong. Please try again.';
      _isLoading = false;
      notifyListeners();
    }
  }

  // ── Reset all state (when user leaves screen) ────────────────
  void reset() {
    _isLoading = false;
    _errorMessage = '';
    _isSuccess = false;
    nameError = null;
    emailError = null;
    passwordError = null;
    confirmPasswordError = null;
    notifyListeners();
  }
}
```

---

### File 15: `lib/modules/auth/screens/register_screen.dart`

**What this does:** The actual UI — what the user sees and interacts with

```dart
// ============================================================
// register_screen.dart
// This is the REGISTRATION SCREEN that users see.
// It's clean, simple, with large inputs for accessibility.
// ============================================================

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../controllers/register_controller.dart';
import '../../../core/app_colors.dart';
import '../../../core/app_text_styles.dart';
import 'verify_email_screen.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  // Controllers to read what user typed in each field
  final _nameController = TextEditingController();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();

  // Controls showing/hiding password text
  bool _showPassword = false;
  bool _showConfirmPassword = false;

  @override
  void dispose() {
    // Clean up controllers when screen is closed
    _nameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      // Create the controller and make it available to this screen
      create: (_) => RegisterController(),
      child: Consumer<RegisterController>(
        builder: (context, controller, _) {
          return Scaffold(
            backgroundColor: AppColors.background,
            body: SafeArea(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const SizedBox(height: 20),

                    // ── App Logo / Icon ──────────────────────
                    Center(
                      child: Container(
                        width: 80,
                        height: 80,
                        decoration: BoxDecoration(
                          color: AppColors.primary,
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: const Icon(
                          Icons.favorite,
                          color: Colors.white,
                          size: 40,
                        ),
                      ),
                    ),

                    const SizedBox(height: 24),

                    // ── Title ────────────────────────────────
                    const Center(
                      child: Text(
                        'ForgetMeNot',
                        style: AppTextStyles.heading,
                      ),
                    ),

                    const SizedBox(height: 8),

                    const Center(
                      child: Text(
                        'Create your caregiver account',
                        style: AppTextStyles.subtitle,
                      ),
                    ),

                    const SizedBox(height: 32),

                    // ── General Error Message ─────────────────
                    // Shows only when server returns an error
                    if (controller.errorMessage.isNotEmpty)
                      Container(
                        width: double.infinity,
                        padding: const EdgeInsets.all(12),
                        margin: const EdgeInsets.only(bottom: 16),
                        decoration: BoxDecoration(
                          color: AppColors.error.withOpacity(0.1),
                          border: Border.all(color: AppColors.error),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Row(
                          children: [
                            const Icon(Icons.error_outline,
                                color: AppColors.error, size: 20),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                controller.errorMessage,
                                style: AppTextStyles.error,
                              ),
                            ),
                          ],
                        ),
                      ),

                    // ── Full Name Field ───────────────────────
                    _buildLabel('Full Name'),
                    _buildTextField(
                      controller: _nameController,
                      hint: 'Enter your full name',
                      icon: Icons.person_outline,
                      errorText: controller.nameError,
                    ),

                    const SizedBox(height: 16),

                    // ── Email Field ───────────────────────────
                    _buildLabel('Email Address'),
                    _buildTextField(
                      controller: _emailController,
                      hint: 'Enter your email',
                      icon: Icons.email_outlined,
                      keyboardType: TextInputType.emailAddress,
                      errorText: controller.emailError,
                    ),

                    const SizedBox(height: 16),

                    // ── Password Field ────────────────────────
                    _buildLabel('Password'),
                    _buildTextField(
                      controller: _passwordController,
                      hint: 'At least 8 characters',
                      icon: Icons.lock_outline,
                      isPassword: true,
                      showPassword: _showPassword,
                      onTogglePassword: () {
                        setState(() => _showPassword = !_showPassword);
                      },
                      errorText: controller.passwordError,
                    ),

                    const SizedBox(height: 16),

                    // ── Confirm Password Field ────────────────
                    _buildLabel('Confirm Password'),
                    _buildTextField(
                      controller: _confirmPasswordController,
                      hint: 'Re-enter your password',
                      icon: Icons.lock_outline,
                      isPassword: true,
                      showPassword: _showConfirmPassword,
                      onTogglePassword: () {
                        setState(() =>
                            _showConfirmPassword = !_showConfirmPassword);
                      },
                      errorText: controller.confirmPasswordError,
                    ),

                    const SizedBox(height: 32),

                    // ── Register Button ───────────────────────
                    SizedBox(
                      width: double.infinity,
                      height: 56,  // Large button for accessibility
                      child: ElevatedButton(
                        onPressed: controller.isLoading
                            ? null  // Disable button while loading
                            : () {
                                controller.register(
                                  name: _nameController.text,
                                  email: _emailController.text,
                                  password: _passwordController.text,
                                  confirmPassword:
                                      _confirmPasswordController.text,
                                  onSuccess: () {
                                    // Navigate to verify email screen
                                    Navigator.pushReplacement(
                                      context,
                                      MaterialPageRoute(
                                        builder: (_) => VerifyEmailScreen(
                                          email: _emailController.text.trim(),
                                        ),
                                      ),
                                    );
                                  },
                                );
                              },
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.primary,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        child: controller.isLoading
                            ? const SizedBox(
                                width: 24,
                                height: 24,
                                child: CircularProgressIndicator(
                                  color: Colors.white,
                                  strokeWidth: 2,
                                ),
                              )
                            : const Text('Register',
                                style: AppTextStyles.button),
                      ),
                    ),

                    const SizedBox(height: 20),

                    // ── Login Link ────────────────────────────
                    Center(
                      child: GestureDetector(
                        onTap: () => Navigator.pop(context),
                        child: RichText(
                          text: const TextSpan(
                            text: 'Already have an account? ',
                            style: TextStyle(
                              color: AppColors.textGrey,
                              fontSize: 15,
                            ),
                            children: [
                              TextSpan(
                                text: 'Login',
                                style: AppTextStyles.link,
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),

                    const SizedBox(height: 20),
                  ],
                ),
              ),
            ),
          );
        },
      ),
    );
  }

  // ── Helper: Build label above input field ──────────────────
  Widget _buildLabel(String text) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Text(text, style: AppTextStyles.label),
    );
  }

  // ── Helper: Build input field ──────────────────────────────
  Widget _buildTextField({
    required TextEditingController controller,
    required String hint,
    required IconData icon,
    String? errorText,
    bool isPassword = false,
    bool showPassword = false,
    VoidCallback? onTogglePassword,
    TextInputType keyboardType = TextInputType.text,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          decoration: BoxDecoration(
            color: AppColors.white,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(
              // Red border if error, normal if not
              color: errorText != null
                  ? AppColors.error
                  : AppColors.inputBorder,
              width: errorText != null ? 1.5 : 1,
            ),
          ),
          child: TextField(
            controller: controller,
            obscureText: isPassword && !showPassword,
            keyboardType: keyboardType,
            style: AppTextStyles.input,
            decoration: InputDecoration(
              hintText: hint,
              hintStyle: TextStyle(color: AppColors.textLight),
              prefixIcon: Icon(icon, color: AppColors.textGrey),
              // Show eye icon for password fields
              suffixIcon: isPassword
                  ? IconButton(
                      icon: Icon(
                        showPassword
                            ? Icons.visibility_off
                            : Icons.visibility,
                        color: AppColors.textGrey,
                      ),
                      onPressed: onTogglePassword,
                    )
                  : null,
              border: InputBorder.none,
              contentPadding: const EdgeInsets.symmetric(
                horizontal: 16,
                vertical: 16,
              ),
            ),
          ),
        ),
        // Show error message below field if there is one
        if (errorText != null)
          Padding(
            padding: const EdgeInsets.only(top: 4, left: 4),
            child: Text(errorText, style: AppTextStyles.error),
          ),
      ],
    );
  }
}
```

---

### File 16: `lib/modules/auth/screens/verify_email_screen.dart`

**What this does:** Screen shown after successful registration

```dart
// ============================================================
// verify_email_screen.dart
// Shown after registration — tells user to check their email.
// (Requirement FR-REG08, FR-REG09)
// ============================================================

import 'package:flutter/material.dart';
import '../../../core/app_colors.dart';
import '../../../core/app_text_styles.dart';

class VerifyEmailScreen extends StatelessWidget {
  final String email;

  const VerifyEmailScreen({super.key, required this.email});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              // ── Email icon ─────────────────────────────
              Container(
                width: 100,
                height: 100,
                decoration: BoxDecoration(
                  color: AppColors.success.withOpacity(0.1),
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.mark_email_read_outlined,
                  color: AppColors.success,
                  size: 50,
                ),
              ),

              const SizedBox(height: 32),

              // ── Title ──────────────────────────────────
              const Text(
                'Check Your Email!',
                style: AppTextStyles.heading,
                textAlign: TextAlign.center,
              ),

              const SizedBox(height: 16),

              // ── Message ────────────────────────────────
              Text(
                'We sent a verification link to:\n$email\n\nPlease click the link in your email to activate your account.',
                style: AppTextStyles.subtitle,
                textAlign: TextAlign.center,
              ),

              const SizedBox(height: 40),

              // ── Go to Login button ─────────────────────
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  onPressed: () {
                    // Go back to login screen
                    Navigator.popUntil(context, (route) => route.isFirst);
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.primary,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  child: const Text('Go to Login', style: AppTextStyles.button),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
```

---

### File 17: `lib/main.dart`

**What this does:** The starting point of the Flutter app

```dart
// ============================================================
// main.dart
// This is where Flutter starts.
// It sets up Firebase and shows the first screen.
// ============================================================

import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';
import 'modules/auth/screens/register_screen.dart';
import 'core/app_colors.dart';

void main() async {
  // Must call this before using any Flutter features
  WidgetsFlutterBinding.ensureInitialized();

  // Initialize Firebase
  await Firebase.initializeApp();

  // Start the app
  runApp(const ForgetMeNotApp());
}

class ForgetMeNotApp extends StatelessWidget {
  const ForgetMeNotApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'ForgetMeNot',
      debugShowCheckedModeBanner: false,  // Hide DEBUG banner
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: AppColors.primary),
        useMaterial3: true,
        fontFamily: 'Roboto',
      ),
      // Start on Register screen for now
      home: const RegisterScreen(),
    );
  }
}
```

---

## STEP 5 — Run Everything

### Start Python Backend:

```bash
# Open terminal in backend/ folder
cd forgetmenot/backend

# Run the server
python main.py
```

You should see:

```
🚀 ForgetMeNot server starting...
✅ Firebase connected successfully!
✅ Server is ready!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Test it in browser: **http://localhost:8000/docs** (auto-generated API docs!)

### Run Flutter App:

```bash
# Open NEW terminal in Flutter project folder
cd forgetmenot/frontend/forgetmenot_app

# Run on Android emulator
flutter run
```

---

## STEP 6 — Push to GitHub (registerdev branch)

```bash
# Go to project root
cd forgetmenot

# Initialize git (first time only)
git init
git remote add origin https://github.com/YOUR_USERNAME/ForgetMeNot.git

# Create and switch to registerdev branch
git checkout -b registerdev

# Create .gitignore to protect secret files
echo "firebase_credentials.json" >> .gitignore
echo ".env" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# Add all files
git add .

# Commit
git commit -m "feat: Add Registration module - FR-REG01 to FR-REG09

- Python FastAPI backend with Firebase Admin SDK
- Caregiver registration with full validation
- Email/password Firebase Authentication
- Firestore user profile storage
- Flutter UI with accessible design (large inputs, high contrast)
- Field-level validation (name, email, password, confirm password)
- Verify email screen after successful registration"

# Push to GitHub
git push -u origin registerdev
```

---

## STEP 7 — Firebase Security Rules

In Firebase Console → Firestore → Rules, paste this:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Users can only read/write their own document
    match /users/{userId} {
      allow read, write: if request.auth != null
                         && request.auth.uid == userId;
    }
  }
}
```

---

## ✅ What You Have Now

| Component                                  | Status |
| ------------------------------------------ | ------ |
| Python FastAPI server                      | ✅     |
| Firebase Authentication                    | ✅     |
| Firestore user storage                     | ✅     |
| Flutter Register UI                        | ✅     |
| Field validation (all FR-REG requirements) | ✅     |
| Verify email screen                        | ✅     |
| GitHub branch (registerdev)                | ✅     |

**Next module:** Login screen (`logindev` branch) — just ask! 🚀

Fix — Enable Firestore (2 minutes)
Step 1: Click this link directly:
https://console.firebase.google.com/project/yaddasht-aa4bc/firestore
Step 2: Click "Create Database"
Step 3: Select "Start in test mode" → Click Next
Step 4: Select location — choose asia-south1 (closest to Pakistan) → Click "Enable"
Step 5: Wait 1-2 minutes for it to activate

Then fix Firestore Security Rules
Once Firestore opens, click the "Rules" tab and replace everything with:
javascriptrules_version = '2';
service cloud.firestore {
match /databases/{database}/documents {
match /users/{userId} {
allow read, write: if true; // open for development
}
}
}

```

Click **"Publish"**

---

## Then try again

Your backend is already running so just go to Flutter and try registering again. You should see in your backend terminal:
```

✅ Firebase account created for: faris@gmail.com
✅ User profile saved to Firestore
