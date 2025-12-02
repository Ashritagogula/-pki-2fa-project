from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .crypto_utils import load_private_key, decrypt_seed, save_seed, load_seed
from .totp_utils import generate_totp_code, verify_totp_code, seconds_remaining_in_period

app = FastAPI()

class DecryptSeedRequest(BaseModel):
    encrypted_seed: str

class Verify2FARequest(BaseModel):
    code: str | None = None

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/decrypt-seed")
def decrypt_seed_endpoint(body: DecryptSeedRequest):
    """
    1. Load student private key
    2. Decrypt encrypted_seed using RSA/OAEP-SHA256
    3. Validate 64-char hex
    4. Save to /data/seed.txt
    """
    try:
        private_key = load_private_key("student_private.pem")
        hex_seed = decrypt_seed(body.encrypted_seed, private_key)
        save_seed(hex_seed)
        return {"status": "ok"}
    except Exception:
        # In production: log the real error
        raise HTTPException(status_code=500, detail="Decryption failed")

@app.get("/generate-2fa")
def generate_2fa():
    """
    Read seed from /data/seed.txt, generate TOTP and remaining seconds.
    """
    try:
        hex_seed = load_seed()
        code = generate_totp_code(hex_seed)
        valid_for = seconds_remaining_in_period(30)
        return {"code": code, "valid_for": valid_for}
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal error")

@app.post("/verify-2fa")
def verify_2fa(body: Verify2FARequest):
    """
    - 400 if code missing
    - 500 if seed missing
    - 200 {"valid": true/false} otherwise
    """
    if not body.code:
        raise HTTPException(status_code=400, detail="Missing code")

    try:
        hex_seed = load_seed()
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")

    is_valid = verify_totp_code(hex_seed, body.code, valid_window=1)
    return {"valid": bool(is_valid)}
