// Mechanical Lab Lite - shared module for the threejs-short-scene examples.
//
// Clean-room note: this module and the three scenes that import it
// (gear-assembly.html, exploded-diagram.html, cross-section.html) were
// written from scratch as public teaching examples. They share only a
// quality bar with any private production work - procedural geometry,
// physically based materials, honest mechanism math, deterministic time -
// and contain no private engine source, templates, automation, or assets.
//
// What lives here so the scenes do not triplicate it:
//   - stage scaffolding: 9:16 letterbox, HUD, caption table, preset
//     buttons, keyboard shortcuts, URL params, window.seek(t)
//   - renderer setup: ACES tone mapping, soft shadows, local clipping,
//     image-based lighting from a procedural RoomEnvironment (PMREM)
//   - ambient occlusion: SSAOPass postprocessing from the pinned
//     Three.js addons, plus baked-style contact
//     shadow discs that stay on when postprocessing is off
//   - a PBR material palette with procedural roughness / bump variation
//   - procedural part builders: gears with real tooth counts, stepped
//     shafts, ball bearings, hex bolts, springs, labels, leader lines
//   - easing helpers and the gear mesh phase formula
//
// Dependencies: Three.js pinned in each scene's import map (0.186.1),
// including the three/addons/ path for RoomEnvironment and the
// postprocessing passes. No other network fetches, no external assets:
// every texture below is drawn on a canvas at runtime from a seeded
// generator, so frames are reproducible.
//
// URL parameters understood by every scene:
//   ?t=2.5          start paused at t=2.5s (deterministic frame capture)
//   ?cam=orbit      camera preset: orbit | push | detail (keys 1/2/3;
//                   cam=cutaway is accepted as an alias for detail)
//   ?playing=0      start paused (playing=1 to force play)
//   ?quality=low    pixelRatio 1, shadows and AO off (low-end / fast capture)
//   ?ao=off         disable SSAO postprocessing, keep contact shadows
//   ?safe=1         show the 9:16 safe-zone overlay

import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { SSAOPass } from 'three/addons/postprocessing/SSAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ------------------------------------------------------------ math helpers */

