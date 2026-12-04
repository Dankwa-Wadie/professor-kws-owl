// Professor KWS built from primitives. Units: total height ≈ 2 (feet y=0, ear tips y≈2).
// Look follows the 2D mascot: flat soft shading, NO outlines (only the glasses are black).
import * as THREE from './three.module.js';

export const PAL = {
  brown: 0x9a8775, brownDark: 0x857262, brownTip: 0x6f5e50, beige: 0xd9c7ae, cream: 0xf3e3c8, creamLine: 0xd5bc98,
  orange: 0xf7882f, orangeDark: 0xe0701c, iris: 0xe8891e, black: 0x1a1a1a, white: 0xffffff,
  mouth: 0x4a1a12, tongue: 0xe8806a, pencil: 0xf5b82e, beak: 0xf5a52c, wood: 0xf1d2a0, ferrule: 0x9aa0a6, eraser: 0xe58a9a,
};

const grad = (() => { // soft 3-step toon ramp (flat illustration look)
  const d = new Uint8Array([150, 215, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
})();
const mats = {};
const M = (c) => (mats[c] ??= new THREE.MeshToonMaterial({ color: c, gradientMap: grad }));

function mesh(geo, color, { parent } = {}) { const m = new THREE.Mesh(geo, M(color)); parent?.add(m); return m; }
const sph = (r = 1, w = 40, h = 28) => new THREE.SphereGeometry(r, w, h);
const at = (o, x, y, z, sx = 1, sy = sx, sz = sx) => (o.position.set(x, y, z), o.scale.set(sx, sy, sz), o);
function rod(a, b, r, color, parent) { // cylinder from point a to b
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 10), M(color));
  m.position.copy(A).add(B).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  parent.add(m); return m;
}
// a rounded feather: flattened capsule, rotated by angle a (0 = pointing up)
function feather(parent, x, y, z, a, len, r, color, flat = 0.5) {
  const f = mesh(new THREE.CapsuleGeometry(r, len, 6, 14), color, { parent });
  f.position.set(x, y, z); f.rotation.z = -a; f.scale.z = flat; return f;
}

