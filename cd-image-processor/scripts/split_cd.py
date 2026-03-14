import os
import subprocess
import re
import sys
from pathlib import Path
from mutagen.flac import FLAC, Picture

def parse_cue_to_tracks(cue_path):
    """
    Detects encoding and extracts track boundaries and metadata.
    Returns: { "artist": "", "album": "", "tracks": [ { "num": 1, "title": "", "start_seconds": 0.0 } ] }
    """
    encodings = ["gb18030", "utf-8", "utf-16", "big5", "iso-8859-1"]
    lines = []
    
    for enc in encodings:
        try:
            with open(cue_path, "r", encoding=enc) as f:
                lines = f.readlines()
                break
        except (UnicodeDecodeError, LookupError):
            continue
    
    if not lines:
        return None

    album_info = {"artist": "Unknown Artist", "album": "Unknown Album", "tracks": []}
    current_track = None

    def cue_time_to_seconds(cue_time):
        parts = list(map(int, cue_time.split(":")))
        # MM:SS:FF (75 frames per second)
        return parts[0] * 60 + parts[1] + parts[2] / 75.0

    def format_ffmpeg_time(seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = seconds % 60
        return f"{h:02d}:{m:02d}:{s:06.3f}"

    for line in lines:
        line = line.strip()
        if not line: continue
        
        if line.startswith("PERFORMER") and not current_track:
            album_info["artist"] = line.split("PERFORMER ", 1)[1].replace('"', '')
        elif line.startswith("TITLE") and not current_track:
            album_info["album"] = line.split("TITLE ", 1)[1].replace('"', '')
        elif line.startswith("TRACK"):
            current_track = {"num": int(line.split()[1]), "title": "Unknown Title", "artist": album_info["artist"]}
            album_info["tracks"].append(current_track)
        elif line.startswith("TITLE") and current_track:
            current_track["title"] = line.split("TITLE ", 1)[1].replace('"', '')
        elif line.startswith("PERFORMER") and current_track:
            current_track["artist"] = line.split("PERFORMER ", 1)[1].replace('"', '')
        elif line.startswith("INDEX 01"):
            cue_time = line.split("INDEX 01 ", 1)[1]
            current_track["start_seconds"] = cue_time_to_seconds(cue_time)

    for i in range(len(album_info["tracks"])):
        track = album_info["tracks"][i]
        track["start_time"] = format_ffmpeg_time(track["start_seconds"])
        if i < len(album_info["tracks"]) - 1:
            duration = album_info["tracks"][i+1]["start_seconds"] - track["start_seconds"]
            track["duration"] = format_ffmpeg_time(duration)
        else:
            track["duration"] = None

    return album_info

def clean_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name).strip()

def process_album(cue_path, audio_path, output_root, cover_path=None):
    cue_path = Path(cue_path)
    audio_path = Path(audio_path)
    album_info = parse_cue_to_tracks(cue_path)
    if not album_info: return False

    target_dir = Path(output_root) / clean_filename(album_info["artist"]) / clean_filename(album_info["album"])
    target_dir.mkdir(parents=True, exist_ok=True)
    
    if any(target_dir.glob("*.flac")):
        print(f"  ! Skipping: {target_dir} already contains FLAC files.")
        return True

    print(f"  → Splitting {len(album_info['tracks'])} tracks...")
    for track in album_info["tracks"]:
        dst_file = target_dir / f"{track['num']:02d}. {clean_filename(track['title'])}.flac"
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", track["start_time"]]
        if track["duration"]: cmd.extend(["-t", track["duration"]])
        cmd.extend(["-i", str(audio_path), "-c:a", "flac", str(dst_file)])
        
        try:
            subprocess.run(cmd, check=True)
            audio = FLAC(dst_file)
            audio["artist"] = track["artist"]
            audio["album"] = album_info["album"]
            audio["title"] = track["title"]
            audio["tracknumber"] = str(track["num"])
            if cover_path and os.path.exists(cover_path):
                picture = Picture()
                with open(cover_path, "rb") as f: picture.data = f.read()
                picture.type, picture.mime = 3, "image/jpeg"
                audio.add_picture(picture)
            audio.save()
        except Exception as e:
            print(f"    ✗ Error: {e}")
            
    if cover_path and os.path.exists(cover_path):
        import shutil
        shutil.copy2(cover_path, target_dir / "cover.jpg")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 split_cd.py <cue_path> <output_root> [cover_path]")
        sys.exit(1)
    
    cue = sys.argv[1]
    out = sys.argv[2]
    cov = sys.argv[3] if len(sys.argv) > 3 else None
    
    # Auto-find audio file if cue is provided
    cue_p = Path(cue)
    audio_p = None
    for ext in [".flac", ".ape", ".wav"]:
        if (cue_p.with_suffix(ext)).exists():
            audio_p = cue_p.with_suffix(ext)
            break
        if (cue_p.parent / f"CDImage{ext}").exists():
            audio_p = cue_p.parent / f"CDImage{ext}"
            break
            
    if not audio_p:
        # Final fallback: only one large audio file in dir
        candidates = [f for f in cue_p.parent.glob("*") if f.suffix.lower() in [".flac", ".ape", ".wav"]]
        if len(candidates) == 1: audio_p = candidates[0]
        
    if audio_p:
        process_album(cue, audio_p, out, cov)
    else:
        print(f"Error: No matching audio file found for {cue}")
