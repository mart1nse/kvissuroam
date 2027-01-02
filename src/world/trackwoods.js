// Rapla's wood floor along the other cities' laps (the richer look, ?rich=1). Martin, 16 Dec 2026: "the nice rapla grass to
// velodrome and new trees and undergrowth to the forest parts of the race track would be doable without much cost on perf
// etc?", then "possible to preload when city is being loaded as the racetrack is one potential option the player is going
// to? ... waiting 2 sec more behind the loading bar is better than issue later on" (Pirita-Kose), and that evening "could
// you add the beautiful undergrowth layer that we added to rapla and pirita kose, also to: tartu toomemägi and majoraadi
// and ülenurma sides and ends of airstrip. tallinn velodrome. pärnu both tracks aswell".
//
// The laps' own trees stay as they are; under them the floor of src/world/rpl/woodfloor.js: bilberry, ferns, scrub, fallen
// logs and the needle litter over the air photo, in communities that come and go, the litter carried out over the open
// ground to the track near a wood; and young spruces and birches between
// the stems near the lap, as Rapla's undergrowth.js has them.
//
// All of it is made once, at the page's start, while the garage is up: where the woods are and how high their ground is
// were read once from the map squares' files (tools/race/track-woods.py: <city data>/<area>-woods.png and .json), fetched
// behind the loading bar, and nothing of it is built, loaded or let go while lapping. Each kind is in pieces of 128 m
// squares drawn only near the camera (`userData.within`: 60 to 120 m, a phone's two thirds), none in the looks the car's
// paint mirrors. A phone has a plant where a computer has three; an iPhone or a phone under 6 GB (`tightPhone`) has the
// floor's picture and the young trees only. The ground's program reads one floor mask (WOOD in src/world/terrain.js): the
// area nearest the car puts its own there (a uniform's value, no program). `?woodfloor=0` none.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { nearby, haze } from '../still.js';
import { RICH_TALLINN, RICH_TARTU, RICH_AUDRU, RAPLA, HML, HEL, RIGA, BORN_NEW, VANTAA, RICH_LOOK, TOOME_PREVIEW, VANAMOISA } from '../city.js';
import { realTreeKit } from './scenery.js';
import { buildWoodFloor } from './rpl/woodfloor.js';
import { WOOD } from './terrain.js';
import { copies } from './packcopies.js';
import { parts } from '../cities/parts.js';
import PIRITA from '../race/pirita.json';
import VELO from '../race/velopath.json';
import TOOME from '../race/track.json';
import RAADI from '../race/raadi.json';
import AUDRU from '../race/audru.json';
import AUDRURX from '../race/audrurx.json';
import DRAG from '../race/dragpath.json';
import ERMLAND from '../race/ermland.json';
import VANA from '../race/vanamoisa.json';
import AHVENISTO from '../race/ahvenisto.json';
import THUNDER from '../race/thunder.json';

