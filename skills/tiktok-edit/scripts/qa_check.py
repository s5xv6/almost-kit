#!/usr/bin/env python3
"""QA a rendered edit: ffprobe summary, black-frame scan, contact sheet.
Usage: qa_check.py final.mp4 [contact_sheet.jpg]
Exit 0 only if the file probes and the contact sheet is written; 1 otherwise.
This is a report helper, not a spec gate - it does not fail on dimensions,
fps, or loudness (use a real QA gate for publish decisions)."""
import json, subprocess, sys, os, shutil

if len(sys.argv) < 2:
    sys.exit("usage: qa_check.py final.mp4 [contact_sheet.jpg]")
path = sys.argv[1]
sheet = sys.argv[2] if len(sys.argv) > 2 else "contact_sheet.jpg"
if not os.path.isfile(path):
    sys.exit(f"error: file not found: {path}")
for tool in ("ffprobe", "ffmpeg"):
    if shutil.which(tool) is None:
        sys.exit(f"error: {tool} not found on PATH; install ffmpeg")

probe = subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries",
     "stream=codec_name,width,height,r_frame_rate", "-show_entries",
     "format=duration,size", "-of", "json", path],
    capture_output=True, text=True)
if probe.returncode:
    sys.exit(f"error: ffprobe failed: {probe.stderr.strip()[-400:]}")
info = json.loads(probe.stdout or "{}")
print(json.dumps(info, indent=1))

black = subprocess.run(
    ["ffmpeg", "-i", path, "-vf", "blackdetect=d=0.2", "-f", "null", "-"],
    capture_output=True, text=True)
hits = [l for l in black.stderr.splitlines() if "black_start" in l]
print("black segments:", hits if hits else "none")

sheet_run = subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
     "fps=1,scale=270:480,tile=6x6", "-frames:v", "1", sheet],
    capture_output=True, text=True)
ok = sheet_run.returncode == 0 and os.path.exists(sheet)
print("contact sheet:", sheet if ok else "FAILED")
sys.exit(0 if ok else 1)
