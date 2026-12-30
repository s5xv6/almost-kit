# Mechanical Lab Lite - gear assembly

Scene 1 of 3 in Mechanical Lab Lite, a clean-room set of public teaching
scenes written from scratch for this skill: procedural geometry and
materials only, no private engine source, templates, automation, or
assets. Shared scaffolding, the PBR material palette, part builders
(gears, bearings, bolts, shafts), lighting, and ambient occlusion live in
[mechanical-lab.js](mechanical-lab.js); this scene file is the mechanism.

A belt-driven 18-tooth brass input gear meshes with a 24-tooth steel
idler, which drives a 12-tooth output gear 1.50x faster than the input,
in the same direction, with a tachometer bezel and needle keyed to the
output shaft. Finned motor, bearing housings with visible ball bearings,
stepped shafts, cast back plate, and a glass guard complete the rig.

![Gear assembly at orbit, push-in, and mesh detail presets](gear-assembly-preview.png)

Headless Chromium capture at deterministic seek times (orbit t=1.5s,
push-in t=7.5s, mesh detail t=4.5s), 540x960 per panel. The capture
environment's browser could not reach the CDN, so previews were rendered
from a scratch copy with a local Three.js 0.186.1 build substituted for
the CDN import; scene code was otherwise identical to the shipped files.

## Install and run

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill threejs-short-scene

# Or run the scene directly (any static server works; ES modules do not
# load from file:// in most browsers):
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/gear-assembly.html
```

URL parameters: `?t=1.5` start paused at a seek time,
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
  else is fetched; there are no fonts, textures, or models - surface
  variation is canvas-generated at runtime from a seeded generator.
- A modern browser with WebGL. Python 3 only for the optional preview
  server. ffmpeg only if assembling captured frames into video.

## How the mechanism stays honest

- One module for all gears (m = 0.11): pitch radius r = m x N / 2, and
  each centre distance equals the sum of the two pitch radii, so teeth
  mesh instead of overlapping or floating apart. Tooth profile is a
  trapezoidal approximation of an involute with backlash allowance,
  addendum 0.92m, dedendum 1.15m, real through lightening holes.
- Angles are derived, not faked: idler = -input x 18/24 + phase, output
  chained from the idler the same way. The phase offset comes from
  `meshPhase()` in mechanical-lab.js, which solves tooth-centre against
  gap-centre at the contact point for every angle, not just t=0. The
  mesh detail preview panel is the visual proof.
- Bearing cages spin at half their shaft speed (the standard teaching
  approximation for a fixed outer race). The tach needle uses the output
  angle directly, so "1.50x faster" is literally true in the render.
- Timing: input 2 turns per 12s, idler -1.5 turns, output 3 turns.
  Seeking is deterministic - `seek(t)` always renders the same frame
  for the same t - but the 12s cycle is not claimed as a seamless
  loop: not every element (belt, markers, camera) maps exactly onto
  itself at the wrap point, so a visible jump can occur there.

## Camera configuration

All presets are eased functions of t (quintic smootherstep); preset
switching is instant by design, since a wall-clock blend would make
`seek(t)` depend on when the key was pressed.

| Preset | Behaviour | Framing |
|---|---|---|
| `orbit` | Azimuth swings +/-0.44 rad on a sine phase, radius 13.2, elevation bobs at twice the rate | Whole rig: motor, three gears, dial |
| `push` | Radius eases 13.4 to 9.0 and azimuth -0.38 to 0.30 over the first 70%, then holds; look target rises from input to output | Settles on idler, output gear, and dial |
| `detail` | Dollies toward the idler/output mesh point (radius 5.6 to 4.3) and returns; glass guard slides away and back | Tooth mesh and marker dots fill the frame |

Camera aspect is locked to 9:16 and the stage letterboxes, so
composition never changes with window size.

## Lighting, materials, ambient occlusion

- PBR throughout: MeshPhysicalMaterial brass / steel / painted metal with
  metalness and roughness variation from procedural canvas textures
  (brushed lines on steel, fine grain on brass, coarse bump on cast
  iron), clearcoat on painted parts.
- Image-based lighting from a procedural RoomEnvironment through PMREM
  (no HDR file), under a 3-point rig: warm key directional (0xffe2bc,
  3.4, position 4.5, 6.5, 7) as the only shadow caster with a 1024
  shadow map and soft PCF radius; cool hemisphere fill (0xbcd6ff /
  0x3a2f22, 0.85); blue rim from behind (0x6fc3ff, 2.1). ACES filmic
  tone mapping, exposure 1.08.
- Ambient occlusion is SSAOPass postprocessing from the pinned addons
  (kernel radius scaled from the lab default, min/max distance tuned for
  mechanism scale), composited through EffectComposer + OutputPass.
  GTAOPass was tried first and washed the frame out under headless
  SwiftShader capture, so SSAO is the shipped pass. `?ao=off` or
  `?quality=low` skips the composer; a baked radial-gradient contact
  shadow under the rig keeps it grounded either way.

## Animation timeline (12s cycle)

| Time | Visual | Caption |
|---|---|---|
| 0-3s | Motor belt and input gear turning, marker dots show relative speed | "Motor belt drives the 18-tooth input gear." |
| 3-6s | Idler visibly counter-rotates against both neighbours | "The 24-tooth idler flips the direction." |
| 6-9s | Output gear and tach needle outpace the input | "Output: 12 teeth, so it turns 1.50x faster." |
| 9-12s | Full cycle completes; deterministic seek, wrap may jump | "Same direction as the input. That is the idler." |

## Render instructions

Stills: load `gear-assembly.html?t=1.5&cam=orbit` (or any t/preset
pair), or call `window.seek(1.5)` from devtools or a headless browser
after `window.setCameraPreset('detail')`. `window.__duration` is 12.

Frame sequence for video: set the viewport to 1080x1920 (or 540x960 and
upscale knowingly), load `gear-assembly.html?playing=0&cam=push`, then
for each frame call `window.seek(frame / 30)` and screenshot the stage.
Assemble with ffmpeg:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p gear-assembly.mp4
```

Because `seek(t)` is exact, re-rendering produces identical frames.

## Adapting it

Change `TEETH` and radii, centre distances, ratios, and phase offsets
follow from the formulas. Swap the motor and dial for your own
input/output dressing, keep mechanical-lab.js scaffolding, and keep the
timing honest: pick tooth counts and input turns so every gear makes
an integer or symmetry-mapped number of turns per cycle, and check
belt, markers, and camera too before claiming a seamless loop.
