import requests

URL = "http://127.0.0.1:8000/build"

payload = {"url": "https://www.vit.ac.in"}  # <-- change this to any site you want
headers = {"Content-Type": "application/json"}

res = requests.post(URL, json=payload, headers=headers)

print("Status code:", res.status_code)
print("Response:", res.json())
