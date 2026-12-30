// The clay of Tapa's autocross track as a season of cars leaves it (Martin, 30 Dec 2026, of drafts of new looks for the unpaved tracks: "implement for rapla autocorss"): a
// dark, damp groove polished by everybody's line, their wheel tracks round it, clods thrown out beside it and banked along the borders, and dry clay cracked in
// plates where nobody drives. All of it is one field of heights, lit where the game's sun stands and baked into one picture of the whole lap (tools/tapa/cross/worn.py); near the
// car a second one, 3 m of clay that tiles, has the clods, the crumbs and the cracks themselves. What a car leaves behind goes with it: clayMark in src/skidmarks.js.
//
// For the eye alone: heights, grip, borders and the lap are the ground's own under it. It hides that ground, whose program is the dearest of a frame, so it costs a card
// little or nothing. `&tapaclay=0` the ground as it was.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { skyPics } from '../../sky/skypics.js';
import { packedSteps } from '../../ktx2.js';
import { underLeaves } from '../leaftop.js';
import TX from '../../race/tapacross.json';

const ROWS = 4, WIDE = 8192, MARGIN = 64, ACROSS = 22, TILE = 3;                  // (tools/tapa/cross/worn.py)
const PIECES = 12, STEPS = 1416, PAST = 1.2, EDGE = 0.45;                          // (STEPS: the four rows of the picture meet between two steps; m the clay runs out past a border; and where its loose edge begins inside it)
const lin = (r, g, b) => { const c = new THREE.Color().setRGB(r / 255, g / 255, b / 255, THREE.SRGBColorSpace); return `vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)})`; };
const DRY = lin(150, 132, 92), PACK = lin(96, 83, 58), LOOSE = lin(143, 121, 82);

