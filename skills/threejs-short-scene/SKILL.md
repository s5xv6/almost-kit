---
name: threejs-short-scene
description: Build a Three.js vertical (9:16, 1080x1920) animated short scene (reference scene in one HTML file, Mechanical Lab Lite scenes share a module) - mechanism-style demo, camera presets (orbit / push-in / cutaway), 3-point lighting, deterministic time scrubbing for frame capture, and low-end performance caps. Use when the user asks for a 3D short, a vertical Three.js scene, an animated mechanism visual, or frames rendered from a web 3D scene.
---

# Three.js Short Scene (vertical, deterministic)

The bundled reference scene is one HTML file that renders a 9:16
animated 3D scene: no build step and no external assets, but Three.js
itself loads from a CDN import map, so the page needs internet access
(or a local copy of Three.js) and a modern browser. It is not fully
offline or dependency-free. The three Mechanical Lab Lite scenes are
not single files: each is an HTML file plus the shared
`mechanical-lab.js` module, served over HTTP. The scene is a pure
function of time, so any frame can be reproduced exactly with `seek(t)` -
that is what makes frame-by-frame capture, contact sheets, and honest QA
stills possible instead of "screenshot it and hope".

A complete runnable reference ships with this skill:
[examples/scene.html](examples/scene.html) (two meshing gears driving a
slider-crank piston). Copy it as the starting point and replace the rig, not
the scaffolding. A full worked run is in
[examples/example.md](examples/example.md).

## Mechanical Lab Lite

Three polished mechanism scenes ship alongside the reference scene, built
on a shared module, [examples/mechanical-lab.js](examples/mechanical-lab.js),
so the scaffolding exists once: 9:16 letterboxed stage, HUD and caption
table, preset buttons and keys, URL params (`?t=`, `?cam=`, `?playing=`,
`?quality=`, `?ao=`, `?safe=`), `window.seek(t)`, ACES tone mapping,
image-based lighting from a procedural RoomEnvironment (PMREM, no HDR
file), a 3-point light rig, SSAO ambient occlusion (SSAOPass through
EffectComposer + OutputPass; `?ao=off` or `?quality=low` skips the
composer and baked contact-shadow discs keep parts grounded), a PBR
material palette with procedural roughness/bump variation, and part
builders for gears with real tooth counts, stepped shafts, ball
bearings, hex bolts, springs, labels, and leader lines. Each scene is
one HTML file importing that module, with its own guide (install,
camera, lighting, timeline, render instructions, dependencies) and a
headless-captured preview:

| Scene | Teaches | Files |
|---|---|---|
| Gear assembly | 18T/24T/12T tooth-count ratios, idler direction flip, exact mesh phase solve, bearing cage speed, tach dial | [gear-assembly.html](examples/gear-assembly.html), [guide](examples/gear-assembly.md), [preview](examples/gear-assembly-preview.png) |
| Exploded diagram | Ten parts separating on the shaft axis in teardown order, bolts unscrewing by thread pitch, numbered labels with leader lines, blueprint grid | [exploded-diagram.html](examples/exploded-diagram.html), [guide](examples/exploded-diagram.md), [preview](examples/exploded-diagram-preview.png) |
| Cross-section | Animated clipping-plane section with hatch cut faces, slider-crank constraint solve, 2:1 cam timing, per-stroke flow particles | [cross-section.html](examples/cross-section.html), [guide](examples/cross-section.md), [preview](examples/cross-section-preview.png) |

Clean-room statement: Mechanical Lab Lite was written from scratch as
public teaching material. It shares only a quality bar with any private
production work - procedural geometry, physically based materials,
honest mechanism math, deterministic time - and contains no private
engine source, templates, automation, or assets. Everything is
procedural; the only network dependency is the pinned Three.js 0.186.1
CDN import map (including the `three/addons/` path), with a documented
local-copy option in each guide. Because the scenes import
mechanical-lab.js as an ES module, serve the folder over HTTP rather
than opening the files directly. Their previews were captured headless
at deterministic seek times with a local Three.js 0.186.1 build
substituted for the CDN import, because the capture browser could not
reach the CDN; the scene code was otherwise identical. GTAOPass was
evaluated for ambient occlusion and rejected after it washed the frame
out under headless SwiftShader capture; SSAOPass is the shipped pass.

