// A model's normals and colours in fewer bytes (Martin, 22 Dec 2026: "a thorough performance, hitch, smoothness, memory
// etc optimization in each city"). A normal is three floats, 12 bytes a corner, where four signed bytes say the same to a
// third of a degree, and a colour three floats where 16-bit steps show nothing the screen could. A Toomemägi lap on a phone
// held some 40 MB of such floats, on the page and again on the graphics card, and every one of them had to be sent there.
//
// Call it on a shape that is done: three.js reads both kinds the same way (getX and setXYZ turn them back), code that takes
// `attributes.normal.array` for floats does not. `fine`: 16 bits a normal, for smooth ground that mirrors flat light.
// The colours stay floats where one is over 1 (what glows) or where a city's pastel pass has yet to soften them
// (src/world/pastel.js looks for floats: not in Tartu).
import * as THREE from 'three';
import { pastel } from './pastel.js';
import { jobs } from '../jobs.js';

const floats = (a) => !!a && !a.isInterleavedBufferAttribute && a.itemSize === 3 && a.array instanceof Float32Array;
// (corners a to b of a list, each into four figures of its own: the hot loops, plain functions)
function packN(A, out, k, a, b) {
  for (let i = a, o = a * 4, p = a * 3; i < b; i++, o += 4, p += 3) { out[o] = Math.round(A[p] * k); out[o + 1] = Math.round(A[p + 1] * k); out[o + 2] = Math.round(A[p + 2] * k); }
}
function packC(A, out, a, b) {
  for (let i = a, o = a * 4, p = a * 3; i < b; i++, o += 4, p += 3) { out[o] = A[p] * 65535 + 0.5; out[o + 1] = A[p + 1] * 65535 + 0.5; out[o + 2] = A[p + 2] * 65535 + 0.5; }
}
function dim(A, n) { for (let i = 0; i < n; i++) if (!(A[i] <= 1 && A[i] >= 0)) return false; return true; }
const normalOf = (out) => new THREE.BufferAttribute(out, 4, true);
// (a list of its own with room for a fourth figure nobody reads: a colour of four figures would be another program, and one
// of three 16-bit ones lies across the card's 4-byte steps)
const colourOf = (out) => new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(out, 4), 3, 0, true);

export function slimNormals(geo, fine = false) {
  const a = geo?.attributes?.normal;
  if (!floats(a)) return geo;
  const out = new (fine ? Int16Array : Int8Array)(a.count * 4);
  packN(a.array, out, fine ? 32767 : 127, 0, a.count);
  geo.setAttribute('normal', normalOf(out));
  return geo;
}
export function slimColours(geo) {
  const a = geo?.attributes?.color;
  if (!floats(a) || pastel.city || !dim(a.array, a.count * 3)) return geo;
  const out = new Uint16Array(a.count * 4);
  packC(a.array, out, 0, a.count);
  geo.setAttribute('color', colourOf(out));
  return geo;
}
// the same straight from the longer lists a piece was gathered in (Parts, src/race/landmarks.js), n corners of them, in steps
// for the work queue: a street's merged piece was 20 ms in one go
const BLOCK = 16384;
export function* slimFrom(geo, N, C, n) {
  const nor = new Int8Array(n * 4), col = !pastel.city && dim(C, n * 3) ? new Uint16Array(n * 4) : null;
  for (let a = 0; a < n; a += BLOCK) {
    if (jobs.late()) yield;
    const b = Math.min(n, a + BLOCK);
    packN(N, nor, 127, a, b);
    if (col) packC(C, col, a, b);
  }
  geo.setAttribute('normal', normalOf(nor));
  geo.setAttribute('color', col ? colourOf(col) : new THREE.BufferAttribute(C.slice(0, n * 3), 3));
}
export const slim = (geo, fine = false) => slimColours(slimNormals(geo, fine));
// normals that all point straight up (flat paint, water, ground laid by hand), n corners of them
export function upNormals(n) {
  const a = new Int8Array(n * 4);
  for (let i = 1; i < a.length; i += 4) a[i] = 127;
  return new THREE.BufferAttribute(a, 4, true);
}
