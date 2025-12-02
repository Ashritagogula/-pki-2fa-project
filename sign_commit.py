import base64
import subprocess
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


def get_latest_commit_hash() -> str:
    """
    Get latest commit hash using git.
    """
    result = subprocess.run(
        ["git", "log", "-1", "--format=%H"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def load_private_key(path: str = "student_private.pem"):
    with open(path, "rb") as f:
        key_data = f.read()
    return serialization.load_pem_private_key(key_data, password=None)


def load_public_key(path: str = "instructor_public.pem"):
    with open(path, "rb") as f:
        key_data = f.read()
    return serialization.load_pem_public_key(key_data)


def sign_message(message: str, private_key) -> bytes:
    """
    Sign ASCII commit hash using RSA-PSS + SHA-256, max salt length.
    """
    message_bytes = message.encode("utf-8")
    signature = private_key.sign(
        message_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    return signature


def encrypt_with_public_key(data: bytes, public_key) -> bytes:
    """
    Encrypt data using RSA-OAEP + SHA-256.
    """
    ciphertext = public_key.encrypt(
        data,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return ciphertext


def main():
    # 1. Get latest commit hash from git
    commit_hash = get_latest_commit_hash()
    print("Commit hash:", commit_hash)

    # 2. Load keys
    student_private = load_private_key("student_private.pem")
    instructor_public = load_public_key("instructor_public.pem")

    # 3. Sign commit hash
    signature = sign_message(commit_hash, student_private)

    # 4. Encrypt signature with instructor public key
    encrypted_signature = encrypt_with_public_key(signature, instructor_public)

    # 5. Base64 encode to single-line string
    encrypted_signature_b64 = base64.b64encode(encrypted_signature).decode("utf-8")

    print("\n===== COPY THESE FOR SUBMISSION =====")
    print("Commit Hash:")
    print(commit_hash)
    print("\nEncrypted Commit Signature (Base64, single line):")
    print(encrypted_signature_b64)


if __name__ == "__main__":
    main()
