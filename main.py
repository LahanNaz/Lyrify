import threading
from time import sleep, monotonic
from Spotify_api import fetch_spotify_track
from Lyric_api import fetch_lyrics
from Screen_mngr import display, close
import re

SLEEP_TIME = 3
current_thread_id = 0

def main():
    global current_thread_id
    current_track = None
    was_paused = False

    try:
        while True:
            artist, track, _ = fetch_spotify_track()
            print(f"Main: Track: {track}")

            if not track:
                if not was_paused:
                    display("PAUSED")
                    was_paused = True
                    current_thread_id += 1  # stop lyric thread
                print("No track / paused")
            else:
                if track != current_track or was_paused:
                    print(f"Old Track:{current_track}   Track Now:{track}")
                    current_thread_id += 1
                    current_track = track
                    my_id = current_thread_id

                    if was_paused:
                        display("RESUMED")
                        was_paused = False
                    else:
                        display("Title", artist=artist, track=track)

                    threading.Thread(
                        target=lyrics_sync,
                        args=(artist, track, my_id),
                        daemon=True
                    ).start()

            sleep(SLEEP_TIME)

    except KeyboardInterrupt:
        print("Shutting down...")
    finally:
        close()


def lyrics_sync(artist, track, my_id):
    global current_thread_id
    print("STARTING SYNC")

    def still_valid():
        return my_id == current_thread_id

    lyrics = fetch_lyrics(artist, track)
    if lyrics == 'Unavailable' or not still_valid():
        print("Lyrics Unavailable or thread outdated!")
        return False

    timestamps, lines = convert_lyrics(lyrics)
    timestamps.append(timestamps[-1] + 3000)
    timestamps.append(600000)
    lines.append("🎵 🎵 🎵")
    lines.append("🎵 🎵 🎵")

    t_before = int(monotonic() * 1000)
    _, _, skip_time = fetch_spotify_track()
    t_after = int(monotonic() * 1000)

    if skip_time is None:
        print("No playback on start — exiting thread.")
        return False

    skip_time += (t_after - t_before) // 2
    start = t_after
    index = find_index(skip_time, timestamps)
    l = 0

    while still_valid():
        if l % 5 == 0:
            synced, new_progress, new_t = in_sync(skip_time, start)

            if new_progress is None:
                print("Playback paused, waiting...")
                sleep(1)
                l = 0
                continue

            if not synced:
                if not still_valid():
                    break
                print("Out of sync — resyncing...")
                skip_time = new_progress
                start = new_t
                index = find_index(skip_time, timestamps)
                l = 1
                continue
            else:
                print("In Sync!")

        if int(monotonic() * 1000) - start + skip_time - timestamps[index + 1] >= 0:
            index += 1
        display("Lyric", line=lines[index])
        sleep(0.1)
        l += 1

    print(f"Thread {my_id} exiting.")
    return True


def in_sync(skip_time, start):
    t_before = int(monotonic() * 1000)
    _, _, time_progress = fetch_spotify_track()
    t_after = int(monotonic() * 1000)

    if time_progress is None:
        return False, None, None

    compensated_progress = time_progress + (t_after - t_before) // 2
    elapsed = t_after - start
    diff = compensated_progress - skip_time - elapsed

    print(f"Sync diff: {diff}ms")
    return abs(diff) < 500, compensated_progress, t_after


def find_index(skip_time, timestamps):
    if skip_time < timestamps[0]:
        return 0
    for i in range(len(timestamps) - 1):
        if timestamps[i] <= skip_time < timestamps[i + 1]:
            return i
    return len(timestamps) - 1


def convert_lyrics(lyrics):
    times = []
    lines = []
    for line in lyrics.strip().split('\n'):
        match = re.match(r'\[(\d+):(\d+\.\d+)\](.*)', line)
        if match:
            minutes = int(match.group(1))
            seconds = float(match.group(2))
            ms = round((minutes * 60 + seconds) * 1000)
            times.append(ms)
            l = match.group(3).strip()
            lines.append(l if l else "<<NOTES>>")
    return times, lines


if __name__ == "__main__":
    main()
