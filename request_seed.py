import requests

API_URL = "https://eajeyq4r3zljoq4rpovy2nthda0vtjqf.lambda-url.ap-south-1.on.aws"

student_id = "23P31A0517"
repo_url = "https://github.com/Ashritagogula/-pki-2fa-project"

with open("student_public.pem", "r") as f:
    public_key = f.read()

payload = {
    "student_id": student_id,
    "github_repo_url": repo_url,
    "public_key": public_key
}


response = requests.post(API_URL, json=payload)
print(response.json())
