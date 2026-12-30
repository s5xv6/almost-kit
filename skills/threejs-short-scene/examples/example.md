# Worked example - gears + piston vertical scene

## Example scene index

Four reproducible scenes ship with this skill. The worked example below
is a standalone HTML file; the other three are Mechanical Lab Lite
scenes built on the shared [mechanical-lab.js](mechanical-lab.js)
module (PBR materials, RoomEnvironment image-based lighting, SSAO
ambient occlusion, procedural part builders). All use procedural
original assets, deterministic `seek(t)`, a 9:16 stage, and Three.js
pinned in an import map with a documented local-copy option, and each
has its own guide and headless-captured preview:

| Scene | Guide | Preview | What it teaches |
|---|---|---|---|
| [scene.html](scene.html) - gears + piston (this worked example) | this file | [preview.png](preview.png) | Meshing gears, slider-crank constraint, camera presets |
| [gear-assembly.html](gear-assembly.html) - mechanical gear assembly | [gear-assembly.md](gear-assembly.md) | [gear-assembly-preview.png](gear-assembly-preview.png) | Tooth-count ratios, idler flip, mesh phase solve, tach dial |
| [exploded-diagram.html](exploded-diagram.html) - exploded gearbox diagram | [exploded-diagram.md](exploded-diagram.md) | [exploded-diagram-preview.png](exploded-diagram-preview.png) | Axial explosion, numbered labels, leader lines |
| [cross-section.html](cross-section.html) - engine cross-section | [cross-section.md](cross-section.md) | [cross-section-preview.png](cross-section-preview.png) | Clipping-plane section, hatch lines, flow particles |

The three Mechanical Lab Lite previews were captured headless at
deterministic seek times with a local Three.js 0.186.1 build substituted
for the CDN import (the capture browser could not reach the CDN); scene
code was otherwise identical to the shipped files. Each guide states its
capture times. Mechanical Lab Lite is clean-room public teaching
material: no private engine source, templates, automation, or assets.

**Request:** "Make a short vertical 3D scene showing how rotating gears can
drive a piston up and down. I want stills I can drop into a presentation,
plus the option to capture frames for a video later."

**Deliverable:** [scene.html](scene.html) - one HTML file (Three.js loads from a CDN, so it needs internet or a local Three.js copy), 12-second
seamless loop, 9:16 stage, no assets to download.

![Scene captured headless at orbit, push-in, and cutaway presets](preview.png)

Headless Chromium capture at deterministic seek times (orbit t=1.5s,
push-in t=7.5s, cutaway t=4.5s), Three.js served locally for the
capture. The captions and meta line in each frame are the scene's own
HUD, so the capture also proves the seek landed on the intended beat.

## Beat sheet (written before any code)

| Time | Visual | Caption |
|---|---|---|
| 0-3s | Both gears turning, piston stroking, full mechanism in frame | "Two gears, one piston." |
| 3-6s | Viewer can compare gear speeds (painted marker dots) | "The small gear turns 1.5x faster." |
| 6-9s | Attention on the crank pin + connecting rod | "Its pin drags the rod up and down." |
| 9-12s | Full cycle completes, loops to the opening frame | "Rotation in, straight-line motion out." |

Camera: `orbit` by default (gentle azimuth swing), `push` for a slow move
into the gears, `cutaway` to slide the glass housing away and fade the
piston sleeve. Keys 1/2/3 switch; space pauses.

## How the mechanism stays honest

The motion is constrained, not faked with independent sine waves:

- Gear A has 18 teeth, gear B has 12, and their centres are exactly
  `R_A + R_B` apart, so the teeth mesh. Gear B's angle is derived from gear
  A's: `angleB = -angleA * 18/12 + PI/12` (the half-tooth offset keeps teeth
  interleaved instead of colliding). The "1.5x faster" caption is therefore
  literally true in the render.
- A crank pin sits on gear B's face. The piston is constrained to slide on a
  vertical line, and its height is solved from the pin position and the rod
  length (slider-crank geometry). The rod is stretched between the two real
  endpoints every frame, so it can never detach or change length visually.
- Gear A makes exactly 2 turns per 12s loop and the orbit camera swings on a
  sine phase, so frame `t=12` is frame `t=0` - the loop has no jump.

## Deterministic capture (the presentation stills)

Because every value is a pure function of `t`, stills are reproducible:

```text
scene.html?t=1.5&cam=orbit     -> paused frame mid-first-beat
scene.html?t=4.5&cam=push      -> paused frame, camera pushed in
scene.html?t=7.5&cam=cutaway   -> housing slid away, linkage exposed
scene.html?t=7.5&safe=1        -> same frame with safe-zone overlay
```

Or from devtools / a headless browser: `window.seek(7.5)` renders that exact
frame on demand; `window.__duration` is `12`. For a 30fps video sequence,
step `seek(frame / 30)` from 0 to 359 and screenshot the stage each time,
then assemble with ffmpeg. The same file serves the live page, the stills,
and the video - no separate render pipeline to keep in sync.

## Lighting and performance choices

- 3-point preset: warm key light (the only shadow caster, 1024² shadow map
  with a tight frustum), cool hemisphere fill, blue rim from behind so the
  brass/steel gears separate from the dark back plate.
- `pixelRatio` capped at 2 (1 with `?quality=low`, which also disables
  shadows) - at 1080×1920 this is the difference between smooth and slideshow
  on low-end GPUs, and the scene still reads clearly in low mode.
- Procedural geometry only (extruded gear outlines, cylinders, boxes);
  materials shared from one table; no per-frame allocations in `update()`
  beyond a small look-target vector.

## QA performed on this example

- Module script extracted and syntax-checked with `node --check`.
- Math reviewed by hand: centre distance equals pitch-radius sum; piston
  travel stays inside the sleeve for the full crank circle; rod length is
  constant by construction.
- Beat/caption table in the code matches the beat sheet above; caption
  selection is by `t`, so paused stills show the right caption.
- Not verified in this run: an actual browser render (no browser in the
  authoring environment). First viewer should confirm the gears visually
  mesh without tooth overlap and that captions sit inside the safe zone with
  `?safe=1` - both are one-glance checks at `t=1.5`.

## Adapting it

Swap the rig section (gears/piston) for your subject - a Geneva drive, a
peristaltic pump, a folding linkage - and keep the scaffolding: import map,
9:16 stage, lighting preset, `update(t)`/`seek(t)`, URL params, captions
table. Write the beat sheet first, derive motion from the mechanism's real
constraints, and re-run the QA gates in the skill before delivering.
