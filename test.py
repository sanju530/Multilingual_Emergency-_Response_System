import requests

url = "http://localhost:8000/upload"
files = {"audio": open("sample.wav", "rb")}
data = {"location": "Delhi"}

resp = requests.post(url, files=files, data=data)
print(resp.json())
