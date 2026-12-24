// Nuance for plain surfaces, at next to no cost (Martin, 16 Dec 2026: "if somethign is painted, then the initial versions
// are sometimes plain (liek big patch of one color without texture and nuance). is it possible to make sure that every new
// build tries to add the nuance BUT still maksing sure that its built light").
//
// A few small grain pictures shared by the whole game, each painted once the first time it is asked for: 128 pixels
// square, tiling, grey round the material's own colour (64 KB each on the card, with mipmaps 85). A surface keeps its
// colour (or its vertex colours) and is multiplied by the grain, laid in metres, so a wall of 30 m and a post of 1 m have
// the same grain size, and a model of many parts in one merged piece stays one piece:
//
//   import { grainy, metreUV } from './grain.js';
//   const mat = grainy(new THREE.MeshLambertMaterial({ color: 0xd8c8b8 }), 'plaster');
//   metreUV(geometry);                 // UVs in metres from each face's way (once, when the geometry is made)
//
// Kinds: 'plaster' (rendered walls), 'render' (the same, clean and new), 'concrete' (kerbs, slabs, pillars), 'metal' (painted steel, barriers, poles),
// 'wood' (planks, fences), 'stone' (paving, gravel, rock). The colour is lifted by the grain's mean, so the surface reads
// the colour it was given, as before, only with nuance in it.
//
// What it costs: no canvas per wall and nothing painted again, one more shader program for each kind of material that
// takes a map (a plain Lambert with vertex colours and a map is one program, whatever the grain), made ahead by the
// warmer like any other. Prefer one kind and one material for a whole place. A material whose code paints its own picture
// (painter, paintWall, pixelSheet) has its nuance there already; this is for the boxes and flat faces of a Parts or a
// hand-built model that would otherwise be one colour.
import * as THREE from 'three';

const SIZE = 128;
const KINDS = {
  //       metres a tile, how strong (0: flat, 1: full)
  plaster: { m: 2.4, k: 1 },
  render: { m: 1.6, k: 1 },                   // (clean new plaster: an even fine roughness, no spots, no stains; a house that is to look well kept)
  concrete: { m: 2.0, k: 1 },
  metal: { m: 1.2, k: 1 },
  wood: { m: 1.4, k: 1 },
  stone: { m: 1.0, k: 1 },
  brick: { m: 1.04, k: 1, px: 256 },          // (four bricks long, fourteen courses high: the hand-made places' walls, src/world/forge.js)
};
const made = new Map();

// value noise that tiles: a lattice of `n` cells each way, wrapped
function lattice(n, seed) {
  let s = seed >>> 0;
  const v = new Float32Array(n * n);
  for (let i = 0; i < v.length; i++) { s = (Math.imul(s, 1103515245) + 12345) >>> 0; v[i] = s / 4294967296; }
  return (x, y) => {           // x, y in 0..1
    const fx = x * n, fy = y * n, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = fx - x0, ty = fy - y0;
    const a = (i, j) => v[(((j % n) + n) % n) * n + (((i % n) + n) % n)];
    const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
    return (a(x0, y0) * (1 - sx) + a(x0 + 1, y0) * sx) * (1 - sy) + (a(x0, y0 + 1) * (1 - sx) + a(x0 + 1, y0 + 1) * sx) * sy;
  };
}

// one grain's brightness at u, v (0..1, tiling), about 0.75 to 1
function painter(kind) {
  const n2 = lattice(2, 11), n4 = lattice(4, 23), n8 = lattice(8, 37), n16 = lattice(16, 51), n32 = lattice(32, 67), n64 = lattice(64, 79);
  let s = 4099;
  const rnd = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296);
  switch (kind) {
    case 'plaster': return (u, v) => 0.9 + 0.05 * (n4(u, v) - 0.5) + 0.06 * (n16(u, v) - 0.5) + 0.06 * (n64(u, v) - 0.5) - 0.06 * Math.max(0, n2(u, v) - 0.6) * 2.5 - (rnd() < 0.012 ? 0.08 : 0);
    case 'render': return (u, v) => 0.945 + 0.02 * (n16(u, v) - 0.5) + 0.035 * (n64(u, v) - 0.5) + 0.03 * (rnd() - 0.5);
    case 'concrete': return (u, v) => 0.89 + 0.06 * (n8(u, v) - 0.5) + 0.08 * (n32(u, v) - 0.5) + 0.07 * (rnd() - 0.5) - (rnd() < 0.02 ? 0.14 : 0) - 0.07 * Math.max(0, n4(u, v) - 0.62) * 2.6;
    case 'metal': return (u, v) => 0.92 + 0.03 * (n32(u * 0.25, v) - 0.5) + 0.03 * (rnd() - 0.5) - 0.07 * Math.max(0, n4(u, v * 0.25) - 0.55) * 2.2 * (0.6 + 0.4 * n16(u, v));
    case 'wood': return (u, v) => { const g = Math.sin((v + 0.03 * n4(u, v)) * Math.PI * 2 * 9 + 3 * n8(u * 0.5, v)); return 0.88 + 0.05 * g + 0.05 * (n16(u * 0.25, v * 2) - 0.5) + 0.03 * (rnd() - 0.5) - 0.05 * Math.max(0, n2(u, v) - 0.6) * 2.5; };
    case 'brick': {
      const tone = Array.from({ length: 56 }, () => rnd());
      return (u, v) => {
        const y = v * 14, row = Math.floor(y), x = u * 4 + (row & 1) * 0.5, i = Math.floor(x), fx = (x - i) * 0.26, fy = (y - row) * 0.0743;
        const joint = Math.min(fx, 0.26 - fx, fy, 0.0743 - fy) < 0.0055;
        return joint ? 0.99 + 0.02 * (rnd() - 0.5) : 0.77 + 0.13 * tone[(row * 4 + (i & 3)) % 56] + 0.06 * (n64(u, v) - 0.5) + 0.05 * (rnd() - 0.5);
      };
    }
    default: return (u, v) => 0.86 + 0.1 * (n32(u, v) - 0.5) + 0.1 * (n64(u, v) - 0.5) + 0.08 * (rnd() - 0.5) - 0.05 * Math.max(0, n4(u, v) - 0.6) * 2.5;   // stone
  }
}

