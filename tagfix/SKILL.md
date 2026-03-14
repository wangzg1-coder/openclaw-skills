---
name: tagfix
description: Fix metadata issues in music files, specifically duplicate title tags in FLAC files caused by embedded cover art. Use when a user reports redundant tags or when ffprobe shows both 'TITLE' and 'title=cover'.
---

# Tagfix

Fixes metadata inconsistencies in music files.

## Overview

Some FLAC files contain embedded cover art with its own "title" metadata (often set to "cover"). This can cause some music players and probes to show duplicate titles. This skill provides a script to identify and clear these redundant tags without affecting the actual song title or the image data.

## Quick Start

Run the included script on a file or directory:

```bash
python3 {baseDir}/scripts/fix-music-tags.py "/path/to/music/file.mp3"
```

Or for an entire directory:

```bash
python3 {baseDir}/scripts/fix-music-tags.py "/path/to/music/directory"
```

## How it Works

The script uses `ffmpeg` to:
1. Map all streams (audio and video/cover).
2. Set the title metadata for the first video stream (`-metadata:s:v:0 title=""`) to empty.
3. Copy all codecs (`-codec copy`) to ensure zero quality loss.
4. Replace the original file with the fixed version.

## Requirements

- `ffmpeg` must be installed on the system.
- `ffprobe` (usually comes with ffmpeg) is used for detection.
