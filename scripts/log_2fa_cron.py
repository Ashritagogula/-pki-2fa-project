#!/usr/bin/env python3
import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow importing from app/
sys.path.append(str(Path(__file__).resolve().parents[1] / "app"))

from crypto_utils import load_seed
from totp_utils import generate_totp_code

def main():
    try:
        hex_seed = load_seed()
        code = generate_totp_code(hex_seed)
    except FileNotFoundError:
        print("Seed not decrypted yet", file=sys.stderr)
        return
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return

    now_utc = datetime.now(timezone.utc)
    timestamp = now_utc.strftime("%Y-%m-%d %H:%M:%S")
    print(f"{timestamp} - 2FA Code: {code}")

if __name__ == "__main__":
    main()
