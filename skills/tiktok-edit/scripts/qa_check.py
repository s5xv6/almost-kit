#!/usr/bin/env python3
"""QA a rendered edit: ffprobe summary, black-frame scan, contact sheet.
Usage: qa_check.py final.mp4 [contact_sheet.jpg]"""
import json, subprocess, sys, os

path = sys.argv[1]
sheet = sys.argv[2] if len(sys.argv) > 2 else "contact_sheet.jpg"

probe = subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries",
     "stream=codec_name,width,height,r_frame_rate", "-show_entries",
     "format=duration,size", "-of", "json", path],
    capture_output=True, text=True)
info = json.loads(probe.stdout or "{}")
print(json.dumps(info, indent=1))

black = subprocess.run(
    ["ffmpeg", "-i", path, "-vf", "blackdetect=d=0.2", "-f", "null", "-"],
    capture_output=True, text=True)
hits = [l for l in black.stderr.splitlines() if "black_start" in l]
print("black segments:", hits if hits else "none")

subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
                "fps=1,scale=270:480,tile=6x6", "-frames:v", "1", sheet])
print("contact sheet:", sheet if os.path.exists(sheet) else "FAILED")