// each city's areas: the laps, and how far from a wood the litter goes over open ground. Tartu's drag strip has no wood
// within 180 m: its area is the open field's litter alone (the mask's blue, near every lap; Martin, 17 Dec 2026: "ülenurma
// and some audru parts did not get the littering ... is there some other nice litter types that could exist also on open
// grass fields?")
// And the big map's named spots no lap's area covers (Martin, 17 Dec 2026: "adding the nice grass with litter to the grass
// around all the spawn spot on every map"): an area round one point each, its floor's mask alone, no plants (the field's
// litter round the spot, the wood's under any wood near it). Their places as the big map has them (src/world/spots.js,
// tln/spots.js, prn/spots.js, rpl/spots.js); keep in step with SPOTS in tools/race/track-woods.py, which bakes them.
// And the ERM jump's landing ground west of the roof, out over the pit and up its banks (Martin, 17 Dec 2026: "the whole
// erm jump landing area ... could use the undergrowth and nice grass. extra important that loading is done perhaps already
// in advance and memory is not going over board on phones"): an area of its own with plants, built in the garage as the laps'.
const SPOTS = {
  tartu: { erm: [3426.2, 749.1], tigutorn: [2167, 3127], vaksal: [534.8, 3560.6], kaarsild: [1580.8, 2787.7], tamme: [985.4, 4463.1], lodjakoda: [880.4, 1655], pauluse: [1101.5, 3837], tagurpidi: [2517.5, 1308.5] },
  tallinn: { oldtown: [-5694, 2905], lennusadam: [-6098, 1238], kadriorg: [-3060, 2790.5], lauluvaljak: [-2135, 2124], teletorn: [2274, -1130], airport: [-2650, 5395], kopli: [-9526, 22.2], nomme: [-9157.8, 8413.2], fkkart: [-12498.7, 6370.1], linnahall: [-5238.9, 1863.2], tartumnt: [-4618, 3460] },
  parnu: { prnmud: [2726.5, 3051], endla: [2729.5, 1796] },
  rapla: { raplakirik: [-2756, 1832], raplajaam: [-562, 3344], raplaloko: [-2669, 1512] },
};
const spots = (city) => Object.entries(SPOTS[city]).map(([id, p]) => ({ name: `spot-${id}`, laps: [[p]], openNear: 30, plants: false }));
const AREAS = RICH_TALLINN ? [{ name: 'pirita', laps: [PIRITA.pts, VELO.pts], openNear: 30 }, ...spots('tallinn')]
  : RICH_TARTU ? [{ name: 'toome', laps: [TOOME.pts], openNear: 30 }, { name: 'raadi', laps: [RAADI.pts], openNear: 30 }, { name: 'drag', laps: [DRAG.pts], openNear: 30 }, { name: 'ermland', laps: [ERMLAND.pts], openNear: 30 },
    ...(VANAMOISA ? [{ name: 'vanamoisa', laps: [VANA.pts], openNear: 30, plants: false }] : []), ...spots('tartu')]      // (the road circuit of 1959: the floor and the fields' litter along it)
    : RICH_AUDRU ? [{ name: 'audru', laps: [AUDRU.pts, AUDRURX.pts], openNear: 30 }, ...spots('parnu')]
      : RAPLA && RICH_LOOK ? spots('rapla')
        // (Hämeenlinna's Ahvenisto circuit in its pine wood: the realism run of 21 Dec 2026)
        : HML && RICH_LOOK ? [{ name: 'ahvenisto', laps: [AHVENISTO.pts], openNear: 30 }]
          // (Helsinki: the floor along its street circuit, no plants on the course's verges; its parks have theirs from `driven`, below)
          : HEL && RICH_LOOK ? [{ name: 'thunder', laps: [THUNDER.pts], openNear: 30, plants: false }] : [];
export const TRACK_WOODS = (AREAS.length > 0 || ((VANTAA || RIGA) && RICH_LOOK)) && typeof location !== 'undefined' && !/[?&]woodfloor=0/.test(location.search);

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