export const clamp01 = (x) => Math.min(1, Math.max(0, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export function smoothstep(x) { x = clamp01(x); return x * x * (3 - 2 * x); }
// Quintic ease: zero velocity AND zero acceleration at both ends. This is
// the workhorse for camera moves and exploded-view travel - parts settle
// instead of stopping abruptly.
export function smootherstep(x) {
  x = clamp01(x);
  return x * x * x * (x * (x * 6 - 15) + 10);
}
export const easeInOutCubic = (x) => {
  x = clamp01(x);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
// 0 before a, eases to 1 at b, holds, eases back to 0 between c and d.
export function pulse(t, a, b, c, d) {
  return smootherstep((t - a) / (b - a)) * (1 - smootherstep((t - c) / (d - c)));
}
// Staggered 0..1 progress for item i of n inside a window: each item starts
// a little later than the previous one, all finish together-ish. Used for
// exploded views so parts peel off in order instead of moving as a slab.
export function stagger(t, start, end, i, n, spread = 0.45) {
  const span = end - start;
  const localStart = start + span * spread * (n <= 1 ? 0 : i / (n - 1));
  return smootherstep((t - localStart) / (span * (1 - spread)));
}

/* ------------------------------------------------- procedural textures */
// Deterministic PRNG (mulberry32) so canvas textures are identical on
// every load - a Math.random() texture would break frame reproducibility
// in spirit even if seek(t) stayed exact.
function seededRandom(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Fine grain noise, used as roughnessMap + bumpMap on cast / machined metal.
// Values hover around mid grey so the material's own roughness still rules.
export function noiseTexture(seed = 7, size = 256, contrast = 0.35) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(size, size);
  const rand = seededRandom(seed);
  for (let i = 0; i < img.data.length; i += 4) {
    const v = 128 + (rand() - 0.5) * 255 * contrast;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
    img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

// Horizontal brushing lines for turned / milled steel.
export function brushedTexture(seed = 11, size = 256) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d');
  const rand = seededRandom(seed);
  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, size, size);
  for (let y = 0; y < size; y++) {
    const v = 108 + Math.floor(rand() * 40);
    ctx.fillStyle = `rgb(${v},${v},${v})`;
    ctx.fillRect(0, y, size, 1);
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

// Radial gradient disc: the baked contact-shadow fallback. A soft dark
// ellipse under a part grounds it even with shadows / AO switched off.
export function contactShadow(radiusX, radiusY, opacity = 0.42) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const grad = ctx.createRadialGradient(64, 64, 4, 64, 64, 62);
  grad.addColorStop(0, 'rgba(0,0,0,0.85)');
  grad.addColorStop(0.6, 'rgba(0,0,0,0.45)');
  grad.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(canvas);
  const mesh = new THREE.Mesh(
    new THREE.PlaneGeometry(radiusX * 2, radiusY * 2),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity, depthWrite: false }),
  );
  mesh.renderOrder = 1;
  return mesh;
}

/* -------------------------------------------------------- PBR palette */
// MeshStandardMaterial / MeshPhysicalMaterial throughout. Metals get high
// metalness and rely on the RoomEnvironment reflections; painted parts get
// a clearcoat layer; cast iron gets noise bump so it reads as cast, not
// plastic. envMapIntensity is set per material because one global value
// makes brass glow and rubber shine at the same time.
export function makeMaterials() {
  const grain = noiseTexture(7, 256, 0.4);
  const fineGrain = noiseTexture(23, 256, 0.18);
  const brushed = brushedTexture(11, 256);
  const std = (opts) => new THREE.MeshStandardMaterial(opts);
  const phys = (opts) => new THREE.MeshPhysicalMaterial(opts);
  return {
    brass: phys({ color: 0xd9a84e, metalness: 1.0, roughness: 0.32,
      roughnessMap: fineGrain, envMapIntensity: 1.15 }),
    copper: phys({ color: 0xb87347, metalness: 1.0, roughness: 0.36,
      roughnessMap: fineGrain, envMapIntensity: 1.1 }),
    steel: phys({ color: 0xc3ced6, metalness: 1.0, roughness: 0.28,
      roughnessMap: brushed, bumpMap: brushed, bumpScale: 0.15,
      envMapIntensity: 1.1 }),
    polishedSteel: phys({ color: 0xd7dee5, metalness: 1.0, roughness: 0.12,
      envMapIntensity: 1.25 }),
    darkSteel: std({ color: 0x4a545e, metalness: 0.9, roughness: 0.45,
      roughnessMap: grain, envMapIntensity: 0.8 }),
    castIron: std({ color: 0x333a41, metalness: 0.55, roughness: 0.82,
      roughnessMap: grain, bumpMap: grain, bumpScale: 0.6, envMapIntensity: 0.45 }),
    castPaint: phys({ color: 0x2e6f6a, metalness: 0.15, roughness: 0.5,
      clearcoat: 0.55, clearcoatRoughness: 0.35,
      bumpMap: grain, bumpScale: 0.25, envMapIntensity: 0.7 }),
    redPaint: phys({ color: 0xb8432f, metalness: 0.1, roughness: 0.42,
      clearcoat: 0.7, clearcoatRoughness: 0.25, envMapIntensity: 0.8 }),
    creamPaint: phys({ color: 0xe6ddc8, metalness: 0.05, roughness: 0.5,
      clearcoat: 0.4, clearcoatRoughness: 0.4, envMapIntensity: 0.6 }),
    aluminium: phys({ color: 0xb9c0c7, metalness: 1.0, roughness: 0.42,
      roughnessMap: fineGrain, envMapIntensity: 0.95 }),
    rubber: std({ color: 0x1d1f22, metalness: 0.0, roughness: 0.95,
      bumpMap: grain, bumpScale: 0.3, envMapIntensity: 0.25 }),
    plate: std({ color: 0x27313b, metalness: 0.35, roughness: 0.88,
      roughnessMap: grain, bumpMap: grain, bumpScale: 0.35, envMapIntensity: 0.4 }),
    gasket: std({ color: 0x8a6f4d, metalness: 0.0, roughness: 0.92,
      bumpMap: grain, bumpScale: 0.4, envMapIntensity: 0.3 }),
    // Glass env intensity stays low on purpose: through the HDR
    // composer target, a bright room reflection at 10% opacity still
    // washes the whole frame pale. FrontSide avoids double-layer alpha.
    glass: phys({ color: 0xa8d4e6, metalness: 0, roughness: 0.08,
      transparent: true, opacity: 0.14, envMapIntensity: 0.35,
      depthWrite: false }),
    markerYellow: std({ color: 0xffd25a, metalness: 0.1, roughness: 0.5,
      emissive: 0x664d00, emissiveIntensity: 0.35 }),
    markerRed: std({ color: 0xe5484d, metalness: 0.1, roughness: 0.5,
      emissive: 0x5c0d10, emissiveIntensity: 0.4 }),
  };
}

/* ------------------------------------------------------- part builders */
// All builders return a Group or Mesh with castShadow / receiveShadow set.
// Axis convention: rotating parts face the viewer, axle along +Z, unless
// the name says otherwise (post = axle along Y).

export function box(w, h, d, material, x = 0, y = 0, z = 0) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
  mesh.position.set(x, y, z);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Cylinder with its axle along Z (facing the viewer).
export function disc(radius, depth, material, x = 0, y = 0, z = 0, segments = 40) {
  const mesh = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, depth, segments), material);
  mesh.rotation.x = Math.PI / 2;
  mesh.position.set(x, y, z);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Cylinder with its axle along Y (upright post / piston / valve stem).
export function post(radius, height, material, x = 0, y = 0, z = 0, segments = 32) {
  const mesh = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, height, segments), material);
  mesh.position.set(x, y, z);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Flat ring (annulus) facing the viewer, extruded with a small bevel so
