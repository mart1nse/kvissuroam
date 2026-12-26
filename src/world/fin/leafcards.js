// What is drawn as pictures of leaves on small sheets: the creeper on the walls (creeper.js) and the stands of reeds in the shallows (shore.js) of
// Hämeenlinna and Helsinki. One picture made leaf by leaf in Blender (tools/fin/blender/creeper.py -> public/data/nature/creeper.webp), one material and one
// program for all of it; a wall or a stretch of shore is one merged piece of quads, 24 bytes a corner, made in the work queue. The wind that goes over the map
// (src/world/wind.js) moves each corner by as many metres as it says itself (`sway`), so nothing of it costs the page a frame.
import * as THREE from 'three';
import { WIND, WIND_GLSL } from '../wind.js';
import { treeTone } from '../realtrees.js';

// the picture's cells: column, row from the top, rows high
export const CELL = {
  ivy: [[0, 0, 1], [1, 0, 1]], ivyHang: [2, 0, 1], ivyTip: [3, 0, 1], russet: [[0, 1, 1], [1, 1, 1]], russetHang: [2, 1, 1], russetTip: [3, 1, 1],
  reeds: [0, 2, 2], straw: [1, 2, 2], mace: [2, 2, 2], herb: [3, 2, 2],
};
// (metres of a cell, as creeper.py has them)
export const SIZE = { reeds: [1.36, 2.72], straw: [1.36, 2.72], mace: [1.1, 2.2], herb: [1.06, 1.72] };

async function picture(url, from) {
  const file = await fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${url} ${r.status}`)))), list = [];
  for (let k = 0, y = 0; k < 7; y += 1024 >> k, k++) if (k >= from) list.push(createImageBitmap(file, 0, y, 1024 >> k, 1024 >> k, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  const levels = await Promise.all(list), t = new THREE.Texture(levels[0]);
  t.mipmaps = levels; t.generateMipmaps = false; t.flipY = false; t.premultiplyAlpha = false; t.name = 'creeper and reeds';
  t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true;
  t.userData.keepImage = true;             // (phonetex.js: its copies are its own)
  return t;
}

function material(map) {
  const m = new THREE.MeshLambertMaterial({ map, vertexColors: true, alphaTest: 0.5, side: THREE.DoubleSide });
  m.name = 'creeper and reeds'; m.userData.pastel = true; m.userData.shared = true;
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uWind = WIND;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\nattribute float aSway;\n${WIND_GLSL}`).replace('#include <begin_vertex>', `#include <begin_vertex>
      if (aSway > 0.0) {
        vec2 at = (modelMatrix * vec4(position, 1.0)).xz; float g = gustAt(at), ph = dot(at, vec2(0.9, 0.7)), z = uWind.z;
        transformed.xz += uWind.xy * aSway * (0.15 + 0.85 * g + (0.08 + 0.2 * g) * sin(z * 2.1 + ph)) + vec2(-uWind.y, uWind.x) * aSway * (0.1 + 0.12 * g) * sin(z * 3.3 + ph * 2.3);
        transformed.y -= aSway * 0.3 * g * g;
      }`);
    // (a colour goes to twice the picture's own; a sheet is lit alike from both its sides)
    sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb *= vColor.rgb * 2.0;').replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'));
  };
  m.customProgramCacheKey = () => 'leaf cards';
  return treeTone(m, 'leaf cards');
}

let made = null;
/** The one material, asked for once: { mat: null until its picture is here, ok: false should it not come }. `send` puts a picture on the card (sendTex). */
export function leafCards(phone, send) {
  if (made) return made;
  made = { mat: null, ok: true };
  if (typeof createImageBitmap !== 'function') { made.ok = false; return made; }
  picture(`${import.meta.env.BASE_URL}data/nature/creeper.webp`, phone ? 1 : 0).then((t) => { send?.(t); made.mat = material(t); }, (e) => { console.warn('creeper', e.message); made.ok = false; });
  return made;
}

