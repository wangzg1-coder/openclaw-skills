#!/bin/bash
# fix_flac_tags.sh: Remove "title: cover" metadata from embedded cover art in FLAC files.

if [[ -z "$1" ]]; then
  echo "Usage: $0 <file-or-directory>"
  exit 1
fi

TARGET="$1"

process_file() {
  local f="$1"
  if ffprobe -v quiet -show_streams "$f" | grep -q "title=cover"; then
    echo "Fixing: $f"
    tmp_f="${f%.flac}.tmp.flac"
    ffmpeg -y -hide_banner -loglevel error -i "$f" -map 0 -metadata:s:v:0 title="" -codec copy "$tmp_f" && mv "$tmp_f" "$f"
  else
    echo "No issue found in: $f"
  fi
}

if [[ -f "$TARGET" ]]; then
  process_file "$TARGET"
elif [[ -d "$TARGET" ]]; then
  find "$TARGET" -name "*.flac" | while read -r f; do
    process_file "$f"
  done
else
  echo "Error: $TARGET is not a valid file or directory"
  exit 1
fi
