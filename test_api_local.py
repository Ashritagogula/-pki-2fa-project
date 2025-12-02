from fastapi.testclient import TestClient
import json

from app.main import app

client = TestClient(app)

def test_decrypt_seed():
    # 1. Read encrypted seed from file
    with open("encrypted_seed.txt", "r") as f:
        encrypted_seed = f.read().strip()

    resp = client.post(
        "/decrypt-seed",
        json={"encrypted_seed": encrypted_seed}
    )

    print("### /decrypt-seed ###")
    print("Status:", resp.status_code)
    print("Body  :", resp.text)

def test_generate_2fa():
    resp = client.get("/generate-2fa")

    print("\n### /generate-2fa ###")
    print("Status:", resp.status_code)
    print("Body  :", resp.text)

    if resp.status_code == 200:
        data = resp.json()
        return data["code"]
    return None

def test_verify_2fa(code: str):
    resp = client.post("/verify-2fa", json={"code": code})

    print("\n### /verify-2fa (correct code) ###")
    print("Status:", resp.status_code)
    print("Body  :", resp.text)

    # Also test with a wrong code
    resp_wrong = client.post("/verify-2fa", json={"code": "000000"})
    print("\n### /verify-2fa (wrong code) ###")
    print("Status:", resp_wrong.status_code)
    print("Body  :", resp_wrong.text)

if __name__ == "__main__":
    test_decrypt_seed()
    code = test_generate_2fa()
    if code:
        test_verify_2fa(code)