// edges catch the key light instead of reading as razor sharp.
export function ring(outerR, innerR, depth, material, segments = 48) {
  const shape = new THREE.Shape();
  shape.absarc(0, 0, outerR, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, innerR, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012,
    bevelSegments: 1, curveSegments: segments,
  });
  geo.translate(0, 0, -depth / 2);
  const mesh = new THREE.Mesh(geo, material);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Rounded rectangle plate (housing back plates, covers), extruded along Z.
export function roundedPlate(w, h, depth, radius, material) {
  const x = -w / 2, y = -h / 2;
  const shape = new THREE.Shape();
  shape.moveTo(x + radius, y);
  shape.lineTo(x + w - radius, y);
  shape.quadraticCurveTo(x + w, y, x + w, y + radius);
  shape.lineTo(x + w, y + h - radius);
  shape.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
  shape.lineTo(x + radius, y + h);
  shape.quadraticCurveTo(x, y + h, x, y + h - radius);
  shape.lineTo(x, y + radius);
  shape.quadraticCurveTo(x, y, x + radius, y);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03,
    bevelSegments: 2, curveSegments: 10,
  });
  geo.translate(0, 0, -depth / 2);
  const mesh = new THREE.Mesh(geo, material);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Hex bolt facing the viewer: washer, hex head, chamfered top, threaded
// shaft stub behind. Rotate the group around Z to "unscrew" it.
export function hexBolt(MAT, radius = 0.1, shaftLength = 0.34) {
  const group = new THREE.Group();
  const washer = disc(radius * 1.45, radius * 0.32, MAT.darkSteel, 0, 0, -radius * 0.16, 28);
  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, radius * 0.85, 6), MAT.steel);
  head.rotation.x = Math.PI / 2;
  head.position.z = radius * 0.42;
  head.castShadow = head.receiveShadow = true;
  const chamfer = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.72, radius * 0.92, radius * 0.22, 24), MAT.steel);
  chamfer.rotation.x = Math.PI / 2;
  chamfer.position.z = radius * 0.95;
  chamfer.castShadow = true;
  const shaft = disc(radius * 0.55, shaftLength, MAT.darkSteel,
    0, 0, -shaftLength / 2 - radius * 0.2, 18);
  group.add(washer, head, chamfer, shaft);
  return group;
}

