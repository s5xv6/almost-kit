# Example scene - mechanical gear assembly

A finned motor drives a 16-tooth input gear, a 22-tooth idler flips the
direction, and a 12-tooth output gear turns 1.33x faster than the input in
the same direction, with a pointer dial reading output speed. Stacked
vertically for the 9:16 stage. All geometry is procedural and original:
extruded gear outlines, cylinders, boxes, torus dial. No external assets.

![Gear assembly at orbit, push-in, and mesh detail presets](gear-assembly-preview.png)

Headless Chromium capture at deterministic seek times (orbit t=1.5s,
push-in t=7.5s, mesh detail t=4.5s), 540x960 per panel. The capture
environment had no CDN access, so the preview was rendered from a scratch
copy with a local Three.js 0.186.1 build substituted for the CDN import;
the scene code was otherwise identical to the shipped file. The HUD line
in each panel is the scene's own, proving the seek landed on the beat.

## Install and run

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill threejs-short-scene

# Or run the scene directly (any static server works):
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/gear-assembly.html
```

URL parameters: `?t=1.5` start paused at a seek time, `?cam=orbit|push|detail`
camera preset (`cutaway` is accepted as an alias for `detail`),
`?playing=0` start paused, `?quality=low` pixelRatio 1 and shadows off,
`?safe=1` safe-zone overlay. Keys 1/2/3 switch preset, space pauses.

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

## How the mechanism stays honest

- Pitch radius is proportional to tooth count (r = teeth x 0.05), and each
  centre distance equals the sum of the two pitch radii, so teeth mesh
  instead of overlapping or floating apart.
- Angles are derived, not faked: idler = -input x 16/22 plus a small phase
  offset, output = input x 16/12 plus its offset. The offsets place a tooth
  centre opposite a gap centre at each contact point; they were derived
  from the tooth profile and verified in the mesh-detail preview panel.
- The dial pointer uses the output angle directly, so "1.33x faster" is
  literally true in the render. Painted marker dots make each gear's speed
  readable in a still.
- Input makes exactly 2 turns per 12s loop and the orbit camera swings on a
  sine phase, so frame t=12 is frame t=0 with no jump.

## Camera configuration

| Preset | Behaviour | Framing |
|---|---|---|
| `orbit` | Azimuth swings +/-0.5 rad on a sine phase, radius 11, height bobs gently | Whole rig: motor, three gears, dial |
| `push` | Eases from radius 12 to 8.2 over the first 70% of the loop, then holds; look target rises from input to output | Settles on idler, output gear, and dial |
| `detail` | Fixed close view of the idler/output mesh point (pos 2.2, 1.15, 6.4); glass guard slides away and returns | Tooth mesh and marker dots fill the frame |

Camera aspect is locked to 9:16 and the stage letterboxes, so composition
never changes with window size. Preset switching is instant by design: a
wall-clock blend would make `seek(t)` depend on when the key was pressed.

## Lighting

3-point preset shared by the examples: warm key directional light
(0xffe3c0, intensity 3.8, position 4, 6, 6) as the only shadow caster with
a 1024 shadow map and a tight frustum; cool hemisphere fill
(0xbcd6ff sky, 0x3a2f22 ground, 1.35); blue rim directional from behind
(0x6fc3ff, 2.0, position -5, 3, -6) so brass, steel, and the red output
gear separate from the back plate. `?quality=low` disables shadows and
caps pixelRatio at 1.

## Animation timeline (12s loop)

| Time | Visual | Caption |
|---|---|---|
| 0-3s | Motor and input gear turning, marker dots show relative speed | "Motor drives the 16-tooth input gear." |
| 3-6s | Idler visibly counter-rotates against both neighbours | "The 22-tooth idler flips the direction." |
| 6-9s | Output gear and dial pointer outpace the input | "Output: 12 teeth, so it turns 1.33x faster." |
| 9-12s | Full cycle completes, loops to the opening frame | "Same direction as the input. That is the idler." |

In the `detail` preset the glass guard slides off during the first 20% of
the loop, holds clear, and returns over the last 20%.

## Render instructions

Stills: load `gear-assembly.html?t=1.5&cam=orbit` (or any t/preset pair),
or call `window.seek(1.5)` from devtools or a headless browser after
`window.setCameraPreset('detail')`. `window.__duration` is 12.

Frame sequence for video: set the viewport to 1080x1920 (or 540x960 and
upscale knowingly), load `gear-assembly.html?playing=0&cam=push`, then for
each frame call `window.seek(frame / 30)` and screenshot the stage. Assemble
with ffmpeg:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p gear-assembly.mp4
```

Because `seek(t)` is exact, re-rendering produces identical frames; there
is no separate render pipeline to keep in sync.

## Adapting it

Change `TEETH` and the radii follow; keep centre distances as radius sums
and re-derive the phase offsets if you change the tooth profile. Swap the
motor and dial for your own input/output dressing, and keep the
scaffolding: import map, 9:16 stage, lighting preset, `update(t)` /
`seek(t)`, URL params, captions table.
