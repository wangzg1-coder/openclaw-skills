---
name: music-tag-enhancer
description: "Automatically enhance music files with high-quality album covers and synchronized lyrics. Use when a user wants to: (1) Add or fix album cover art in MP3/FLAC files, (2) Download and embed synchronized .lrc lyrics, (3) Create .lrc sidecar files for hardware players like Sony Walkman or iRiver, (4) Recover missing Artist/Title metadata from filenames."
---

# Music Tag Enhancer

This skill provides automated tools to fetch, embed, and recover high-quality metadata (covers and lyrics) into music files.

## Core Features

- **Cover Art**: Searches and embeds high-resolution album covers into audio tags.
- **Lyrics (Internal)**: Embeds synchronized lyrics into the `USLT` (Unsynchronized Lyrics) or `SYLT` (Synchronized Lyrics) tags.
- **Lyrics (External)**: Generates `.lrc` sidecar files with the same name as the audio file, essential for most hardware DAP (Digital Audio Player) devices.
- **Metadata Recovery**: Restores Artist and Title tags by parsing "Artist - Title" filename patterns.

## Usage Guide

### 🚀 Recommendation: Use Sub-Agents for Batches

When processing multiple songs, it is **highly recommended** to spawn a sub-agent to prevent context overflow from large amounts of metadata (lyrics and search data).

Example request:
"Spawn a sub-agent to fix covers and lyrics for all songs in ~/Music/Artist/Album using the music-tag-enhancer skill."

### Using the Python Scripts

- **Enhancement (Covers/Lyrics)**: `scripts/fix-tags-lyrics.py`. It accepts one or more file paths or directories.
```bash
python3 {baseDir}/scripts/fix-tags-lyrics.py "/path/to/song.mp3"
```

- **Recovery (Filename to Tag)**: `scripts/filename-to-tag.py`. It accepts a directory to process.
```bash
python3 {baseDir}/scripts/filename-to-tag.py "/path/to/music/directory"
```

## How it Works

The scripts use the `mutagen` library and multiple public NetEase Cloud Music APIs to find matches and update tags directly.

## Requirements

- `python3` with `requests` and `mutagen` libraries.
- To install requirements: `python3 -m pip install requests mutagen --break-system-packages`
