// Tallinn's pavements and kerbs at their real place, shape and size (Martin, 22 Dec 2026: "real life location of and shape and
// size and visuals of sidewalk kerbs and streets", "pavement: type, high kerbs, sidewalks"; with TLN_PREVIEW, `&pave=0` without).
// Where each lies, what it is laid of and which road edges have a kerb comes from the city's base map (tools/tln/pave.py). For
// each 160 m tile near the car one piece is made (pavetile.js, in the shape worker: src/world/shapework.js):
// - a pavement is its own outline laid over the map's ground (cut on the ground's 2 m squares, so it follows it), raised by the
//   kerb's height near a kerb and level with the ground from 12 m off; where the kerb is let down for a crossing or a drive it
//   comes down over a metre; its stones laid along the nearest kerb or house wall; darker at the foot of a wall;
// - a granite kerb stands along every road edge that has one, with grass or earth behind it where no pavement is.
// One material for all of it: the pictures of real stones (src/world/tiles.js, tools/tln/blender/tiles.py) as the layers of
// one array picture, 256 px each. And what is drawn is what the wheels meet: the same triangles say how high the ground is
// (`world.addBump`).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { askShape, waitedOut } from '../shapework.js';
import { offSteps } from '../groundcut.js';
import { PAVE, paveSquares } from './pavefile.js';
import { RIGA } from '../../city.js';
import { RAIN } from '../terrain.js';
import { wetTop } from '../wettop.js';
import { MOSSY, MOSS_GLSL } from '../fin/moss.js';
import { STONE_3D, stoneTop } from '../stone3d.js';
import { CAP, CELL, FACE, FALL, G, G0, LAYERS, S, TILE, readTile, tileSteps } from './pavetile.js';

const NEAR = 230, NEAR_PHONE = 110;                                         // m from the car to a tile

const MEAN = 0.52;                                                          // (the pictures' mean in linear light)
// how high the stones of the first four pictures stand (src/world/stone3d.js): one strip out of the same Blender models, and what its white is, m
const HIGH = 'heights.webp', TOP = [0.0152, 0.014, 0.0284, 0.0201].map((m, k) => (k === 2 ? m : m * 1.5).toFixed(4));      // (the flat ones a half more, or their fine joints hardly show)

