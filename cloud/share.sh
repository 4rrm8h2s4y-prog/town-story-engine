#!/usr/bin/env bash
# Puts one finished video at a temporary web address, so an upload tool (Zapier -> YouTube) can fetch it.
#   bash cloud/share.sh bounce/clips/<name>/out.mp4     prints URL=...    (the project is public: anyone could open it)
#   bash cloud/share.sh --remove                        takes it away again after the upload
# Uses its own branch "video-upload" without history; the main branch is never touched.
set -e
cd "$(dirname "$0")/.."
if [ "$1" = "--remove" ]; then   # cloud sessions may not delete branches, so the video is replaced by an empty branch
  C=$(git commit-tree "$(git mktree </dev/null)" -m "Empty"); git push -q -f origin "$C:refs/heads/video-upload" && echo REMOVED; exit
fi
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ffmpeg -v error -y -i "$1" -c:v libx264 -pix_fmt yuv420p -b:v 9M -maxrate 12M -bufsize 18M -c:a copy -movflags +faststart "$T/video.mp4"
[ "$(stat -c %s "$T/video.mp4")" -lt 95000000 ] || { echo "video is too big for GitHub (95 MB)"; exit 1; }
B=$(git hash-object -w "$T/video.mp4")
C=$(git commit-tree "$(printf '100644 blob %s\tvideo.mp4\n' "$B" | git mktree)" -m "Temporary file for the upload")
git push -q -f origin "$C:refs/heads/video-upload"
R=$(git remote get-url origin | sed -E 's#.*[:/]([^/]+/[^/]+)$#\1#; s#\.git$##')
echo "URL=https://raw.githubusercontent.com/$R/$C/video.mp4"