// the baked pictures and stems, fetched while the page loads (main.js waits for them behind the loading bar)
export async function loadTrackWoods(DATA, { phone = false, tight = false } = {}) {
  if (!TRACK_WOODS) return null;
  const fin = parts.hameenlinna;               // (src/world/hml/plants.js, on Hämeenlinna's pages alone)
  const [list, driven, pictures] = await Promise.all([
    // (Tapa's autocross track on a Tallinn page that has the town: src/cities/tapa.js; Vantaa's kart track on Helsinki's; Biķernieki on Riga's)
    Promise.all([...AREAS, ...(parts.tapa.TAPA_FLOOR ? [parts.tapa.TAPA_FLOOR] : []), ...(VANTAA ? [parts.helsinki.VANTAA_FLOOR] : []), ...(RIGA ? [parts.riga.BIK_FLOOR] : [])].map((a) => loadArea(DATA, a.name).then((d) => Object.assign(d, a)))),
    DRIVEN ? loadDriven(DATA).catch((err) => { console.warn('driven squares', err); return null; }) : null,
    // (Ahvenisto's plants' own pictures; a tight phone has no plants)
    fin.FIN_PLANTS && !tight ? fin.loadPlantPictures(DATA, phone) : null,
  ]);
  list.driven = driven;
  if (pictures) for (const d of list) d.pictures = { ...pictures, uv: fin.BERRY_UV };
  return list;
}
// the squares players drive most (tools/race/driven-mask.py from the live /stats heat map; Martin, 17 Dec 2026: "consult
// the heatmap. check the most driven roads and at least make the edges of these roads get the nice grass?"): a picture
// of a few KB the ground reads beside the nearest area's mask, the field's litter on their grass. Rapla has no heat map.
const DRIVEN = RICH_TALLINN || RICH_TARTU || RICH_AUDRU || ((HML || BORN_NEW) && RICH_LOOK);   // (Hämeenlinna and Helsinki: the whole map, no heat map yet)
async function loadDriven(DATA) {
  const [img, meta] = await Promise.all([
    new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = `${DATA}driven.png`; }),
    fetch(`${DATA}driven.json`).then((r) => r.json()),
  ]);
  const tex = new THREE.Texture(img);
  tex.flipY = false; tex.generateMipmaps = false;
  tex.minFilter = tex.magFilter = THREE.LinearFilter;
  tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.needsUpdate = true;
  return { tex, rect: new THREE.Vector4(meta.x0, meta.z0, 1 / meta.w, 1 / meta.h) };
}
const picture = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
async function loadArea(DATA, name) {
  const [img, meta, over] = await Promise.all([
    picture(`${DATA}${name}-woods.png`),
    fetch(`${DATA}${name}-woods.json`).then((r) => r.json()),
    // (where the air photo has trees over the ground, for the park's floor of Toomemägi's remaster: TOOME_FLOOR in terrain.js)
    TOOME_PREVIEW && name === 'toome' ? picture(`${DATA}toome-cover.png`).catch(() => null) : null,
  ]);
  const NC = meta.n, cv = document.createElement('canvas'); cv.width = cv.height = NC;
  const g = cv.getContext('2d', { willReadFrequently: true });
  let cover = null;
  if (over) {
    g.drawImage(over, 0, 0);
    const c = g.getImageData(0, 0, NC, NC).data;
    cover = new Uint8Array(NC * NC);
    for (let i = 0; i < NC * NC; i++) cover[i] = c[i * 4];
  }
  if (RIGA && name === 'bikernieki') cover = parts.riga.drivenCover(meta);      // (how far each place is from the lap's driven line, which is dry there: src/world/riga/dry.js)
  g.drawImage(img, 0, 0);
  const px = g.getImageData(0, 0, NC, NC).data;
  const wood = new Uint8Array(NC * NC), H = new Float32Array(NC * NC).fill(NaN);
  for (let i = 0; i < NC * NC; i++) {
    wood[i] = px[i * 4] > 127 ? 1 : 0;
    const h = px[i * 4 + 1] * 256 + px[i * 4 + 2];
    if (h) H[i] = (h - 10000) / 100;
  }
  return { NC, C: meta.cell, x0: meta.x0, z0: meta.z0, reach: meta.reach, wood, H, cover, mask: cv, trees: Float32Array.from(meta.trees) };
}

// all the city's areas as one place: each built once in the work queue at the start, and the floor mask of the one the
// car is in (or nearest to) given to the ground
export function createTrackWoods(scene, world, list, opts = {}) {
  const areas = list.map((d) => createArea(scene, world, d, opts));
  // (the driven squares' picture: to the card behind the loading bar, read by the ground once any area's floor is built)
  if (list.driven) { opts.send?.(list.driven.tex); WOOD.drive.value = list.driven.tex; WOOD.drect.value.copy(list.driven.rect); }
  // (another floor made elsewhere whose mask the ground takes when the car is in it: Rapla's kart track, undergrowth.js)
  if (opts.others) areas.push({ update() {}, own: opts.others });
  let on = null;
  return {
    info: () => Object.fromEntries(areas.filter((a) => a.info).map((a) => [a.name, a.info()])),
    update(c) {
      for (let i = 0; i < areas.length; i++) areas[i].update();
      // (the nearest area's frame: inside one, or the one whose middle is nearest)
      let best = null, bd = Infinity;
      for (let i = 0; i < areas.length; i++) {
        const o = areas[i].own();
        if (!o) continue;
        const r = o.rect, w = 1 / r.z, dx = c.x - (r.x + w / 2), dz = c.z - (r.y + w / 2), d = Math.max(Math.abs(dx), Math.abs(dz)) - w / 2;
        if (d < bd) { bd = d; best = o; }
      }
      // (by the mask the ground holds: each area's build puts its own there as it ends)
      if (best && (best !== on || WOOD.tex.value !== best.mask)) {
        on = best;
        WOOD.tex.value = best.mask; WOOD.rect.value.copy(best.rect);
      }
    },
  };
}

