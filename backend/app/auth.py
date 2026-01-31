import os, json, time
from typing import Optional, Dict
from jose import jwt, JWTError
import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
AUTH_DIR = os.path.join(DATA_DIR, "auth")
os.makedirs(AUTH_DIR, exist_ok=True)
USERS_PATH = os.path.join(AUTH_DIR, "users.json")

JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise ValueError("JWT_SECRET environment variable must be set for production security")
JWT_ALG = "HS256"
TOKEN_TTL_SECONDS = 60*60*12

# Direct bcrypt functions for Python 3.14 compatibility
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception:
        return False

bearer = HTTPBearer(auto_error=False)

def _load_users():
    if not os.path.exists(USERS_PATH):
        return []
    with open(USERS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def _save_users(users):
    with open(USERS_PATH, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def ensure_default_users():
    if os.path.exists(USERS_PATH) and os.path.getsize(USERS_PATH) > 2:
        return
    users=[
        {"username":"admin","role":"admin","password_hash": hash_password("admin123")},
        {"username":"author","role":"author","password_hash": hash_password("author123")},
        {"username":"reviewer","role":"reviewer","password_hash": hash_password("reviewer123")},
        {"username":"viewer","role":"viewer","password_hash": hash_password("viewer123")},
    ]
    _save_users(users)

def authenticate(username: str, password: str) -> Optional[Dict]:
    for u in _load_users():
        if u.get("username")==username and verify_password(password, u.get("password_hash","")):
            return {"username": u["username"], "role": u["role"]}
    return None

def create_token(user: Dict) -> str:
    now = int(time.time())
    payload = {"sub": user["username"], "role": user["role"], "iat": now, "exp": now + TOKEN_TTL_SECONDS}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

def decode_token(token: str) -> Dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    if creds is None:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    data = decode_token(creds.credentials)
    return {"username": data.get("sub"), "role": data.get("role")}

def require_role(*roles):
    def _dep(user=Depends(get_current_user)):
        if user.get("role") not in roles:
            raise HTTPException(status_code=403, detail=f"Requires role: {roles}")
        return user
    return _dep