async function picture(file, wide, high, phone) {
  try {
    const r = await fetch(`${import.meta.env.BASE_URL}data/tln/bake/${file}`);
    if (!r.ok) throw new Error(`${r.status}`);
    const map = new THREE.Texture(await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none', ...(phone ? { resizeWidth: wide / 2, resizeHeight: high / 2, resizeQuality: 'high' } : null) }));
    map.flipY = false; map.anisotropy = phone ? 2 : 8; map.name = file.split('.')[0]; map.needsUpdate = true;
    return map;
  } catch (e) { console.warn(file, e?.message || e); return null; }
}

// aClay: where in the picture of the lap (x, y), how light the clay is there (z), and how cracked; at the loose edge how much of it is left (w)
function clay(near, sharp, phone, edge) {
  const m = new THREE.MeshLambertMaterial({ map: near, polygonOffset: true, polygonOffsetFactor: edge ? -1 : -1.5, polygonOffsetUnits: edge ? -1 : -1.5, ...(edge ? { transparent: true, depthWrite: false } : null) });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uWorn = sharp.worn; sh.uniforms.uSharp = sharp;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aClay;\nvarying vec4 vClay;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vClay = aClay;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vClay;\nuniform sampler2D uWorn;${phone ? '' : '\nuniform sampler2D uSharp;'}`)
      .replace('#include <map_fragment>', `
      {
        vec3 n = texture2D(map, vMapUv).rgb, w = texture2D(uWorn, vClay.xy).rgb;${phone ? '' : `
        w.rg = texture2D(uSharp, vClay.xy).rg;`}
        float clod = 2.0 * n.r, crumb = max(0.3, 1.0 + 1.7 * (2.0 * n.g - 1.0));
        float lo = smoothstep(0.12, 0.74, w.b + 0.22 * (clod - 1.0));
        float pk = smoothstep(0.06, 0.86, w.g - 0.12 * (crumb - 1.0)) * (1.0 - lo);
        float crack = ${edge ? '0.0' : 'n.b * vClay.w * smoothstep(0.5, 0.14, w.g) * (1.0 - lo)'};
        vec3 c = mix(mix(${DRY}, ${LOOSE}, lo), ${PACK}, pk) * vClay.z;
        c *= mix(mix(crumb, 1.0, 0.5 * pk), clod, lo) * (1.0 - 0.48 * crack);
        float lit = 2.0 * w.r;
        diffuseColor.rgb = c * clamp(lit * mix(1.0, lit, 0.8), 0.4, 1.7);${edge ? `
        diffuseColor.a = smoothstep(0.30, 0.64, vClay.w + 0.4 * (clod - 1.0) * vClay.w * (1.0 - vClay.w) * 4.0);` : ''}
      }`);
  };
  m.customProgramCacheKey = () => `tapa clay ${phone} ${edge}`;
  underLeaves(m);
  return m;
}

// a soft made-up unevenness of the ground, 0 to 1, some `s` m from one hump to the next
const wave = (x, z, s) => 0.5 + 0.25 * (Math.sin(x / s + 1.7 * Math.sin(z / s * 0.61)) + Math.sin(z / s * 1.13 + 1.3 * Math.sin(x / s * 0.47 + 2)));

// at: a place by the lap; half: how far its border is (tapacross.js); fine: a computer that has room for the picture twice as fine
export function* tapaClay(group, world, { at, half, phone = false, fine = false, renderer = null }) {
  let near, worn;
  picture('tapa-clay-near.webp', 1024, 1024, phone).then((m) => { if (m) m.wrapS = m.wrapT = THREE.RepeatWrapping; near = m; });
  picture('tapa-clay.webp', 4096, 1024, phone).then((m) => { worn = m; });
  while (near === undefined || worn === undefined) yield 'wait';
  if (!near || !worn) return;
  jobs.upload(near); yield; jobs.upload(worn); yield;
  const sharp = { value: worn, worn: { value: worn } }, N = TX.pts.length, turns = Math.round(N / TILE);
  const H = phone ? drawnBy(world) : (x, z) => world.heightAt(x, z);
  const top = clay(near, sharp, phone, false), rim = clay(near, sharp, phone, true);
  const lay = (rows, cols, put, mat, name) => {
    const n = rows * cols, pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), own = new Float32Array(n * 4), idx = new Uint16Array((rows - 1) * (cols - 1) * 6);
    let k = 0, t = 0;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++, k++) {
      put(r, c, pos, k * 3, uv, k * 2, own, k * 4);
      if (r < rows - 1 && c < cols - 1) { const a = k, b = k + cols; idx[t++] = a; idx[t++] = a + 1; idx[t++] = b; idx[t++] = a + 1; idx[t++] = b + 1; idx[t++] = b; }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aClay', new THREE.BufferAttribute(own, 4)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere(); g.userData.boxed = true;
    const m = new THREE.Mesh(g, mat);
    m.name = name; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.noOcc = true; m.userData.ahead = true;
    if (mat === rim) { m.renderOrder = -1; m.userData.within = phone ? 120 : 260; }
    group.add(m);
  };
  const per = STEPS / PIECES, cols = phone ? 9 : 15;
  for (let p = 0; p < PIECES; p++) {
    const row = Math.floor(p * ROWS / PIECES), first = row * STEPS / ROWS;
    const spot = (r, q, a, pos, i, uv, j, own, k) => {                             // (r: steps on from the piece's first; q: m to the right of the middle)
      const s = p * per + r, m = s * N / STEPS, [x, z] = at(m, -q);
      pos[i] = x; pos[i + 1] = H(x, z) + 0.008; pos[i + 2] = z;
      uv[j] = s / STEPS * turns; uv[j + 1] = q / TILE;
      own[k] = (MARGIN + (s - first) / (STEPS / ROWS) * (WIDE - 2 * MARGIN)) / WIDE; own[k + 1] = (row + 0.5 + q / ACROSS) / ROWS;
      own[k + 2] = 0.86 + 0.28 * wave(x, z, 4.1) * (0.6 + 0.8 * wave(z, x, 13)); own[k + 3] = a < 0 ? Math.min(1, Math.max(0, wave(x + 40, z, 5.3) * 2.6 - 0.25)) : a;
    };
    const wide = (r, side) => half((p * per + r) * N / STEPS, side);
    lay(per + 1, cols, (r, c, ...o) => { const a = -wide(r, 1) + EDGE, b = wide(r, -1) - EDGE; spot(r, a + (b - a) * c / (cols - 1), -1, ...o); }, top, 'tapa clay');
    if (jobs.late()) yield;
    for (const side of [1, -1]) {
      lay(per + 1, 4, (r, c, ...o) => { const f = (side > 0 ? 3 - c : c) / 3, q = wide(r, side) - EDGE + (EDGE + PAST) * f; spot(r, side > 0 ? -q : q, 1 - f, ...o); }, rim, 'tapa clay edge');
      if (jobs.late()) yield;
    }
  }
  if (!fine || !renderer) return;
  let got; skyPics(`${import.meta.env.BASE_URL}data/tln/bake/tapa-clay-fine.bin`, (_, t) => { got = t; });
  return { *sharpen() {
    for (let k = 0; got === undefined && k < 1200; k++) yield 'wait';
    if (!got?.isCompressedTexture) return;
    got.anisotropy = 16; got.name = 'tapa clay, fine'; got.needsUpdate = true;
    yield* packedSteps(renderer, got); yield 'frame'; sharp.value = got;
  } };
}

// the ground as a phone draws it, in triangles of 4 m, where that stands higher than the ground a wheel feels
export function drawnBy(world) {
  const S = 4;
  return (x, z) => {
    const c = Math.floor(x / S), r = Math.floor(z / S), u = x / S - c, v = z / S - r, h = (i, j) => world.heightAt((c + i) * S, (r + j) * S);
    const a = u + v < 1 ? h(0, 0) * (1 - u - v) + h(1, 0) * u + h(0, 1) * v : h(1, 1) * (u + v - 1) + h(1, 0) * (1 - v) + h(0, 1) * (1 - u);
    return Math.max(a, world.heightAt(x, z)) + 0.01;
  };
}
