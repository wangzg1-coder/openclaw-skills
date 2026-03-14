# Music Organizer

This skill automates the organization of music libraries by extracting metadata from audio files and moving them into a standardized directory structure.

## Core Features

1.  **Tag-based Organization**: Uses `ffprobe` to read Artist and Album tags.
2.  **Standard Hierarchy**: Moves files to `~/Music/{Artist}/{Album}/`.
3.  **Sidecar Support**: Automatically moves companion files like `.cue`, `.log`, `.jpg`, `.nfo`, `.lrc` (lyrics), and artwork folders along with the music.
4.  **Batch Processing**: Can handle multiple album folders at once.

## Usage Guide

When asked to organize music, use the provided Python script to ensure metadata-accurate directory creation.

### Using the Python Script

The script `scripts/organize.py` is the primary tool. It accepts one or more folder paths as arguments.

```bash
python3 scripts/organize.py "/path/to/album/folder"
```

### Workflow

1.  **Identify Folders**: Determine which folders in `~/Downloads` or elsewhere contain music.
2.  **Run Organizer**: Execute the script on those folders.
3.  **Verify**: Check that files moved to `~/Music`.
4.  **Clean up**: The script attempts to remove empty source folders after moving.

## Supported Formats

-   **Audio**: `.flac`, `.mp3`, `.m4a`, `.wav`, `.dsf`, `.dff`, `.ape`
-   **Lyrics**: `.lrc` (synchronized lyrics files)
-   **Sidecars**: All files in the same directory as the audio (covers, logs, cues, lyrics) are moved.

## Troubleshooting

-   **Missing Tags**: If Artist/Album tags are missing, it defaults to "Unknown Artist/Unknown Album".
-   **Duplicate Files**: The script skips moving files if the target file already exists to prevent data loss.
-   **Permission**: Ensure `ffprobe` is installed and accessible in the system PATH.