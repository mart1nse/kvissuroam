// Birds of the squares and harbours (Martin, 26 Dec 2026, of ten things for Hämeenlinna and Helsinki under the northern lights: "birds"; Riga's
// squares and quays have them too). A flock stands about, pecks, looks round, some sleep with their bill on their back; a car that comes near puts it up, it goes
// round over the place a few times and settles again where it stood. Gulls also go round over open water for good. For the eye alone: no car meets one.
//
//   const birds = createBirds(scene, world, { phone, places, water, scare });
//   places   [{ x, z, kind: 'gull' | 'crow' | 'pigeon', n, r, y?, sit?, asleep? }]   n of them within r m of a point, on the ground there or at the height
//            y; or, `sit: [x, y, z, ...]`, each on a spot of its own (a post, a parapet, a ridge); asleep: how many of them sleep (0 to 1)
//   water    [{ x, z, y, r, n }]      gulls that go round there, r m out and y m up
//   scare    (x, z, r) => true        what else puts a flock up (a tram); other players' cars do by themselves
//   birds.add(place), birds.drop(place)      as a map square comes and goes
//   birds.update(car) among the places, birds.frame(now, car, others) once a frame
//
// Modelled in Blender (tools/fin/blender/birds.py, public/data/nature/birds.bin, 7 KB a bird): one skin in two shapes, standing and flying. The page
// writes a bird's figures when its flock goes up or comes down, and nothing between: the way it flies, its wings, its head are worked out from the clock in the
// corners' program. One piece a kind, one program for all three.
import * as THREE from 'three';
import { haze } from '../still.js';
import { jobs } from '../jobs.js';

export const BIRDS = typeof location === 'undefined' || !/[?&]birds=0/.test(location.search);

const S = 12, NEVER = 1e8;                    // figures a bird; a time that does not come
// by kind: how far it is seen, how many at once (a phone's), beats a second, how much of the time it glides, how far down a beat goes, how wide and how high it goes round, how fast, from how
// far a car puts it up, the root of its neck, how far it wanders on its feet
const KIND = {
  gull: { see: 190, room: 90, phone: 30, beat: 2.7, glide: 0.72, deep: 0.55, R: 22, H: 13, v: 10.5, shy: 11, neck: [0.145, 0.30], walk: 0.15 },
  crow: { see: 150, room: 90, phone: 26, beat: 3.6, glide: 0.18, deep: 0.62, R: 18, H: 9, v: 9.5, shy: 17, neck: [0.10, 0.27], walk: 0.5 },
  pigeon: { see: 130, room: 170, phone: 50, beat: 6.4, glide: 0.3, deep: 0.8, R: 15, H: 12, v: 12, shy: 12, neck: [0.07, 0.185], walk: 0.6 },
};
const part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };

