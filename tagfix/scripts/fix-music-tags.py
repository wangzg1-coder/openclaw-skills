#!/usr/bin/env python3
"""
Fix MP3/FLAC tags using mutagen library.
Removes duplicate/empty tags and normalizes metadata.
"""

import os
import sys
from pathlib import Path

try:
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, ID3NoHeaderError
    from mutagen.flac import FLAC
    from mutagen.mp4 import MP4
    from mutagen.asf import ASF
except ImportError:
    print("Installing mutagen...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "mutagen", "-q"])
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, ID3NoHeaderError
    from mutagen.flac import FLAC
    from mutagen.mp4 import MP4

def fix_mp3(filepath):
    """Fix ID3 tags in MP3 file."""
    try:
        audio = MP3(filepath, ID3=ID3)
        if audio.tags is None:
            print(f"  ⚭ No tags: {os.path.basename(filepath)}")
            return False
        
        fixed = False
        # Remove empty or problematic tags
        tags_to_clean = ['TIT1', 'TIT2', 'TIT3', 'TPE1', 'TALB', 'TCON']
        
        for tag in tags_to_clean:
            if tag in audio.tags:
                frame = audio.tags[tag]
                # Check if text is empty or garbage
                text = str(frame)
                if not text or text.strip() == '' or len(text) > 500:
                    del audio.tags[tag]
                    fixed = True
                    print(f"  ✓ Removed empty {tag}")
        
        # Remove duplicate TIT2 (title) entries
        title_frames = [k for k in audio.tags.keys() if k.startswith('TIT2')]
        if len(title_frames) > 1:
            for tf in title_frames[1:]:
                del audio.tags[tf]
                fixed = True
                print(f"  ✓ Removed duplicate title")
        
        if fixed:
            audio.save()
            print(f"  ✓ Fixed: {os.path.basename(filepath)}")
        else:
            print(f"  ✓ OK: {os.path.basename(filepath)}")
        
        return True
        
    except ID3NoHeaderError:
        print(f"  ⚭ No ID3 header: {os.path.basename(filepath)}")
        return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def fix_flac(filepath):
    """Fix tags in FLAC file."""
    try:
        audio = FLAC(filepath)
        
        fixed = False
        # Check for duplicate title tags
        if 'title' in audio:
            titles = audio['title']
            if isinstance(titles, list) and len(titles) > 1:
                audio['title'] = titles[0]
                fixed = True
                print(f"  ✓ Removed duplicate title")
        
        # Remove empty tags
        empty_tags = [k for k in audio.keys() if not audio[k] or (isinstance(audio[k], list) and not audio[k][0])]
        for tag in empty_tags:
            del audio[tag]
            fixed = True
        
        if fixed:
            audio.save()
            print(f"  ✓ Fixed: {os.path.basename(filepath)}")
        else:
            print(f"  ✓ OK: {os.path.basename(filepath)}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def fix_file(filepath):
    """Fix tags based on file extension."""
    ext = Path(filepath).suffix.lower()
    
    if ext == '.mp3':
        return fix_mp3(filepath)
    elif ext == '.flac':
        return fix_flac(filepath)
    else:
        print(f"  ⚭ Unsupported format: {ext}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: fix-music-tags.py <file_or_directory>")
        sys.exit(1)
    
    target = Path(sys.argv[1]).expanduser()
    
    if not target.exists():
        print(f"Error: {target} does not exist")
        sys.exit(1)
    
    files_to_fix = []
    
    if target.is_file():
        files_to_fix = [target]
    elif target.is_dir():
        extensions = {".mp3", ".flac"}
        files_to_fix = [f for f in target.rglob("*") if f.suffix.lower() in extensions]
        print(f"Found {len(files_to_fix)} music files in {target}\n")
    
    if not files_to_fix:
        print("No music files found")
        sys.exit(0)
    
    success = 0
    failed = 0
    skipped = 0
    
    for i, f in enumerate(files_to_fix, 1):
        print(f"[{i}/{len(files_to_fix)}] ", end="")
        result = fix_file(str(f))
        if result is True:
            success += 1
        elif result is False:
            failed += 1
        else:
            skipped += 1
    
    print(f"\n{'='*50}")
    print(f"Done! Success: {success}, Failed: {failed}, Skipped: {skipped}")

if __name__ == "__main__":
    main()
