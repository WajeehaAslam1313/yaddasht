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
try:
    from routes.auth import router as auth_router
except ModuleNotFoundError:
    from backend.routes.auth import router as auth_router

# Import Firebase service to initialize on startup
try:
    from services.firebase_service import initialize_firebase
except ModuleNotFoundError:
    from backend.services.firebase_service import initialize_firebase

# ── Create the FastAPI app ────────────────────────────────────
app = FastAPI(
    title="YADDASHT API",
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