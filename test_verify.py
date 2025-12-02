import requests

# 1. Get current 2FA code from /generate-2fa
gen_resp = requests.get("http://127.0.0.1:8080/generate-2fa").json()
code = gen_resp.get("code")
print("Code from /generate-2fa:", code)

# 2. Send it to /verify-2fa
verify_resp = requests.post(
    "http://127.0.0.1:8080/verify-2fa",
    json={"code": code}
)

print("Status code:", verify_resp.status_code)
print("Response:", verify_resp.text)
