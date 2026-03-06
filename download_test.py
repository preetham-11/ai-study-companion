import requests

url = "https://ncert.nic.in/textbook/pdf/aemr1dd.zip"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "*/*",
    "Referer": "https://ncert.nic.in/"
}

response = requests.get(url, headers=headers, stream=True)

if response.status_code == 200:
    with open("aemr1dd.zip", "wb") as f:
        for chunk in response.iter_content(1024):
            f.write(chunk)
    print("Downloaded successfully")
else:
    print("Failed:", response.status_code)