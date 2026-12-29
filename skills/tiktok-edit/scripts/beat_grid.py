#!/usr/bin/env python3
"""Print beat/bar cut times for a BPM. Usage: beat_grid.py BPM [offset_s] [bars]"""
import sys

try:
    bpm = float(sys.argv[1]) if len(sys.argv) > 1 else 140.0
    offset = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    bars = int(sys.argv[3]) if len(sys.argv) > 3 else 16
except ValueError:
    sys.exit("usage: beat_grid.py BPM [offset_s] [bars]  (numbers only)")
if bpm <= 0 or bars <= 0:
    sys.exit("error: BPM and bars must be positive")
beat = 60.0 / bpm
print(f"BPM={bpm} beat={beat:.3f}s bar={beat*4:.3f}s offset={offset}s")
for bar in range(bars):
    times = [offset + (bar * 4 + b) * beat for b in range(4)]
    print(f"bar {bar+1:2d}: " + "  ".join(f"{t:6.2f}" for t in times))
