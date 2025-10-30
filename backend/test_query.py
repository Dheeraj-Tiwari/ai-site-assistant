import requests

URL = "http://127.0.0.1:8000/query"

payload = {"query": "What courses does VIT Chennai offer?"}
headers = {"Content-Type": "application/json"}

res = requests.post(URL, json=payload, headers=headers)

print("Status code:", res.status_code)
print("Response:", res.json())