const FIN_AT = [[60, 50], [-135, 120], [-400, 300], [100, 300]];       // (Ahvenisto's map squares, a point in each)
function createArea(scene, world, data, { phone = false, tight = false, send = null } = {}) {
  const group = nearby(new THREE.Group());          // (hundreds of squares, each seen only near: src/still.js)
  group.name = `${data.name} woods`;
  scene.add(group);
  let built = false, floor = null, young = 0, ms = 0, tufts = 0;
  const { NC, C, x0, z0, H } = data;
  // the ground's height from the baked cells (their middles, bilinear), the map's where no cell has it
  const heightAt = (x, z) => {
    const fx = (x - x0) / C - 0.5, fz = (z - z0) / C - 0.5, c = Math.floor(fx), r = Math.floor(fz);
    if (c < 0 || r < 0 || c >= NC - 1 || r >= NC - 1) return world.heightAt(x, z);
    const i = r * NC + c, a = H[i], b = H[i + 1], d = H[i + NC], e = H[i + NC + 1];
    if (a !== a || b !== b || d !== d || e !== e) return world.heightAt(x, z);
    const tx = fx - c, tz = fz - r;
    return (a * (1 - tx) + b * tx) * (1 - tz) + (d * (1 - tx) + e * tx) * tz;
  };
  const ground = { heightAt };
  function* build() {
    const t0 = performance.now();
    // metres from each cell within 164 m of the lap to its middle (the floor grows a little thicker near it, no log
    // right by it; the floor's litter reaches out to the lap's edge from the woods; the open fields' litter goes out to
    // 160 m, `fieldReach` in woodfloor.js), stamped round the lap's points
    const dist = new Float32Array(NC * NC).fill(1e9), R = Math.ceil(164 / C);
    for (const P of data.laps) {
      for (let k = 0; k < P.length; k += 3) {
        const px = P[k][0], pz = P[k][1], c0 = Math.floor((px - x0) / C), r0 = Math.floor((pz - z0) / C);
        for (let r = Math.max(0, r0 - R); r <= Math.min(NC - 1, r0 + R); r++) {
          const z = z0 + (r + 0.5) * C, dz = (z - pz) ** 2;
          for (let c = Math.max(0, c0 - R); c <= Math.min(NC - 1, c0 + R); c++) {
            const x = x0 + (c + 0.5) * C, q = (x - px) ** 2 + dz, i = r * NC + c;
            if (q < dist[i]) dist[i] = q;
          }
        }
        if ((k & 63) === 0 && jobs.late()) yield;
      }
    }
    for (let i = 0; i < NC * NC; i++) if (dist[i] < 1e9) dist[i] = Math.sqrt(dist[i]);
    const cellOf = (x, z) => { const c = Math.floor((x - x0) / C), r = Math.floor((z - z0) / C); return c < 0 || r < 0 || c >= NC || r >= NC ? -1 : r * NC + c; };
    const distTo = (x, z) => { const i = cellOf(x, z); return i < 0 ? 1e9 : dist[i]; };
    const kit = realTreeKit();
    if (!kit) return;                      // (?trees=old: the simple trees have no foliage to give)
    const size = NC * C, centre = [x0 + size / 2, z0 + size / 2];
    // (a tight phone: the floor's picture alone, no plants: grid given with no wood cells to plant in)
    // (a spot's area: the floor's picture alone, no plants)
    const plants = data.plants !== false;
    const plantWood = tight || !plants ? new Uint8Array(NC * NC) : data.wood;
    floor = yield* buildWoodFloor(group, ground, {
      kit, distTo, ok: data.okAt ? (x, z) => distTo(x, z) > 6 && data.okAt(x, z, 0.5) : (x, z) => distTo(x, z) > 6, phone, reach: phone ? 55 : 75, centre, size, sq: 128,
      grid: { NC, wood: plantWood, mask: data.mask, cover: data.cover }, send, openNear: data.openNear, ends: data.okAt ? (x, z) => data.okAt(x, z, 0.4) : null, pictures: data.pictures ?? null,
    });
    // (Ahvenisto's banks: the grasses, the willowherb and the heather shaped in Blender. A job of their own, in the queue while the map's
    // squares there are on their way and set aside while they are not: a car sent to Häme Castle before they had come left it waiting
    // for good, and GETTING READY and DRIVE's bar wait for the queue, 15 s at every trip to the garage; Martin, 28 Dec 2026)
    if (data.pictures && plants && !tight && floor.own.mat) {
      const ready = () => FIN_AT.every((a) => world.ready(a[0], a[1]));
      let begun = false;
      jobs.add(function* () {
        while (!ready()) yield 'wait';
        begun = true;
        tufts = yield* parts.hameenlinna.finPlants(group, world, { data, dist, heightAt, phone, mat: floor.own.mat });
      }, `${data.name} plants`, () => ready() || (!begun && world.pending() > 0));
    }
    // young trees between the stems within 55 m of the lap, by two trees in three, as at Rapla (undergrowth.js)
    const T = data.trees;
    for (const id of plants ? [4, 1] : []) {
      const sap = kit.sapling?.(id);
      if (!sap) continue;
      const cells = new Map();
      for (let t = 0; t < T.length; t += 2) {
        const x = T[t], z = T[t + 1];
        if (hash(x * 0.37, z * 0.91) > (phone ? 0.25 : 0.66)) continue;
        if ((id === 4) !== (hash(z * 1.3, x * 0.7) < 0.6)) continue;
        for (let k = 0; k < (phone ? 1 : 2); k++) {
          const a = hash(x + k * 7.7, z * 0.53) * 6.283, off = 2.2 + hash(z + k * 3.3, x * 0.29) * 3.2;
          const px = x + Math.cos(a) * off, pz = z + Math.sin(a) * off, ci = cellOf(px, pz);
          if (ci < 0 || !data.wood[ci] || dist[ci] > 55 || dist[ci] < 7) continue;
          if (data.okAt && !data.okAt(px, pz, 1.5)) continue;          // (a circuit whose walls stand near it: none before them)
          const key = Math.floor(px / 192) + ',' + Math.floor(pz / 192);
          let list = cells.get(key); if (!list) cells.set(key, (list = [])); list.push(px, pz, hash(px, pz));
        }
        if ((t & 1023) === 0 && jobs.late()) yield;
      }
      for (const list of cells.values()) {
        const n = list.length / 3, all = copies(n);
        for (let i = 0; i < n; i++) {
          const x = list[i * 3], z = list[i * 3 + 1], h = list[i * 3 + 2];
          const hi = 2 + h * 3.5, w = hi * (id === 4 ? 0.62 : 0.55);
          const g = 0.6 + 0.18 * hash(x * 2.1, z);
          all.put(x, heightAt(x, z) - 0.05, z, h * 6.283, w, hi, g * 0.92, g, g * 0.9);
        }
        const ym = all.mesh(sap.geometry, sap.material);
        ym.name = 'young trees'; ym.userData.within = phone ? 160 : 240;
        haze.inAside(ym, false);
        young += n;
        yield;
        group.add(ym);
      }
    }
    ms = Math.round(performance.now() - t0);
  }
  return {
    name: data.name,
    info: () => ({ built, floor, young, tufts, ms, pieces: group.children.length }),
    own: () => floor?.own ?? null,
    update() {
      if (built) return;
      built = true;
      jobs.add(build, `${data.name} woods`);
    },
  };
}
