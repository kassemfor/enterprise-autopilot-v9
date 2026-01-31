import os, json
from typing import Any
from cryptography.fernet import Fernet, InvalidToken

_KEY_ENV="DATA_ENCRYPTION_KEY"

def _fernet():
    key=os.getenv(_KEY_ENV,"").strip()
    if not key:
        return None
    try:
        return Fernet(key.encode("utf-8"))
    except Exception:
        return None

def load_enc_json(path: str, default: Any):
    if not os.path.exists(path):
        return default
    b=open(path,"rb").read()
    f=_fernet()
    if f is None:
        try:
            return json.loads(b.decode("utf-8"))
        except Exception:
            return default
    try:
        pt=f.decrypt(b)
        return json.loads(pt.decode("utf-8"))
    except InvalidToken:
        return default
    except Exception:
        return default

def save_enc_json(path: str, obj: Any):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data=json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
    f=_fernet()
    if f is None:
        open(path,"wb").write(data)
        return
    ct=f.encrypt(data)
    open(path,"wb").write(ct)
