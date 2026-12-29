# Example scene - exploded engineering diagram

A small centrifugal pump drawn as a blueprint-style exploded diagram: six
numbered parts (base, casing, impeller, seal, bearing, cover) separate
along the shaft axis with leader lines and labels, hold, then reassemble
in reverse order. Cover bolts unscrew and rise furthest. All geometry is
procedural and original; labels are canvas-drawn sprites, so there are no
font files or external assets.

![Exploded pump diagram at orbit, push-in, and front diagram presets](exploded-diagram-preview.png)

Headless Chromium capture at t=6.5s (exploded hold) in all three presets,
540x960 per panel. The capture environment had no CDN access, so the
preview was rendered from a scratch copy with a local Three.js 0.186.1
build substituted for the CDN import; the scene code was otherwise
identical to the shipped file.

## Install and run

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill threejs-short-scene

# Or run the scene directly (any static server works):
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/exploded-diagram.html
```

URL parameters: `?t=6.5` start paused at a seek time,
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

## How the diagram stays honest

- Each part has an assembled height and an exploded height on one shared
  axis (the dashed centre line). Position is a lerp by the explode factor
  e(t), so parts can never drift off-axis or pass through each other.
- Labels and leader lines fade in with e(t): the assembled view is a clean
  product shot, the exploded view is a labelled diagram, and any still in
  between is reproducible with `seek(t)`.
- The impeller and shaft spin together at exactly 6 turns per loop, even
  while exploded, which is the diagram convention this scene teaches:
  explosion shows assembly order, rotation shows function.
- Cover bolts rise, spread slightly, and rotate one full turn with e(t),
  reading as unscrewing without any physics state.

## Camera configuration

| Preset | Behaviour | Framing |
|---|---|---|
| `orbit` | Azimuth swings +/-0.55 rad, radius 11.5, gentle height bob; the rig also sways on Y while exploded | Whole stack with labels, depth readable |
| `push` | Eases from radius 12.5 to 10.4 over the first 70% of the loop, drifting right so labels stay in frame | Closer diagram, labels still readable |
| `detail` | Fixed straight-on view (pos 0.25, 0, 12.8) | Flat engineering-diagram framing; leader lines horizontal |

The look target is offset to x=0.25 so the part stack and its right-hand
labels share the 9:16 frame. Camera aspect is locked to 9:16; preset
switching is instant so `seek(t)` stays exact.

## Lighting

Blueprint variant of the 3-point preset: cool key directional light
(0xd8ecff, intensity 3.8, position 4, 6, 6) as the only shadow caster with
a 1024 shadow map; hemisphere fill raised to 1.0 so dark blue parts keep
detail; cyan rim (0x37c8ff, 2.6) from behind for edge separation against
the deep blue backdrop (0x0e2238, fog off so the grid stays crisp).
`?quality=low` disables shadows and caps pixelRatio at 1.

## Animation timeline (12s loop)

| Time | Visual | Caption |
|---|---|---|
| 0-2.5s | Assembled pump, impeller spinning inside the casing | "One pump, six parts on a single axis." |
| 2.5-5s | Parts separate along the axis, labels and leaders fade in, bolts unscrew | "Exploding along the shaft axis." |
| 5-8.5s | Exploded hold with gentle turntable sway; read the part numbers bottom to top | "Cover, seal, impeller: the wet end." |
| 8.5-11s | Parts reassemble in reverse order, labels fade out | "Reassembling in reverse order." |
| 11-12s | Assembled hold, loops to the opening frame | (same caption) |

## Render instructions

Stills: load `exploded-diagram.html?t=6.5&cam=detail` for the flat
labelled diagram, or call `window.seek(6.5)` from devtools or a headless
browser. `window.__duration` is 12. For a parts-list graphic, capture the
detail preset at t=6.5 at 1080x1920; labels are sprites, so they stay
crisp at any capture size.

Frame sequence for video: set the viewport to 1080x1920, load
`exploded-diagram.html?playing=0&cam=orbit`, step `window.seek(frame / 30)`
from 0 to 359 screenshotting the stage each time, then assemble:

```bash
ffmpeg -framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p exploded-diagram.mp4
```

## Adapting it

Replace the six `addPart` blocks with your own assembly: each part needs a
number, a short label, assembled and exploded heights, and a build
function. Keep exploded spacing even enough that labels do not collide at
the hold, and keep one shared axis; a second axis reads as a different
diagram type. Retiming is one function: `explodeFactor(t)`.