// Stepped shaft along Z from a profile of [radius, length] segments,
// built as a lathe so shoulders and chamfers are one clean surface.
// Segments run from z = -total/2 to +total/2.
export function steppedShaft(segments, material) {
  const total = segments.reduce((sum, [, len]) => sum + len, 0);
  const points = [];
  let y = -total / 2;
  points.push(new THREE.Vector2(0.001, y));
  for (const [radius, len] of segments) {
    points.push(new THREE.Vector2(radius, y));
    y += len;
    points.push(new THREE.Vector2(radius, y));
  }
  points.push(new THREE.Vector2(0.001, y));
  const geo = new THREE.LatheGeometry(points, 36);
  const mesh = new THREE.Mesh(geo, material);
  mesh.rotation.x = Math.PI / 2; // lathe Y axis becomes Z
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Ball bearing facing the viewer: outer race, inner race, and a cage group
// of polished balls. Spin cageGroup at roughly half the shaft speed (the
// exact cage speed for a fixed outer race is omega/2 * (1 - ballD/pitchD);
// half is the standard teaching approximation and reads correctly).
export function ballBearing(MAT, outerR = 0.42, width = 0.22, balls = 9) {
  const group = new THREE.Group();
  const innerR = outerR * 0.52;
  const pitchR = (outerR + innerR) / 2;
  const ballR = (outerR - innerR) * 0.30;
  group.add(ring(outerR, pitchR + ballR * 0.72, width, MAT.darkSteel));
  group.add(ring(pitchR - ballR * 0.72, innerR, width, MAT.steel));
  const cage = new THREE.Group();
  const ballGeo = new THREE.SphereGeometry(ballR, 20, 14);
  for (let i = 0; i < balls; i++) {
    const a = (i / balls) * Math.PI * 2;
    const ball = new THREE.Mesh(ballGeo, MAT.polishedSteel);
    ball.position.set(Math.cos(a) * pitchR, Math.sin(a) * pitchR, 0);
    ball.castShadow = true;
    cage.add(ball);
  }
  group.add(cage);
  group.userData.cage = cage;
  return group;
}

/* ---------------------------------------------------------------- gears */
// Gear outline with a trapezoidal tooth profile and slightly curved flanks
// (three points per flank approximating an involute). Module m = 2r/N is
// the standard sizing: addendum = m, dedendum = 1.25m, so meshing gears
// share the module and centre distance = sum of pitch radii.
// Tooth centres sit at angles k * 2pi/N - the mesh phase formula below
// depends on that convention, keep it if you edit the profile.
export function gearGeometry(pitchRadius, teeth, thickness, opts = {}) {
  const module_ = (2 * pitchRadius) / teeth;
  const tipR = pitchRadius + module_ * 0.92;      // slight tip shortening
  const rootR = pitchRadius - module_ * 1.15;
  const step = (Math.PI * 2) / teeth;
  // Half tooth thickness at the pitch circle is a quarter pitch minus a
  // backlash allowance, so meshing teeth never visually interpenetrate.
  const halfTooth = step * 0.235;
  const halfTip = halfTooth * 0.55;
  const halfRoot = halfTooth * 1.25;
  const shape = new THREE.Shape();
  const pt = (r, a) => [Math.cos(a) * r, Math.sin(a) * r];
  for (let i = 0; i < teeth; i++) {
    const c = i * step; // tooth centre angle
    const outline = [
      [rootR, c - step / 2],                    // root arc start (gap centre)
      [rootR, c - halfRoot],
      [pitchRadius, c - halfTooth],             // flank, mid point
      [tipR, c - halfTip],
      [tipR, c + halfTip],                      // tip land
      [pitchRadius, c + halfTooth],
      [rootR, c + halfRoot],
      [rootR, c + step / 2],
    ];
    outline.forEach(([r, a], j) => {
      const [x, y] = pt(r, a);
      if (i === 0 && j === 0) shape.moveTo(x, y); else shape.lineTo(x, y);
    });
  }
  shape.closePath();
  // Centre bore for the shaft.
  const bore = new THREE.Path();
  bore.absarc(0, 0, opts.bore ?? pitchRadius * 0.18, 0, Math.PI * 2, true);
  shape.holes.push(bore);
  // Real lightening holes (through-holes in the extrusion, not dark discs).
  const holes = opts.lighteningHoles ?? (pitchRadius > 0.75 ? 5 : 0);
  if (holes > 0) {
    const holeOrbit = pitchRadius * 0.55;
    const holeR = pitchRadius * 0.16;
    for (let i = 0; i < holes; i++) {
      const a = (i / holes) * Math.PI * 2 + Math.PI / holes;
      const hole = new THREE.Path();
      hole.absarc(Math.cos(a) * holeOrbit, Math.sin(a) * holeOrbit,
        holeR, 0, Math.PI * 2, true);
      shape.holes.push(hole);
    }
  }
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness, bevelEnabled: true, bevelThickness: 0.015,
    bevelSize: 0.012, bevelSegments: 1, curveSegments: 6,
  });
  geo.translate(0, 0, -thickness / 2);
  return geo;
}

