#!/usr/bin/env bash
# Master a video for X (Twitter): H.264 High@5.0, yuv420p, 2-second GOP.
# Skips rescaling and frame-rate conversion when the source is already native.
#
#   encode_for_x.sh [--no-audio] <input_video> [fps: 24|30|60] [output.mp4]
#
#   --no-audio   drop the sound track from the output
set -euo pipefail

usage() { echo "Usage: $0 [--no-audio] <input_video> [fps: 24|30|60] [output.mp4]" >&2; exit 1; }
NO_AUDIO=0
if [ "${1:-}" = "--no-audio" ]; then NO_AUDIO=1; shift; fi
[ $# -ge 1 ] || usage

INPUT="$1"
FPS="${2:-24}"
OUTPUT="${3:-${INPUT%.*}_x_${FPS}fps.mp4}"

case "$FPS" in 24|30|60) ;; *) echo "fps must be 24, 30 or 60 (got '$FPS')" >&2; exit 1;; esac
[ -f "$INPUT" ] || { echo "Input not found: $INPUT" >&2; exit 1; }
for tool in ffmpeg ffprobe; do
  command -v "$tool" >/dev/null || { echo "$tool is not installed" >&2; exit 1; }
done
if [ "$(cd "$(dirname "$INPUT")" && pwd)/$(basename "$INPUT")" = \
     "$(cd "$(dirname "$OUTPUT")" 2>/dev/null && pwd)/$(basename "$OUTPUT")" ]; then
  echo "Output would overwrite the input; pass a different output name" >&2; exit 1
fi

GOP=$((FPS * 2))

probe() { ffprobe -v error -select_streams v:0 -show_entries "stream=$1" -of default=nw=1:nk=1 "$INPUT" | head -1; }
WIDTH=$(probe width)
HEIGHT=$(probe height)
SRC_FPS=$(probe r_frame_rate)
[ -n "$WIDTH" ] && [ -n "$HEIGHT" ] || { echo "No video stream in $INPUT" >&2; exit 1; }

# X's native frame for each orientation
if [ "$WIDTH" -gt "$HEIGHT" ]; then BOX_W=1920; BOX_H=1080
elif [ "$WIDTH" -eq "$HEIGHT" ]; then BOX_W=1080; BOX_H=1080
else BOX_W=1080; BOX_H=1920
fi

FILTERS=""
add() { FILTERS="${FILTERS:+$FILTERS,}$1"; }

if [ "$WIDTH" -gt "$BOX_W" ] || [ "$HEIGHT" -gt "$BOX_H" ]; then
  echo "Fitting ${WIDTH}x${HEIGHT} inside ${BOX_W}x${BOX_H} (lanczos)."
  add "scale=w=${BOX_W}:h=${BOX_H}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos"
elif [ $((WIDTH % 2)) -ne 0 ] || [ $((HEIGHT % 2)) -ne 0 ]; then
  # yuv420p needs even dimensions; drop one edge pixel instead of resampling
  echo "Cropping odd size ${WIDTH}x${HEIGHT} to even dimensions (no rescale)."
  add "crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0"
else
  echo "Resolution ${WIDTH}x${HEIGHT} is within X's ${BOX_W}x${BOX_H} frame; skipping the scaler."
fi

if [ "$SRC_FPS" = "${FPS}/1" ]; then
  echo "Frame rate ${SRC_FPS} already matches the target; skipping frame resampling."
else
  echo "Converting frame rate ${SRC_FPS} -> ${FPS}/1."
  add "fps=${FPS}"
fi

# Build the argument list without empty arrays (macOS bash 3.2 + set -u rejects them)
set -- -y -i "$INPUT"
if [ -n "$FILTERS" ]; then set -- "$@" -vf "$FILTERS"; fi
set -- "$@" -map 0:v:0
if [ "$NO_AUDIO" = 1 ]; then
  echo "Removing the sound track (--no-audio)."
  set -- "$@" -an
elif [ -n "$(ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$INPUT")" ]; then
  echo "Keeping the sound track (pass --no-audio to remove it)."
  set -- "$@" -map 0:a:0 -c:a aac -b:a 128k -ar 48000
fi

echo "Encoding '$INPUT' -> '$OUTPUT' (${FPS} fps, GOP ${GOP})..."
ffmpeg -hide_banner -loglevel warning -stats "$@" \
  -c:v libx264 -profile:v high -level:v 5.0 -pix_fmt yuv420p \
  -preset veryslow -crf 16 -maxrate 12M -bufsize 24M \
  -x264-params "ref=5:bframes=3:aq-mode=3:aq-strength=0.8:deblock=-1,-1" \
  -g "$GOP" -keyint_min "$GOP" -sc_threshold 0 \
  -movflags +faststart \
  "$OUTPUT"

echo "Done. Output specs:"
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,profile,level,width,height,pix_fmt,r_frame_rate,bit_rate \
  -of default=noprint_wrappers=1 "$OUTPUT"
