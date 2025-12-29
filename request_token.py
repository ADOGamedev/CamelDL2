import urllib.request, urllib.parse, urllib, urllib.error
import json

def get_token():
    client_id = "fa4da50aed8148f394e3b12ec10d808f"
    client_secret = "cc841d9c17394bf19bd72dbd5e30dd60"

    url = "https://accounts.spotify.com/api/token"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded" 
    }
    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret
    }

    data_encoded = urllib.parse.urlencode(data).encode("utf-8")

    request = urllib.request.Request(url, data=data_encoded, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request) as response:
            data = response.read().decode()
    except Exception as e:
        print(e)
        return
    
    json_data = json.loads(data)
    token = json_data["access_token"]

    return token