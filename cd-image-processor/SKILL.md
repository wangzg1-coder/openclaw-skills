---
name: cd-image-processor
description: Automated CD image (CUE + APE/FLAC/WAV) processing. Use when a user needs to split a single monolithic CD image file into individual lossless tracks based on a CUE sheet, including metadata tagging (Artist, Album, Title, Track Number) and embedding/copying album cover art (cover.jpg).
---

# CD Image Processor

Automated toolset for converting CD image files into organized, tagged, lossless music libraries.

## Overview

This skill enables the automated splitting of CD images (typically a single large `.flac` or `.ape` file accompanied by a `.cue` sheet) into individual `.flac` tracks. It handles:
- **Encoding Detection**: Automatically detects CUE file encoding (GB18030, Big5, UTF-8, etc.).
- **Precise Splitting**: Uses `ffmpeg` for sample-accurate splitting.
- **Metadata Tagging**: Extracts track info (Artist, Title, Album) from the CUE and embeds it into FLAC tags.
- **Cover Art**: Automatically embeds and copies `cover.jpg` if present in the source directory.

## Workflow

### 1. Split a single CD image
Use the `split_cd.py` script. It will automatically try to find the audio file corresponding to the CUE.

```bash
python3 scripts/split_cd.py <path_to_cue> <output_directory> [optional_cover_path]
```

### 2. Batch Processing
To process all CUE files in a directory (like `~/Downloads`):

```python
import os
from pathlib import Path
from scripts.split_cd import process_album

downloads = Path("~/Downloads").expanduser()
music_root = Path("~/Music").expanduser()

for cue in downloads.rglob("*.cue"):
    # script logic handles finding audio and skipping existing
    pass
```

## Requirements
- `ffmpeg` must be installed on the system.
- Python `mutagen` library.

## Resources

### scripts/
- `split_cd.py`: The core processing script for splitting, tagging, and cover embedding.
