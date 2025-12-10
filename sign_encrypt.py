# sign_encrypt.py
# Usage: python sign_encrypt.py
# Output: prints a single-line base64 encrypted signature and writes enc.b64

import sys
import base64
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

repo_root = Path(".").resolve()
commit_file = repo_root / "commit.txt"
priv_pem = repo_root / "student_private.pem"
instr_pub_pem = repo_root / "instructor_public.pem"
sig_bin = repo_root / "sig.bin"
enc_bin = repo_root / "enc.bin"
enc_b64 = repo_root / "enc.b64"

def read_commit():
    if not commit_file.exists():
        print("ERROR: commit.txt not found. Run 'git log -1 --format=%H' and save to commit.txt", file=sys.stderr)
        sys.exit(1)
    return commit_file.read_text().strip()

def load_private():
    if not priv_pem.exists():
        print("ERROR: student_private.pem not found in repo root.", file=sys.stderr)
        sys.exit(1)
    data = priv_pem.read_bytes()
    return serialization.load_pem_private_key(data, password=None)

def load_instructor_pub():
    if not instr_pub_pem.exists():
        print("ERROR: instructor_public.pem not found in repo root.", file=sys.stderr)
        sys.exit(1)
    data = instr_pub_pem.read_bytes()
    return serialization.load_pem_public_key(data)

def main():
    commit = read_commit()
    priv = load_private()
    instr_pub = load_instructor_pub()

    # Sign the ASCII commit hash using RSA-PSS-SHA256 with max salt length
    signature = priv.sign(
        commit.encode("utf-8"),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    sig_bin.write_bytes(signature)

    # Encrypt the signature with instructor public key using OAEP-SHA256
    ciphertext = instr_pub.encrypt(
        signature,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    enc_bin.write_bytes(ciphertext)

    # Base64 encode and write enc.b64 (single line)
    b64 = base64.b64encode(ciphertext).decode("utf-8")
    enc_b64.write_text(b64)

    # Print the single-line base64 to stdout (copy this for submission)
    print(b64)

if __name__ == "__main__":
    main()