// A gear with hub, set screw, and painted timing markers. Markers come in
// opposed pairs when markerCount is even, which also keeps loop points
// clean for gears that make a half-integer number of turns per loop.
export function makeGear(MAT, pitchRadius, teeth, thickness, material, opts = {}) {
  const group = new THREE.Group();
  const wheel = new THREE.Mesh(gearGeometry(pitchRadius, teeth, thickness, opts), material);
  wheel.castShadow = wheel.receiveShadow = true;
  group.add(wheel);
  const hubR = Math.max(pitchRadius * 0.30, (opts.bore ?? pitchRadius * 0.18) + 0.09);
  group.add(disc(hubR, thickness * 1.55, MAT.darkSteel, 0, 0, 0, 32));
  // Set screw on the hub face.
  const screw = disc(0.045, 0.06, MAT.polishedSteel, hubR * 0.62, 0, thickness * 0.8, 6);
  group.add(screw);
  const markers = opts.markers ?? 1;
  const markerMat = opts.markerMaterial ?? MAT.markerYellow;
  for (let i = 0; i < markers; i++) {
    const a = (i / markers) * Math.PI * 2;
    const dot = new THREE.Mesh(
      new THREE.SphereGeometry(Math.max(0.05, pitchRadius * 0.075), 16, 12), markerMat);
    dot.position.set(Math.cos(a) * pitchRadius * 0.8,
      Math.sin(a) * pitchRadius * 0.8, thickness * 0.55);
    dot.castShadow = true;
    group.add(dot);
  }
  return group;
}

// Phase offset so gear B meshes with gear A: a tooth centre of A meets a
// gap centre of B at the contact point, for every angle, not just t=0.
//   thetaB = -(Na/Nb) * thetaA + meshPhase(Na, Nb, phiAB)
// where phiAB is the direction from A's centre to B's centre.
// Derivation: Na*(phiAB - thetaA) + Nb*(phiBA - thetaB) = pi (mod 2pi)
// is invariant under the meshing ratio and states tooth-vs-gap.
export function meshPhase(teethA, teethB, phiAB) {
  const phiBA = phiAB + Math.PI;
  return phiBA - Math.PI / teethB + (teethA / teethB) * phiAB;
}

// Helical spring along Y (valve springs, return springs) as a tube swept
// along a helix curve. Compress it by scaling Y - wire diameter distorts
// slightly, invisible at short-scene scale.
export function spring(radius, height, coils, wireR, material) {
  const points = [];
  const turns = Math.max(24, coils * 16);
  for (let i = 0; i <= turns; i++) {
    const k = i / turns;
    const a = k * coils * Math.PI * 2;
    points.push(new THREE.Vector3(
      Math.cos(a) * radius, (k - 0.5) * height, Math.sin(a) * radius));
  }
  const curve = new THREE.CatmullRomCurve3(points);
  const mesh = new THREE.Mesh(
    new THREE.TubeGeometry(curve, turns, wireR, 8, false), material);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// Text label sprite drawn on a canvas at runtime: procedural, no font
// files. Sprites always face the camera, which is what diagram labels want.
export function labelSprite(text, accent = '#ffd25a', scale = 1) {
  const canvas = document.createElement('canvas');
  canvas.width = 512; canvas.height = 112;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = 'rgba(10,16,22,0.85)';
  ctx.strokeStyle = accent; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.roundRect(4, 4, 504, 104, 20); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#e8eef4';
  ctx.font = '600 44px system-ui, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 58);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  const sprite = new THREE.Sprite(
    new THREE.SpriteMaterial({ map: texture, transparent: true, depthWrite: false, depthTest: false }));
  sprite.scale.set(1.65 * scale, 0.36 * scale, 1);
  sprite.renderOrder = 5;
  return sprite;
}

