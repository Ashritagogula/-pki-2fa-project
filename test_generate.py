import requests

url = "http://127.0.0.1:8080/generate-2fa"

response = requests.get(url)

print("Status code:", response.status_code)
print("Response:", response.text)
