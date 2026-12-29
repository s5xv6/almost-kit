#!/usr/bin/env python3
"""Hard QA gates for character edits. Exits 1 on any failure.

Usage: qa.py <file.mp4> [--contact contact-sheet.jpg]
Gates (references/quality-gates.md): 1080x1920, 60fps, -14..-11 LUFS,
true peak <= -1 dBTP, no near-black segment >0.5s except a final blackout.
Black check uses pix_th=0.04: pix_th=0.10 false-fails dark cinematic
grades (a past dark edit had 1.72s of dark scene flagged as black),
while 0.04 still catches a real gap (a past v1 had 1.32s of black mid-edit).
"""
import json, os, re, shutil, subprocess, sys

if len(sys.argv) < 2:
    sys.exit("usage: qa.py <file.mp4> [--contact contact-sheet.jpg]")
f = sys.argv[1]
if not os.path.isfile(f):
    sys.exit(f"error: file not found: {f}")
for tool in ("ffprobe", "ffmpeg"):
    if shutil.which(tool) is None:
        sys.exit(f"error: {tool} not found on PATH; install ffmpeg")
contact = sys.argv[sys.argv.index("--contact") + 1] if "--contact" in sys.argv else "contact-sheet.jpg"
fails = []

try:
    probe = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f],
        stderr=subprocess.STDOUT, text=True))
except subprocess.CalledProcessError as exc:
    sys.exit(f"error: ffprobe failed: {(exc.output or '').strip()[-400:]}")
video = next((s for s in probe["streams"] if s["codec_type"] == "video"), None)
duration = float(probe["format"]["duration"])
if not video:
    fails.append("no video stream")
else:
    w, h = video["width"], video["height"]
    num, den = (int(x) for x in video["avg_frame_rate"].split("/"))
    fps = num / den if den else 0
    print(f"video: {w}x{h} {fps:.2f}fps {duration:.2f}s")
    if (w, h) != (1080, 1920):
        fails.append(f"resolution {w}x{h} != 1080x1920")
    if abs(fps - 60) > 0.1:
        fails.append(f"fps {fps:.2f} != 60")

loud = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", f, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
    capture_output=True, text=True).stderr
m = re.search(r'\{\s*"input_i".*?\}', loud, re.S)
if m:
    stats = json.loads(m.group(0))
    lufs, tp = float(stats["input_i"]), float(stats["input_tp"])
    print(f"audio: {lufs:.2f} LUFS, true peak {tp:.2f} dBTP")
    if not -14 <= lufs <= -11:
        fails.append(f"loudness {lufs:.2f} LUFS outside -14..-11")
    if tp > -1:
        fails.append(f"true peak {tp:.2f} dBTP > -1")
else:
    fails.append("loudness measurement failed")

black = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.1:pix_th=0.04",
     "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
for start, end, dur in re.findall(
        r"black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)", black):
    start, end, dur = float(start), float(end), float(dur)
    print(f"black: {start:.2f}-{end:.2f}s ({dur:.2f}s)")
    if dur > 0.5 and end < duration - 0.05:
        fails.append(f"black segment {start:.2f}-{end:.2f}s ({dur:.2f}s) mid-edit")
    elif dur > 0.25 and end < duration - 0.05:
        print(f"  warn: dark segment {start:.2f}-{end:.2f}s ({dur:.2f}s), check contact sheet")

sheet = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f,
                        "-vf", "fps=2,scale=270:480,tile=8x6",
                        "-frames:v", "1", contact],
                       capture_output=True, text=True)
if sheet.returncode == 0 and os.path.exists(contact):
    print(f"{contact} written")
else:
    fails.append(f"contact sheet failed: {sheet.stderr.strip()[-200:]}")

if fails:
    print("QA FAIL:")
    for fail in fails:
        print(f"  - {fail}")
    sys.exit(1)
print("QA PASS")
