import os
import shutil
import subprocess
import sys

def get_tag(file_path, tag_name):
    """Extract metadata tag using ffprobe."""
    try:
        cmd = [
            'ffprobe', 
            '-v', 'error', 
            '-show_entries', f'format_tags={tag_name}', 
            '-of', 'default=noprint_wrappers=1:nokey=1', 
            file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout.strip()
    except Exception:
        return None

def process_directory(source_dir, music_base_dir, dry_run=False):
    """
    Scan a directory for audio files, determine artist/album, 
    and move all files to ~/Music/Artist/Album.
    """
    if not os.path.isdir(source_dir):
        return

    # 1. Find all audio files in the directory
    audio_extensions = ('.flac', '.mp3', '.m4a', '.wav', '.dsf', '.dff', '.ape')
    audio_files = [f for f in os.listdir(source_dir) if f.lower().endswith(audio_extensions)]
    
    if not audio_files:
        # Check subdirectories
        for item in os.listdir(source_dir):
            item_path = os.path.join(source_dir, item)
            if os.path.isdir(item_path):
                process_directory(item_path, music_base_dir, dry_run)
        return

    # 2. Get metadata from the first audio file
    first_file = os.path.join(source_dir, audio_files[0])
    artist = get_tag(first_file, 'artist') or get_tag(first_file, 'ARTIST') or "Unknown Artist"
    album = get_tag(first_file, 'album') or get_tag(first_file, 'ALBUM') or "Unknown Album"

    # Clean names for filesystem
    artist = artist.replace('/', '_').replace(':', '_').strip()
    album = album.replace('/', '_').replace(':', '_').strip()
    
    target_dir = os.path.join(music_base_dir, artist, album)
    
    if dry_run:
        print(f"[DRY RUN] Would move: {source_dir} -> {target_dir}")
        return

    print(f"Moving: {source_dir} -> {target_dir}")
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    # 3. Move all files and sub-folders in the source directory to the target
    # This includes audio files, .lrc lyrics files, .cue sheets, .log files, 
    # cover art (.jpg, .png), and any other companion files
    for item in os.listdir(source_dir):
        source_item = os.path.join(source_dir, item)
        target_item = os.path.join(target_dir, item)
        
        try:
            if not os.path.exists(target_item):
                shutil.move(source_item, target_item)
            else:
                print(f"   [SKIP] File exists: {item}")
        except Exception as e:
            print(f"   [ERROR] Moving {item}: {e}")

    # 4. Cleanup empty source directory
    try:
        if not os.listdir(source_dir):
            os.rmdir(source_dir)
    except Exception:
        pass

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 organize.py <folder1> [folder2] ...")
        sys.exit(1)

    music_path = os.path.expanduser("~/Music")
    
    for folder in sys.argv[1:]:
        # Handle relative and absolute paths
        folder_path = os.path.abspath(os.path.expanduser(folder))
        if os.path.exists(folder_path):
            process_directory(folder_path, music_path)
        else:
            print(f"Folder not found: {folder}")