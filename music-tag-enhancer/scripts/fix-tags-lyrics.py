import requests
import os
import sys
import json
import re
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC, USLT, ID3NoHeaderError
from pathlib import Path

APIS = [
    "https://music-api.heheda.top",
    "https://api.v8.ink",
    "https://music.v.show"
]

def clean_query(text):
    """Clean filename to create a better search query."""
    # 1. Remove leading track numbers like "01. ", "1 - ", "01 "
    text = re.sub(r"^\d+[\s\.\-\/_]+", "", text)
    
    # 2. Split by common separators if present (Artist - Title)
    if " - " in text:
        parts = text.split(" - ", 1)
        artist = parts[0].strip()
        title = parts[1].strip()
    else:
        artist = ""
        title = text.strip()
    
    # 3. Clean title/artist from common noise
    noise_patterns = [
        r"\(Live\)", r"\[Live\]", r"\(Explicit\)", r"\[Explicit\]",
        r"\d{4}\s*-\s*", r"\.mp3$", r"\.flac$", r"\(Official Video\)"
    ]
    for pattern in noise_patterns:
        title = re.sub(pattern, "", title, flags=re.IGNORECASE).strip()
        artist = re.sub(pattern, "", artist, flags=re.IGNORECASE).strip()
    
    return f"{artist} {title}".strip()

def search_song(query):
    for api in APIS:
        try:
            print(f"  ? Trying API: {api} for '{query}'")
            r = requests.get(f"{api}/search?keywords={query}&limit=1", timeout=5)
            data = r.json()
            if data.get('code') == 200 and data['result']['songs']:
                song = data['result']['songs'][0]
                return {
                    "id": song['id'],
                    "name": song['name'],
                    "artist": song['artists'][0]['name'],
                    "album": song['album']['name'],
                    "pic_url": song['album']['picUrl'] if 'picUrl' in song['album'] else None
                }
        except:
            continue
    return None

def get_lyrics(song_id):
    for api in APIS:
        try:
            r = requests.get(f"{api}/lyric?id={song_id}", timeout=5)
            data = r.json()
            if data.get('code') == 200 and 'lrc' in data:
                return data['lrc']['lyric']
        except:
            continue
    return None

def process_song(filepath):
    p = Path(filepath).resolve()
    # Use cleaned query
    query = clean_query(p.stem)
        
    print(f"\nProcessing: {p.name}")
    
    info = search_song(query)
    # Fallback: if "Artist Title" fails, try just "Title" if it was a split string
    if not info and " " in query:
        parts = query.split(" ", 1)
        if len(parts) > 1:
            print(f"  ! Retrying fallback query: '{parts[1]}'")
            info = search_song(parts[1])

    if not info:
        print("  ✗ Song not found via any API")
        return False
        
    print(f"  ✓ Found: {info['artist']} - {info['name']} (Album: {info['album']})")
    pic_url = info['pic_url']
    lyrics = get_lyrics(info['id'])
    
    if pic_url:
        print(f"  ✓ Downloading cover: {pic_url}")
        try:
            r = requests.get(pic_url, timeout=10)
            if r.status_code == 200:
                audio = MP3(str(p), ID3=ID3)
                try:
                    audio.add_tags()
                except:
                    pass
                audio.tags.add(APIC(encoding=3, mime='image/jpeg', type=3, desc='Front Cover', data=r.content))
                audio.save()
                print("  ✓ Embedded cover")
            else:
                print("  ✗ Failed to download cover")
        except Exception as e:
             print(f"  ✗ Cover error: {e}")
            
    if lyrics:
        lrc_path = p.with_suffix(".lrc")
        with open(lrc_path, "w", encoding="utf-8") as f:
            f.write(lyrics)
        print(f"  ✓ Saved .lrc file")
        
        try:
            audio = MP3(str(p), ID3=ID3)
            audio.tags.add(USLT(encoding=3, lang='eng', desc='Lyrics', text=lyrics))
            audio.save()
            print("  ✓ Embedded lyrics in ID3")
        except Exception as e:
            print(f"  ✗ Lyric embedding error: {e}")
    else:
        print("  ✗ No lyrics found")
        
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 fix-tags-lyrics.py <path1> [path2] ...")
        sys.exit(1)
        
    paths_to_process = []
    for arg in sys.argv[1:]:
        p = Path(arg).expanduser().resolve()
        if p.is_file():
            paths_to_process.append(p)
        elif p.is_dir():
            extensions = {".mp3", ".flac"}
            paths_to_process.extend([f for f in p.rglob("*") if f.suffix.lower() in extensions])
            
    print(f"Found {len(paths_to_process)} songs to process.")
    for i, f in enumerate(paths_to_process, 1):
        print(f"[{i}/{len(paths_to_process)}] ", end="")
        process_song(str(f))