![Example scene captured headless at orbit, push-in, and cutaway presets](examples/preview.png)

<sub>Headless Chromium capture of the bundled scene at deterministic
seek times (orbit t=1.5s, push-in t=7.5s, cutaway t=4.5s). Three.js
was served locally for the capture; the shipped file loads it from a
CDN. Not browser-tested in CI.</sub>

## When to use / when not to

- Use when: a short vertical 3D visual, a mechanism/process demo, a product
  turntable, an animated diagram, or stills/frames captured from a 3D scene.
- Don't use when: the job is editing existing footage (use a video-editing
  workflow), a full game/interactive app (use a real project scaffold), or a
  photoreal render (use a path tracer / DCC tool - this skill trades realism
  for speed and determinism; setup is a browser plus CDN access).

## One-command usage

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill threejs-short-scene

# Or just run the bundled example scene:
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/scene.html
```

Then ask the agent for the outcome, e.g. "a 10-second vertical Three.js scene
of a Geneva drive indexing, push-in camera, captions at each step".

## Inputs

- Subject/mechanism, loop length (default 8-15s), and what the viewer should
  understand by the end. If missing, pick sensible defaults and state them.
- Output need: live page, stills at chosen times, or a frame sequence for
  video assembly. This decides whether capture hooks must be exercised.
- Any brand colors / caption text. Never invent logos or load remote assets
  the user did not supply.

## Hard rules

1. **Deterministic time.** Every animated value - object transforms, camera,
   material opacity, caption - is computed from `t` alone inside one
   `update(t)` function. No accumulated increments, no `Date.now()` /
   clock reads inside `update()`, no physics state that depends on frame
   history. If it cannot be reproduced by `seek(t)`, it is a bug.
2. **Fixed 9:16 stage.** The canvas is letterboxed to exactly 9:16 at any
   window size; camera aspect is constant. Composition must not change when
   the window resizes - only scale.
3. **Safe zones.** Keep the key action and captions inside the central area:
   roughly the middle 84% of width, avoiding the top ~12% and bottom ~18%
   where platform UI sits. Ship a `?safe=1` overlay toggle to prove it.
4. **Performance caps by default.** `pixelRatio = min(devicePixelRatio, 2)`
   (1 in a low-quality mode), one shadow-casting light with a ≤1024 shadow
   map, no post-processing chain unless the user asks (Mechanical Lab
   Lite scenes ship SSAO with `?ao=off` / `?quality=low` escape hatches), geometry/materials
   reused instead of cloned per frame, zero allocations in the render loop
   (reuse temp vectors).
5. **No external assets.** Procedural geometry and materials only, unless the
   user supplies files. The only network dependency is the Three.js CDN
   import map, pinned to an exact version.
6. **Loop cleanly or don't loop.** If the scene loops, every motion must be
   periodic over the loop duration (integer turns, sine phases), so the last
   frame flows into the first with no jump.

## Workflow

1. **Spec the beat sheet first.** List what happens at which second and what
   each caption says. Camera preset per beat. This is the contract the code
   is checked against.
2. **Start from the example scaffolding.** Keep: import map, 9:16 stage +
   resize, 3-point lighting preset, `update(t)` / `seek(t)` /
   `window.__duration`, URL params (`?t=`, `?cam=`, `?playing=0`,
   `?quality=low`, `?safe=1`). Replace the rig-building section.
3. **Build the rig procedurally.** Primitives, lathe/extrude shapes, and
   groups. Name pivots so rotation axes are obvious (`gearA`, `piston`).
   For mechanisms, derive motion from the real constraint where practical -
   e.g. gear speed ratio from tooth counts, piston height solved from the
   crank pin - instead of faking each part with independent sine waves.
   Faked motion drifts out of sync; constrained motion cannot.
4. **Light with the 3-point preset.** Warm key (only shadow caster), cool
   hemisphere fill, colored rim from behind. Tune intensities before adding
   more lights; flat-looking scenes are usually a fill/rim problem, not a
   "needs more lights" problem.
5. **Camera presets as functions of t.** Provide at least:
   - `orbit` - azimuth swings or circles, subject stays centered;
   - `push` - radius eases in over the first ~70%, then holds;
   - `cutaway` - fixed 3/4 view while a housing/shell fades or slides away
     to reveal internals (transparent material or a clipping plane).
   Preset switching is instant; a wall-clock blend would break determinism.
6. **Captions from the beat sheet.** Caption text is selected by `t` from a
   table, rendered as an HTML overlay (crisp at any resolution, trivially
   restyled) - not baked into textures.
7. **Verify (QA gates below), then deliver** the file path, how to run it,
   the URL params, and which checks actually ran.

## Frame capture

Because `seek(t)` is exact, a headless browser can render a video-ready
sequence: load `scene.html?playing=0&cam=push`, then for each frame call
`window.seek(frame / fps)` and screenshot the stage element at 1080×1920
(set the viewport to 1080×1920, or 540×960 and upscale knowingly). Assemble
with ffmpeg (`-framerate 30 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p`).
`preserveDrawingBuffer: true` is set in the example so canvas readback also
works; drop it if you never read pixels back and want the small perf win.

## Performance notes (low-end devices)

- Pixel ratio is the dominant cost at 1080×1920 - cap it (rule 4) before
  optimizing anything else.
- Shadow maps: one light, 1024², tight frustum around the rig. A loose
  frustum wastes texels and looks worse *and* slower.
- Prefer `MeshStandardMaterial` with modest segment counts (24-32 for hero
  cylinders, fewer for background parts). Merge static geometry if draw
  calls pass ~100.
- `?quality=low` (pixelRatio 1, shadows off) is the escape hatch for weak
  GPUs and fast capture; make sure the scene still reads well in it.
- Avoid per-frame `new` in `update()`; reuse module-level temp objects.

## QA gates

- [ ] Page loads with no console errors; scene visible at 9:16 in a wide
      and a tall window (letterboxed, composition unchanged).
- [ ] `seek(0)`, `seek(duration/2)`, `seek(duration - epsilon)` render the
      expected beats; calling `seek(t)` twice gives identical frames.
- [ ] All three camera presets render and keep the subject in the safe zone
      (`?safe=1` screenshot checked, not assumed).
- [ ] Loop point checked: frame at `t=duration` matches `t=0` (no jump).
- [ ] `?quality=low` still renders correctly; frame rate acceptable on the
      weakest target device you can test, or the limitation is stated.
- [ ] JS syntax checked (e.g. extract the module script and run
      `node --check` on it) if a browser was not available.

Never claim a gate passed that you did not run; if no browser was available,
say the check was syntax/review-only and name what still needs a visual pass.

## Agent compatibility

Plain Markdown + one HTML file. Install discovery was verified via the
Agent Skills standard route (`npx skills add`); the workflow was not
separately end-to-end tested inside each agent below, and the example
scene was syntax-checked with Node and reviewed, not browser-rendered in
CI:

- **Claude Code / Codex / Gemini CLI / OpenCode:** install with
  `npx skills add s5xv6/almost-kit --skill threejs-short-scene`, or copy this
  folder into the agent's skills directory; the agent follows this file.
- **Cursor / Copilot:** install via the same standard route if your
  version supports it, otherwise reference this `SKILL.md` from your
  rules/instructions file, or paste the workflow section into the chat;
  the example scene is the template to adapt. This fallback route is
  untested.
- No agent-specific APIs are used. Requirements: a modern browser with
  WebGL, internet access for the pinned Three.js CDN import (or vendor
  Three.js locally), Python 3 only for the optional local preview server,
  and ffmpeg only if assembling captured frames into video. Node is
  optional, for `node --check` syntax checking.

## Example

See [examples/example.md](examples/example.md) for a full worked run and
the index of all example scenes, [examples/scene.html](examples/scene.html)
for the original runnable scene, and the gear assembly, exploded diagram,
and cross-section guides linked in the table near the top of this file.
