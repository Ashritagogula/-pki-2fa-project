#!/usr/bin/env python3
import base64
import subprocess
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def load_private_key(path: str) -> rsa.RSAPrivateKey:
    data = Path(path).read_bytes()
    return serialization.load_pem_private_key(data, password=None)


def load_public_key(path: str) -> rsa.RSAPublicKey:
    data = Path(path).read_bytes()
    return serialization.load_pem_public_key(data)


def sign_message(message: str, private_key: rsa.RSAPrivateKey) -> bytes:
    """
    Sign a message using RSA-PSS with SHA-256.
    """
    message_bytes = message.encode("utf-8")
    return private_key.sign(
        message_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )


def encrypt_with_public_key(data: bytes, public_key: rsa.RSAPublicKey) -> bytes:
    """
    Encrypt data using RSA/OAEP with SHA-256.
    """
    return public_key.encrypt(
        data,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )


def get_latest_commit_hash() -> str:
    result = subprocess.check_output(
        ["git", "log", "-1", "--format=%H"],
        text=True,
    ).strip()
    if len(result) != 40:
        raise ValueError(f"Unexpected commit hash: {result}")
    return result


def main() -> None:
    commit_hash = get_latest_commit_hash()

    student_private = load_private_key("student_private.pem")
    instructor_public = load_public_key("instructor_public.pem")

    signature = sign_message(commit_hash, student_private)
    encrypted_signature = encrypt_with_public_key(signature, instructor_public)

    encoded = base64.b64encode(encrypted_signature).decode("ascii")

    print("Commit Hash:", commit_hash)
    print("Encrypted Signature:", encoded)


if __name__ == "__main__":
    main()
