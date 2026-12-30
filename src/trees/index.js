// The trees of the new look (NEW_TREES in src/city.js; Martin, 24 Dec 2026, for Helsinki: "Research tree types and bushes, feel fre to
// reinvent them to make it phtoorealistic. Rays coming trhough small gaps between the leaves and painting the shadows ion the ground").
// Each kind's sprays are drawn leaf by leaf and its crown grown twig by twig in Blender and Python (tools/trees/), a file a kind;
// here they are unpacked by a worker, get their material (skin.js, light.js), their far views (views.js) and their shadow
// (shade.js), and are handed to the map with the same names the painted trees have (src/world/realtrees.js createRealTrees), so all
// that sets trees asks nothing new. A phone and the lower levels take the lighter files (`-s`: half the picture, two fifths of the triangles),
// and its far views are 96 px high for 128, 64 on an iPhone short of memory (`tight`: 20 MB less on its card).
import * as THREE from 'three';
import { DATA, TALLINN, HML, RIGA, EE_MORE } from '../city.js';
import { cardOnlyAttrs, cardOnlyLevels, letGo } from '../world/cardonly.js';
import { GREAT_ON, KINDS, OLD_TREES, greatAt, leavesOf } from './kinds.js';
import { SUN } from './light.js';
import { skin, skinDepth } from './skin.js';
import { viewMaker, viewsMaterial, viewsGeometry } from './views.js';
import { shadeSet } from './shade.js';
import { lumpGeometry, bushGeometry } from './bushes.js';

const FILES = 'data/trees/';
let ready = null, got = null, oldBark = null, giveUp = null, phone = false, far = 128, sunFrom = null;

function texture(levels, kind, name, aniso) {
  const L = levels, F = kind === 'bc5' ? THREE.RED_GREEN_RGTC2_Format : kind === 'eac' ? THREE.RG11_EAC_Format : THREE.RGFormat;
  const t = kind ? new THREE.CompressedTexture(L, L[0].width, L[0].height, F, THREE.UnsignedByteType) : new THREE.DataTexture(L[0].data, L[0].width, L[0].height, F, THREE.UnsignedByteType);
  if (!kind) t.mipmaps = L;
  t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.flipY = false; t.unpackAlignment = 1;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.wrapS = THREE.ClampToEdgeWrapping; t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso;      // (up the stem the bark repeats)
  t.name = name; t.needsUpdate = true;
  return cardOnlyLevels(t);
}
function geometry(m, big) {
  const g = new THREE.BufferGeometry(), at = (name, list, size) => g.setAttribute(name, new THREE.BufferAttribute(list, size, true));
  at('position', new Int16Array(m.pos), 4); at('normal', new Int8Array(m.nor), 4); at('uv', new Uint16Array(m.uv), 2); at('la', new Uint8Array(m.la), 4); at('lb', new Uint8Array(m.lb), 4);
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(m.idx), 1));
  // (three.js reads the places as they are kept, -1 to 1: its box is told in the tree's own measure)
  const p = g.attributes.position, box = new THREE.Box3(), v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) box.expandByPoint(v.set(p.getX(i), p.getY(i), p.getZ(i)).multiplyScalar(big));
  g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); g.userData.boxed = true;
  return g;
}

// The spruce whose boughs would reach over the Pirita-Kose lap's road (scenery.js ROADSIDE, Tallinn; Martin, 28 Nov 2026: "make the
// branches start a bit higher up and perhaps more reduced on the side of the road"): the spruce's own shape without its lowest
// boughs, those towards the road (its +x) two fifths as long. Made once from the spruce before the card has it; its far views and
// its shadow are taken of it like any kind's.
const ROADSIDE = 6, BARE_TO = 0.33, SHORT = 0.4;
const kindBy = (id) => KINDS[id] || KINDS[4];
function byRoad(f) {
  const g = f.geo, p = g.attributes.position.array.slice(), lb = g.attributes.lb.array, old = g.index.array, idx = [], out = new THREE.BufferGeometry();
  // (a bough's height in the tree, a dry stub's as a negative: skin.js)
  const mark = (i) => (lb[i * 4 + 3] - 128) / 127, gone = (i) => { const m = mark(i); return m > 0 ? m < BARE_TO : m < 0 && -m > BARE_TO; };
  for (let i = 0; i < old.length; i += 3) if (!gone(old[i])) idx.push(old[i], old[i + 1], old[i + 2]);
  for (let i = 0; i < p.length / 4; i++) if (mark(i) > 0 && p[i * 4] > 0) p[i * 4] = Math.round(p[i * 4] * SHORT);
  for (const k of ['normal', 'uv', 'la', 'lb']) out.setAttribute(k, g.attributes[k]);
  out.setAttribute('position', new THREE.BufferAttribute(p, 4, true)); out.setIndex(new THREE.BufferAttribute(new Uint16Array(idx), 1));
  out.boundingBox = g.boundingBox; out.boundingSphere = g.boundingSphere; out.userData.boxed = true;
  return { ...f, geo: out, wood: false };
}

