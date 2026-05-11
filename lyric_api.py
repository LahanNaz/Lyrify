import requests

def fetch_lyrics(artist, track):
    url = "https://lrclib.net/api/get"
    
    params = {
        "artist_name": artist,
        "track_name": track
    }

    try:
        response = requests.get(url, params=params)

        # Check if request worked
        if response.status_code != 200:
            print(f"Error: {response.status_code}")
            return "Unavailable"

        data = response.json()
        return data.get("syncedLyrics") or "Unavailable"

    except Exception as e:
        print(e)
        return "Unavailable"