// ------------------------------------------------------------------ the material
let made = null;
function material(phone) {
  if (made) return made;
  made = { mat: null, ready: false };
  const px = phone ? 128 : 256;
  const file = (name) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => no(new Error(name)); im.src = `${import.meta.env.BASE_URL}data/tiles/${name}`; });
  Promise.all([STONE_3D ? file(HIGH).catch(() => null) : null, ...LAYERS.map(([name]) => file(`${name}.jpg`))]).then(([high, ...ims]) => {
    const data = new Uint8Array(px * px * 4 * ims.length), cv = document.createElement('canvas');
    cv.width = cv.height = px;
    const cx = cv.getContext('2d', { willReadFrequently: true });
    ims.forEach((im, k) => { cx.drawImage(im, 0, 0, px, px); data.set(cx.getImageData(0, 0, px, px).data, k * px * px * 4); });
    // (into the fourth channel, which says 1 where nothing has a height)
    if (high) for (let k = 0; k < TOP.length; k++) {
      cx.drawImage(high, 0, k * high.width, high.width, high.width, 0, 0, px, px);
      const d = cx.getImageData(0, 0, px, px).data, o = k * px * px * 4;
      for (let i = 0; i < d.length; i += 4) data[o + i + 3] = d[i];
    }
    const tex = new THREE.DataArrayTexture(data, px, px, ims.length);
    tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
    tex.generateMipmaps = true; tex.anisotropy = phone ? 2 : 8; tex.name = 'pavements'; tex.needsUpdate = true;
    const mat = new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
    mat.name = 'pavements'; mat.userData.pastel = true; mat.userData.shared = true;
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uTiles = { value: tex };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aLayer;\nattribute vec2 aSt;\nvarying vec3 vSt;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvSt = vec3(aSt / 256.0, aLayer);')
        // (a kerb a hand nearer to the eye than it is: the ground under it and under the pavement is cut at other points)
        .replace('#include <project_vertex>', '#include <project_vertex>\nif (aLayer > 5.5) gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 - 0.06 / max(1.0, length(mvPosition.xyz))), 1.0);');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform highp sampler2DArray uTiles;\nvarying vec3 vSt;')
        .replace('#include <map_fragment>', high ? '#include <map_fragment>' : `diffuseColor.rgb *= texture(uTiles, vec3(vSt.xy, floor(vSt.z + 0.5))).rgb * ${(1 / MEAN).toFixed(3)};`)
        .replace('#include <color_fragment>', `#include <color_fragment>${RIGA ? '\ndiffuseColor.rgb *= vec3(1.0, 0.985, 0.97) / (0.95 + 1.4 * dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11)));' : ''}`);      // (Riga's light slabs under its light sky read as snow; the dark setts keep theirs)
      if (high) stoneTop(sh, {
        px: [px, px], uv: 'vSt.xy', head: 'float stL = 0.0;', deep: `(stL < 3.5 ? vec4(${TOP.join(', ')})[int(stL)] : 0.0)`,
        read: (uv, lod) => `textureLod(uTiles, vec3(${uv}, stL), ${lod}).a`, look: (uv, dx, dy) => `textureGrad(uTiles, vec3(${uv}, stL), ${dx}, ${dy})`, plain: 'texture(uTiles, vec3(stU, stL))',
        first: 'stL = floor(vSt.z + 0.5);', use: `diffuseColor.rgb *= stT.rgb * ${(1 / MEAN).toFixed(3)};`,
      });
      if (RAIN) wetTop(sh, 0.76, phone);
      if (MOSSY) {
        sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vMoss;').replace('#include <project_vertex>', '#include <project_vertex>\nvMoss = (modelMatrix * vec4(transformed, 1.0)).xz;');
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${MOSS_GLSL}`)
          .replace('#include <color_fragment>', '#include <color_fragment>\nif (vSt.z < 5.5) diffuseColor.rgb = mossy(diffuseColor.rgb, ' + (high ? 'stT.g' : 'texture(uTiles, vec3(vSt.xy, floor(vSt.z + 0.5))).g') + ', vMoss);');
      }
    };
    mat.customProgramCacheKey = () => (high ? 'pavements with depth' : 'pavements');
    made.tex = tex; made.mat = mat; made.ready = true;
  }).catch((e) => { console.warn(`the pavements' pictures could not be loaded (${e.message})`); made.ready = true; });
  return made;
}

// the piece out of its lists (pavetile.js)
function pieceOf(d) {
  const geo = new THREE.BufferGeometry(), nb = new THREE.InterleavedBuffer(d.nor, 4);
  geo.setAttribute('position', new THREE.BufferAttribute(d.pos, 3));
  geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(nb, 3, 0, true));
  geo.setAttribute('aLayer', new THREE.InterleavedBufferAttribute(nb, 1, 3, false));
  geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(d.col, 4), 3, 0, true));
  geo.setAttribute('aSt', new THREE.BufferAttribute(d.st, 2));
  geo.setIndex(new THREE.BufferAttribute(d.index, 1));
  const B = d.box;
  geo.boundingBox = new THREE.Box3(new THREE.Vector3(B[0], B[1], B[2]), new THREE.Vector3(B[3], B[4], B[5])); geo.userData.boxed = true;
  geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(d.ball[0], d.ball[1], d.ball[2]), d.ball[3]);
  return geo;
}

