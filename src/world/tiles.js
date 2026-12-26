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
import { TILES } from './tilelist.js';
import { STONE_3D, standUp } from './stone3d.js';

// (a picture's mean in linear light)
const MEAN = 0.52;
export { TILES };
const made = new Map();
// Four of the pictures know how high their stones stand (one strip out of the same Blender models, 37 KB: tiles.py heights): where stones have a depth it lies in the
// picture's alpha, 128 the joint's bottom, 255 a stone's top (stone3d.js, standUp). [its place in the strip, m from the bottom to the top]
const HIGH = { slabs: [0, 0.0228], pavers: [1, 0.021], setts: [2, 0.0284], flags: [3, 0.0302] };
let strip = null;
const highs = () => (strip ||= new Promise((ok) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = `${import.meta.env.BASE_URL}data/tiles/heights.webp`; }));
async function withHigh(img, kind) {
  const im = await highs(), w = img.width, h = img.height;
  if (!im) return img;
  const cv = document.createElement('canvas'), g = cv.getContext('2d', { willReadFrequently: true });
  cv.width = w; cv.height = h;
  g.drawImage(im, 0, HIGH[kind][0] * im.width, im.width, im.width, 0, 0, w, h);
  const up = g.getImageData(0, 0, w, h).data;
  g.drawImage(img, 0, 0);
  const all = g.getImageData(0, 0, w, h), d = all.data;
  for (let i = 0; i < d.length; i += 4) d[i + 3] = 128 + (up[i] >> 1);
  g.putImageData(all, 0, 0);
  return cv;
}
export function askTiles(kinds) {
  for (const kind of kinds) {
    if (made.has(kind) || !TILES[kind]) continue;
    const t = { map: null, done: false, there: null };
    let tell;
    t.there = new Promise((r) => { tell = r; });
    made.set(kind, t);
    const img = new Image();
    img.decoding = 'async';
    img.onload = async () => {
      const up = STONE_3D && HIGH[kind] ? await withHigh(img, kind) : img;
      const map = new THREE.Texture(up);
      map.userData.high = up !== img;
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
  return map.userData.high && material.isMeshLambertMaterial ? standUp(material, HIGH[kind][1]) : material;
}
