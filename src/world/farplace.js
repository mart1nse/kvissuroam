// A big hand-made place that rests while the car is far away (Martin, 23 Dec 2026, picking from the ideas of Pärnu's optimization:
// "Do 1 2 3 4 5 6 7 8 10"; phones, `?farplace=0` without). The Audru circuit, its pits and its paddock stood in the scene for the
// whole visit once the car had been there, some 25 MB on a phone's graphics card and as much on its page where nothing had been
// drawn yet, in the middle of the town 3 km off, where a phone is nearest its limit.
//
// So past OUT m from the place, for some seconds, its groups go out of the scene and its shapes off the card; and within BACK m,
// or as the car is put there, they come back as anything new does, through the warmer, the haze still before them.
//  - A shape comes back from the numbers the page has. What the page let go of once it was on the card (`cardOnly`) has been put
//    aside as a Blob: the browser keeps those outside the page, and gives them back in some milliseconds.
//  - Only what is drawn: the walls, kerbs, cones and huts a car meets are the world's own and stay as they are, and a list written
//    while somebody drives (tyres shoved about, cones, the huts' pieces) stays on the page with whatever is written meanwhile.
//  - A shape whose numbers are nowhere but on the card stays there.
//
//   farPlace(group)                                   where the place makes a group (before anything is added to it)
//   const far = createFarPlace(scene, { x, z })       update(car) with the places; at(pose) as the car is put somewhere
import { jobs } from '../jobs.js';
import { warm } from '../warm.js';
import { asideOf, keepAside, letGo } from './cardonly.js';

const OUT = 2300, BACK = 1800, WAIT = 8000;
let on = false;
export function setFarPlaces(v) { on = !!v && !/[?&]farplace=0/.test(location.search); }

const groups = [];
export function farPlace(group) {
  if (!on || groups.includes(group)) return group;
  groups.push(group);
  group.addEventListener('childadded', (e) => e.child.traverse((o) => { if (o.geometry?.attributes) keepAside(o.geometry); }));
  return group;
}

const listsOf = (g) => [...Object.values(g.attributes), g.index].filter(Boolean).map((a) => (a.isInterleavedBufferAttribute ? a.data : a));
function shapesOf(group) { const s = new Set(); group.traverse((o) => { if (o.geometry?.attributes?.position) s.add(o.geometry); }); return s; }
// one shape off the card: true when it could go
function rest(g) {
  const l = listsOf(g);
  for (const a of l) if (a.array === null && !asideOf(a)?.blob) return false;
  if (g.boundingSphere === null) g.computeBoundingSphere();
  for (const a of l) if (a.array !== null && a.onUploadCallback === letGo && asideOf(a)) letGo.call(a);
  g.dispose();
  return true;
}

export function createFarPlace(scene, { x, z }) {
  if (!on) return null;
  let state = 'here', since = 0;                             // here, going, away, coming
  const own = [];                                            // the groups taken out
  function* go() {
    for (const g of groups) if (g.parent === scene && g.children.length) { scene.remove(g); own.push(g); }
    yield;
    // (a shape that something else in the scene is drawn from too stays: a bush of the kits)
    const pics = new Set(), others = new Set();
    scene.traverse((o) => { if (o.geometry?.attributes) others.add(o.geometry); for (const m of [o.material].flat()) if (m?.map) others.add(m.map); });
    yield;
    for (const group of own) {
      for (const g of shapesOf(group)) { if (!others.has(g)) rest(g); if (jobs.late()) yield; }
      group.traverse((o) => {
        if (o.isInstancedMesh) o.dispose();
        // (a page of Blender's units, blend.js: its picture packed for the card, whose numbers the page has)
        for (const m of [o.material].flat()) if (m?.map?.isCompressedTexture && m.map.mipmaps?.[0]?.data) pics.add(m.map);
      });
      yield;
    }
    for (const t of pics) if (!others.has(t)) t.dispose();
    state = 'away';
  }
  function* come() {
    while (state === 'going') yield 'wait';
    state = 'coming';
    for (const group of own.splice(0)) {
      const want = new Set();
      for (const g of shapesOf(group)) for (const a of listsOf(g)) if (a.array === null && asideOf(a)?.blob) want.add(a);
      let left = want.size;
      for (const a of want) {
        const k = asideOf(a);
        k.blob.arrayBuffer().then((b) => { a.array = new k.of(b); }, (err) => console.warn('farplace', err?.message || err)).finally(() => { left--; });
      }
      while (left > 0) yield 'wait';
      // (a shape whose numbers could not be read again is left out: better a gap than a page that stops)
      group.traverse((o) => { if (o.geometry?.attributes?.position && listsOf(o.geometry).some((a) => a.array === null && want.has(a))) o.visible = false; });
      warm.forget(group);
      warm.scope(() => scene.add(group));
      yield;
    }
    state = 'here';
  }
  const near = (p, r) => (p.x - x) * (p.x - x) + (p.z - z) * (p.z - z) < r * r;
  let asked = false;
  return {
    info: () => ({ state, groups: groups.map((g) => [g.name, g.parent === scene]) }),
    at(p) { if ((state === 'away' || state === 'going') && !asked && near(p, BACK)) { asked = true; jobs.add(come, 'a far place back'); } },
    update(car) {
      if (!car) return;
      if (state === 'here') {
        asked = false;
        if (near(car, OUT) || !groups.length) { since = 0; return; }
        since ||= performance.now();
        if (performance.now() - since < WAIT) return;
        since = 0; state = 'going';
        jobs.add(go, 'a far place resting');
      } else this.at(car);
    },
  };
}