// the rise at a point of a tile (its own metres)
function feelAt(F, x, z) {
  const c = Math.min(G - 1, Math.floor(z / CELL)) * G + Math.min(G - 1, Math.floor(x / CELL)), T = F.tv, V = F.xz;
  let h = 0;
  for (let i = F.heads[c]; i < F.heads[c + 1]; i++) {
    const a = T[i * 3] * 3, b = T[i * 3 + 1] * 3, d = T[i * 3 + 2] * 3;
    const x0 = V[a], z0 = V[a + 1], ux = V[b] - x0, uz = V[b + 1] - z0, wx = V[d] - x0, wz = V[d + 1] - z0, px = x - x0, pz = z - z0, det = ux * wz - uz * wx;
    const p = (px * wz - pz * wx) / det, q = (ux * pz - uz * px) / det;
    if (p < -1e-4 || q < -1e-4 || p + q > 1.0001) continue;
    h = V[a + 2] + (V[b + 2] - V[a + 2]) * p + (V[d + 2] - V[a + 2]) * q;
    break;
  }
  for (let i = F.kHead[c]; i < F.kHead[c + 1]; i++) {
    const o = F.kItem[i] * 7, K = F.kSeg, ex = K[o + 2] - K[o], ez = K[o + 3] - K[o + 1], l = Math.sqrt(ex * ex + ez * ez);
    if (l < 1e-3) continue;
    const px = x - K[o], pz = z - K[o + 1], s = (px * ex + pz * ez) / l;
    if (s < 0 || s > l) continue;
    const d = (px * ez - pz * ex) / l;                      // in from the road's edge
    if (d < 0) continue;
    if (K[o + 6] === 0) { if (d < FACE) h = Math.min(h, (K[o + 4] + (K[o + 5] - K[o + 4]) * s / l) * d / FACE); continue; }
    if (d > CAP + FALL) continue;
    const top = K[o + 4] + (K[o + 5] - K[o + 4]) * s / l, r = d < FACE ? top * d / FACE : d < CAP ? top : top * (1 - (d - CAP) / FALL);
    if (r > h) h = r;
  }
  return h;
}

