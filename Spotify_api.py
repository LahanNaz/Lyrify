import spotipy
import spotipy.oauth2
import os

sp = spotipy.Spotify(auth_manager=spotipy.oauth2.SpotifyOAuth(    client_id=os.getenv("SPOTIFY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
    redirect_uri="http://127.0.0.1:8888/callback",
    scope="user-read-playback-state"

))


def fetch_spotify_track():
    current = sp.current_playback()
    
    if current and current['is_playing']:
        track = current['item']
        name = track['name']
        artist = track['artists'][0]['name']
        progress = current['progress_ms']

    else:
        print("Nothing playing")
        name = None
        artist = None
        progress = None

    return artist, name, progress
  