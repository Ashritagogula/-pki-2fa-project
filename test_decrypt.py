import requests

# Read encrypted seed from file
with open("encrypted_seed.txt", "r") as f:
    encrypted_seed = f.read().strip()

url = "http://127.0.0.1:8080/decrypt-seed"

payload = {"encrypted_seed": encrypted_seed}

response = requests.post(url, json=payload)

print("Status code:", response.status_code)
print("Response:", response.text)
