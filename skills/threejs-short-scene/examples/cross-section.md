# Mechanical Lab Lite - cross-section

Scene 3 of 3 in Mechanical Lab Lite, a clean-room set of public teaching
scenes written from scratch for this skill: procedural geometry and
materials only, no private engine source, templates, automation, or
assets. Shared scaffolding, the PBR material palette, part builders,
lighting, and ambient occlusion live in
[mechanical-lab.js](mechanical-lab.js); this scene file is the mechanism.

A single-cylinder four-stroke engine sliced open by an animated clipping
plane. Block, head, cam cover, crankcase, and bore liner are clipped;
piston, connecting rod, crankshaft with flywheel and counterweights,
valves, cam lobes, and timing belt are not, so the mechanism stays
readable inside the cut. Hatch-textured cut faces fade in as the plane
reaches the centreline. Two full four-stroke cycles per 12s loop.

![Cross-section at orbit, push-in, and valve detail presets](cross-section-preview.png)

Headless Chromium capture at deterministic seek times (orbit t=3.8s
power stroke, push-in t=7.8s compression, valve detail t=6.75s intake),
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
# then open http://localhost:8000/cross-section.html
```

URL parameters: `?t=3.8` start paused at a seek time,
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
  else is fetched; hatch texture and surface variation are
  canvas-generated at runtime.
- A modern browser with WebGL. Python 3 only for the optional preview
  server. ffmpeg only if assembling captured frames into video.

## How the mechanism stays honest

- Slider-crank is solved, not faked: piston pin height =
  crankY + r cos(theta) + sqrt(L^2 - (r sin(theta))^2) with crank radius
  0.62 and rod length 1.95; rod angle is asin(r sin(theta) / L), so the
  big end never leaves the crank pin and the rod never changes length.
- Four-stroke timing: one cycle is 720 crank degrees. Camshaft turns at
  exactly half crank speed, driven by a visible 2:1 timing belt (crank
  pulley r 0.26, cam pulley r 0.52). Valve lift is a raised-sine profile
  across its own stroke only - intake on stroke 0, exhaust on stroke 3 -
  valves slide along their stem axes and springs compress with lift.
  Cam lobe profile is r(a) = base + lift x max(0, cos a)^3, phased so
  the nose points down at peak lift.
- Flow particles run along the port curves only during their stroke
  (blue in on intake, orange out on exhaust), positions a pure function
  of stroke progress. Spark flash and point light fire at the start of
  each power stroke and decay deterministically.
- The clipping plane (normal -Z) animates its constant from in front of
  the engine to the centreline and back before the loop point; only
  housing materials carry it. Hatch faces at z = 0.015 fade in as the
  plane arrives, selling the cut as solid material.

## Camera configuration

All presets are eased functions of t; preset switching is instant by
design, since a wall-clock blend would make `seek(t)` depend on when the
key was pressed.

| Preset | Behaviour | Framing |
|---|---|---|
| `orbit` | Azimuth swings +/-0.42 rad on a sine phase, radius 11.9 | Whole engine, section opening and closing |
| `push` | Radius eases 12.8 to 8.7 over the first 70%, look target rises from crank to head | Settles on piston, valves, and cam |
| `detail` | Side angle (azimuth 0.98 to 0.78) so the timing belt goes edge-on; dollies 6.6 to 5.6 and returns | Cam lobes, tappets, springs, spark plug in profile |

Camera aspect is locked to 9:16 and the stage letterboxes, so
composition never changes with window size.

## Lighting, materials, ambient occlusion

- PBR throughout: clearcoat painted block and cam cover, aluminium head
  and piston, copper exhaust pipe, polished valve stems and crank pin,
  cast-iron crankcase with procedural bump.
- Image-based lighting from a procedural RoomEnvironment through PMREM
  (no HDR file), under a 3-point rig: warm key directional (0xffe2bc,
  3.4) as the only shadow caster with a 1024 shadow map and soft PCF
  radius; cool hemisphere fill; blue rim from behind; plus the spark
  point light on power strokes. ACES filmic tone mapping, exposure 1.08.
- Ambient occlusion is SSAOPass postprocessing from the pinned addons,
  composited through EffectComposer + OutputPass. GTAOPass was tried
  first and washed the frame out under headless SwiftShader capture, so
  SSAO is the shipped pass. `?ao=off` or `?quality=low` skips the
  composer; a baked contact shadow under the base keeps the engine
  grounded either way. Note the SSAO depth pass does not know about the
  clipping plane, so AO inside the section is approximate - subtle at
  the shipped kernel size.

## Animation timeline (12s loop, two cycles)

| Time | Stroke | Visual |
|---|---|---|
| 0-1.5s | Intake | Piston falls, intake valve opens, blue flow in; section starts opening at 0.6s |
| 1.5-3s | Compression | Both valves shut, piston rises; section fully open by 2.8s, hatch faces in |
| 3-4.5s | Power | Spark flash at stroke start, piston driven down |
| 4.5-6s | Exhaust | Exhaust valve opens, orange flow out |
| 6-10.5s | Second cycle | Intake, compression, power repeat with the section held open |
| 10.5-12s | Exhaust | Section plane closes 10.3-11.8s, loops to the opening frame |

## Render instructions

Stills: load `cross-section.html?t=3.8&cam=orbit` (or any t/preset
pair), or call `window.seek(3.8)` from devtools or a headless browser
after `window.setCameraPreset('detail')`. `window.__duration` is 12.

Frame sequence for video: set the viewport to 1080x1920 (or 540x960 and
upscale knowingly), load `cross-section.html?playing=0&cam=push`, then
for each frame call `window.seek(frame / 30)` and screenshot the stage.
Assemble with ffmpeg:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p cross-section.mp4
```

Because `seek(t)` is exact, re-rendering produces identical frames.

## Adapting it

Keep the constraint solves and swap the dressing: a two-stroke variant
drops the valve train and fires every revolution; a steam engine swaps
the head for a valve chest. If you move the section plane, remember only
housing materials should carry it - clipping the mechanism defeats the
purpose of the cut.
