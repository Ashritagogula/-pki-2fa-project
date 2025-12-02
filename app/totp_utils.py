import base64
import time
import pyotp

def _hex_to_base32(hex_seed: str) -> str:
    """Convert 64-char hex seed to base32 string."""
    seed_bytes = bytes.fromhex(hex_seed)
    b32 = base64.b32encode(seed_bytes).decode("utf-8")
    return b32

def generate_totp_code(hex_seed: str) -> str:
    """Generate current 6-digit TOTP code (SHA-1, 30s)."""
    b32 = _hex_to_base32(hex_seed)
    totp = pyotp.TOTP(b32, digits=6, interval=30)  # SHA-1 by default
    return totp.now()

def verify_totp_code(hex_seed: str, code: str, valid_window: int = 1) -> bool:
    """
    Verify TOTP with ±valid_window periods (±30s when window=1).
    """
    b32 = _hex_to_base32(hex_seed)
    totp = pyotp.TOTP(b32, digits=6, interval=30)
    return totp.verify(code, valid_window=valid_window)

def seconds_remaining_in_period(interval: int = 30) -> int:
    """Seconds left in current TOTP period."""
    now = int(time.time())
    return interval - (now % interval)