const FLY = /* glsl */ `
attribute vec4 aOut;       // (the corner as the bird flies, 1/20000 m; w along the wing, +-1 at a tip)
attribute vec3 aOutN;
attribute vec4 aCol;       // (a: 1 where its own tint takes hold)
attribute float aHead;
attribute vec4 bHome;      // (where it stands; w the way it goes up)
attribute vec4 bTime;      // (when it goes up, when it comes down, its own chance figure; w 0 on its feet, 1 on a perch, 2 asleep there)
attribute vec4 bWay;       // (the middle of its round from where it stands, how wide, under 0 the other way round, how high)
uniform vec4 uBird;        // (the clock, beats a second, how much it glides, how deep a beat)
uniform vec4 uBirdB;       // (metres a second, the neck's root x and y, how far it walks)
uniform vec4 uBirdC;       // (where the piece stands on the map, how far it is seen)
varying vec3 vBird;
vec3 bP, bN;
float bSeed;
// where it is at a time, from where it stands
vec3 birdAt(float t) {
  float s = clamp((t - bTime.x) / 4.2, 0.0, 1.0), d = clamp((t - bTime.y) / 5.0, 0.0, 1.0), k = s * s * (3.0 - 2.0 * s) * (1.0 - d * d * (3.0 - 2.0 * d));
  if (k <= 0.0) return vec3(0.0);
  float q = bSeed * 6.2831853, own = 0.75 + 0.5 * fract(bSeed * 7.31), R = bWay.z * own, a = bHome.w + (t - max(bTime.x, -900.0)) * uBirdB.x / bWay.z + (fract(bSeed * 3.7) - 0.5) * 0.9;
  vec3 at = vec3(bWay.x + abs(R) * cos(a), bWay.w * (0.75 + 0.5 * fract(bSeed * 11.7)), bWay.y + abs(R) * sin(a));
  at += vec3(sin(t * 0.7 + q), 0.7 * sin(t * 0.53 + q * 2.0), cos(t * 0.61 + q)) * 1.3;
  return at * vec3(k, k * (1.4 - 0.4 * k), k);
}
void birdPut() {
  bSeed = bTime.z;
  float t = uBird.x, up = t - bTime.x, down = t - bTime.y, q = bSeed * 6.2831853;
  float open = smoothstep(-0.05, 0.22, up) * (1.0 - smoothstep(4.55, 4.95, down)), size = 0.92 + 0.16 * fract(bSeed * 5.3);
  vec3 stand = position * 0.00005, fly = aOut.xyz * 0.00005, at = vec3(0.0);
  float yaw = fract(bSeed * 17.0) * 6.2831853, tip = 0.0, roll = 0.0;
  vec3 n = normalize(mix(normal, aOutN, open));
  if (open < 1.0) {
    // on its feet: the head turns in jerks, pecks, or lies on the back; and it walks about a little
    float calm = floor(t * 0.55 + q), look = (fract(sin(calm * 12.9898 + q) * 43758.5453) - 0.5) * 1.7, next = (fract(sin((calm + 1.0) * 12.9898 + q) * 43758.5453) - 0.5) * 1.7;
    look = mix(look, next, smoothstep(0.86, 1.0, fract(t * 0.55 + q)));
    float peck = bTime.w > 0.5 ? 0.0 : smoothstep(0.35, 0.8, sin(t * 0.31 + q * 3.0)) * smoothstep(0.1, 0.9, sin(t * 5.2 + q)), sleep = bTime.w > 1.5 ? 1.0 : 0.0;
    look = mix(look, 2.75, sleep) * aHead;
    vec2 o = vec2(stand.x - uBirdB.y, stand.z); float c = cos(look), s = sin(look);
    stand.x = uBirdB.y + c * o.x + s * o.y; stand.z = c * o.y - s * o.x;
    stand.y -= aHead * (sleep * 0.22 * uBirdB.z + peck * 0.72 * uBirdB.z); stand.x += aHead * (peck * 0.35 * uBirdB.z - sleep * 0.1 * uBirdB.z);
    if (bTime.w < 0.5) {
      vec2 g = vec2(sin(t * 0.23 + q), sin(t * 0.17 + q * 2.0)) * uBirdB.w * 1.5; at.xz += g * (1.0 - open);
      yaw = atan(cos(t * 0.17 + q * 2.0) * 0.17, cos(t * 0.23 + q) * 0.23);
    }
  }
  if (open > 0.0) {
    vec3 a = birdAt(t - 0.07), b = birdAt(t + 0.07), v = (b - a) / 0.14; at += birdAt(t);
    float l = length(v.xz), in3 = smoothstep(0.3, 2.0, l), way = atan(v.z, v.x), turn = mod(way - yaw + 3.14159265, 6.2831853) - 3.14159265;
    yaw += turn * in3; tip = atan(v.y, max(l, 2.0)) * 0.75; roll = -sign(bWay.z) * 0.5 * smoothstep(4.0, 9.0, l);
    // the wings: hard at work going up and coming down, else by turns beating and gliding
    float work = max(1.0 - smoothstep(2.5, 4.5, up), smoothstep(3.0, 4.2, down)), glide = (1.0 - work) * smoothstep(-0.25, 0.25, sin(t * 0.8 + q * 2.0) - 1.0 + 2.0 * uBird.z);
    float s = abs(aOut.w), ph = 6.2831853 * uBird.y * (1.0 + 0.45 * work) * t + q * 9.0, beat = mix(uBird.w * (1.0 + 0.35 * work) * sin(ph - s * 0.6), 0.10 + 0.03 * sin(t * 1.7 + q), glide) + 0.06;
    fly.y += abs(fly.z) * sin(beat) * smoothstep(0.0, 0.12, s); fly.z *= mix(1.0, cos(beat), smoothstep(0.0, 0.12, s));
    if (s > 0.0) n = normalize(n + open * vec3(0.0, 0.0, -sign(aOut.w) * sin(beat)));
    fly.y += open * 0.12 * (1.0 - smoothstep(0.0, 0.4, up)) * float(up > 0.0) - 0.02 * cos(ph) * (1.0 - glide);
  }
  vec3 p = mix(stand, fly, open) * size;
  float c = cos(roll), s = sin(roll); p.yz = vec2(c * p.y - s * p.z, s * p.y + c * p.z); n.yz = vec2(c * n.y - s * n.z, s * n.y + c * n.z);
  c = cos(tip); s = sin(tip); p.xy = vec2(c * p.x - s * p.y, s * p.x + c * p.y); n.xy = vec2(c * n.x - s * n.y, s * n.x + c * n.y);
  c = cos(yaw); s = sin(yaw); p.xz = vec2(c * p.x - s * p.z, s * p.x + c * p.z); n.xz = vec2(c * n.x - s * n.z, s * n.x + c * n.z);
  vec3 foot = bHome.xyz + at; float far = distance(foot + uBirdC.xyz, cameraPosition);
  bP = foot + p * (1.0 - smoothstep(0.8, 1.0, far / uBirdC.w)); bN = n;
  vBird = aCol.rgb * aCol.rgb;
  // (town pigeons are of many coats: most as the picture, some near black, some white, some brown)
  if (aCol.a > 0.0) { float h = fract(bSeed * 23.0); vBird *= mix(vec3(1.0), h < 0.6 ? vec3(0.85 + 0.4 * h) : h < 0.82 ? vec3(0.32, 0.33, 0.36) : h < 0.92 ? vec3(1.9, 1.85, 1.75) : vec3(1.15, 0.72, 0.52), aCol.a); }
}
`;
const START = /void\s+main\s*\(\s*\)\s*\{/;
function birdMaterial(uniforms) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
  m.name = 'birds';
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = FLY + s.vertexShader.replace(START, 'void main() {\n  birdPut();').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n  objectNormal = bN;').replace('#include <begin_vertex>', 'vec3 transformed = bP;');
    // (a little of its own colour whatever the light: a gull shows white before a dark shore, as one does at dusk)
    s.fragmentShader = 'varying vec3 vBird;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb *= vBird;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vBird * 0.05;');
  };
  m.customProgramCacheKey = () => 'birds';
  return m;
}