// the shared grain picture of a kind, and its mean brightness in linear light: { map, mean, metres }
export function grainMap(kind = 'plaster') {
  if (made.has(kind)) return made.get(kind);
  const spec = KINDS[kind] || KINDS.plaster, f = painter(kind), T = spec.px || SIZE;
  const cv = document.createElement('canvas');
  cv.width = cv.height = T;
  const cx = cv.getContext('2d'), im = cx.createImageData(T, T), d = im.data;
  let lin = 0;
  for (let y = 0; y < T; y++) {
    for (let x = 0; x < T; x++) {
      const g = Math.max(0, Math.min(1, 1 - (1 - f(x / T, y / T)) * spec.k)), b = Math.round(g * 255), i = (y * T + x) * 4;
      d[i] = b; d[i + 1] = b; d[i + 2] = Math.min(255, Math.round(b * 1.005)); d[i + 3] = 255;
      lin += Math.pow(b / 255, 2.2);
    }
  }
  cx.putImageData(im, 0, 0);
  const map = new THREE.CanvasTexture(cv);
  map.colorSpace = THREE.SRGBColorSpace; map.wrapS = map.wrapT = THREE.RepeatWrapping; map.anisotropy = 4;
  map.name = `grain ${kind}`;
  const out = { map, mean: lin / (T * T), metres: spec.m };
  made.set(kind, out);
  return out;
}

// a material given a grain: its map is the shared picture, its colour lifted so the surface reads as the colour it had.
// A material that has a map already is left as it is.
export function grainy(material, kind = 'plaster') {
  if (!material || material.map) return material;
  const g = grainMap(kind);
  material.map = g.map;
  material.color?.multiplyScalar(1 / g.mean);
  material.userData.grain = kind;
  material.needsUpdate = true;
  return material;
}

// UVs in metres for a geometry with no UVs of its own (boxes, extruded shapes, a merged Parts): each corner takes the two
// coordinates across the way its face looks, so every face has the grain at the same size whatever its shape.
// metres: how many metres one tile of the grain covers (the kind's own by default). Run it once, when the shape is made.
export function metreUV(geometry, kind = 'plaster', metres = (KINDS[kind] || KINDS.plaster).m) {
  const pos = geometry.attributes.position;
  if (!geometry.attributes.normal) geometry.computeVertexNormals();
  const nor = geometry.attributes.normal, n = pos.count, uv = new Float32Array(n * 2), k = 1 / metres;
  for (let i = 0; i < n; i++) {
    const ax = Math.abs(nor.getX(i)), ay = Math.abs(nor.getY(i)), az = Math.abs(nor.getZ(i));
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    if (ay >= ax && ay >= az) { uv[i * 2] = x * k; uv[i * 2 + 1] = z * k; }          // tops and floors
    else if (ax >= az) { uv[i * 2] = z * k; uv[i * 2 + 1] = y * k; }                  // faces looking along x
    else { uv[i * 2] = x * k; uv[i * 2 + 1] = y * k; }                                // faces looking along z
  }
  geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geometry;
}

// The grain multiplied over a material that has a painted picture of its own, where that picture is too coarse for the
// surface's size to carry a fine grain (a whole deck or yard painted on one canvas of a few pixels a metre: its stains,
// wheel paths and patches are in the paint, the grain at the scale of a step is this). ru, rv: how many tiles of the
// grain the picture's 0..1 covers each way (its size in metres over the kind's metres). One program for every material
// given the same kind this way (its key), the colour kept by the grain's mean, nothing painted or held more.
export function grainOver(material, kind = 'stone', ru = 1, rv = 1) {
  if (!material || !material.map) return material;
  const g = grainMap(kind);
  const U = { uGrainOver: { value: g.map }, uGrainRep: { value: new THREE.Vector2(ru, rv) }, uGrainK: { value: 1 / g.mean } };
  material.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D uGrainOver;\nuniform vec2 uGrainRep;\nuniform float uGrainK;')
      .replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_MAP\ndiffuseColor.rgb *= texture2D(uGrainOver, vMapUv * uGrainRep).rgb * uGrainK;\n#endif');
  };
  material.customProgramCacheKey = () => `grain-over-${kind}`;
  material.userData.grain = kind;
  return material;
}