// Two-point leader line whose endpoints are rewritten each frame from t.
export function leaderLine(color = 0xffd25a) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
  const line = new THREE.Line(geo,
    new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0, depthTest: false }));
  line.frustumCulled = false;
  line.renderOrder = 4;
  return line;
}
export function setLine(line, a, b) {
  const pos = line.geometry.attributes.position;
  pos.setXYZ(0, a.x, a.y, a.z);
  pos.setXYZ(1, b.x, b.y, b.z);
  pos.needsUpdate = true;
}

// Dashed centreline along Z (diagram axis). Returns a Line with dash
// material; remember computeLineDistances is already applied here.
export function centreline(length, color = 0x7fb4d8) {
  const geo = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, 0, -length / 2),
    new THREE.Vector3(0, 0, length / 2),
  ]);
  const line = new THREE.Line(geo, new THREE.LineDashedMaterial({
    color, dashSize: 0.22, gapSize: 0.13, transparent: true, opacity: 0.75,
  }));
  line.computeLineDistances();
  return line;
}

/* ------------------------------------------------------------- the stage */
// createLab builds renderer / scene / camera / lights / HUD and owns the
// deterministic clock. The scene file supplies duration, presets, captions
// and one update(t, phase, preset) callback that positions everything -
// mechanism AND camera - as a pure function of t. Nothing in update may
// read a wall clock or accumulate state; seek(t) must reproduce a frame
// exactly, which is what makes headless capture honest.
export function createLab(opts) {
  const {
    duration,
    presets,                 // [['orbit', '1 Orbit'], ...]
    captions,                // [[startSeconds, 'text'], ...] sorted
    background = 0x141a20,
    fov = 42,
    meta = null,             // optional (t, preset) => extra HUD string
    aoRadius = 0.32,
  } = opts;

  const params = new URLSearchParams(location.search);
  const lowQuality = params.get('quality') === 'low';
  const aoEnabled = !lowQuality && params.get('ao') !== 'off';
  let playing = params.get('playing') !== '0' && !params.has('t');
  let time = Number.parseFloat(params.get('t') ?? '0') || 0;
  let camPreset = presets[0][0];
  const requested = params.get('cam');
  if (requested) {
    const normalized = requested === 'cutaway' ? 'detail' : requested;
    if (presets.some(([name]) => name === normalized)) camPreset = normalized;
  }

  // DOM: stage, safe-zone overlay, buttons, HUD. Injected here so each
  // scene file stays focused on the mechanism.
  const style = document.createElement('style');
  style.textContent = `
    html, body { margin: 0; height: 100%; background: #0d1116; overflow: hidden;
      font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
    #stage { position: absolute; left: 50%; top: 50%;
      transform: translate(-50%, -50%); background: #141a20;
      box-shadow: 0 0 0 1px #2a333d; }
    #stage canvas { display: block; width: 100%; height: 100%; }
    #hud { position: absolute; left: 0; right: 0; bottom: 0;
      padding: 26px 14px 12px; color: #e8eef4; font-size: 13px;
      line-height: 1.45; pointer-events: none;
      background: linear-gradient(transparent, rgba(0,0,0,.62)); }
    #caption { font-size: 19px; font-weight: 650; margin-bottom: 4px;
      text-shadow: 0 1px 6px rgba(0,0,0,.8); }
    #meta { opacity: .85; font-variant-numeric: tabular-nums; }
    #buttons { position: absolute; top: 10px; left: 10px; display: flex;
      gap: 6px; z-index: 3; }
    #buttons button { cursor: pointer; border: 1px solid #3a4654;
      background: rgba(16,20,24,.78); color: #e8eef4; border-radius: 8px;
      padding: 6px 10px; font-size: 13px; white-space: nowrap; }
    #buttons button[aria-pressed="true"] { background: #2f6f8f;
      border-color: #2f6f8f; }
    #safe { position: absolute; inset: 12% 8% 18% 8%; z-index: 2;
      border: 2px dashed rgba(255,210,90,.8); display: none;
      pointer-events: none; }`;
  document.head.appendChild(style);

  const stage = document.createElement('div');
  stage.id = 'stage';
  stage.innerHTML = '<div id="safe"></div><div id="buttons"></div>' +
    '<div id="hud"><div id="caption"></div><div id="meta"></div></div>';
  document.body.appendChild(stage);
  const captionEl = stage.querySelector('#caption');
  const metaEl = stage.querySelector('#meta');
  const buttonsEl = stage.querySelector('#buttons');
  if (params.get('safe') === '1') {
    stage.querySelector('#safe').style.display = 'block';
  }

  const renderer = new THREE.WebGLRenderer({
    antialias: true, preserveDrawingBuffer: true,
  });
  // Cap pixel ratio: full devicePixelRatio at 1080x1920 is the single
  // biggest perf cost on low-end GPUs. 2 is plenty; 1 for quality=low.
  renderer.setPixelRatio(lowQuality ? 1 : Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = !lowQuality;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.localClippingEnabled = true; // cross-section scene needs it
  stage.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(background);
  scene.fog = new THREE.Fog(background, 20, 38);

  // Image-based lighting: a procedural room (bright boxes as softboxes)
  // rendered through PMREM. This is what makes the PBR metals read as
  // metal - directional lights alone give flat specular dots. No HDR file.
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.5;

  const camera = new THREE.PerspectiveCamera(fov, 9 / 16, 0.1, 100);
  camera.position.set(0, 0, 12);

  /* 3-point lighting preset. Key: warm, the only shadow caster. Fill:
     cool hemisphere, lifts shadows. Rim: blue from behind, separates the
     mechanism from the backdrop. The environment map sits under all
     three at low intensity for reflections, not as a fourth light. */
  const key = new THREE.DirectionalLight(0xffe2bc, 3.4);
  key.position.set(4.5, 6.5, 7);
  key.castShadow = !lowQuality;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -5.5; key.shadow.camera.right = 5.5;
  key.shadow.camera.top = 6.5; key.shadow.camera.bottom = -5.5;
  key.shadow.camera.near = 1; key.shadow.camera.far = 25;
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.02;
  key.shadow.radius = 4; // PCFSoft blur radius: soft contact edges
  scene.add(key);

  const fill = new THREE.HemisphereLight(0xbcd6ff, 0x3a2f22, 0.85);
  scene.add(fill);

  const rim = new THREE.DirectionalLight(0x6fc3ff, 2.1);
  rim.position.set(-5.5, 3.5, -6);
  scene.add(rim);

  /* Ambient occlusion. SSAOPass from the pinned addons, deterministic
     for a given frame. (GTAOPass was tried first and washed the frame
     out under headless SwiftShader capture, so SSAO is the shipped
     pass.) It darkens creases - gear roots,
     bearing races, housing corners - where the shadow map cannot reach.
     ?ao=off or ?quality=low skips the composer entirely and the scenes
     fall back on contact-shadow discs + hemisphere fill. */
  let composer = null;
  if (aoEnabled) {
    composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));
    const ssao = new SSAOPass(scene, camera, 540, 960);
    ssao.output = SSAOPass.OUTPUT.Default;
    // SSAOPass seeds its sample kernel and rotation noise with
    // Math.random, which would make seek(t) frames differ between page
    // loads. Replace both with seeded versions (same distributions) so
    // captures are byte-reproducible.
    {
      const rand = seededRandom(1337);
      ssao.kernel = ssao.kernel.map((sample, i, kernel) => {
        const v = new THREE.Vector3(rand() * 2 - 1, rand() * 2 - 1, rand());
        v.normalize();
        const scale = i / kernel.length;
        v.multiplyScalar(lerp(0.1, 1, scale * scale));
        return v;
      });
      ssao.ssaoMaterial.uniforms.kernel.value = ssao.kernel;
      const noiseData = new Float32Array(16);
      for (let i = 0; i < 16; i++) noiseData[i] = rand() * 2 - 1;
      const noiseTex = new THREE.DataTexture(
        noiseData, 4, 4, THREE.RedFormat, THREE.FloatType);
      noiseTex.wrapS = noiseTex.wrapT = THREE.RepeatWrapping;
      noiseTex.needsUpdate = true;
      ssao.noiseTexture = noiseTex;
      ssao.ssaoMaterial.uniforms.tNoise.value = noiseTex;
    }
    ssao.kernelRadius = aoRadius * 26; // SSAO kernel is in world-ish units
    ssao.minDistance = 0.004;
    ssao.maxDistance = 0.09;
    composer.addPass(ssao);
    composer.addPass(new OutputPass());
  }

  const MAT = makeMaterials();
  let updateFn = () => {};

  function render() {
    const wrapped = ((time % duration) + duration) % duration;
    const phase = wrapped / duration;
    updateFn(wrapped, phase, camPreset);
    const caption = [...captions].reverse().find(([start]) => wrapped >= start);
    captionEl.textContent = caption ? caption[1] : '';
    const extra = meta ? ` - ${meta(wrapped, camPreset)}` : '';
    metaEl.textContent =
      `t=${wrapped.toFixed(2)}s / ${duration}s - cam=${camPreset}${extra}` +
      `${playing ? '' : ' - paused (seek)'} - keys 1/2/3, space = play/pause`;
    if (composer) composer.render();
    else renderer.render(scene, camera);
  }

  // 9:16 stage letterboxed inside any window: composition never changes
  // with window size, only scale.
  function resize() {
    const w = window.innerWidth, h = window.innerHeight;
    const stageW = Math.min(w, (h * 9) / 16);
    const stageH = (stageW * 16) / 9;
    stage.style.width = `${stageW}px`;
    stage.style.height = `${stageH}px`;
    renderer.setSize(stageW, stageH, false);
    if (composer) composer.setSize(stageW, stageH);
    render();
  }
  window.addEventListener('resize', resize);

  const presetButtons = presets.map(([name, label]) => {
    const button = document.createElement('button');
    button.textContent = label;
    button.dataset.cam = name;
    button.addEventListener('click', () => setCameraPreset(name));
    buttonsEl.appendChild(button);
    return button;
  });
  function setCameraPreset(name) {
    const normalized = name === 'cutaway' ? 'detail' : name;
    if (!presets.some(([n]) => n === normalized)) return;
    camPreset = normalized;
    for (const b of presetButtons) {
      b.setAttribute('aria-pressed', String(b.dataset.cam === camPreset));
    }
    render();
  }
  for (const b of presetButtons) {
    b.setAttribute('aria-pressed', String(b.dataset.cam === camPreset));
  }

  window.addEventListener('keydown', (e) => {
    const index = ['1', '2', '3'].indexOf(e.key);
    if (index >= 0 && presets[index]) setCameraPreset(presets[index][0]);
    if (e.key === ' ') { playing = !playing; e.preventDefault(); render(); }
  });

  // Public capture API: pause and render one exact frame. A capture script
  // can step t from 0 to __duration at 1/30 and screenshot each seek().
  window.__duration = duration;
  window.seek = (t) => { time = t; playing = false; render(); };
  window.setCameraPreset = setCameraPreset;

  let lastStamp = null;
  function tick(stamp) {
    requestAnimationFrame(tick);
    if (lastStamp === null) { lastStamp = stamp; return; }
    const dt = Math.min((stamp - lastStamp) / 1000, 0.1);
    lastStamp = stamp;
    if (playing) { time = (time + dt) % duration; render(); }
  }

  return {
    THREE, scene, camera, renderer, MAT, params, lowQuality, aoEnabled,
    lights: { key, fill, rim },
    get preset() { return camPreset; },
    // Register the scene update callback and start. Call once, after the
    // rig is built. resize() performs the first render.
    start(fn) {
      updateFn = fn;
      resize();
      requestAnimationFrame(tick);
    },
  };
}

// Cinematic camera helper: position on a sphere around a look target with
// azimuth / elevation / radius, all eased by the caller from t. Keeps
// preset code to three numbers per beat instead of raw XYZ triples.
export function orbitPosition(azimuth, elevation, radius, target) {
  return new THREE.Vector3(
    target.x + Math.sin(azimuth) * Math.cos(elevation) * radius,
    target.y + Math.sin(elevation) * radius,
    target.z + Math.cos(azimuth) * Math.cos(elevation) * radius,
  );
}
