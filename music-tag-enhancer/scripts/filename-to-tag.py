#!/usr/bin/env python3
"""
Recover MP3/FLAC tags from filenames.
Expected format: "Artist - Title.mp3" or "Artist - Title.flac"
"""

import os
import sys
import re
from pathlib import Path

try:
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, TIT2, TPE1, ID3NoHeaderError
    from mutagen.flac import FLAC
except ImportError:
    print("Installing mutagen...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "mutagen", "-q"])
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, TIT2, TPE1, ID3NoHeaderError
    from mutagen.flac import FLAC

def parse_filename(filename):
    """
    Parse filename to extract artist and title.
    Expected: "Artist - Title"
    """
    name = Path(filename).stem
    # Common separators: " - ", " -- ", "-" 
    if " - " in name:
        parts = name.split(" - ", 1)
        return parts[0].strip(), parts[1].strip()
    elif " -- " in name:
        parts = name.split(" -- ", 1)
        return parts[0].strip(), parts[1].strip()
    elif "-" in name:
        parts = name.split("-", 1)
        return parts[0].strip(), parts[1].strip()
    return None, name

def fix_mp3(filepath):
    artist, title = parse_filename(filepath)
    if not artist:
        print(f"  ⚠ Skipping (couldn't parse artist): {os.path.basename(filepath)}")
        return False
    
    try:
        try:
            audio = MP3(filepath, ID3=ID3)
        except ID3NoHeaderError:
            audio = MP3(filepath)
            audio.add_tags()
        
        if audio.tags is None:
            audio.add_tags()
            
        audio.tags["TPE1"] = TPE1(encoding=3, text=artist)
        audio.tags["TIT2"] = TIT2(encoding=3, text=title)
        audio.save()
        print(f"  ✓ Tagged: {artist} - {title}")
        return True
    except Exception as e:
        print(f"  ✗ Error {os.path.basename(filepath)}: {e}")
        return False

def fix_flac(filepath):
    artist, title = parse_filename(filepath)
    if not artist:
        return False
        
    try:
        audio = FLAC(filepath)
        audio["artist"] = artist
        audio["title"] = title
        audio.save()
        print(f"  ✓ Tagged: {artist} - {title}")
        return True
    except Exception as e:
        print(f"  ✗ Error {os.path.basename(filepath)}: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: filename-to-tag.py <directory>")
        sys.exit(1)
        
    target_dir = Path(sys.argv[1]).expanduser()
    if not target_dir.is_dir():
        print(f"Error: {target_dir} is not a directory")
        sys.exit(1)
        
    extensions = {".mp3", ".flac"}
    files = [f for f in target_dir.glob("*") if f.suffix.lower() in extensions]
    
    print(f"Found {len(files)} music files. Starting recovery...\n")
    
    count = 0
    for f in files:
        # Check if tags are missing or if we should just force update (safer given the requirement)
        if fix_mp3(str(f)) if f.suffix.lower() == ".mp3" else fix_flac(str(f)):
            count += 1
            
    print(f"\nDone! Successfully tagged {count} files.")

if __name__ == "__main__":
    main()
