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
    # NEW — correct path
    credentials_path = os.path.join(
        os.path.dirname(__file__),  # services/ folder
        "..",                        # goes up to backend/
        "firebase_credentials.json"  # file is in backend/ ✅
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