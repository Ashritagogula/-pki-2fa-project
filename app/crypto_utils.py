import base64
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

DATA_DIR = Path("/data")

def load_private_key(path: str = "student_private.pem"):
    """Load RSA private key from PEM file."""
    with open(path, "rb") as f:
        key_data = f.read()
    return serialization.load_pem_private_key(key_data, password=None)

def decrypt_seed(encrypted_seed_b64: str, private_key) -> str:
    """
    Decrypt base64-encoded encrypted seed using RSA/OAEP(SHA-256).
    Returns 64-char hex string.
    """
    # 1. Base64 decode
    ciphertext = base64.b64decode(encrypted_seed_b64)

    # 2. RSA/OAEP-SHA256 decrypt
    plaintext_bytes = private_key.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    seed = plaintext_bytes.decode("utf-8").strip()

    # 3. Validate 64-char hex
    if len(seed) != 64:
        raise ValueError("Seed must be 64-character hex")

    allowed = "0123456789abcdef"
    if any(c not in allowed for c in seed):
        raise ValueError("Seed must contain only lowercase hex characters")

    return seed

def save_seed(hex_seed: str):
    """Persist hex seed to /data/seed.txt."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    seed_path = DATA_DIR / "seed.txt"
    seed_path.write_text(hex_seed, encoding="utf-8")

def load_seed() -> str:
    """Load stored seed from /data/seed.txt."""
    seed_path = DATA_DIR / "seed.txt"
    if not seed_path.exists():
        raise FileNotFoundError("Seed not decrypted yet")
    return seed_path.read_text(encoding="utf-8").strip()