const F = 6;                                         // (32-bit words a corner)
/** A piece being laid: quads, then `geometry()`. Places are metres from (ox, oz). */
export class Cards {
  constructor(ox, oz, room = 256) { this.ox = ox; this.oz = oz; this.n = 0; this.grow(room); this.lo = [1e9, 1e9, 1e9]; this.hi = [-1e9, -1e9, -1e9]; }
  grow(room) {
    const f = new Float32Array(room * 4 * F); if (this.f) f.set(this.f);
    this.f = f; this.s = new Uint16Array(f.buffer); this.b = new Uint8Array(f.buffer); this.i = new Int8Array(f.buffer); this.room = room;
  }
  // its middle, half its width as a vector, half its height as a vector, its cell, whether turned over, its face, its colour (1 = the picture's own is 128 a channel), the light at its foot and head, how far the
  // wind moves its foot and its head (m)
  quad(x, y, z, rx, ry, rz, ux, uy, uz, cell, flip, nx, ny, nz, r, g, b, lit0, lit1, sway0, sway1) {
    if (this.n === this.room) this.grow(this.room * 2);
    const { f, s, b: B, i: I, lo, hi } = this, E = 1.5 / 1024, u0 = cell[0] / 4 + E, u1 = (cell[0] + 1) / 4 - E, v1 = 1 - cell[1] / 4 - E, v0 = 1 - (cell[1] + cell[2]) / 4 + E;
    for (let k = 0; k < 4; k++) {
      const a = k & 1 ? 1 : -1, c = k & 2 ? 1 : -1, o = (this.n * 4 + k) * F, X = x + rx * a + ux * c, Y = y + ry * a + uy * c, Z = z + rz * a + uz * c, lit = c < 0 ? lit0 : lit1;
      f[o] = X; f[o + 1] = Y; f[o + 2] = Z;
      if (X < lo[0]) lo[0] = X; if (X > hi[0]) hi[0] = X; if (Y < lo[1]) lo[1] = Y; if (Y > hi[1]) hi[1] = Y; if (Z < lo[2]) lo[2] = Z; if (Z > hi[2]) hi[2] = Z;
      s[o * 2 + 6] = ((a < 0) !== flip ? u0 : u1) * 65535; s[o * 2 + 7] = (c < 0 ? v0 : v1) * 65535;
      I[o * 4 + 16] = nx * 127; I[o * 4 + 17] = ny * 127; I[o * 4 + 18] = nz * 127;
      B[o * 4 + 20] = Math.min(255, r * lit * 128); B[o * 4 + 21] = Math.min(255, g * lit * 128); B[o * 4 + 22] = Math.min(255, b * lit * 128); B[o * 4 + 23] = Math.min(255, (c < 0 ? sway0 : sway1) * 255);
    }
    this.n++;
  }
  geometry() {
    const g = new THREE.BufferGeometry(), n = this.n * 4, buf = this.f.buffer.slice(0, n * F * 4);
    // (a list a kind, each a multiple of four bytes a corner, as the cards take them)
    const pos = new Float32Array(n * 3), f = new Float32Array(buf), uv = new Uint16Array(n * 2), s = new Uint16Array(buf), nor = new Int8Array(n * 4), i8 = new Int8Array(buf), col = new Uint8Array(n * 4), u8 = new Uint8Array(buf), idx = n > 65535 ? new Uint32Array(this.n * 6) : new Uint16Array(this.n * 6);
    for (let k = 0; k < n; k++) {
      const o = k * F; pos[k * 3] = f[o]; pos[k * 3 + 1] = f[o + 1]; pos[k * 3 + 2] = f[o + 2]; uv[k * 2] = s[o * 2 + 6]; uv[k * 2 + 1] = s[o * 2 + 7];
      for (let q = 0; q < 4; q++) { nor[k * 4 + q] = i8[o * 4 + 16 + q]; col[k * 4 + q] = u8[o * 4 + 20 + q]; }
    }
    for (let k = 0; k < this.n; k++) { const o = k * 6, v = k * 4; idx[o] = v; idx[o + 1] = v + 1; idx[o + 2] = v + 3; idx[o + 3] = v; idx[o + 4] = v + 3; idx[o + 5] = v + 2; }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true));
    g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
    const ci = new THREE.InterleavedBuffer(col, 4);
    g.setAttribute('color', new THREE.InterleavedBufferAttribute(ci, 3, 0, true)); g.setAttribute('aSway', new THREE.InterleavedBufferAttribute(ci, 1, 3, true));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    const { lo, hi } = this; g.boundingBox = new THREE.Box3(new THREE.Vector3(...lo).addScalar(-0.3), new THREE.Vector3(...hi).addScalar(0.3)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); g.userData.boxed = true;
    return g;
  }
}
