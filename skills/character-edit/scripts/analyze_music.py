#!/usr/bin/env python3
"""Decode audio via ffmpeg to PCM, spectral flux + low-band energy, autocorr tempo, transient peaks."""
import subprocess,sys,json,os,shutil
try:
    import numpy as np
    from scipy.signal import find_peaks
except ImportError as exc:
    sys.exit(f"error: missing dependency ({exc.name}); pip install numpy scipy")
if len(sys.argv)<2:
    sys.exit("usage: analyze_music.py <audio-or-video-file>")
path=sys.argv[1]; sr=48000
if not os.path.isfile(path):
    sys.exit(f"error: file not found: {path}")
if shutil.which("ffmpeg") is None:
    sys.exit("error: ffmpeg not found on PATH; install ffmpeg")
try:
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(sr),"-f","f32le","-"],stderr=subprocess.STDOUT)
except subprocess.CalledProcessError as exc:
    sys.exit(f"error: ffmpeg could not decode {path}: {exc.output.decode(errors='replace').strip()[-400:]}")
x=np.frombuffer(raw,dtype=np.float32)
hop=512; win=2048
if len(x)<win*4:
    sys.exit("error: audio too short or silent to analyze (need a few seconds)")
frames=np.lib.stride_tricks.sliding_window_view(x,win)[::hop]
spec=np.abs(np.fft.rfft(frames*np.hanning(win),axis=1))
flux=np.maximum(0,np.diff(spec,axis=0)).sum(1)
low=spec[:,:20].sum(1)
env=flux/(flux.max() or 1)+low[1:]/(low.max() or 1)  # silent input must not divide by zero
peaks,_=find_peaks(env,distance=int(sr/hop*0.2),prominence=env.std())
times=peaks*hop/sr
# tempo autocorr on envelope
e=env-env.mean(); ac=np.correlate(e,e,'full')[len(e)-1:]
lo,hi=int(sr/hop*60/180),int(sr/hop*60/70)
lag=lo+np.argmax(ac[lo:hi]); bpm=60/(lag*hop/sr)
print(json.dumps({"bpm":round(float(bpm),2),"duration":round(len(x)/sr,3),
 "accents":[{"time":round(float(t),3),"strength":round(float(env[p]),3)} for t,p in zip(times,peaks)]},indent=1))
