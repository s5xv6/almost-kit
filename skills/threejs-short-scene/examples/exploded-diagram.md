# Mechanical Lab Lite - exploded diagram

Scene 2 of 3 in Mechanical Lab Lite, a clean-room set of public teaching
scenes written from scratch for this skill: procedural geometry and
materials only, no private engine source, templates, automation, or
assets. Shared scaffolding, the PBR material palette, part builders,
lighting, and ambient occlusion live in
[mechanical-lab.js](mechanical-lab.js); this scene file is the mechanism.

A single-shaft gearbox bearing housing takes itself apart along its own
shaft axis: six cover bolts unscrew, then cover, gasket, front bearing,
copper spacer, 20-tooth gear, stepped shaft with pulley, rear bearing,
and oil seal peel off in staggered teardown order, hold with numbered
labels and leader lines over a blueprint grid, then reassemble in
reverse. While assembled, the gear meshes with its 12-tooth pinion
at the exact tooth-count ratio; during teardown the teeth disengage
as parts separate along the shaft axis, and the synchronized motion
from that point is illustrative, not a simulation of a driven
gearbox being dismantled under load.

![Exploded diagram at orbit, push-in, and bearing detail presets](exploded-diagram-preview.png)

Headless Chromium capture at deterministic seek times (all panels
t=6.5s, the labelled exploded hold; orbit / push-in / bearing detail),
540x960 per panel. The capture environment's browser could not reach the
CDN, so previews were rendered from a scratch copy with a local Three.js
0.186.1 build substituted for the CDN import; scene code was otherwise
identical to the shipped files.

## Install and run

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill threejs-short-scene

# Or run the scene directly (any static server works; ES modules do not
# load from file:// in most browsers):
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/exploded-diagram.html
```

URL parameters: `?t=6.5` start paused at a seek time,
`?cam=orbit|push|detail` camera preset (`cutaway` is an alias for
`detail`), `?playing=0` start paused, `?quality=low` pixelRatio 1 with
shadows and AO off, `?ao=off` disable SSAO only, `?safe=1` safe-zone
overlay. Keys 1/2/3 switch preset, space pauses.

## Dependencies

- Three.js pinned in the import map:
  `https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js`
  plus the matching `three/addons/` path (RoomEnvironment for image-based
  lighting, EffectComposer / RenderPass / SSAOPass / OutputPass for
  ambient occlusion). The page needs internet access for those imports,
  or a local copy: download the Three.js 0.186.1 package, serve it next
  to the examples, and point both import map entries at it.
- [mechanical-lab.js](mechanical-lab.js) in the same folder. Nothing
  else is fetched; the blueprint grid, labels, and surface variation are
  canvas-generated at runtime.
- A modern browser with WebGL. Python 3 only for the optional preview
  server. ffmpeg only if assembling captured frames into video.

## How the mechanism stays honest

- Exploded travel is along the shaft axis only, each part with its own
  staggered quintic ease (`stagger()` in mechanical-lab.js): front parts
  leave first, exactly like a real teardown, and reassembly runs the
  stagger in reverse order. The housing is the fixed reference part.
- Cover bolts unscrew honestly: rotation = axial travel / thread pitch
  (0.16 units per turn) x 2pi, so spin and travel agree like a thread.
- The 20T gear and 12T pinion share module 0.095, centre distance equals
  the pitch-radius sum, and while assembled the pinion angle is derived
  with the same `meshPhase()` tooth-against-gap solve as the gear
  scene. Once teardown separates the parts, the teeth disengage and
  the continued synchronized rotation is illustrative only. Bearing
  cages turn at half shaft speed. Shaft makes exactly 2 turns per
  cycle; seeking is deterministic, the wrap is not claimed seamless.
- Labels are numbered in assembly order (1 housing to 10 cover bolts),
  alternate above/below the axis so they stay inside the 9:16 frame,
  shrink as the camera pushes in, and fade in only for the exploded
  hold. Leader line endpoints are recomputed from t every frame.

## Camera configuration

All presets are eased functions of t; preset switching is instant by
design, since a wall-clock blend would make `seek(t)` depend on when the
key was pressed. The assembly group is tilted so the shaft axis runs
across the frame and exploded travel reads as screen movement.

| Preset | Behaviour | Framing |
|---|---|---|
| `orbit` | Azimuth swings +/-0.40 rad on a sine phase, radius 15.8 | Whole exploded stack with labels |
| `push` | Radius eases 13.8 to 10.2 over the first 70%, azimuth -0.42 to 0.34, target rises toward the cover end | Gear, bearings, and cover fill the frame |
| `detail` | Dollies in (radius 6.4 to 4.9) for the exploded hold and returns before reassembly | Bearing / gear stack close-up |

Camera aspect is locked to 9:16 and the stage letterboxes, so
composition never changes with window size.

## Lighting, materials, ambient occlusion

- PBR throughout: clearcoat painted cast housing and cover, brushed
  steel gear and shaft, copper spacer, brass pinion, rubber oil seal,
  fibre gasket, each with procedural roughness/bump variation.
- Image-based lighting from a procedural RoomEnvironment through PMREM
  (no HDR file), under a 3-point rig: warm key directional (0xffe2bc,
  3.4) as the only shadow caster with a 1024 shadow map and soft PCF
  radius; cool hemisphere fill; blue rim from behind. ACES filmic tone
  mapping, exposure 1.08.
- Ambient occlusion is SSAOPass postprocessing from the pinned addons,
  composited through EffectComposer + OutputPass. GTAOPass was tried
  first and washed the frame out under headless SwiftShader capture, so
  SSAO is the shipped pass. `?ao=off` or `?quality=low` skips the
  composer; a baked contact shadow under the base keeps the rig
  grounded either way.

## Animation timeline (12s cycle)

| Time | Visual | Caption |
|---|---|---|
| 0-1.8s | Assembled housing, shaft and gear turning | "One gearbox housing, ten parts, one axis." |
| 1.8-5.2s | Bolts unscrew, parts peel off in teardown order | "Bolts unscrew, then parts peel off in order." |
| 5.2-8.6s | Exploded hold, numbered labels and leader lines fade in | "Every part labelled, nothing hidden." |
| 8.6-11.4s | Reassembly in reverse order, labels fade out | "Reassembling in reverse order." |
| 11.4-12s | Assembled hold; deterministic seek, wrap may jump | (same caption) |

## Render instructions

Stills: load `exploded-diagram.html?t=6.5&cam=orbit` (or any t/preset
pair), or call `window.seek(6.5)` from devtools or a headless browser
after `window.setCameraPreset('detail')`. `window.__duration` is 12.

Frame sequence for video: set the viewport to 1080x1920 (or 540x960 and
upscale knowingly), load `exploded-diagram.html?playing=0&cam=orbit`,
then for each frame call `window.seek(frame / 30)` and screenshot the
stage. Assemble with ffmpeg:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p exploded-diagram.mp4
```

Because `seek(t)` is exact, re-rendering produces identical frames.

## Adapting it

The part registry is the whole trick: each part declares assembled z,
exploded travel, label, and label side, and the stagger does the rest.
Swap the gearbox stack for a pump, a valve body, or a motor, keep travel
on one axis, keep teardown order physically plausible (fasteners first),
and the diagram stays honest.