// the file's units: name -> { v: corners, position, normal, aOut, aOutN, aCol, aHead, index }
let file = null;
export function birdUnits() {
  return (file ||= fetch('data/nature/birds.bin').then((r) => { if (!r.ok) throw new Error(`birds.bin ${r.status}`); return r.arrayBuffer(); }).then((buf) => {
    const d = new DataView(buf), out = new Map(); let o = 4;
    for (let u = d.getUint32(0, true); u > 0; u--) {
      const l = d.getUint8(o++); let name = ''; for (let i = 0; i < l; i++) name += String.fromCharCode(d.getUint8(o++));
      const nv = d.getUint32(o, true), ni = d.getUint32(o + 4, true); o += 8;
      const q = { nv, position: new Int16Array(nv * 4), aOut: new Int16Array(nv * 4), normal: new Int8Array(nv * 4), aOutN: new Int8Array(nv * 4), aCol: new Uint8Array(nv * 4), aHead: new Float32Array(nv), span: new Float32Array(nv), index: new Uint16Array(ni) };
      for (let i = 0; i < nv; i++, o += 28) {
        for (let k = 0; k < 4; k++) { q.position[i * 4 + k] = d.getInt16(o + k * 2, true); q.aOut[i * 4 + k] = d.getInt16(o + 8 + k * 2, true); q.normal[i * 4 + k] = d.getInt8(o + 16 + k); q.aOutN[i * 4 + k] = d.getInt8(o + 20 + k); q.aCol[i * 4 + k] = d.getUint8(o + 24 + k); }
        q.aHead[i] = q.position[i * 4 + 3] / 32767;
      }
      for (let i = 0; i < ni; i++, o += 2) q.index[i] = d.getUint16(o, true);
      out.set(name, q);
    }
    return out;
  }));
}

