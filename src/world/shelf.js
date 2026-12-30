// Many small lists of a place's pieces put on a few shared ones before they go to the card (phones; Martin, 30 Dec 2026: "iphone 13 restarts in
// riga. bikernieki rallycross and garage and spawn on main track").
//
// Each piece hands the card a list for its corners, one for its normals, its colours, its picture places and its triangles, and a piece of copies one more for their
// places. At Biķernieki a phone's card held 6,700 lists, 2,700 of them under 256 bytes, where Tartu's centre has 1,800: every one of them is an object of
// its own to an iPhone's driver, with room round it. Here pieces keep their shape, place and limits, and only where their numbers lie changes: a stretch of a list
// of 64 KB that small lists of the same sort share (a list of over 12 KB gains nothing by it and keeps its own), neighbours on the map together and what is drawn only near
// apart from what is seen from far, so that little goes to the card that no eye comes to. The card is told the same sorts of lists, so no program or kind of drawing is new.
//
// For what stands as long as the page does: one piece thrown away by itself would take its neighbours' numbers off the card. A piece whose corners are
// written again while driving stays out of it. `?shelf=0` without.
import * as THREE from 'three';
import { letGo } from './cardonly.js';
import { softPiece } from './pastel.js';

const OFF = typeof location !== 'undefined' && /[?&]shelf=0/.test(location.search), ROOM = 65536, SMALL = 12288, CELL = 160, plain = THREE.BufferAttribute.prototype.onUploadCallback;

const at = new THREE.Vector3();

// a stretch of a shared list, to whoever reads it an ordinary list of its own
class Slice extends THREE.InterleavedBufferAttribute {
  constructor(data, itemSize, first, inside, n, normalized) { super(data, itemSize, first * data.stride + inside, normalized); this.first = first; this.n = n; this.view = null; }
  get count() { return this.n; }
  get array() {
    if (!this.data.array) return (this.view = null);
    return (this.view ||= this.data.array.subarray(this.first * this.data.stride, (this.first + this.n) * this.data.stride));
  }
  getComponent(i, c) { const v = this.data.array[i * this.data.stride + this.offset + c]; return this.normalized ? THREE.MathUtils.denormalize(v, this.data.array) : v; }      // (three's asks `array`, which is this stretch alone here)
  get madeOf() { return this.data.madeOf; }
  get version() { return this.data.version; }
  get usage() { return this.data.usage; }
  addUpdateRange(a, n) { this.data.addUpdateRange(this.first * this.data.stride + a, n); }
  clearUpdateRanges() { this.data.clearUpdateRanges(); }
  onUpload(f) { this.data.onUpload(f); return this; }
}

const dataOf = (a) => (a.isInterleavedBufferAttribute ? a.data : a);
const may = (l) => !!l.array && !l.shelf && l.usage === THREE.StaticDrawUsage && l.version === 0 && (l.onUploadCallback === plain || l.onUploadCallback === letGo) && l.array.byteLength <= SMALL;

function join(lists, stride, each, goes) {
  let n = 0;
  for (const l of lists) n += l.array.length;
  const all = new lists[0].array.constructor(n), d = each ? new THREE.InstancedInterleavedBuffer(all, stride, each) : new THREE.InterleavedBuffer(all, stride), at = new Map();
  n = 0;
  for (const l of lists) { all.set(l.array, n); at.set(l, n / stride); n += l.array.length; }
  d.shelf = true;
  if (goes) d.onUpload(letGo);
  return [d, at];
}

