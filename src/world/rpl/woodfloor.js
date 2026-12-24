// The floor of Rapla's woods round the tracks, in place of the undergrowth's even shrubs (`?woodfloor=0` those; the
// rich look; Martin, 15 Dec 2026, the greenery proposal: "it also should not be an even look over 100m. some plants
// come and go, some longer parts with only a handful of them ... real life randomness and variety", and then
// "implement the undergrowth but make a review before implementing regarding the real-lifeness of the plants"):
// - plants in communities that come and go: a broad noise picks what grows where (bilberry carpets, fern stands,
//   scrub with its first yellows, bare needle floor), a second one at a few tens of metres where it grows at all, and
//   a third, long one makes stretches of a hundred metres with only a handful; fallen logs here and there;
// - the floor itself over the air photo: needle litter, a few fallen leaves, frayed moss and twigs near the camera,
//   in the litter's own colours at the photo's own shade (under the crowns the photo is violet-blue, and multiplied
//   by it the litter read lilac; WOOD in terrain.js reads a mask made here).
// The review's changes: the bilberry was the map's leafy lump flattened (green pancakes) and is sprigs of thin stems
// and small leaves now, three crossed sheets and one over them (8 triangles); the ferns' fronds arch out from a
// bare stalk and bend down at the tip (8 fronds, 64 triangles), in more sizes; the fallen leaves were bright
// confetti and the moss round discs. Scrub is the leafy bush, tinted. All of it in its own colours (not the pastel
// pass). One piece a kind a 64 m square, each drawn only near; built through the work queue with the undergrowth.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { WOOD } from '../terrain.js';
import { treeTone } from '../realtrees.js';
import { occlude } from '../../occlude.js';
import { PIECE_FX } from './grassfx.js';
import { copies } from '../packcopies.js';

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
function vnoise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  const a = hash(xi, zi), b = hash(xi + 1, zi), c = hash(xi, zi + 1), d = hash(xi + 1, zi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const fbm = (x, z) => 0.55 * vnoise(x, z) + 0.3 * vnoise(x * 2.03 + 7.1, z * 2.03 - 3.3) + 0.15 * vnoise(x * 4.1 - 1.7, z * 4.1 + 9.2);
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// Every piece of plants on the page: a lower graphics level draws the first share of each (PIECE_FX; `applyFx` in
// src/main.js), and as a piece's plants are written in no order of place, the share is an even thinning.
const PLANT_PIECES = [];
const thin = (im) => { im.count = Math.max(1, Math.round(im.userData.copies * PIECE_FX.value)); };
export function floorFx() { for (const im of PLANT_PIECES) thin(im); }

let SHARED = null;          // the plants' pictures and materials and the floor's picture, one set for the page

function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

function fernTexture() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d'), r = rng(7);
  for (let f = 0; f < 2; f++) {
    const ox = f * 256 + 128;
    const leaf = (x, y, ang, len, w, col) => {
      g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = col;
      g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(len * 0.5, -w, len, 0); g.quadraticCurveTo(len * 0.5, w, 0, 0); g.fill(); g.restore();
    };
    for (let k = 0; k < 34; k++) {
      const t = k / 34, y = 500 - t * 480, span = 112 * Math.sin(Math.PI * Math.min(1, 0.15 + t * 0.95)) * (1 - t * 0.55);
      for (const side of [-1, 1]) {
        const base = side * (0.35 + 0.25 * t), n = Math.max(3, Math.round(span / 7));
        for (let p = 0; p < n; p++) {
          const s = p / n, px = ox + side * s * span * Math.cos(base * 0.6), py = y - s * span * 0.32;
          const col = `hsl(${84 + 16 * r() - 8 * t},${46 + 12 * r()}%,${36 + 14 * r() + 8 * (1 - t)}%)`;
          leaf(px, py, side > 0 ? -0.9 - 0.4 * s : Math.PI + 0.9 + 0.4 * s, 17 * (1 - s * 0.6), 5.5 * (1 - s * 0.5), col);
          leaf(px, py, side > 0 ? 0.5 + 0.3 * s : Math.PI - 0.5 - 0.3 * s, 15 * (1 - s * 0.6), 5 * (1 - s * 0.5), col);
        }
      }
    }
    g.strokeStyle = '#4b5a22'; g.lineWidth = 3; g.beginPath(); g.moveTo(ox, 510); g.lineTo(ox, 18); g.stroke();
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}
function fernGeometry() {
  // eight fronds round a crown, each rising from a bare stalk, arching out and its tip bending down as a fern's does
  const pos = [], uv = [], nor = [], col = [], idx = [], r = rng(3), S = 4;
  for (let f = 0; f < 8; f++) {
    const yaw = (f / 8) * Math.PI * 2 + (r() - 0.5) * 0.6, L = 0.6 + 0.55 * r(), W = 0.36 * L, rise = 1.0 + 0.7 * r(), twist = (r() - 0.5) * 0.5;
    const ca = Math.cos(yaw), sa = Math.sin(yaw), u0 = (f % 2) * 0.5, o = pos.length / 3;
    for (let s = 0; s <= S; s++) {
      const t = s / S, out = L * (0.08 + 0.92 * t), up = L * (rise * t - (rise - 0.1) * t * t * 1.25) * 0.85 + 0.02;
      const w = W * 0.5 * Math.min(1, 0.25 + 1.6 * t) * (1 - 0.45 * t * t), tw = twist * t;
      for (const e of [-1, 1]) {
        const ww = w * e, lift = e * tw * w;
        pos.push(ca * out - sa * ww, up + lift, sa * out + ca * ww); uv.push(u0 + (e > 0 ? 0.5 : 0), t); nor.push(ca * 0.25, 1, sa * 0.25);
        const c = 0.5 + 0.5 * t; col.push(c, c, c);
      }
    }
    for (let s = 0; s < S; s++) { const a = o + s * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setIndex(idx);
  return geo;
}

// bilberry: a knee-high carpet of thin green stems with small oval leaves, as three upright sheets crossed and one
// lying over them (the camera looks down on it), 8 triangles. The picture: a side view (left) and a top view (right)
function berryTexture() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256;
  const g = cv.getContext('2d'), r = rng(23);
  const leaf = (x, y, a, l, col) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = col; g.beginPath(); g.ellipse(l * 0.5, 0, l * 0.5, l * 0.3, 0, 0, 7); g.fill(); g.restore(); };
  const lc = () => (r() < 0.06 ? `hsl(${8 + r() * 20},${45 + r() * 20}%,${34 + r() * 10}%)` : `hsl(${80 + r() * 22},${48 + r() * 22}%,${34 + r() * 20}%)`);
  // side: stems from the ground, branching, leaves along them, denser and smaller towards the top
  for (let k = 0; k < 60; k++) {
    let x = 10 + r() * 236, y = 256, a = -Math.PI / 2 + (r() - 0.5) * 0.5;
    const H = 120 + r() * 125;
    g.strokeStyle = `hsl(${88 + r() * 20},${40 + r() * 15}%,${24 + r() * 10}%)`; g.lineWidth = 1.6;
    for (let s = 0; s < 12; s++) {
      const l = H / 12, nx = x + Math.cos(a) * l, ny = y + Math.sin(a) * l;
      g.beginPath(); g.moveTo(x, y); g.lineTo(nx, ny); g.stroke();
      x = nx; y = ny; a += (r() - 0.5) * 0.5;
      if (s > 2) for (const side of [-1, 1]) if (r() < 0.9) leaf(x, y, a + side * (0.8 + r() * 0.6), 5 + r() * 4, lc());
      if (x < 4 || x > 252) break;
    }
  }
  // top: a roundish crowd of leaves seen from above, thinning to the edge
  for (let k = 0; k < 1500; k++) {
    const rr = Math.sqrt(r()) * 120, an = r() * 7, x = 384 + Math.cos(an) * rr, y = 128 + Math.sin(an) * rr;
    if (rr > 90 && r() < 0.6) continue;
    leaf(x, y, r() * 7, 5 + r() * 4, lc());
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}
function bothSides(sh) { sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0')); }
// (uvs: the side view's and the top view's places in the picture, [u0, v0, u1, v1] each)
function berryGeometry(uvs = [[0, 0, 0.5, 1], [0.5, 0, 1, 1]]) {
  const at = ([a, b, c, d]) => [[a, b], [c, b], [c, d], [a, d]];
  const pos = [], uv = [], nor = [], col = [], idx = [];
  const quad = (p, u, shade) => { const o = pos.length / 3; for (let i = 0; i < 4; i++) { pos.push(...p[i]); uv.push(...u[i]); nor.push(0, 1, 0); col.push(shade[i], shade[i], shade[i]); } idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (let k = 0; k < 3; k++) {
    const a = k * Math.PI / 3, c = Math.cos(a) * 0.5, s = Math.sin(a) * 0.5;
    quad([[-c, 0, -s], [c, 0, s], [c, 1, s], [-c, 1, -s]], at(uvs[0]), [0.55, 0.55, 1, 1]);
  }
  quad([[-0.55, 0.72, -0.55], [0.55, 0.72, -0.55], [0.55, 0.82, 0.55], [-0.55, 0.82, 0.55]], at(uvs[1]), [1, 1, 1, 1]);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setIndex(idx);
  return geo;
}

// fallen wood: a log of seven sides lying on the floor, bark below, moss along its top, 24 triangles
function logGeometry() {
  const geo = new THREE.CylinderGeometry(1, 1, 1, 7, 1, false);
  geo.rotateZ(Math.PI / 2);
  const p = geo.attributes.position, c = [];
  for (let i = 0; i < p.count; i++) {
    const top = Math.max(0, p.getY(i)), end = Math.abs(p.getX(i)) > 0.49 && Math.hypot(p.getY(i), p.getZ(i)) < 0.2;
    const m = end ? 0 : Math.min(1, top * 1.3);
    // (linear colours: bark dark grey-brown, moss along the top, the cut ends pale wood)
    c.push(end ? 0.24 : 0.06 - 0.015 * m, end ? 0.16 : 0.045 + 0.04 * m, end ? 0.08 : 0.035 - 0.015 * m);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  return geo;
}

// the floor's detail, 512 px over 4 m: needles, fallen leaves, moss cushions, twigs, cones; read as a multiplier of
// the photo's colour (its mean is handed over, so the photo's own shade stays on average)
function floorTexture(N = 512) {
  let cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d'), r = rng(11);
  g.fillStyle = '#3b2e20'; g.fillRect(0, 0, 512, 512);
  const wrap = (fn) => { for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) fn(dx, dy); };
  // soft darker and paler ground under the litter
  for (let k = 0; k < 40; k++) { const x = r() * 512, y = r() * 512, R = 30 + r() * 70, c = r() < 0.5 ? 'rgba(20,14,8,0.25)' : 'rgba(90,70,45,0.18)'; wrap((dx, dy) => { g.fillStyle = c; g.beginPath(); g.arc(x + dx, y + dy, R, 0, 7); g.fill(); }); }
  // moss cushions: frayed crowds of fine green dots round a few centres each, never one round disc
  for (let k = 0; k < 9; k++) {
    const x0 = r() * 512, y0 = r() * 512, hue = 72 + r() * 28;
    for (let c = 0; c < 6; c++) {
      const x = x0 + (r() - 0.5) * 70, y = y0 + (r() - 0.5) * 50, R = 8 + r() * 22;
      for (let n = 0; n < R * R * 1.2; n++) {
        const rr = R * Math.pow(r(), 0.7), an = r() * 7, px = (x + Math.cos(an) * rr + 512) % 512, py = (y + Math.sin(an) * rr * 0.8 + 512) % 512;
        g.fillStyle = `hsla(${hue + r() * 12},${30 + r() * 20}%,${15 + r() * 14}%,0.7)`; g.fillRect(px, py, 1.5, 1.5);
      }
    }
  }
  // needle litter: thousands of short thin needles in browns, a few greyer old ones
  for (let k = 0; k < 6000; k++) { const x = r() * 512, y = r() * 512, a = r() * 7, l = 3 + r() * 5; g.strokeStyle = r() < 0.15 ? `hsl(${30 + r() * 10},${12 + r() * 10}%,${30 + r() * 14}%)` : `hsl(${20 + r() * 16},${38 + r() * 25}%,${16 + r() * 20}%)`; g.lineWidth = 0.9; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  // a few fallen leaves, mostly brown, now and then a birch's yellow
  for (let k = 0; k < 140; k++) { const x = r() * 512, y = r() * 512, s = 2.5 + r() * 3; g.fillStyle = r() < 0.2 ? `hsl(${42 + r() * 10},${55 + r() * 20}%,${36 + r() * 12}%)` : `hsl(${18 + r() * 16},${40 + r() * 20}%,${20 + r() * 12}%)`; g.beginPath(); g.ellipse(x, y, s, s * 0.6, r() * 3, 0, 7); g.fill(); }
  // twigs and a few cones
  for (let k = 0; k < 26; k++) { const x = r() * 512, y = r() * 512, a = r() * 7, l = 16 + r() * 40; g.strokeStyle = `hsl(25,${20 + r() * 15}%,${10 + r() * 10}%)`; g.lineWidth = 1.5 + r(); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 0.3) * l * 0.5, y + Math.sin(a + 0.3) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  for (let k = 0; k < 10; k++) { const x = r() * 512, y = r() * 512; g.fillStyle = '#4a3420'; g.beginPath(); g.ellipse(x, y, 6, 3.5, r() * 3, 0, 7); g.fill(); }
  const d = g.getImageData(0, 0, 512, 512).data; let mr = 0, mg = 0, mb = 0;
  for (let i = 0; i < d.length; i += 64) { mr += d[i]; mg += d[i + 1]; mb += d[i + 2]; }
  const n = d.length / 64, lin = (c) => Math.pow(c / n / 255, 2.2);
  // (a phone's halved: 0.35 MB on its card for 1.4, the needles a little softer, its mean the same; 19 Dec 2026)
  if (N < 512) { const sm = document.createElement('canvas'); sm.width = sm.height = N; sm.getContext('2d').drawImage(cv, 0, 0, N, N); cv.width = cv.height = 1; cv = sm; }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8;
  return { tex, mean: new THREE.Vector3(lin(mr), lin(mg), lin(mb)) };
}

// the open field's floor, 3 m a side (Martin, 17 Dec 2026, of the open grass by the tracks: "is there some other nice
// litter types that could exist also on open grass fields?", then "make them look really real life like and beautiful,
// photorealistic, but still fitting into the surrounding"): seen from above, the living blades over dark gaps, last
// summer's dry thatch lying in tufts, clover, frayed moss, a few blown leaves and small stones. Read by the ground's
// program as a multiplier of the photo's colour (its mean is handed over), as the wood's floor is. Its alpha is the
// seed heads and the last flowers, small dots that the program colours and lets show only in some stretches. Made once
// for the page as data (a canvas would wipe the colour wherever its alpha is 0); 512 px, a phone's 256.
function meadowTexture(N = 512) {
  const cv = document.createElement('canvas'); cv.width = cv.height = N;
  const g = cv.getContext('2d'), r = rng(31), S = N / 512;
  g.scale(S, S);
  g.fillStyle = '#3a3a1e'; g.fillRect(0, 0, 512, 512);
  const wrap = (fn) => { for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) fn(dx, dy); };
  const stroke = (x, y, a, l, w, col, bend = 0) => wrap((dx, dy) => {
    g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(x + dx, y + dy);
    g.quadraticCurveTo(x + dx + Math.cos(a + bend) * l * 0.5, y + dy + Math.sin(a + bend) * l * 0.5, x + dx + Math.cos(a) * l, y + dy + Math.sin(a) * l); g.stroke();
  });
  // the soil and the shade under the sward: soft darker and paler blotches
  for (let k = 0; k < 36; k++) { const x = r() * 512, y = r() * 512, R = 20 + r() * 60, c = r() < 0.55 ? 'rgba(18,16,6,0.28)' : 'rgba(96,90,52,0.2)'; wrap((dx, dy) => { g.fillStyle = c; g.beginPath(); g.arc(x + dx, y + dy, R, 0, 7); g.fill(); }); }
  // living blades seen from above: short thin strokes in many greens, crowded
  for (let k = 0; k < 9000; k++) {
    const x = r() * 512, y = r() * 512, a = r() * 7, l = 4 + r() * 9;
    stroke(x, y, a, l, 0.8 + r() * 0.7, `hsl(${68 + r() * 34},${28 + r() * 26}%,${18 + r() * 20}%)`, (r() - 0.5) * 0.6);
  }
  // last summer's dry thatch: pale straw blades lying flat in tufts, radiating from where the tuft stood
  // (small and soft: a tuft of the sward lain over, a hand's width, never a star)
  for (let t = 0; t < 110; t++) {
    const cx = r() * 512, cy = r() * 512, n = 6 + Math.floor(r() * 12), lean = r() * 7;
    for (let k = 0; k < n; k++) {
      const a = lean + (r() - 0.5) * 1.2, l = 6 + r() * 12, x = cx + (r() - 0.5) * 10, y = cy + (r() - 0.5) * 10;
      stroke(x, y, a, l, 0.8 + r() * 0.5, `hsla(${38 + r() * 12},${20 + r() * 16}%,${32 + r() * 14}%,0.8)`, (r() - 0.5) * 0.7);
    }
  }
  // and loose straw between them
  for (let k = 0; k < 1600; k++) stroke(r() * 512, r() * 512, r() * 7, 3 + r() * 8, 0.7, `hsla(${36 + r() * 14},${14 + r() * 16}%,${30 + r() * 14}%,0.75)`, (r() - 0.5) * 0.5);
  // clover: trefoils in a cooler, deeper green, in a few drifts
  for (let c = 0; c < 7; c++) {
    const x0 = r() * 512, y0 = r() * 512, R = 18 + r() * 30;
    for (let k = 0; k < 40 + r() * 50; k++) {
      const rr = R * Math.sqrt(r()), an = r() * 7, x = x0 + Math.cos(an) * rr, y = y0 + Math.sin(an) * rr, s = 1.6 + r() * 1.4, rot = r() * 7;
      const col = `hsl(${96 + r() * 18},${30 + r() * 16}%,${22 + r() * 12}%)`;
      wrap((dx, dy) => { g.fillStyle = col; for (let l = 0; l < 3; l++) { const la = rot + l * 2.094; g.beginPath(); g.arc(x + dx + Math.cos(la) * s, y + dy + Math.sin(la) * s, s, 0, 7); g.fill(); } });
    }
  }
  // frayed moss in the sward's low places
  for (let k = 0; k < 6; k++) {
    const x0 = r() * 512, y0 = r() * 512, R = 10 + r() * 18;
    for (let n = 0; n < R * R * 1.4; n++) {
      const rr = R * Math.pow(r(), 0.7), an = r() * 7, px = (x0 + Math.cos(an) * rr + 512) % 512, py = (y0 + Math.sin(an) * rr * 0.8 + 512) % 512;
      g.fillStyle = `hsla(${70 + r() * 20},${32 + r() * 18}%,${20 + r() * 14}%,0.75)`; g.fillRect(px, py, 1.5, 1.5);
    }
  }
  // a few blown leaves and small stones
  for (let k = 0; k < 16; k++) { const x = r() * 512, y = r() * 512, sz = 3 + r() * 3; g.fillStyle = r() < 0.3 ? `hsl(${40 + r() * 10},${45 + r() * 15}%,${38 + r() * 10}%)` : `hsl(${18 + r() * 14},${35 + r() * 15}%,${22 + r() * 10}%)`; g.beginPath(); g.ellipse(x, y, sz, sz * 0.6, r() * 3, 0, 7); g.fill(); }
  for (let k = 0; k < 22; k++) {
    const x = r() * 512, y = r() * 512, sz = 1.6 + r() * 2.6, gr = 40 + r() * 22;
    g.fillStyle = `hsl(35,6%,${gr - 18}%)`; g.beginPath(); g.ellipse(x + 0.8, y + 0.8, sz, sz * 0.75, 0, 0, 7); g.fill();
    g.fillStyle = `hsl(${30 + r() * 20},${4 + r() * 6}%,${gr}%)`; g.beginPath(); g.ellipse(x, y, sz, sz * 0.75, r() * 3, 0, 7); g.fill();
  }
  const d = g.getImageData(0, 0, N, N).data, out = new Uint8Array(N * N * 4);
  out.set(d);
  // the seed heads and the last flowers: small round dots in the alpha alone, in loose groups
  for (let i = 3; i < out.length; i += 4) out[i] = 0;
  const dot = (x, y, R) => {
    for (let yy = Math.floor(y - R - 1); yy <= y + R + 1; yy++) for (let xx = Math.floor(x - R - 1); xx <= x + R + 1; xx++) {
      const v = Math.max(0, Math.min(1, R + 0.5 - Math.hypot(xx - x, yy - y)));
      const j = ((((yy % N) + N) % N) * N + (((xx % N) + N) % N)) * 4 + 3;
      out[j] = Math.max(out[j], Math.round(v * 255));
    }
  };
  for (let c = 0; c < 26; c++) {
    const x0 = r() * N, y0 = r() * N, R = (8 + r() * 26) * S;
    for (let k = 0; k < 3 + r() * 9; k++) { const rr = R * Math.sqrt(r()), an = r() * 7; dot(x0 + Math.cos(an) * rr, y0 + Math.sin(an) * rr, (1 + r() * 1.6) * Math.max(S, 0.6)); }
  }
  let mr = 0, mg = 0, mb = 0;
  for (let i = 0; i < d.length; i += 16) { mr += d[i]; mg += d[i + 1]; mb += d[i + 2]; }
  const n = d.length / 16, lin = (c) => Math.pow(c / n / 255, 2.2);
  const tex = new THREE.DataTexture(out, N, N, THREE.RGBAFormat);
  tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8;
  tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.generateMipmaps = true; tex.needsUpdate = true;
  return { tex, mean: new THREE.Vector3(lin(mr), lin(mg), lin(mb)) };
}

// trees: flat [x, z, ...] of the woods' stems; distTo(x, z): metres to the nearer lap; ok(x, z): ground free for plants
// grid: where the wood is, worked out before (Tallinn's Pirita-Kose lap: tools/race/pirita-woods.py), { wood: a byte a
// 4 m cell, NC cells a side from centre - size / 2, mask: a picture the ground reads, red where the wood is }; trees are
// then not looked at. sq: metres of a piece's square (a long lap's floor in fewer, larger pieces). openNear: metres from
// a wood the floor reaches over open ground (to the track wherever the lap is near, Rapla's clearing).
function withCover(cv, cover, n) {
  const px = new Uint8Array(cv.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, n, n).data);
  for (let i = 0; i < n * n; i++) px[i * 4 + 3] = cover[i];
  cv.width = cv.height = 0;
  const t = new THREE.DataTexture(px, n, n, THREE.RGBAFormat);
  t.needsUpdate = true;
  return t;
}
export function* buildWoodFloor(group, world, { trees, kit, distTo, ok, reach = 75, phone = false, centre, size = 900, grid = null, sq = 64, send = null, openNear = Infinity, ends = null, fieldReach = phone ? 110 : 160, pictures = null }) {
  // where the wood is: a 4 m grid of cells within 7 m of a stem
  const C = 4, half = size / 2, NC = grid ? grid.NC : Math.ceil(size / C), cellOf = (x, z) => Math.floor((x - centre[0] + half) / C) + Math.floor((z - centre[1] + half) / C) * NC;
  const wood = grid ? grid.wood : new Uint8Array(NC * NC);
  for (let t = 0; t < (grid ? 0 : trees.length); t += 2) {
    const cx = Math.floor((trees[t] - centre[0] + half) / C), cz = Math.floor((trees[t + 1] - centre[1] + half) / C);
    for (let dz = -2; dz <= 2; dz++) for (let dx = -2; dx <= 2; dx++) {
      const x = cx + dx, z = cz + dz;
      if (x >= 0 && z >= 0 && x < NC && z < NC && dx * dx + dz * dz <= 4) wood[x + z * NC] = 1;
    }
  }
  // the floor's mask over the air photo, 1 px a cell: red the wood's floor, green the same floor carried out over the
  // open ground to the track (Martin, 16 Dec 2026: "any chance this could be extended all the way to the track? just
  // the bottom part and everything that sits ontop of it except plants and bushes and larger items? taking into account
  // all the real shade"), whole near the wood's edge and half of it by the track, within `reach` of the lap and, where
  // `openNear` says so, that many metres of a wood (Pirita's lap runs past gardens and streets too). The tarmac, the
  // gravel and a deck keep none (the ground's program), the grass's blades stand over it as before.
  let cv = grid ? grid.mask : null;
  if (!cv) { cv = document.createElement('canvas'); cv.width = NC; cv.height = NC; }
  {
    const g2 = cv.getContext('2d', { willReadFrequently: true }), img = grid ? g2.getImageData(0, 0, NC, NC) : g2.createImageData(NC, NC), px = img.data;
    // metres to the nearest wood cell, a two-pass chamfer over the grid (capped: nothing reads past 60 m)
    const dw = new Float32Array(NC * NC);
    for (let i = 0; i < NC * NC; i++) dw[i] = (grid ? px[i * 4] > 127 : wood[i]) ? 0 : 60;
    const D = C * Math.SQRT2;
    for (let z = 0; z < NC; z++) {
      for (let x = 0; x < NC; x++) {
        const i = x + z * NC; let v = dw[i];
        if (x > 0) v = Math.min(v, dw[i - 1] + C);
        if (z > 0) { v = Math.min(v, dw[i - NC] + C); if (x > 0) v = Math.min(v, dw[i - NC - 1] + D); if (x < NC - 1) v = Math.min(v, dw[i - NC + 1] + D); }
        dw[i] = v;
      }
      if (jobs.late()) yield;
    }
    for (let z = NC - 1; z >= 0; z--) {
      for (let x = NC - 1; x >= 0; x--) {
        const i = x + z * NC; let v = dw[i];
        if (x < NC - 1) v = Math.min(v, dw[i + 1] + C);
        if (z < NC - 1) { v = Math.min(v, dw[i + NC] + C); if (x < NC - 1) v = Math.min(v, dw[i + NC + 1] + D); if (x > 0) v = Math.min(v, dw[i + NC - 1] + D); }
        dw[i] = v;
      }
      if (jobs.late()) yield;
    }
    for (let i = 0; i < NC * NC; i++) {
      const isWood = dw[i] === 0;
      let open = 0;
      if (!isWood) {
        const x = centre[0] - half + ((i % NC) + 0.5) * C, z = centre[1] - half + (Math.floor(i / NC) + 0.5) * C;
        const d = distTo(x, z);
        if (d < reach) open = smooth(reach, reach - 15, d) * (openNear < 1e6 ? smooth(openNear, openNear * 0.5, dw[i]) : 1) * (0.5 + 0.5 * smooth(20, 0, dw[i]));
      }
      // (blue: the field litter over the open ground near the lap, wood or none: thatch, clover, worn earth,
      // molehills and seed heads, the ground's program; Martin, 17 Dec 2026)
      let field = 0;
      if (!isWood) {
        const x = centre[0] - half + ((i % NC) + 0.5) * C, z = centre[1] - half + (Math.floor(i / NC) + 0.5) * C;
        field = smooth(fieldReach, fieldReach - 20, distTo(x, z));
      }
      px[i * 4] = isWood ? 255 : 0; px[i * 4 + 1] = Math.round(open * 255); px[i * 4 + 2] = Math.round(field * 255); px[i * 4 + 3] = 255;
      if ((i & 4095) === 0 && jobs.late()) yield;
    }
    g2.putImageData(img, 0, 0);
  }
  yield;
  // plants: a jittered 1.3 m grid inside the wood and within reach of the laps
  const STEP = phone ? 2.2 : 1.3, fern = [], berry = [], scrub = [];
  for (let z = centre[1] - half; z < centre[1] + half; z += STEP) {
    // (a grid given: most of its cells are no wood, so a point is first asked of its own cell, jitter left out)
    const row = grid ? Math.floor((z - centre[1] + half) / C) * NC : 0;
    for (let x = centre[0] - half; x < centre[0] + half; x += STEP) {
      if (grid && !wood[row + Math.floor((x - centre[0] + half) / C)]) continue;
      const px = x + (hash(x, z) - 0.5) * STEP, pz = z + (hash(z, x) - 0.5) * STEP;
      const ci = cellOf(px, pz);
      if (ci < 0 || ci >= wood.length || !wood[ci]) continue;
      const d = distTo(px, pz);
      if (d > reach || !ok(px, pz)) continue;
      // what grows here: the broad community, whether it grows at all, and the long stretches nearly bare
      const kind = fbm(px / 55 + 3.1, pz / 55 - 8.4);
      const grows = fbm(px / 16 - 5.5, pz / 16 + 1.9);
      const sparse = fbm(px / 160 + 0.7, pz / 160 + 4.2);
      const thr = 0.42 + 0.3 * smooth(0.45, 0.62, sparse) - 0.08 * (1 - d / reach);
      let p = smooth(thr, thr + 0.12, grows);
      const lone = hash(px * 3.1, pz * 1.7) < 0.012;            // a handful anywhere, where nothing else grows
      if (p <= 0 && !lone) continue;
      const roll = hash(px * 1.31, pz * 0.77);
      if (!lone && roll > p) continue;
      const h = hash(px * 0.41, pz * 2.3);
      if (kind < 0.4) berry.push(px, pz, h, kind);
      else if (kind < 0.62) { if (roll < p * 0.55) fern.push(px, pz, h, kind); else if (roll < p * 0.8) berry.push(px, pz, h, kind); }
      else if (kind < 0.72) { if (roll < p * 0.3) scrub.push(px, pz, h, kind); }
      else if (roll < p * 0.18) scrub.push(px, pz, h, kind);
    }
    if (jobs.late()) yield;
  }
  // fallen wood: on a 9 m grid, one in five where the wood is, more where the floor is bare
  const logs = [];
  for (let z = centre[1] - half; z < centre[1] + half; z += 9) {
    for (let x = centre[0] - half; x < centre[0] + half; x += 9) {
      const px = x + (hash(x * 0.7, z) - 0.5) * 9, pz = z + (hash(z * 0.9, x) - 0.5) * 9, ci = cellOf(px, pz);
      if (ci < 0 || ci >= wood.length || !wood[ci] || distTo(px, pz) > reach || distTo(px, pz) < 6 || !ok(px, pz)) continue;
      if (hash(px * 2.1, pz * 0.6) > (phone ? 0.12 : 0.2)) continue;
      const L = hash(px * 0.37, pz * 1.9), way = hash(pz * 0.53, px * 1.1), ex = Math.cos(way * 6.283) * (1.2 + 2.5 * L), ez = -Math.sin(way * 6.283) * (1.2 + 2.5 * L);
      if (ends && !(ends(px - ex, pz - ez) && ends(px + ex, pz + ez))) continue;          // (walls near: neither end through one)
      logs.push(px, pz, L, way);
    }
    if (jobs.late()) yield;
  }
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), pv = new THREE.Vector3(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  // each kind in pieces of 64 m squares, each drawn only within `within` of the camera (src/still.js): a wood's floor
  // is only seen from near, and the far ones are left out of the frame and the shadow pass
  const NEAR = phone ? 0.65 : 1;           // (a phone draws each kind nearer)
  const pieces = (geo, mat, list, place, name, within, SQ = sq) => {
    const cells = new Map();
    for (let i = 0; i < list.length; i += 4) {
      const key = Math.floor(list[i] / SQ) + ',' + Math.floor(list[i + 1] / SQ);
      let c = cells.get(key); if (!c) cells.set(key, (c = [])); c.push(i);
    }
    const out = [];
    for (const idx of cells.values()) {
      // (in no order of place, for `floorFx`: the ones a lower graphics level keeps stand evenly)
      const key = new Map(idx.map((i) => [i, hash(list[i] * 5.7, list[i + 1] * 3.9)]));
      idx.sort((a, b) => key.get(a) - key.get(b));
      let im;
      if (name === 'wood floor logs') {
        im = new THREE.InstancedMesh(geo, mat, idx.length); im.matrixAutoUpdate = false;
        idx.forEach((i, n) => {
          const x = list[i], z = list[i + 1], h = list[i + 2], [w, hi, c] = place(x, z, h, list[i + 3]);
          pv.set(x, world.heightAt(x, z) - 0.05, z); q.setFromAxisAngle(up, h * 6.283);
          im.setMatrixAt(n, m.compose(pv, q, sc.set(w, hi, w))); im.setColorAt(n, c);
        });
        im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
        im.userData.list = idx.flatMap((i) => [list[i], list[i + 1], list[i + 2], list[i + 3]]);
      } else {
        // (each plant's place in 16 bytes: src/world/packcopies.js)
        const all = copies(idx.length);
        for (const i of idx) {
          const x = list[i], z = list[i + 1], h = list[i + 2], [w, hi, c] = place(x, z, h, list[i + 3]);
          all.put(x, world.heightAt(x, z) - 0.05, z, h * 6.283, w, hi, c.r, c.g, c.b);
        }
        im = all.mesh(geo, mat, { own: true });
        PLANT_PIECES.push(im); thin(im);
      }
      im.name = name; im.receiveShadow = true; im.userData.within = within * NEAR;
      haze.inAside(im, false);
      occlude(im);                         // (left out of the frame wholly behind something: src/occlude.js)
      out.push(im);
    }
    return out;
  };
  const logPieces = (list, mat) => {
    if (!list.length) return [];
    const geo = logGeometry(), eu = new THREE.Euler();
    return pieces(geo, mat, list, () => [1, 1, col.setRGB(1, 1, 1)], 'wood floor logs', 70, Math.max(192, sq)).map((im) => {
      // the shared placing laid it upright and round: lay each log along its own way, sunk into the floor
      for (let n = 0; n < im.count; n++) {
        im.getMatrixAt(n, m); pv.setFromMatrixPosition(m);
        const i = n, L = im.userData.list[i * 4 + 2], h2 = im.userData.list[i * 4 + 3];
        const len = 2 + 5 * L, rad = 0.09 + 0.16 * h2;
        const yaw = h2 * 6.283, hx = Math.cos(yaw) * len * 0.5, hz = -Math.sin(yaw) * len * 0.5;
        const y0 = world.heightAt(pv.x - hx, pv.z - hz), y1 = world.heightAt(pv.x + hx, pv.z + hz);
        eu.set(0, yaw, Math.atan2(y1 - y0, len));
        pv.y = (y0 + y1) * 0.5 + rad * 0.35;
        im.setMatrixAt(n, m.compose(pv, q.setFromEuler(eu), sc.set(len, rad, rad)));
        const tone = 0.75 + 0.45 * hash(pv.x * 3.3, pv.z), mossy = 0.6 + 0.8 * hash(pv.z * 1.7, pv.x);
        im.setColorAt(n, col.setRGB(tone, tone * (0.9 + 0.2 * mossy), tone * 0.95));
      }
      im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; im.computeBoundingSphere(); delete im.userData.list;
      return im;
    });
  };
  // the plants' pictures and the floor's go to the card a frame each before anything shows them (a picture first sent
  // in the drawing that shows it is a hitch: tools/drawn-lap.cjs)
  // (made once for the page: a town with several laps builds a floor for each, src/world/trackwoods.js)
  // (the ferns' and the bilberry's only where a floor has any: an iPhone's floors have no plants, and the two pictures
  // were 3.6 MB on its page and its card for nothing, Martin 19 Dec 2026: "trim the look on iphones")
  if (!SHARED) SHARED = { lmat: new THREE.MeshLambertMaterial({ vertexColors: true }) };
  if (!SHARED.fmat && (fern.length || berry.length)) {
    // (pictures: the plants' own, ready-made, { fern, sheet, uv }: Ahvenisto's, src/world/hml/plants.js)
    const fernTex = pictures?.fern ?? fernTexture(); yield; jobs.upload(fernTex); send?.(fernTex); yield;
    const berryTex = pictures?.sheet ?? berryTexture(); yield; jobs.upload(berryTex); send?.(berryTex); yield;
    SHARED.fmat = new THREE.MeshLambertMaterial({ map: fernTex, alphaTest: 0.5, side: THREE.DoubleSide, vertexColors: true });
    SHARED.bmat = new THREE.MeshLambertMaterial({ map: berryTex, alphaTest: 0.5, side: THREE.DoubleSide, vertexColors: true });
    // (a sheet seen from behind lit as from in front: three.js turns its normal over, and of two crossed sheets one stood dark)
    if (pictures) for (const m of [SHARED.fmat, SHARED.bmat]) m.onBeforeCompile = bothSides;
    treeTone(SHARED.fmat); treeTone(SHARED.bmat);
  }
  const { fmat, bmat, lmat } = SHARED;
  // (the trees' TREE CONTRAST, TREE COLOUR and TREES IN THE AIR on the plants too; one kind, so the ferns and the bilberry share their program as before; the logs keep the plain one they share with other things)
  const bush = kit?.bush();
  const made = [
    ...(fern.length ? pieces(fernGeometry(), fmat, fern, (x, z, h) => { const s = 0.55 + 1.15 * h * h + 0.2 * hash(z * 1.3, x); return [s, s * (0.75 + 0.5 * hash(z, x)), col.setRGB(0.7 + 0.34 * h, 0.8 + 0.2 * hash(x, z), 0.5 + 0.14 * h)]; }, 'wood floor ferns', 70) : []),
    ...(berry.length ? pieces(berryGeometry(pictures?.uv), bmat, berry, (x, z, h) => { const w = 0.8 + 0.7 * h, k = hash(x * 2.7, z); return [w, 0.22 + 0.24 * hash(z, x * 1.9), k < 0.1 ? col.setRGB(1.15, 0.78, 0.55) : col.setRGB(0.8 + 0.25 * h, 0.9 + 0.15 * k, 0.7)]; }, 'wood floor bilberry', 60) : []),
    ...(bush ? pieces(bush.geometry, bush.material, scrub, (x, z, h, k) => {
      const s = 0.55 + 0.9 * h, turn = fbm(x / 30 + 11, z / 30) * (k > 0.72 ? 1.4 : 0.8);
      return [s * 1.15, s, turn > 0.62 ? col.setRGB(1.85, 1.45, 0.38) : turn > 0.5 ? col.setRGB(1.3, 1.2, 0.5) : col.setRGB(0.72, 0.88, 0.66)];
    }, 'wood floor scrub', 120) : []),
    ...logPieces(logs, lmat),
  ];
  // a wood's floor in its own colours: the pastel pass leaves them (it took the logs to white)
  for (const im of made) {
    for (const a of [im.geometry.attributes.color, im.instanceColor]) if (a) (a.userData ||= {}).pastel = true;
    im.material.userData.pastel = true;
    yield; group.add(im);
  }
  // the floor over the photo
  if (!SHARED.fl) { SHARED.fl = floorTexture(phone ? 256 : 512); yield; jobs.upload(SHARED.fl.tex); send?.(SHARED.fl.tex); yield; }
  if (!SHARED.fm) { SHARED.fm = meadowTexture(phone ? 256 : 512); yield; jobs.upload(SHARED.fm.tex); send?.(SHARED.fm.tex); yield; }
  const fl = SHARED.fl, fm = SHARED.fm;
  // (with a cover, `grid.cover`: where the air photo has trees over the ground, in the mask's alpha; a plain list of numbers
  // then, as a canvas with an alpha would change its colours. TOOME_FLOOR in terrain.js)
  const mask = grid?.cover ? withCover(cv, grid.cover, NC) : new THREE.CanvasTexture(cv);
  mask.flipY = false; mask.minFilter = mask.magFilter = THREE.LinearFilter; mask.generateMipmaps = false;
  jobs.upload(mask); send?.(mask); yield;
  WOOD.tex.value = mask; WOOD.floor.value = fl.tex; WOOD.mean.value.copy(fl.mean);
  WOOD.meadow.value = fm.tex; WOOD.mmean.value.copy(fm.mean); WOOD.ok.value = 1;
  WOOD.rect.value.set(centre[0] - half, centre[1] - half, 1 / (NC * C), 1);
  // (the mask and its frame ride along unlisted, so a page with several floors can put each in place: trackwoods.js)
  return Object.defineProperty({ ferns: fern.length / 4, berry: berry.length / 4, scrub: scrub.length / 4, logs: logs.length / 4 }, 'own', { value: { mask, rect: WOOD.rect.value.clone(), mat: SHARED.bmat } });
}