export function createBirds(scene, world, { phone = false, places = [], water = [], scare = null } = {}) {
  if (!BIRDS) return { add() {}, drop() {}, update() {}, frame() {}, info: () => null };
  const group = new THREE.Group(); group.name = 'birds'; group.matrixAutoUpdate = false; scene.add(group);
  const clock = { value: 0 }, all = new Set(), live = [], kinds = {}, ORIGIN = 512; let ready = false, lx = 1e9, lz = 1e9, late = false, seen = 0;
  for (const k in KIND) {
    const d = KIND[k], room = phone ? d.phone : d.room;
    kinds[k] = { d, room, n: 0, see: d.see * (phone ? 0.62 : 1), a: new Float32Array(room * S), uBird: { value: new THREE.Vector4(0, d.beat, d.glide, d.deep) }, uBirdB: { value: new THREE.Vector4(d.v, d.neck[0], d.neck[1], d.walk) }, uBirdC: { value: new THREE.Vector4(0, 0, 0, 100) }, mesh: null, buffer: null };
    kinds[k].uBirdC.value.w = kinds[k].see;
  }
  jobs.add(function* () {
    let units = null, bad = false; birdUnits().then((u) => { units = u; }, (e) => { console.warn('birds', e); bad = true; });
    while (!units && !bad) yield 'wait';
    if (bad) return;
    for (const k in KIND) {
      const K = kinds[k], u = units.get(k), g = new THREE.InstancedBufferGeometry(), b = K.buffer = new THREE.InstancedInterleavedBuffer(K.a, S, 1); b.setUsage(THREE.DynamicDrawUsage);
      g.setIndex(new THREE.BufferAttribute(u.index, 1)); g.setAttribute('position', new THREE.BufferAttribute(u.position, 4)); g.setAttribute('normal', new THREE.BufferAttribute(u.normal, 4, true));
      // (along the wing: of -1 to 1, beside three figures of 1/20000 m in the same list)
      g.setAttribute('aOut', new THREE.BufferAttribute(Float32Array.from(u.aOut, (v, i) => (i % 4 === 3 ? v / 32767 : v)), 4)); g.setAttribute('aOutN', new THREE.BufferAttribute(u.aOutN, 4, true));
      g.setAttribute('aCol', new THREE.BufferAttribute(u.aCol, 4, true)); g.setAttribute('aHead', new THREE.BufferAttribute(u.aHead, 1));
      g.setAttribute('bHome', new THREE.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('bTime', new THREE.InterleavedBufferAttribute(b, 4, 4)); g.setAttribute('bWay', new THREE.InterleavedBufferAttribute(b, 4, 8));
      g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
      const m = K.mesh = new THREE.Mesh(g, birdMaterial({ uBird: K.uBird, uBirdB: K.uBirdB, uBirdC: K.uBirdC }));
      m.name = `birds: ${k}s`; m.userData.noOcc = true; m.visible = false; haze.inAside(m, false); group.add(m);
      yield;
    }
    ready = true;
  }, 'birds');

  // ---- a flock's birds, each on its spot: S figures a bird, from the flock's own middle
  function settle(p) {
    const n = p.n, l = [], sit = p.sit;
    for (let i = 0; i < n; i++) {
      const s = part(p.x + i * 1.7, p.z - i * 2.3); let x, y, z, w = 0;
      if (sit) { x = sit[i * 3]; y = sit[i * 3 + 1]; z = sit[i * 3 + 2]; w = 1; }
      else {
        // (more of them in the middle; none in a wall, on water, on a road that is driven or inside a house one drives into)
        const a = part(s, i) * 6.2832, r = p.r * part(i, s * 9) ** 0.7; x = p.x + Math.cos(a) * r; z = p.z + Math.sin(a) * r;
        if (p.y === undefined) { if (world.sdfAt(x, z) < 0.7 || world.surfaceAt(x, z) === 4) continue; y = world.floorAt ? world.floorAt(x, z, world.heightAt(x, z) + 0.5) : world.heightAt(x, z); if (world.ceilAt && world.ceilAt(x, z, y + 0.3) < y + 20) continue; } else y = p.y;
      }
      if (part(i * 3.1, s) < (p.asleep || 0)) w = 2;
      l.push(x - p.x, y, z - p.z, 0, NEVER, NEVER, s, w, 0, 0, 1, 1);
    }
    p.b = Float32Array.from(l); p.n = l.length / S;
    // how high they go round: over the roofs where houses stand in their way
    const d = KIND[p.kind]; let H = d.H, shut = 0;
    for (let i = 0; i < 8; i++) if (world.sdfAt(p.x + Math.cos(i * 0.785) * d.R * 1.5, p.z + Math.sin(i * 0.785) * d.R * 1.5) < 1) shut++;
    p.H = shut > 1 ? H + 14 : H; p.up = 0; p.upAt = 0; p.downAt = 0;
  }
  // gulls over water: always up
  function around(w) {
    const n = w.n, b = new Float32Array(n * S);
    for (let i = 0, o = 0; i < n; i++, o += S) { const s = part(w.x + i, w.z); b[o + 1] = w.y; b[o + 3] = i * 6.283 / n + s; b[o + 4] = -900; b[o + 5] = NEVER; b[o + 6] = s; b[o + 10] = (w.r || 26) * (i % 3 === 2 ? -1 : 1); b[o + 11] = w.high || 11; }
    return { x: w.x, z: w.z, r: w.r || 26, kind: 'gull', n, b, air: true, up: 1, H: 0 };
  }
  for (const p of places) all.add(p);
  for (const w of water) all.add(around(w));

  // ---- which flocks are near: laid into their kind's piece one after another, the nearest first
  const byWay = (a, b) => a.d - b.d;
  function* lay() {
    live.length = 0; late = false;
    for (const p of all) {
      const dx = p.x - lx, dz = p.z - lz; p.d = Math.sqrt(dx * dx + dz * dz) - p.r; p.at = -1;
      if (p.d > kinds[p.kind].see) { if (p.d > 400 && p.b && !p.air) p.b = null; continue; }
      if (!p.b) { if (!world.ready(p.x, p.z)) { late = true; continue; } p.n0 ??= p.n; p.n = p.n0; settle(p); if (jobs.late()) yield; }
      live.push(p);
    }
    live.sort(byWay);
    const ox = Math.round(lx / ORIGIN) * ORIGIN, oz = Math.round(lz / ORIGIN) * ORIGIN; group.position.set(ox, 0, oz); group.updateMatrix(); group.matrixWorldNeedsUpdate = true;
    for (const k in kinds) { const K = kinds[k]; K.n = 0; K.uBirdC.value.x = ox; K.uBirdC.value.z = oz; }
    let j = 0; seen = 0;
    for (const p of live) {
      const K = kinds[p.kind]; if (K.n + p.n > K.room) continue;
      p.at = K.n; K.n += p.n; seen += p.n; put(p, ox, oz); live[j++] = p;
    }
    live.length = j;
    for (const k in kinds) {
      const K = kinds[k], g = K.mesh.geometry; g.instanceCount = K.n; K.mesh.visible = K.n > 0;
      if (K.n) { K.buffer.clearUpdateRanges(); K.buffer.addUpdateRange(0, K.n * S); K.buffer.needsUpdate = true; }
      g.boundingSphere.center.set(lx - ox, world.heightAt(lx, lz), lz - oz); g.boundingSphere.radius = K.see + 60;
    }
  }
  function put(p, ox, oz) {
    const a = kinds[p.kind].a, b = p.b, dx = p.x - ox, dz = p.z - oz;
    for (let i = 0, o = p.at * S, e = p.n * S; i < e; i++) a[o + i] = b[i];
    for (let i = 0, o = p.at * S; i < p.n; i++, o += S) { a[o] += dx; a[o + 2] += dz; }
  }
  function sent(p) { const K = kinds[p.kind]; if (p.at < 0) return; put(p, group.position.x, group.position.z); K.buffer.addUpdateRange(p.at * S, p.n * S); K.buffer.needsUpdate = true; }

  // ---- up they go, away from (x, z); and down again
  function lift(p, now, x, z) {
    const d = KIND[p.kind], b = p.b; let ax = p.x - x, az = p.z - z; const l = Math.sqrt(ax * ax + az * az) || 1; ax /= l; az /= l;
    const way = part(now, p.x) < 0.5 ? -1 : 1, a = Math.atan2(az, ax), R = d.R * (0.85 + 0.3 * part(p.z, now));
    for (let i = 0; i < p.n; i++) {
      const o = i * S, hx = p.x + b[o] - x, hz = p.z + b[o + 2] - z, s = b[o + 6];
      b[o + 3] = a; b[o + 4] = now + 0.045 * Math.max(0, Math.sqrt(hx * hx + hz * hz) - 4) + 0.35 * s * s + (b[o + 7] > 1.5 ? 0.25 : 0); b[o + 5] = NEVER;
      b[o + 8] = ax * R * 0.7 - b[o]; b[o + 9] = az * R * 0.7 - b[o + 2]; b[o + 10] = R * way; b[o + 11] = p.H;
    }
    p.up = 1; p.upAt = now; sent(p);
  }
  function land(p, now) {
    const b = p.b; let last = 0;
    for (let i = 0; i < p.n; i++) { const o = i * S, w = 1.8 * part(b[o + 6], 3); b[o + 5] = now + w; if (w > last) last = w; }
    p.up = 2; p.downAt = now + last + 5.1; sent(p);
  }
  function down(p) { const b = p.b; for (let i = 0; i < p.n; i++) { const o = i * S; b[o + 4] = b[o + 5] = NEVER; } p.up = 0; sent(p); }
  // the nearest car to a flock: its way off less how far it frightens
  let bx = 0, bz = 0, bd = 0, bv = 0;
  function by(p, c, v, shy) { const dx = c.x - p.x, dz = c.z - p.z, d = Math.sqrt(dx * dx + dz * dz) - p.r - shy - Math.min(16, v * 0.55); if (d < bd) { bd = d; bx = c.x; bz = c.z; bv = v; } }

  let turn = 0, laying = false, again = 0;
  return {
    group,
    add(p) { all.add(p.kind ? p : around(p)); lx = 1e9; return p; },
    drop(p) { all.delete(p); lx = 1e9; },
    update(car) {
      if (!ready || !car || laying || (!(late && clock.value > again) && Math.abs(car.x - lx) + Math.abs(car.z - lz) < 18)) return;
      lx = car.x; lz = car.z; late = false; laying = true; again = clock.value + 0.7;
      jobs.add(function* () { yield* lay(); laying = false; }, 'birds near');
    },
    frame(now, own, others) {
      clock.value = now; for (const k in kinds) kinds[k].uBird.value.x = now;
      // (a third of the flocks a frame)
      turn = (turn + 1) % 3;
      for (let i = turn; i < live.length; i += 3) {
        const p = live[i]; if (p.air || p.at < 0) continue;
        const shy = KIND[p.kind].shy; bd = 1e9; bv = 0;
        if (own) by(p, own, Math.sqrt(own.vx * own.vx + own.vy * own.vy), shy);
        if (others) for (const c of others) if (c) by(p, c, 12, shy);
        const gone = scare && scare(p.x, p.z, p.r + shy) === true;
        if (p.up === 0) { if (gone || bd < 0 && (bv > 0.8 || bd < -shy)) lift(p, now, gone && bd > 0 ? p.x + 1 : bx, gone && bd > 0 ? p.z : bz); }
        // (round for a while, then down where nobody is; a car that only stands there is got used to)
        else if (p.up === 1) { const long = now - p.upAt; if (!gone && (long > 8 + 6 * part(p.x, p.z) && bd > 18 || long > 32 && bv < 0.5 && bd > -shy + 3)) land(p, now); }
        else if (now > p.downAt) down(p);
      }
    },
    info: () => ({ flocks: all.size, near: live.length, birds: seen, up: live.filter((p) => p.up && !p.air).length }),
    live, lift, land,
  };
}
