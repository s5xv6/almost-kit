#!/usr/bin/env bash
# Generate a synthetic PASSING short and a deliberately BROKEN one, then run
# the QA gate on both and assert the SPECIFIC findings. No assets needed:
# ffmpeg lavfi color + sine tone.
#
# Usage:  bash make_demo.sh [output-dir]     (default: ./demo-output in cwd)
# Safety: an existing output dir is only reused if it contains nothing
# but this demo's own artifacts; anything else is refused, never deleted.
# Exit 0 means: good.mp4 passed (exit 0, ok:true) and broken.mp4 failed
# (exit 1) with the expected dimension + loudness errors in its JSON report.
# Any generation failure aborts immediately (set -e); a crash is never
# mistaken for an expected QA rejection.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:-$PWD/demo-output}"
QA="$HERE/../tools/shorts_qa.py"

command -v ffmpeg >/dev/null || { echo "ffmpeg not found on PATH" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ffprobe not found on PATH" >&2; exit 1; }
command -v python3 >/dev/null || { echo "python3 not found on PATH" >&2; exit 1; }

if [ -e "$OUT" ] && [ ! -d "$OUT" ]; then
  echo "refusing: $OUT exists and is not a directory" >&2; exit 1
fi
if [ -d "$OUT" ]; then
  for entry in "$OUT"/* "$OUT"/.[!.]*; do
    [ -e "$entry" ] || continue
    case "$(basename "$entry")" in
      good.mp4|broken.mp4|good.json|broken.json|tone.wav) ;;
      *) echo "refusing: $OUT contains $(basename "$entry"), which is not a demo artifact; choose an empty or new output directory" >&2; exit 1 ;;
    esac
  done
  rm -f "$OUT/good.mp4" "$OUT/broken.mp4" "$OUT/good.json" "$OUT/broken.json" "$OUT/tone.wav"
fi
mkdir -p "$OUT"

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

test -s "$OUT/good.mp4"
test -s "$OUT/broken.mp4"

echo
echo "== QA: good.mp4 + sample spec + sample captions (expect PASS) =="
python3 "$QA" "$OUT/good.mp4" \
  --spec "$HERE/sample-spec.json" --captions "$HERE/sample.srt" --strict
GOOD_EXIT=0
set +e
python3 "$QA" "$OUT/good.mp4" --spec "$HERE/sample-spec.json" \
  --captions "$HERE/sample.srt" --strict --json > "$OUT/good.json"
GOOD_JSON_EXIT=$?
echo
echo "== QA: broken.mp4 (expect FAIL: dimensions + loudness) =="
python3 "$QA" "$OUT/broken.mp4"
BROKEN_EXIT=$?
python3 "$QA" "$OUT/broken.mp4" --json > "$OUT/broken.json"
BROKEN_JSON_EXIT=$?
set -e

echo
python3 - "$OUT/good.json" "$OUT/broken.json" \
  "$GOOD_EXIT" "$GOOD_JSON_EXIT" "$BROKEN_EXIT" "$BROKEN_JSON_EXIT" <<'PY'
import json, sys
good = json.load(open(sys.argv[1]))      # valid JSON or this raises
broken = json.load(open(sys.argv[2]))
ge, gje, be, bje = map(int, sys.argv[3:7])
problems = []
if ge != 0 or gje != 0:
    problems.append(f"good.mp4 exit codes {ge}/{gje}, want 0/0")
if good.get("ok") is not True or good.get("errors"):
    problems.append(f"good.mp4 JSON ok={good.get('ok')} errors={good.get('errors')}")
if good.get("info", {}).get("width") != 1080 or good.get("info", {}).get("height") != 1920:
    problems.append(f"good.mp4 dims {good.get('info', {}).get('width')}x{good.get('info', {}).get('height')}, want 1080x1920")
if be != 1 or bje != 1:
    problems.append(f"broken.mp4 exit codes {be}/{bje}, want 1/1")
if broken.get("ok") is not False:
    problems.append("broken.mp4 JSON ok is not false")
errs = " | ".join(broken.get("errors", []))
for needle in ("width 720 != expected 1080", "height 1280 != expected 1920", "loudness"):
    if needle not in errs:
        problems.append(f"broken.mp4 missing expected finding {needle!r}; errors: {errs}")
lufs = broken.get("info", {}).get("lufs_i")
if lufs is None or lufs > -30:
    problems.append(f"broken.mp4 lufs_i={lufs}, want a measured value below -30")
if problems:
    print("DEMO UNEXPECTED:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print(f"DEMO OK - good.mp4 PASS (1080x1920, {good['info'].get('lufs_i')} LUFS, exit 0); "
      f"broken.mp4 FAIL as expected (720x1280, {lufs} LUFS, exit 1, specific findings asserted).")
PY
echo "Try it on your own file:  python3 $QA your-short.mp4"
