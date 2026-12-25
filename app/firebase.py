import os
from pathlib import Path

import firebase_admin
from dotenv import load_dotenv
from firebase_admin import credentials, firestore

# Load environment variables from backend/.env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID")
CREDENTIALS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

if not PROJECT_ID:
    raise RuntimeError("FIREBASE_PROJECT_ID is missing")

if not CREDENTIALS_PATH:
    raise RuntimeError("GOOGLE_APPLICATION_CREDENTIALS is missing")

# Resolve the service account file relative to backend directory
key_path = Path(CREDENTIALS_PATH)
if not key_path.is_absolute():
    key_path = BASE_DIR / key_path

if not key_path.exists():
    raise FileNotFoundError(
        f"Firebase service account not found: {key_path}"
    )

# Initialize Firebase only once
if not firebase_admin._apps:
    cred = credentials.Certificate(str(key_path))
    firebase_admin.initialize_app(
        cred,
        {"projectId": PROJECT_ID}
    )

# Firestore database client
db = firestore.client()

def get_db():
    return db