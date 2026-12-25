import os
from datetime import datetime,timezone, timedelta

from jose import JWSError,jwt
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
TOKEN_EXPIRY_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRY_MINUTES","1440"))

if not SECRET_KEY:
    raise RuntimeError("JWT Access Key is Missing")

def create_access_token(driver_id:str, phone:str)-> str:
    expires_st= datetime.now(timezone.utc)+ timedelta(minutes=TOKEN_EXPIRY_MINUTES)

    payload ={
        "driver_id":driver_id,
        "phone":phone,
        "exp":expires_st
    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

def decode_access_token(token:str):
    try:
        return jwt.decode(token,SECRET_KEY,algorithms=ALGORITHM)
    except JWSError:
        return None
