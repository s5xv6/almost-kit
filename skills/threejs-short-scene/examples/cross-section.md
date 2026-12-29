# Example scene - animated technical cross-section

A single-cylinder four-stroke engine cut open by a clipping plane: the
front half of the block, head, and crankcase is sliced away (the moving
parts are not clipped), hatch lines mark the cut faces, and flow particles
show intake and exhaust stroke by stroke. Piston height is solved from
the crank pin, valve lift follows the stroke, and a dimension arrow marks
the stroke length. All geometry is procedural and original.

![Engine cross-section at orbit, push-in, and section view presets](cross-section-preview.png)

Headless Chromium capture (orbit t=1.5s intake, push-in t=7.5s power,
section view t=10.5s exhaust), 540x960 per panel. The capture environment
had no CDN access, so the preview was rendered from a scratch copy with a
local Three.js 0.186.1 build substituted for the CDN import; the scene
code was otherwise identical to the shipped file.

## Install and run

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill threejs-short-scene

# Or run the scene directly (any static server works):
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/cross-section.html
```

URL parameters: `?t=1.5` start paused at a seek time,
`?cam=orbit|push|detail` camera preset (`cutaway` is accepted as an alias
for `detail`), `?playing=0` start paused, `?quality=low` pixelRatio 1 and
shadows off, `?safe=1` safe-zone overlay. Keys 1/2/3 switch preset, space
pauses.

## Dependencies

- Three.js pinned in the import map:
  `https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js`
  (plus the matching `three/addons/` path, unused by this scene). The page
  needs internet access for that import, or a local copy: download the
  Three.js 0.186.1 package, put `three.module.js` next to the HTML file,
  and change the import map entry to `"three": "./three.module.js"`.
  Nothing else is fetched; there are no fonts, textures, or models.
- A modern browser with WebGL. Python 3 only for the optional preview
  server. ffmpeg only if assembling captured frames into video.

## How the section stays honest

- One clipping plane (normal 0, 0, -1) is attached only to housing
  materials: block, bore, fins, head, ports, crankcase. Piston, rod,
  crank, and valves use unclipped materials, so the cut reveals them
  instead of slicing them. That split is the whole technique.
- Hatch outline and wall ticks sit at z=0 and fade with the cut amount, so
  the section reads as a drawing convention, not a rendering glitch.
- Motion is constrained: crank angle advances 2 revolutions per loop,
  piston height is solved from pin position and rod length, and the rod is
  stretched between the two real endpoints. Valve lift is a sine over its
  stroke (intake stroke 0, exhaust stroke 3), shut otherwise.
- Flow particles ride fixed 3-point paths (port, valve, chamber) with
  progress derived from stroke progress; intake blue, exhaust orange, and
  each group is visible only during its own stroke.

## Camera configuration

| Preset | Behaviour | Cut state |
|---|---|---|
| `orbit` | Azimuth swings +/-0.42 rad, radius 11.5, gentle height bob | Permanent near-half section (plane constant 0.18), hatch at 85% |
| `push` | Eases from radius 12.5 to 8.6 over the first 70% of the loop, look target rises to the head and valves | Full half section (constant 0) |
| `detail` | Fixed straight-on view (pos 0, 0.1, 12.6) | Cut sweeps in over the first 18% of the loop, holds, closes over the last 15% |

The detail sweep is the teaching beat: viewers see the whole engine first,
then the slice that reveals the internals. Camera aspect is locked to
9:16; preset switching is instant so `seek(t)` stays exact.

## Lighting

Warm variant of the 3-point preset: warm key directional light (0xffe3c0,
intensity 3.8, position 4, 6, 6) as the only shadow caster with a 1024
shadow map and `clipShadows` on clipped materials so shadows respect the
cut; hemisphere fill 1.35; amber rim (0xffb36b, 2.0) from behind against
the warm dark backdrop (0x1a1512). Flow particles use emissive materials
so they read inside the dark bore. `?quality=low` disables shadows and
caps pixelRatio at 1.

## Animation timeline (12s loop, 3s per stroke)

| Time | Stroke | Visual | Caption |
|---|---|---|---|
| 0-3s | Intake | Piston falls, inlet valve opens, blue particles flow in | "Intake: piston falls, inlet valve opens." |
| 3-6s | Compression | Both valves shut, piston rises | "Compression: both valves shut, piston rises." |
| 6-9s | Power | Piston driven down, crank and flywheel turn | "Power: the push that turns the crank." |
| 9-12s | Exhaust | Piston rises, exhaust valve opens, orange particles leave | "Exhaust: piston rises, burnt gas leaves." |

## Render instructions

Stills: load `cross-section.html?t=1.5&cam=detail` for the intake section,
or call `window.seek(10.5)` after `window.setCameraPreset('detail')` for
exhaust. `window.__duration` is 12. For a four-panel stroke diagram,
capture the detail preset at t=1.5, 4.5, 7.5, and 10.5.

Frame sequence for video: set the viewport to 1080x1920, load
`cross-section.html?playing=0&cam=detail`, step `window.seek(frame / 30)`
from 0 to 359 screenshotting the stage each time, then assemble:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p cross-section.mp4
```

## Adapting it

The reusable pattern is clipped housing plus unclipped mechanism plus
hatch at the cut plane. For a pump, gearbox, or valve body, keep that
split, move the plane constant range to your housing depth, and redraw the
hatch outline to your profile. If the cut face looks hollow, that is
correct for a clipping plane; add a flat cap shape at z=0 only if your
subject needs a solid-looking face.
