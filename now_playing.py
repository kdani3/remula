import sys
import subprocess
import requests
import json
import identify
from threading import Thread
import mute
def get_linux_metadata():
    """
    Uses playerctl to fetch MPRIS metadata from Linux media players.
    """
    try:
        artist = subprocess.run(
            ["playerctl", "metadata", "xesam:artist"],
            capture_output=True, text=True
        ).stdout.strip()

        title = subprocess.run(
            ["playerctl", "metadata", "xesam:title"],
            capture_output=True, text=True
        ).stdout.strip()

        album = subprocess.run(
            ["playerctl", "metadata", "xesam:album"],
            capture_output=True, text=True
        ).stdout.strip()
        position = subprocess.run([
            "playerctl", "metadata",
            '--format={{duration(position)}}'
        ], 
        capture_output=True, text=True).stdout.strip()

        duration = subprocess.run([
            "playerctl", "metadata",
            '--format={{ duration(mpris:length) }}'
        ], 
        capture_output=True, text=True).stdout.strip()

        if not artist and not title:
            return None

        return {"artist": artist or None, "title": title or None, "album":album or None, "duration": duration or None}

    except FileNotFoundError:
        print("❌ playerctl not found. Install it with: sudo apt install playerctl")
        return None


async def get_windows_metadata():
    """
    Uses GlobalSystemMediaTransportControlsSessionManager to fetch metadata on Windows.
    """
    try:
        from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as Manager
    except ImportError:
        print("❌ Missing dependency 'winrt'. Install with: pip install winrt")
        return None

    sessions = await Manager.request_async()
    session = sessions.get_current_session()

    if not session:
        return None

    media_props = await session.try_get_media_properties_async()
    title = getattr(media_props, "title", None)
    artist = getattr(media_props, "artist", None)

    try:
        if artist and not isinstance(artist, str):
            artist = ", ".join(list(artist))
    except Exception:
        pass

    return {"artist": artist or None, "title": title or None}

def  lyrics_api_request(meta):
    api_req_meta = {k: v.title() for k, v in meta.items()}
    api_req_meta = {k: v.replace(' ', '+') for k, v in api_req_meta.items()}
    
    duration_str = api_req_meta['duration']
    m, s = duration_str.split(":")
    duration_seconds = int(m) * 60 + int(s)
    api_req_meta['duration'] = duration_seconds 

    api_req =  f"artist_name={api_req_meta['artist']}&track_name={api_req_meta['title']}&album_name={api_req_meta['album']}&duration={duration_seconds}"

    url = f"https://lrclib.net/api/get?{api_req}"
    print(url)
    lyrics = requests.get(url).json()

    return lyrics.get("syncedLyrics") or lyrics.get("plainLyrics") or lyrics.get("lyrics")


def json_to_text(response):
    
    return  response.replace('\\n', '\n').replace('\\t', '\t')

    

def main():
    # Detect platform
    if sys.platform.startswith("linux"):
        meta = get_linux_metadata()
        if meta:
            subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "true"])
            print(f"{meta['artist']} - {meta['title']} - {meta['album']} - {meta['duration']}")
            print(lyrics_api_request(meta))
            identify.get_curses_in_lyrics_by_line(json_to_text(lyrics_api_request(meta)))
            identify.get_timestamp(lyrics_api_request(meta))

            mute_thread = Thread(target = mute.timebased_mute, args = (identify.get_timestamp(lyrics_api_request(meta)), meta['duration']))
            mute_thread.start()
            mute_thread.join()
            #mute.timebased_mute(identify.get_timestamp(lyrics_api_request(meta)), meta['duration'])
        else:
            print("No metadata found. Make sure a media player supports MPRIS.")

    elif sys.platform.startswith("win"):
        import asyncio
        meta = asyncio.run(get_windows_metadata())
        if meta:
            print(f"{meta['artist']} - {meta['title']}")
        else:
            print("No active media session or metadata not available.")
    
    else:
        print("Unsupported OS. Only Windows & Linux are supported.")


if __name__ == "__main__":
    main()