// Takes a place's pieces in its group's stead (`add`), and lets them into the group on shelves: `yield* shelf.flush(MB)` once that many are waiting, `flush()` all.
// Off: the pieces go straight into the group.
export function createShelf(group, on) {
  if (!on || OFF) return { real: group, add: (...m) => group.add(...m), *flush() {} };
  let bin = [], held = 0;
  return {
    real: group,
    add(...m) { 
      for (const o of m) {
        const own = [];                                              // (the city's pastel pass softens a colour as its piece is added: here, while each list is its piece's own, not once they are shared)
        o.traverse((q) => { for (const a of [q.geometry?.attributes.color, q.instanceColor]) if (a && a.version === 0) own.push(a); });
        softPiece(o);
        for (const a of own) if (a.version) a.version = 0;            // (none of them has been to the card yet)
        bin.push(o);
        o.traverse((q) => { if (q.geometry) for (const a of Object.values(q.geometry.attributes)) held += a.array?.byteLength || 0; });
      }
    },
    *flush(least = 0) {
      if (!bin.length || held < least * 1048576) return;
      const take = bin.map((o) => {
        const s = o.boundingSphere || o.geometry?.boundingSphere, p = s ? at.copy(s.center).applyMatrix4(o.matrix) : at.set(0, 0, 0);
        return [o, Math.floor(p.x / CELL) * 65536 + Math.floor(p.z / CELL), o.userData.within < 100 ? 'near' : ''];
      }).sort((a, b) => a[1] - b[1]);
      bin = []; held = 0;
      const lists = new Map(), places = [], index = new Map(), shapes = new Set();       // sort of list -> the lists; [holder, name, list]; geometries once each
      const ask = (holder, name, a, reach) => {
        const l = dataOf(a), stride = l.stride || a.itemSize, each = l.isInstancedInterleavedBuffer || l.isInstancedBufferAttribute ? l.meshPerAttribute : 0;
        if (!may(l) || (stride * l.array.BYTES_PER_ELEMENT) % 4) return;
        const key = `${reach} ${l.array.constructor.name} ${stride} ${each} ${a.isFloat16BufferAttribute ? 'h' : ''} ${l.onUploadCallback === letGo}`;
        let s = lists.get(key);
        if (!s) lists.set(key, (s = { stride, each, all: new Set() }));
        s.all.add(l); places.push([holder, name, a]);
      };
      for (const [o, , reach] of take) o.traverse((m) => {
        const g = m.geometry;
        if (!g) return;
        if (m.isInstancedMesh) { if (m.instanceMatrix) ask(m, 'instanceMatrix', m.instanceMatrix, reach); if (m.instanceColor) ask(m, 'instanceColor', m.instanceColor, reach); }
        if (shapes.has(g)) return;
        shapes.add(g);
        const lent = m.userData.copies !== undefined;                 // (a plant's or a tuft's own shape is one list for all its copies already, here and elsewhere)
        for (const k in g.attributes) if (!lent || g.attributes[k].isInstancedBufferAttribute) ask(g.attributes, k, g.attributes[k], reach);
        const I = g.index;
        if (lent || !I || !may(I) || m.userData.cut || g.groups.length) return;
        const key = `${reach} ${I.array.constructor.name} ${I.onUploadCallback === letGo}`;
        let s = index.get(key);
        if (!s) index.set(key, (s = new Map()));
        if (!s.has(I)) s.set(I, []);
        s.get(I).push(g);
      });
      yield;
      const found = new Map();                                       // list -> [the shared one, where in it]
      for (const s of lists.values()) {
        let some = [], n = 0;
        const put = () => { if (some.length > 1) { const [d, at] = join(some, s.stride, s.each, some[0].onUploadCallback === letGo); for (const l of some) found.set(l, [d, at.get(l)]); } some = []; n = 0; };
        for (const l of s.all) { if (n && n + l.array.byteLength > ROOM) { put(); yield; } some.push(l); n += l.array.byteLength; }
        put();
        yield;
      }
      for (const [holder, name, a] of places) {
        const l = dataOf(a), f = found.get(l);
        if (!f) continue;
        const inside = a.isInterleavedBufferAttribute ? a.offset : 0, stride = l.stride || a.itemSize, one = new Slice(f[0], a.itemSize, f[1], inside, l.array.length / stride, a.normalized);
        if (a.gpuType !== undefined) one.gpuType = a.gpuType;
        if (a.isFloat16BufferAttribute) one.isFloat16BufferAttribute = f[0].isFloat16BufferAttribute = true;
        holder[name] = one;
      }
      yield;
      for (const s of index.values()) {
        let some = [], n = 0;
        const put = () => {
          if (some.length > 1) {
            const all = new some[0].array.constructor(n), I = new THREE.BufferAttribute(all, 1);
            I.shelf = true;
            if (some[0].onUploadCallback === letGo) I.onUpload(letGo);
            let at = 0;
            for (const l of some) {
              all.set(l.array, at);
              for (const g of s.get(l)) {
                const { start, count } = g.drawRange;
                if (!g.boundingBox) g.computeBoundingBox();
                g.userData.box ||= g.boundingBox;                     // (it draws a part of a shared list: src/occlude.js)
                g.setIndex(I); g.setDrawRange(at + start, Math.min(count, l.count - start));
              }
              at += l.count + (l.count & 1);                          // (begins on a whole four bytes, as Apple's cards want)
            }
          }
          some = []; n = 0;
        };
        for (const l of s.keys()) { if (n && (n + l.count) * l.array.BYTES_PER_ELEMENT > ROOM) { put(); yield; } some.push(l); n += l.count + (l.count & 1); }
        put();
        yield;
      }
      for (const [o] of take) group.add(o);
      yield;
    },
  };
}
