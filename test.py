import os
a = os.getenv("SPOTIFY_CLIENT_SECRET")
print("Hi")
print(a)
a = """

('Ed Sheeran', 'Perfect', 100351
import lyricsgenius


genius = lyricsgenius.Genius("3Y70qcecH_m3-hm2Fdqz5VTLjmD031UtkaQwgCpkTuM1jewCxej2wwoQJ0nPJ0tb  ")

def get_lyrics(name, artist):

    song = genius.search_song(name, artist)
    if song:
        print(type(song))
        print(song.lyrics)
    else:
        print("No lyrics found!")


get_lyrics(name, artist)


    # name, artist = Spotify_api.get_track()
"""