// Asked for as the page starts, so the files are on their way while the map is read. sun: the way to the sun over the map (a vector that
// stays; its length does not matter)
export function loadTrees(renderer, { small = false, tight = false, sun = null, only = null, base = null } = {}) {
  phone = small; far = tight ? 64 : small ? 96 : 128; sunFrom = sun; if (sun) SUN.value.copy(sun).normalize();
  if (typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined') return (ready = Promise.resolve(null));
  const has = (k) => renderer.extensions.has(k), pack = has('EXT_texture_compression_rgtc') ? 'bc5' : has('WEBGL_compressed_texture_etc') ? 'eac' : '';
  const dir = base ?? (DATA.replace(/data\/.*$/, '') + FILES), wants = (k) => !only || only.includes(+k) || only.some((o) => KINDS[o].leaves === +k), ids = Object.keys(KINDS).filter((k) => wants(k) && (KINDS[k].bloom || KINDS[k].riga ? RIGA || only : KINDS[k].old ? (OLD_TREES && (+k < 22 || GREAT_ON)) || only : OPEN_ON || +k < 10)), url = (id) => `${dir}${KINDS[id].file}${small ? '-s' : ''}.bin`;
  ready = new Promise((ok) => {
    const files = {}, left = new Set(ids), hands = Array.from({ length: Math.min(small ? 2 : 3, ids.length) }, () => new Worker(new URL('./trees.worker.js', import.meta.url), { type: 'module' }));
    const end = (v) => { for (const w of hands) w.terminate(); ok(v); };
    giveUp = () => end(null);
    ids.forEach((id, i) => hands[i % hands.length].postMessage({ url: url(id), kind: pack }));
    const bark = `${dir}old-bark${small ? '-s' : ''}.bin`; if (OLD_TREES) { left.add(bark); hands[0].postMessage({ url: bark, kind: pack }); }      // (one bark for all the old ones)
    for (const w of hands) {
      w.onmessage = ({ data: m }) => {
        if (m.error) { console.warn('trees:', m.error, '(the painted trees instead)'); end(null); return; }
        if (m.url === bark) {
          const pic = (l, what, a) => { const t = texture(l, pack, `old bark: ${what}`, a); t.wrapS = THREE.RepeatWrapping; return { value: t }; };
          oldBark = { a: pic(m.a, 'height and tone', small ? 2 : 4), b: pic(m.b, 'lichen and moss', small ? 1 : 2), size: m.head.size };
          left.delete(bark); if (!left.size) done(); return;
        }
        const id = ids.find((k) => url(k) === m.url), name = KINDS[id].file, h = m.head;
        files[id] = { ...h, geo: geometry(m.lists, h.big) };
        if (m.a) { files[id].a = { value: texture(m.a, pack, `${name}: cover and light`, small ? 2 : 4) }; files[id].b = { value: texture(m.b, pack, `${name}: tone and tilt`, small ? 1 : 2) }; }
        left.delete(id); if (!left.size) done();
      };
      w.onerror = (e) => { console.warn('trees: no worker', e.message); end(null); };
    }
    const done = () => {
        for (const k of ids) { const from = files[KINDS[k].leaves]; if (from) { files[k].a = from.a; files[k].b = from.b; } }      // (an open form wears its kind's leaves)
        if (RIGA && files[24] && files[5]) { files[5] = files[24]; delete files[24]; }      // (Riga's plain pine has a few sprays before its stem: kinds.js)
        if (TALLINN && files[4]) files[ROADSIDE] = byRoad(files[16] || files[4]);      // (of the fuller spruce: the road's side is the one we look at)
        end(files);
    };
  }).then((v) => (got = v));
  return ready;
}
// All else a start needs is in: `ms` more for the trees, then the painted ones stand there. On a line too slow for their files, or with one that never
// comes, the loading bar would stand still for good and after 45 s say that the map is not coming (`node tools/trees/late-test.mjs`).
export async function treesBy(ms) {
  const late = setTimeout(() => { if (!got && giveUp) { console.warn(`trees: their files were not here ${ms / 1000} s after the map (the painted trees instead)`); giveUp(); } }, ms);
  await ready;
  clearTimeout(late);
}

// Hämeenlinna's trees come from the laser scan without their kind (a broad leaf or a needle, how high and how wide): the broad ones are
// shared out here as Finnish towns plant and grow them, each tree by its own place, six in ten as most of those round it are. And none
// is narrower for its height than its kind grows: the scan tells crowns that touch apart too thin, and a spruce of 18 m stood 3 m wide,
// a pole. Written into the tree's own record, so its near form, its far one, its shadow and its sun ray agree.
const LEAST = { 0: 0.46, 1: 0.36, 2: 0.60, 3: 0.32, 4: 0.30, 5: 0.29, 7: 0.50, 8: 0.50, 9: 0.50, 20: 0.62, 21: 0.72 };
const part = (x) => { const f = Math.abs(Math.sin(x) * 43758.5453); return f - Math.floor(f); };
// (deep: how many rows into a wood the tree stands, 0 at its edge or in the open: scenery.js treeDepths)
export function kindOf(type, rec, o, deep = 0) {
  const x = rec[o], z = rec[o + 2], h = rec[o + 3], wide = rec[o + 4], own = part(x * 12.9898 + z * 78.233);
  if (rec[o + 5] < 16) {
    const pick = part(x * 3.71 + z * 9.13) < 0.6 ? part(Math.floor(x / 42) * 12.99 + Math.floor(z / 42) * 78.23) : own;
    if (type === 0) type = wide < 4.2 && h < 9 ? (pick < 0.62 ? 8 : 1) : pick < 0.44 ? 0 : pick < 0.72 ? 7 : pick < 0.86 ? 9 : 3;
    else if (type === 2) type = pick < 0.40 ? 2 : pick < 0.66 ? 0 : pick < 0.86 ? 7 : 9;
    else if (type === 3) type = pick < 0.55 ? 3 : 1;
    rec[o + 5] = 16 + type;
  }
  const great = OLD_TREES && greatAt(x, z); if (great) { rec[o + 3] = Math.max(h, 23 + 3 * own); rec[o + 4] = 16.5 + 2.5 * own; return great; }
  const age = deep ? 0 : oldOf(type, x, z, h, wide);
  rec[o + 4] = age ? Math.max(wide, Math.min(15, h * (0.62 + 0.14 * own))) : Math.max(wide, Math.min(13, h * (LEAST[type] || 0.3) * (0.88 + 0.28 * own)));
  return age || openOf(type, x, z);
}
// Which trees stand open, their boughs to be seen (kinds.js): so many of a kind, half of them told by the 38 m they stand in, so a street has
// some side by side and the next has none. The elms of a map are its alders, ashes and willows too: some are ashes. Told anew
// from the tree's place each time, the record says its kind as before. `?opentrees=0` none.
const OPEN = { 0: [11, 0.45], 1: [12, 0.50], 2: [13, 0.62], 7: [14, 0.42], 9: [10, 0.50] };
// And the pines and spruces with more leaves before their stems (kinds.js): a third of the pines and half the spruces (a spruce has boughs all the way, so
// its stem as a line to the top was the plainer to see), each told by its own place, so one stands among others and no stand is all of a sort.
const FULL = { 4: [16, 0.5], 5: [15, 0.34] };
const OPEN_ON = !/[?&]opentrees=0/.test(typeof location === 'undefined' ? '' : location.search);
function openOf(type, x, z) {
  const full = OPEN_ON && FULL[type]; if (full) return part(x * 5.31 + z * 11.7 + type) < full[1] ? full[0] : type;
  const o = OPEN_ON && OPEN[type]; if (!o) return type;
  const u = part(x * 7.13 + z * 3.97) < 0.5 ? part(Math.floor(x / 38) * 41.3 + Math.floor(z / 38) * 17.9 + type) : part(x * 5.31 + z * 11.7 + type);
  return u < o[1] ? o[0] : type;
}

// And which are very old ones (kinds.js OLD_TREES): of the limes, oaks, maples and elms that stand high and wide, as they do in the parks and along the avenues, most. A
// crown that has had room for a hundred years is wider than the scan saw it among its neighbours, so over an avenue they meet. The stem a car meets goes by the
// height alone (src/world/data.js), as before. Hämeenlinna's scan has every crown some two thirds as wide as it is (LEAST above).
const AGED = { 0: 17, 9: 17, 2: 18, 7: 19 }, TALL = HML ? 18.5 : EE_MORE ? 17 : 16.5, BROAD = HML ? 5.9 : EE_MORE ? 10 : 8.6;      // (one tree in some forty, as in Helsinki)
function oldOf(type, x, z, h, wide) {
  const old = OLD_TREES && AGED[type];
  return old && h > TALL && wide > BROAD && part(x * 9.17 + z * 6.41 + type) < 0.8 ? old : 0;
}

// (the same names as createRealTrees gives: src/world/realtrees.js)
export function createNewTrees(renderer, { lod = 90 } = {}) {
  if (!got) return null;
  const shared = { uTime: { value: 0 }, uLod: { value: lod } }, species = {}, young = {}, quad = viewsGeometry();
  const maker = viewMaker(renderer, far, Object.keys(got).filter((id) => !got[kindBy(id).as]).length), shades = shadeSet(renderer, phone);
  for (const id in got) {
    const k = kindBy(id), g = got[id], pics = { a: g.a, b: g.b }, half = Math.min(0.75, g.half * 1.04), o = { big: g.big, size: g.size, bark: oldBark };
    const same = species[k.as], layer = same ? same.layer : maker.make(k, g.geo, pics, g.big, half);      // (the greatest have the very old ones' crown, and so their far views and their shadow)
    species[id] = {
      ...same, layer, near: g.geo, stem: g.stem,
      nearMat: skin(k, pics, shared, { ...o, lod: 1, wood: g.wood }), soloMat: skin(k, pics, shared, { ...o, lod: 0 }), soloDepth: skinDepth(g.a.value, g.big),
      ...(same ? null : shades.add({ geo: g.geo, pic: g.a.value, big: g.big, half, wide: g.C / g.H, name: k.file, tall: g.H, thin: k.fleck, leaves: leavesOf(id) })),
    };
    // (the lists the card has: a phone's page lets its own copies go)
    cardOnlyAttrs(g.geo, ['normal', 'uv', 'la', 'lb']); if (g.geo.index) g.geo.index.onUpload(function () { if (phone) letGo.call(this); });
  }
  const views = maker.done(); shades.done();
  let lumpGeo = null, bushGeo = null;
  const low = (id) => {
    const sp = species[id]; if (!sp) return null;
    if (!sp.bushMat) { sp.bushMat = skin(KINDS[id], { a: got[id].a, b: got[id].b }, shared, { lod: 0, big: 1, size: got[id].size, bark: oldBark }); Object.defineProperty(sp.bushMat.userData, 'depth', { value: skinDepth(got[id].a.value) }); }      // (not listed: a material's copy writes its notes out as text)
    return sp.bushMat;
  };
  return {
    species, casts: species, views, imp: true, vary: kindOf, oneFar: { geometry: quad, material: viewsMaterial(views, shared) },      // (a map square's far trees, all kinds in one piece)
     leafy: phone ? 45 : 72,      // (how far the near form goes at most: its far one is a sharper picture than the painted trees' was)
    bush: () => { const m = new THREE.Mesh((bushGeo ||= bushGeometry()), low(8)); m.customDepthMaterial = m.material.userData.depth; return m; }, lump: () => ({ geometry: (lumpGeo ||= lumpGeometry()), material: low(0) }),
    // a young tree in a wood: its kind's far views at every distance (two triangles)
    sapling: (id) => species[id] && { geometry: quad, material: (young[id] ||= viewsMaterial(views, shared, species[id].layer)) },
    update(t) {
      shared.uTime.value = t;
      if (!sunFrom) return;
      SUN.value.copy(sunFrom).normalize();
      shades.look();
    },
    setLod(m) { shared.uLod.value = m; },
  };
}

// The painted trees (src/world/realtrees.js) under the new rays: what each kind throws, as the sun sees it, taken from its own model as the new trees' is, so
// their shade has gaps and flecks of sun too and a ray through them ends on its patch. Estonia's cities have them so (Martin, 25 Dec 2026: "switch live the new
// clouds adn sun rays look in current live worlds"), and a page of the other cities whose new trees did not come. sun: the way to the sun over the map, a vector
// that stays. The far trees go on wearing their own pictures: `casts` is asked by what throws the shade alone.
const PAINTED = { 0: [15, 9], 1: [16, 9], 2: [14, 11], 3: [22, 6], 4: [18, 7], 5: [20, 8] };      // (how high and how wide a tree of each kind mostly is, m)
export function shadePainted(renderer, trees, { small = false, sun }) {
  const toSun = () => SUN.value.copy(sun).normalize(), was = trees.update;
  toSun();
  const shades = shadeSet(renderer, small);
  trees.casts = {};
  for (const id in trees.species) {
    const sp = trees.species[id], k = kindBy(id), [H, C] = PAINTED[id] || PAINTED[4];
    trees.casts[id] = shades.add({ geo: sp.near, pic: sp.nearMat.map, half: sp.half, wide: C / H, name: `${k.file}, painted`, tall: H, thin: k.fleck, leaves: leavesOf(id), painted: true });
  }
  shades.done();
  trees.update = (t) => { was(t); toSun(); shades.look(); };
}