export function createPave(scene, world, { phone = false, shadows = true, stride = 1 } = {}) {
  if (!PAVE || !paveSquares().length) return null;
  const group = still(new THREE.Group()), near = phone ? NEAR_PHONE : NEAR, keys = paveSquares().map((k) => k.split('_').map(Number));
  group.name = 'pavements';
  scene.add(group);
  // every tile's place in one table, so the wheels find theirs by two divisions
  const sx0 = Math.min(...keys.map((k) => k[0])), sx1 = Math.max(...keys.map((k) => k[0])) + 1, sz0 = Math.min(...keys.map((k) => k[1])), sz1 = Math.max(...keys.map((k) => k[1])) + 1;
  const X0 = G0 + sx0 * S, Z0 = G0 + sz0 * S, NX = (sx1 - sx0) * 4, table = new Array(NX * (sz1 - sz0) * 4).fill(null), live = new Map(), easing = new Set();
  world.addBump({
    x0: X0, z0: Z0, x1: G0 + sx1 * S - 0.001, z1: G0 + sz1 * S - 0.001,
    at(x, z) {
      const a = Math.floor((x - X0) / TILE), b = Math.floor((z - Z0) / TILE), F = table[b * NX + a];
      return F === null ? 0 : F.k * feelAt(F, x - X0 - a * TILE, z - Z0 - b * TILE);
    },
  });
  const raw = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z), low = (x, z) => world.rawAt(x, z);
  let lastX = 1e9, lastZ = 1e9, again = 0, was = 0, at = null;
  function* build(k, e, sq, rec) {
    const M = material(phone);
    while (!M.ready) yield 'wait';
    if (!M.mat) return;
    if (M.tex && !M.sent) { M.sent = true; jobs.upload(M.tex); yield 'frame'; }
    // (its own ground alone: the next square's may still be on its way)
    const H = world.groundOf(e.x, e.z, TILE);
    let got = null;
    if (H) {
      const bytes = sq.view.buffer.slice(rec.at, rec.end), q = { kind: 'pave', bytes, H: H.H, hs: H.hs, hoff: H.hoff, ox: e.x, oz: e.z, stride };
      const a = askShape(q, [bytes, H.H.buffer]);
      while (a.got === undefined) { yield 'wait'; waitedOut(a); }
      got = a.got;
    }
    if (live.get(k) !== e) return;                                // (the car has gone on meanwhile)
    const inside = (at) => (x, z) => at(Math.min(e.x + TILE - 0.001, Math.max(e.x, x)), Math.min(e.z + TILE - 0.001, Math.max(e.z, z)));
    got ||= yield* tileSteps(readTile(sq.view, rec.at), e.x, e.z, inside(raw), THREE.ShapeUtils.triangulateShape, jobs.late, stride, inside(low));
    if (world.groundCuts) got.index = yield* offSteps(world.groundCuts(CELL), got.pos, got.index, e.x, e.z, TILE, () => jobs.late());      // (none up a tunnel's front wall)
    const geo = pieceOf(got), { feel } = got;
    if (live.get(k) !== e) { geo.dispose(); return; }             // (the car has gone on meanwhile)
    const m = new THREE.Mesh(geo, M.mat);
    m.name = 'pavement'; m.position.set(e.x, 0, e.z); m.receiveShadow = shadows; m.userData.within = near + TILE; m.userData.ahead = true;
    haze.inAside(m, false);
    group.add(m);
    e.mesh = m; e.feel = feel; table[e.cell] = feel;
    // (under the car's own wheels it comes up over a second, not at once)
    if (at && at.x > e.x - 4 && at.x < e.x + TILE + 4 && at.z > e.z - 4 && at.z < e.z + TILE + 4) easing.add(feel); else feel.k = 1;
  }
  return {
    // whether what lies within r of a point is laid and up (what is put down on a pavement and never asked again waits for that: src/world/riga/petals.js)
    laid(x, z, r) {
      if (world.paveOf(Math.floor((x - G0) / S), Math.floor((z - G0) / S)) === undefined) return false;
      for (const e of live.values()) if (x + r > e.x && x - r < e.x + TILE && z + r > e.z && z - r < e.z + TILE && (!e.mesh || e.feel.k < 1)) return false;
      return true;
    },
    info: () => { let tris = 0, n = 0; for (const e of live.values()) if (e.mesh) { n++; tris += e.mesh.geometry.index.count / 3; } return { tiles: live.size, built: n, tris, easing: easing.size, keys: [...live.keys()] }; },
    update(car) {
      if (!car) return;
      at = car;
      const now = performance.now(), dt = Math.min(0.1, (now - was) / 1000);
      was = now;
      for (const F of easing) { F.k = Math.min(1, F.k + dt); if (F.k === 1) easing.delete(F); }
      if (Math.abs(car.x - lastX) + Math.abs(car.z - lastZ) < 16 && (again === 0 || now < again)) return;
      lastX = car.x; lastZ = car.z; again = 0;
      if (car.x < X0 - near || car.z < Z0 - near || car.x > G0 + sx1 * S + near || car.z > G0 + sz1 * S + near) { if (live.size === 0) return; }
      for (const [sx, sz] of keys) {
        const x0 = G0 + sx * S, z0 = G0 + sz * S;
        if (Math.max(x0 - car.x, car.x - x0 - S, z0 - car.z, car.z - z0 - S) > near) continue;
        const sq = world.paveOf(sx, sz);
        if (sq === undefined) { again = now + 500; continue; }    // (its square still on its way)
        if (!sq) continue;
        for (const rec of sq.tiles) {
          const x = x0 + rec.tx * TILE, z = z0 + rec.tz * TILE, k = `${x}_${z}`;
          if (live.has(k)) continue;
          const dx = Math.max(x - car.x, 0, car.x - x - TILE), dz = Math.max(z - car.z, 0, car.z - z - TILE);
          if (dx * dx + dz * dz > near * near) continue;
          const e = { mesh: null, feel: null, x, z, cell: Math.round((z - Z0) / TILE) * NX + Math.round((x - X0) / TILE) };
          live.set(k, e);
          jobs.add(function* () { yield* build(k, e, sq, rec); }, 'pavements');
        }
      }
      for (const [k, e] of live) {
        if (Math.max(e.x - car.x, car.x - e.x - TILE, e.z - car.z, car.z - e.z - TILE) < near + 60) continue;
        live.delete(k);
        if (e.mesh) { group.remove(e.mesh); e.mesh.geometry.dispose(); table[e.cell] = null; easing.delete(e.feel); }
      }
    },
  };
}
