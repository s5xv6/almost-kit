#!/usr/bin/env bash
# Generate a synthetic PASSING short and a deliberately BROKEN one, then run
# the QA gate on both. No assets needed: ffmpeg lavfi color + sine tone.
#
# Usage:  bash make_demo.sh [output-dir]     (default: ./demo-output in cwd)
# Exit 0 means: good.mp4 passed QA and broken.mp4 failed QA, as expected.
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:-$PWD/demo-output}"
QA="$HERE/../tools/shorts_qa.py"
mkdir -p "$OUT"

command -v ffmpeg >/dev/null || { echo "ffmpeg not found on PATH" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ffprobe not found on PATH" >&2; exit 1; }

echo "== Generating synthetic videos in $OUT =="

# 1. Measure the raw tone's loudness, then apply exactly the gain needed to
#    land on -14 LUFS (the same two-pass idea as loudnorm, kept transparent).
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "sine=frequency=440:sample_rate=48000:d=6" \
  -af "pan=stereo|c0=c0|c1=c0" "$OUT/tone.wav"

INPUT_I="$(ffmpeg -hide_banner -i "$OUT/tone.wav" \
  -af "loudnorm=I=-14:TP=-1:LRA=7:print_format=json" -f null - 2>&1 \
  | python3 -c 'import json,re,sys; print(json.loads(re.search(r"\{\s*\"input_i\".*?\}", sys.stdin.read(), re.S).group(0))["input_i"])')"
GAIN="$(python3 -c "print(f'{-14.0 - float(\"$INPUT_I\"):.2f}')")"
echo "tone measured ${INPUT_I} LUFS -> applying ${GAIN} dB for -14 LUFS"

# 2. The good one: 1080x1920, 30fps, 6s, loudness-normalized tone.
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "color=c=0x224466:s=1080x1920:r=30:d=6" \
  -f lavfi -i "sine=frequency=440:sample_rate=48000:d=6" \
  -filter_complex "[1:a]volume=${GAIN}dB,pan=stereo|c0=c0|c1=c0[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart "$OUT/good.mp4"

# 3. The broken one: wrong size (720x1280) and far too quiet.
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "color=c=0x662222:s=720x1280:r=30:d=6" \
  -f lavfi -i "sine=frequency=440:sample_rate=48000:d=6" \
  -filter_complex "[1:a]volume=-30dB,pan=stereo|c0=c0|c1=c0[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
  -c:a aac -b:a 128k "$OUT/broken.mp4"
rm -f "$OUT/tone.wav"

echo
echo "== QA: good.mp4 + sample spec + sample captions (expect PASS) =="
python3 "$QA" "$OUT/good.mp4" \
  --spec "$HERE/sample-spec.json" --captions "$HERE/sample.srt" --strict
GOOD_EXIT=$?

echo
echo "== QA: broken.mp4 (expect FAIL: dimensions + loudness) =="
python3 "$QA" "$OUT/broken.mp4"
BROKEN_EXIT=$?

echo
if [ "$GOOD_EXIT" -eq 0 ] && [ "$BROKEN_EXIT" -eq 1 ]; then
  echo "DEMO OK — good.mp4 passed (exit 0), broken.mp4 failed (exit 1)."
  echo "Try it on your own file:  python3 $QA your-short.mp4"
  exit 0
fi
echo "DEMO UNEXPECTED — good exit=$GOOD_EXIT (want 0), broken exit=$BROKEN_EXIT (want 1)." >&2
exit 1