export function buildOwl() {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);          // everything above the feet (bobs)

  // --- tail + lower wing-tip feathers (behind the legs, fanned down and out like the 2D art)
  const tail = new THREE.Group(); tail.position.set(0, 0.34, -0.12); body.add(tail);
  for (let i = 0; i < 5; i++) {
    const a = Math.PI + (i - 2) * 0.32;                    // pointing down
    feather(tail, Math.sin(a) * -0.16, Math.cos(a) * 0.16, -(i % 2) * 0.02, a, 0.22, 0.07, i % 2 ? PAL.brownTip : PAL.brownDark);
  }
  for (const s of [-1, 1]) for (let k = 0; k < 3; k++)     // wing tips peeking out at the hips
    feather(body, s * (0.36 + k * 0.05), 0.3 - k * 0.07, -0.02 - k * 0.05, s * (2.5 + k * 0.18), 0.12, 0.06, k ? PAL.brownTip : PAL.brownDark, 0.45);

  // --- body egg + belly
  at(mesh(sph(), PAL.brown, { parent: body }), 0, 0.68, 0, 0.5, 0.6, 0.46);
  at(mesh(sph(), PAL.cream, { parent: body }), 0, 0.64, 0.13, 0.4, 0.48, 0.36);
  // scallop rows: tan half-rings sitting on the belly surface
  const bellyZ = (x, y) => 0.13 + 0.36 * Math.sqrt(Math.max(0, 1 - (x / 0.4) ** 2 - ((y - 0.64) / 0.48) ** 2));
  for (let row = 0; row < 5; row++) {
    const y = 0.94 - row * 0.13, n = row === 0 || row === 4 ? 3 : 4, span = row === 4 ? 0.42 : 0.6;
    for (let i = 0; i < n; i++) {
      const x = (i - (n - 1) / 2) * (span / n), z = bellyZ(x, y) + 0.004;
      const arc = new THREE.Mesh(new THREE.TorusGeometry(0.068, 0.011, 8, 20, Math.PI), M(PAL.creamLine));
      arc.position.set(x, y, z); arc.lookAt(x * 2.2, y + (y - 0.64) * 0.6, z + 1); arc.rotateZ(Math.PI);
      body.add(arc);
    }
  }

  // --- head
  const head = new THREE.Group(); head.position.set(0, 1.46, 0); body.add(head);
  at(mesh(sph(), PAL.brown, { parent: head }), 0, 0, 0, 0.6, 0.48, 0.5);
  // ear tufts: one soft extruded feather cluster per side, rising from the head corner,
  // split into a tall outer point and a shorter inner point (as in the 2D art)
  const tuft = new THREE.Shape();
  tuft.moveTo(-0.2, 0);
  tuft.quadraticCurveTo(-0.15, 0.17, -0.05, 0.25);   // inner point
  tuft.quadraticCurveTo(-0.02, 0.17, 0.03, 0.15);    // notch between the points
  tuft.quadraticCurveTo(0.12, 0.27, 0.22, 0.36);     // tall outer point
  tuft.quadraticCurveTo(0.22, 0.16, 0.2, 0);
  tuft.quadraticCurveTo(0, -0.05, -0.2, 0);
  const tuftGeo = new THREE.ExtrudeGeometry(tuft, { depth: 0.1, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.03, bevelSegments: 6, curveSegments: 24 });
  tuftGeo.translate(0, 0, -0.05);
  for (const s of [-1, 1]) {
    const e = mesh(tuftGeo, PAL.brown, { parent: head });
    e.position.set(s * 0.34, 0.27, 0.0); e.rotation.set(0, 0, -s * 0.22); e.scale.set(s * 1.1, 0.85, 1);
  }
  // cream facial disc (two lobes + chin) with a brown V dipping between the eyes
  for (const s of [-1, 1]) at(mesh(sph(), PAL.cream, { parent: head }), s * 0.21, 0.03, 0.36, 0.26, 0.29, 0.14);
  at(mesh(sph(), PAL.cream, { parent: head }), 0, -0.17, 0.38, 0.22, 0.17, 0.12);
  at(mesh(sph(), PAL.brown, { parent: head }), 0, 0.2, 0.43, 0.075, 0.13, 0.06);     // soft brown V between the eye discs
  // eyes: white, orange iris, big pupil, two catch-lights
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * 0.21, 0.05, 0.47); head.add(e);
    at(mesh(sph(), PAL.white, { parent: e }), 0, 0, 0, 0.125, 0.125, 0.05);
    at(mesh(new THREE.CircleGeometry(0.078, 40), PAL.iris, { parent: e }), 0, -0.005, 0.051);
    at(mesh(new THREE.CircleGeometry(0.055, 40), PAL.black, { parent: e }), 0, -0.005, 0.053);
    at(mesh(new THREE.CircleGeometry(0.02, 20), PAL.white, { parent: e }), 0.022, 0.024, 0.055);
    at(mesh(new THREE.CircleGeometry(0.009, 16), PAL.white, { parent: e }), -0.022, -0.026, 0.055);
    eyes.push(e);
  }
  // glasses: rims, bridge, hinges and temple arms running back along the head
  const glasses = new THREE.Group(); glasses.position.set(0, 0.05, 0.53); head.add(glasses);
  for (const s of [-1, 1]) {
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.165, 0.012, 12, 56), M(PAL.black));
    rim.position.x = s * 0.21; glasses.add(rim);
    const hinge = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.04, 0.04), M(PAL.black));
    hinge.position.set(s * 0.385, 0.01, -0.01); glasses.add(hinge);
    rod([s * 0.4, 0.01, -0.02], [s * 0.56, 0.03, -0.2], 0.012, PAL.black, glasses);
    rod([s * 0.56, 0.03, -0.2], [s * 0.64, 0.04, -0.5], 0.012, PAL.black, glasses);
  }
  const bridge = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.011, 8, 16, Math.PI), M(PAL.black));
  bridge.position.y = 0.02; glasses.add(bridge);

  // beak + mouth: upper beak points down over a wide open smile; jaw group opens with talk
  // upper beak: broad rounded wedge (sphere body + soft point) like the 2D art
  const beak = new THREE.Group(); beak.position.set(0, -0.035, 0.54); head.add(beak);
  at(mesh(sph(), PAL.beak, { parent: beak }), 0, 0, 0, 0.1, 0.045, 0.06);
  const tip = mesh(new THREE.ConeGeometry(0.075, 0.08, 24), PAL.beak, { parent: beak });
  at(tip, 0, -0.05, 0.015); tip.rotation.x = Math.PI + 0.25; tip.scale.z = 0.7;
  const jaw = new THREE.Group(); jaw.position.set(0, -0.045, 0.525); head.add(jaw);
  at(mesh(new THREE.CircleGeometry(0.085, 32, Math.PI, Math.PI), PAL.mouth, { parent: jaw }), 0, 0, 0.02, 1, 1.6, 1);
  at(mesh(new THREE.CircleGeometry(0.05, 28), PAL.tongue, { parent: jaw }), 0, -0.105, 0.023, 1, 0.55, 1);  // rounded tongue
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.013, 10, 24, Math.PI), M(PAL.beak));
  lip.rotation.z = Math.PI; lip.position.z = 0.02; lip.scale.y = 1.6; jaw.add(lip);

  // --- scarf: band + hanging tail with fringe
  const scarf = new THREE.Group(); scarf.position.set(0, 1.07, 0); body.add(scarf);
  at(mesh(new THREE.TorusGeometry(0.42, 0.11, 20, 56), PAL.orange, { parent: scarf }), 0, 0, 0).rotation.x = Math.PI / 2;
  for (let i = 0; i < 7; i++) { // rib lines on the front of the band
    const a = (i / 6 - 0.5) * 1.8;
    const rib = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.15, 0.02), M(PAL.orangeDark));
    rib.position.set(Math.sin(a) * 0.53, 0, Math.cos(a) * 0.53); rib.rotation.y = a; scarf.add(rib);
  }
  const scarfTail = new THREE.Group(); scarfTail.position.set(0.2, -0.05, 0.47); scarf.add(scarfTail);
  const tailSegs = [];
  let parent = scarfTail;
  for (let i = 0; i < 4; i++) { // 4 hinged segments → flutter
    const seg = new THREE.Group(); seg.position.y = i ? -0.13 : 0; parent.add(seg);
    at(mesh(new THREE.BoxGeometry(0.25, 0.14, 0.06), PAL.orange, { parent: seg }), 0, -0.07, 0);
    const line = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.13, 0.065), M(PAL.orangeDark)); line.position.set(0.05, -0.07, 0); seg.add(line);
    tailSegs.push(seg); parent = seg;
  }
  for (let i = 0; i < 6; i++) { // fringe
    const f = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.09, 6), M(PAL.orange));
    f.position.set(-0.105 + i * 0.042, -0.175, 0); parent.add(f);
  }

  // --- wings (each with a shoulder piece so it grows out of the body, no seam)
  const wingGeo = sph();
  for (const s of [-1, 1]) at(mesh(sph(), PAL.brown, { parent: body }), s * 0.42, 0.88, 0.02, 0.14, 0.18, 0.2);
  // waving wing (owl's right = viewer's left): broad blade + long fanned primaries
  const waveWing = new THREE.Group(); waveWing.position.set(-0.5, 0.88, 0.06); body.add(waveWing);
  at(mesh(sph(), PAL.brown, { parent: waveWing }), 0, 0, 0, 0.12, 0.12, 0.12);                 // joint
  at(mesh(wingGeo, PAL.brown, { parent: waveWing }), -0.1, 0.24, 0, 0.21, 0.38, 0.09);
  for (let i = 0; i < 5; i++) { const a = -0.65 + i * 0.3; feather(waveWing, -0.1 + Math.sin(a) * 0.36, 0.2 + Math.cos(a) * 0.36, -0.01, a, 0.24 - Math.abs(i - 1.5) * 0.02, 0.07, PAL.brown); }
  for (let i = 0; i < 4; i++) { const a = -0.5 + i * 0.32; feather(waveWing, -0.1 + Math.sin(a) * 0.24, 0.2 + Math.cos(a) * 0.24, 0.05, a, 0.12, 0.06, PAL.brownDark); }
  waveWing.rotation.z = 0.7;
  // pencil wing (owl's left = viewer's right): broad wing curled forward, feather fingers wrap the pencil
  const penWing = new THREE.Group(); penWing.position.set(0.42, 0.9, 0.05); body.add(penWing);
  const pw = at(mesh(wingGeo, PAL.brown, { parent: penWing }), 0.04, -0.2, 0.08, 0.2, 0.4, 0.17); pw.rotation.z = 0.3;
  for (let i = 0; i < 3; i++) feather(penWing, -0.05, -0.33 - i * 0.065, 0.3, Math.PI / 2 - 0.25, 0.11, 0.045, PAL.brownDark, 0.8);
  for (let i = 0; i < 3; i++) feather(penWing, 0.1 + i * 0.05, -0.55 - i * 0.02, 0.06 - i * 0.04, Math.PI - (0.35 + i * 0.15), 0.14, 0.055, i ? PAL.brownTip : PAL.brown, 0.55);
  const pencil = new THREE.Group(); pencil.position.set(-0.05, -0.39, 0.27); pencil.rotation.z = -0.35; penWing.add(pencil);
  at(mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 6), PAL.pencil, { parent: pencil }), 0, 0.05, 0);
  at(mesh(new THREE.ConeGeometry(0.03, 0.08, 6), PAL.wood, { parent: pencil }), 0, 0.34, 0);
  at(mesh(new THREE.ConeGeometry(0.011, 0.03, 6), PAL.black, { parent: pencil }), 0, 0.37, 0);
  at(mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.05, 12), PAL.ferrule, { parent: pencil }), 0, -0.22, 0);
  at(mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 12), PAL.eraser, { parent: pencil }), 0, -0.27, 0);

  // --- legs + feet (static, root)
  for (const s of [-1, 1]) {
    at(mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.14, 14), PAL.orange, { parent: root }), s * 0.2, 0.12, 0.18);
    const foot = new THREE.Group(); foot.position.set(s * 0.2, 0.06, 0.25); root.add(foot);
    for (let k = -1; k <= 1; k++) {
      const toe = mesh(new THREE.CapsuleGeometry(0.055, 0.12, 6, 14), k ? PAL.orange : PAL.orangeDark, { parent: foot });
      toe.rotation.x = Math.PI / 2; toe.rotation.y = k * 0.45; toe.position.set(k * 0.07, 0, 0.06);
    }
  }

  // pose(t, o): t seconds; o = {wave, flutter, bob, fly, squash, talk} each 0..1
  function pose(t, o = {}) {
    const { wave = 1, flutter = 0.3, bob = 1, fly = 0, squash = 0, talk = 0.5 } = o;
    const T = 2 * Math.PI;
    body.position.y = bob * 0.02 * Math.sin(t * T * 0.8);
    body.scale.set(1 + squash * 0.12, 1 - squash * 0.14, 1 + squash * 0.12);
    head.rotation.z = 0.04 * Math.sin(t * T * 0.4);
    const flap = Math.sin(t * T * 3.2);
    const waveZ = 0.7 + wave * 0.25 * Math.sin(t * T * 1.6);
    waveWing.rotation.z = waveZ * (1 - fly) + fly * (1.3 + 0.9 * flap);
    penWing.rotation.z = -fly * (1.3 + 0.9 * flap);
    pencil.visible = fly < 0.5;
    tail.rotation.x = 0.15 * Math.sin(t * T * 0.8) - fly * 0.4;
    jaw.scale.y = 0.4 + 1.1 * talk;                          // 0 = closed smile, 1 = wide open
    tailSegs.forEach((s, i) => { s.rotation.x = flutter * 0.25 * Math.sin(t * 9 - i * 0.9) + fly * 0.9; s.rotation.z = flutter * 0.1 * Math.sin(t * 7 - i); });
    const blink = (t % 3.2) > 3.05 ? 0.12 : 1; eyes.forEach((e) => (e.scale.y = blink));
  }
  pose(0);
  return { root, pose, parts: { head, body, waveWing, penWing, scarf, tail, glasses, pencil, jaw } };
}
