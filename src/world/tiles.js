// Pictures of what a town is laid and built of, taken from real stones modelled in Blender (tools/tln/blender/tiles.py;
// Martin, 22 Dec 2026: "house fronts, real color, texture, 3d depth"): limestone rubble, thin limestone slabs laid dry, dressed
// limestone, flagstones, setts, round cobbles, concrete slabs and blocks, brick, clay pantiles, weatherboards. Each a square whose edges meet,
// near grey, so a surface keeps its own (corner) colour and gets the stones' joints, roundness and unevenness. One small
// picture a kind for the whole game (256 px, 10 to 25 KB to fetch, 0.35 MB on the card), fetched when first asked for.
//
//   askTiles(['rubble', 'cobbles']);                       // ahead
//   while (!tilesReady(kinds)) yield 'wait';               // in a job, before their materials are made
//   const mat = tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), 'rubble');     // UVs: metres / TILES.rubble.m
import * as THREE from 'three';

// how many metres a picture covers (the recipe's), and its mean in linear light
const MEAN = 0.52;
export const TILES = {
  rubble: { m: 2.4 }, drystone: { m: 2.4 }, ashlar: { m: 2.4 }, flags: { m: 3.0 }, setts: { m: 1.6 }, cobbles: { m: 2.4 }, slabs: { m: 2.4 },
  pavers: { m: 1.6 }, brick: { m: 1.56 }, pantiles: { m: 1.6 }, boards: { m: 2.24 },
  kerb: { m: 2.0 }, tarmac: { m: 1.6 }, grit: { m: 1.6 }, panels: { m: 6 }, straw: { m: 0.56 }, panes: { m: 8, own: true },                  // (granite kerb blocks in four rows, old tarmac, fine gravel: layers of tln/pave.js; a square's concrete panels, 512 px)
};
const made = new Map();
export function askTiles(kinds) {
  for (const kind of kinds) {
    if (made.has(kind) || !TILES[kind]) continue;
    const t = { map: null, done: false, there: null };
    let tell;
    t.there = new Promise((r) => { tell = r; });
    made.set(kind, t);
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => {
      const map = new THREE.Texture(img);
      map.colorSpace = THREE.SRGBColorSpace; map.wrapS = map.wrapT = THREE.RepeatWrapping; map.anisotropy = 4;
      map.name = `tiles ${kind}`; map.needsUpdate = true;
      t.map = map; t.done = true; tell();
    };
    img.onerror = () => { t.done = true; tell(); console.warn(`the picture of ${kind} could not be loaded`); };
    img.src = `${import.meta.env.BASE_URL}data/tiles/${kind}.jpg`;
  }
}
export const tilesReady = (kinds) => kinds.every((k) => !TILES[k] || made.get(k)?.done);
// a kind's picture, once: for whoever sends it to the card ahead (null: not there, or taken before)
export function tileToSend(kind) { const t = made.get(kind); if (!t?.map || t.sent) return null; t.sent = true; return t.map; }
export const tilesThere = (kinds) => Promise.all(kinds.map((k) => made.get(k)?.there));        // (the start's loading bar waits for them)

// a material given a kind's picture, its colour lifted by the picture's mean (none when it could not be had: its plain colour)
export function tiled(material, kind) {
  const map = made.get(kind)?.map;
  if (!map) return material;
  material.map = map; if (!TILES[kind].own) material.color?.multiplyScalar(1 / MEAN);
  material.userData.tiles = kind;
  return material;
}
