// Tall grass along the Rapla kart track's edges (Martin, 14 Dec 2026: "is there a way to make the grass taller? wihtout
// not much perf impact. currently in miany cases i see that in the video the grass is almost as high as the inside
// kerbs", "it will not be one horizontal level, but is has depth like 15cm. it is more thick in the lower parts and
// more dense in th ehigher parts", and "perhaps this would make it cost a bit more aswell in traction").
//
// The ground's grass is a photo, flat. Real blades stand on it in a band outside each white line and behind the kerbs:
// tufts of tapered blades from 4 to 15 cm, many short and a few long, so the sward is thick low down and thins out to
// single tips. Light by these choices:
//  - a blade is one triangle, no see-through picture (nothing drawn twice over), no shadow cast;
//  - one tuft shape for all, drawn in instances, in pieces of 32 m of edge that are left out past WITHIN metres
//    (src/still.js userData.within): blades of 3 cm are less than a dot further off;
//  - each tuft takes the colour of the ground photo under it, tree shades and all (kart-grass.jpg, 79 KB, the
//    game's own ground pictures at 0.5 m a pixel with the tarmac filled in from the grass beside it, by
//    tools/race/rapla-grass-colours.py; read once and let go), so the band never shows as a stripe of another green;
//  - a phone and the extra low setup get a third of the tufts, nearer;
//  - past the band the whole clearing has thin grass of wider tufts with fewer blades, so the band has no end to see.
// The taller grass also holds the tyres less and drags them more: world.verge in kart.js (GRIP, DRAG below).
import { WIND, WINDY, WIND_GLSL } from '../wind.js';
import * as THREE from 'three';
import { BLADE_TONE, GRASS_FX } from './grassfx.js';
import { jobs } from '../../jobs.js';
import { copies } from '../packcopies.js';
import { DATA } from '../../city.js';
import { DAMP } from '../terrain.js';
import { TREE_PIC, TREE_SHADE_DECL, TREE_SHADE_OPEN, treeShadeUniforms } from '../treeshade.js';

export const GRIP = 0.9, DRAG = 0.03;       // the tall grass's share of plain grass's grip, and its extra rolling drag
const BAND = 7;                             // m of blades outside where the grass begins, thinning all the way (d = BAND u^3)
const CELL = 20;                            // m: a square of the clearing's thin grass
const PIECE = 16;                           // lap points (32 m) a piece

// Fewer tufts further off (15 Dec 2026, his Mac in fullscreen: the blades were 180 thousand triangles of a frame,
// most of them a pixel or less, and a triangle under a pixel costs the card as much as a big one). From THIN.near
// metres to THIN.far a tuft is left out by a rank of its own (a figure of its place, the same on the page and on the
// card) until only THIN.keep of them stand, each a little wider; a piece's tufts are in the order of that rank, so
// a piece wholly far off is drawn as its first ones only (`count`) and the card is not even given the rest.
// `?grassthin=0` all of them.
// And no blade past END (23 Dec 2026, Martin's pick of ten ideas: "7", blades only near the car): 32 m where it was 45 (a phone's
// 26, 30 before). They sink into the ground over the last quarter of the way; the ground's own picture there is the same to the
// eye, so nothing is painted in their place. And they thin out from 5 m, not 12, to a fifth, not three tenths, each wider for it. On the
// software card 57.6 to 41.7 ms of a frame's 1,250 at KART, half of the rest of it the two pieces beside the car.
const ALL = /[?&](grassthin|grasslit|rich)=0/.test(location.search);
const THIN = { near: 5, far: ALL ? 45 : 32, keep: ALL ? 1 : 0.2 }, END = (phone) => (phone ? (ALL ? 30 : 26) : THIN.far);
const rankOf = (x, z) => { const r = Math.fround(Math.fround(x * 0.7548777) + Math.fround(z * 0.5698403)); return r - Math.floor(r); };
const camAt = new THREE.Vector3();
const F = 9;                                // a tuft's figures while a piece is made: x y z, turn, width, height, its colour
// A piece's tufts into a mesh in the order of their ranks, a tuft in 16 bytes (src/world/packcopies.js; a matrix and a colour
// were 76), and only those a far piece keeps drawn. list: F plain numbers a tuft, one after another (an array a tuft was
// 70 thousand small arrays for the collector at Majoraadi)
function thinned(shape, mat, list, own = false) {
  const n = list.length / F, ranks = new Float32Array(n), order = new Uint32Array(n), sr = new Float32Array(n), all = copies(n);
  for (let k = 0; k < n; k++) { ranks[k] = rankOf(list[k * F], list[k * F + 2]); order[k] = k; }
  order.sort((a, b) => ranks[a] - ranks[b]);
  for (let k = 0; k < n; k++) {
    const o = order[k] * F;
    all.put(list[o], list[o + 1], list[o + 2], list[o + 3], list[o + 4], list[o + 5], list[o + 6], list[o + 7], list[o + 8]);
    sr[k] = ranks[order[k]];
  }
  const im = all.mesh(shape, mat, { own });
  if (THIN.keep < 1) {
    const s = im.userData.sphere;
    im.onBeforeRender = (r, sc_, cam) => {
      camAt.setFromMatrixPosition(cam.matrixWorld);
      const d = Math.max(0, camAt.distanceTo(s.center) - s.radius), t = Math.min(1, Math.max(0, (d - THIN.near) / (THIN.far - THIN.near)));
      const keep = (1 - (1 - THIN.keep) * t * t * (3 - 2 * t)) * GRASS_FX.value;      // (and the graphics level's share: grassfx.js)
      let lo = 0, hi = n;                                // (the first rank over keep)
      while (lo < hi) { const m = (lo + hi) >> 1; if (sr[m] <= keep) lo = m + 1; else hi = m; }
      im.count = Math.min(n, lo + 1);
    };
  }
  return im;
}
const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
const KX0 = -114, KZ0 = -172, KRES = 0.5;    // kart-grass.jpg's frame (tools/race/rapla-grass-colours.py)

// one tuft: blades round its middle, most of them short
function tuftShape(blades, spread = 1, tip = 1, tall = 1) {
  const rnd = rndOf(9), pos = [], col = [], nor = [];
  for (let k = 0; k < blades; k++) {
    const a = rnd() * 6.283, r = (0.02 + rnd() * 0.13) * spread, t = rnd(), hgt = (0.045 + 0.105 * t * t * t) * tall, w = 0.03 + rnd() * 0.02;
    const x = Math.cos(a) * r, z = Math.sin(a) * r, ya = rnd() * 6.283, lean = hgt * (0.15 + rnd() * 0.45), la = a + (rnd() - 0.5) * 2;
    pos.push(x - Math.cos(ya) * w / 2, 0, z - Math.sin(ya) * w / 2, x + Math.cos(ya) * w / 2, 0, z + Math.sin(ya) * w / 2, x + Math.cos(la) * lean, hgt, z + Math.sin(la) * lean);
    const top = 0.7 + (0.25 + (hgt / tall / 0.15) * 0.25) * tip;
    col.push(0.7, 0.7, 0.7, 0.7, 0.7, 0.7, top, top, top * 0.92);
    nor.push(0, 1, 0, 0, 1, 0, 0, 1, 0);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  return g;
}

// track: { P, HW, NORM, N }; begins(side, s): metres out from the white line where the grass begins at lap position s
// (past a kerb); world: heightAt, surfaceAt. Built in the place's queued job.
// thin: under 1 for fewer tufts a metre (the supermoto loop's gravel, kart.js).
// inside(x, z): the track's clearing, for the thin grass over all of it; box: [x0, z0, x1, z1] round it.
// tone: the blades' colour against the photo's (the ground's own shading of it: 0.8 at Rapla).
// pic: the ground's colours under the blades, { url, x0, z0, res } (Rapla's kart-grass.jpg by default; the Audru
// circuit's trial of the richer look has its own, tools/race/audru-grass-colours.py).
// colourAt(x, z, c): the colour under a tuft set into c (THREE.Color, linear), in place of a picture (the velodrome's
// field: its own lawn); bandOk(x, z): false where the band along the edge has none (the pitch); lift: metres the tufts stand over the map's ground (a grass mesh laid over it).
// tint: [r, g, b, amount], the picture's colour drawn towards that hue at its own brightness (Majoraadi's greener grass).
// tip: how much lighter a blade's tip is than its foot and how much it glows with the sun behind it (1; under 1 the
// blades sit into the ground's colour, the Audru circuit's); blades: a tuft's blades (10, a phone's 8); tall: their height.
// own: the blades keep their green where a place's paint goes pastel (src/world/pastel.js: a meadow is not paint).
// y(x, z): the ground's height, for a lap longer than the map loaded round the car as it is built. Without it the far part's blades stand on the
// coarse far ground, up to a metre in the air (Biķernieki; Martin, 29 Dec 2026: "some grass in the air").
// green: only where the picture's ground is not pale (Majoraadi's pale worn verges, the drag strip's pale shoulders beside
// the runway: blades of their colour stood like frost on them).
export function* tallGrass(group, world, { P, HW, NORM, N }, begins, { phone = false, inside = null, box = null, thin = 1, pic = null, tone = 0.8, colourAt = null, lift = 0, bandOk = null, green = false, tint = null, tip = 1, blades = 0, tall = 1, own = false, y = null } = {}) {
  const ground = y || ((x, z) => world.heightAt(x, z));
  const X0 = pic ? pic.x0 : KX0, Z0 = pic ? pic.z0 : KZ0, RES = pic ? pic.res : KRES;
  // the ground's colours: asked for first, waited for without holding the frame, decoded off the page
  // (createImageBitmap) and read off a canvas a strip a step (Majoraadi's megapixel read in one go was 10 ms)
  // (by fetch and not by an Image where the browser can: Safari's engine keeps an image element's unpacked picture, 4 MB of
  // Majoraadi's, for as long as anything holds the element, and the material's own functions hold on to this whole build)
  let px = null, pw = 0, ph = 0, done = !!colourAt, pict = null;
  if (!done) {
    const url = pic ? pic.url : `${DATA}kart-grass.jpg`, end = (p) => { pict = p; done = true; };
    const plain = () => { const img = new Image(); img.onload = () => end(img); img.onerror = () => end(null); img.src = url; };
    if (typeof createImageBitmap !== 'function') plain();
    else fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status))))).then((b) => createImageBitmap(b)).then(end, plain);
  }
  while (!done) yield 'wait';
  if (pict) {
    const cv = document.createElement('canvas'); cv.width = pw = pict.width; cv.height = ph = pict.height;
    const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(pict, 0, 0);
    pict.close?.(); pict = null;
    yield;
    px = new Uint8ClampedArray(pw * ph * 4);
    for (let y = 0; y < ph; y += 128) {
      const rows = Math.min(128, ph - y);
      px.set(cx.getImageData(0, y, pw, rows).data, y * pw * 4);
      if (jobs.late()) yield;
    }
    cv.width = cv.height = 0;
  }
  if (!px && !colourAt) return 0;
  // the colour under (x, z) at a shade, into c
  const under = (x, z, shade) => {
    if (colourAt) { colourAt(x, z, c); return c.multiplyScalar(shade); }
    const o = (Math.min(ph - 1, Math.max(0, Math.floor((z - Z0) / RES))) * pw + Math.min(pw - 1, Math.max(0, Math.floor((x - X0) / RES)))) * 4;
    c.setRGB(px[o] / 255 * shade, px[o + 1] / 255 * shade, px[o + 2] / 255 * shade, THREE.SRGBColorSpace);
    if (tint) {
      const l = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b, tl = 0.2126 * tint[0] + 0.7152 * tint[1] + 0.0722 * tint[2], a = tint[3];
      c.setRGB(c.r + (tint[0] * l / tl - c.r) * a, c.g + (tint[1] * l / tl - c.g) * a, c.b + (tint[2] * l / tl - c.b) * a);
    }
    return c;
  };
  // (green: the picture's ground under (x, z) is not pale, as a worn verge, a path or a shoulder is: bright and nearly grey)
  const greenAt = (x, z) => {
    const o = (Math.min(ph - 1, Math.max(0, Math.floor((z - Z0) / RES))) * pw + Math.min(pw - 1, Math.max(0, Math.floor((x - X0) / RES)))) * 4;
    const hi = Math.max(px[o], px[o + 1], px[o + 2]), lo = Math.min(px[o], px[o + 1], px[o + 2]);
    return hi <= 135 || hi - lo >= hi * 0.3;
  };
  const ok = green && px ? (x, z) => (!bandOk || bandOk(x, z)) && greenAt(x, z) : bandOk;
  yield 'frame';
  const PER_M = (phone ? 13 : 38) * thin;       // (thin: a second track's share of the tufts a metre)
  const WITHIN = END(phone), TONE = tone;     // (TONE: the ground's own shading of its photo)
  const shape = tuftShape(blades ? (phone ? Math.min(8, blades) : blades) : (phone ? 8 : 10), 1, tip, tall);
  // Lit as the ground under it is (Martin, 14 Dec 2026, of the grass as "a very large part of the view": it stood
  // unlit, so it was bright in the trees' shade and dull in the sun). Every blade takes the light as flat ground
  // does, whichever way it faces (a blade lit by its own side went black on its far side), and the trees' and the
  // car's shadows fall on it; a blade's tip glows when the low sun is behind it, and the blades sway from the clock on
  // the graphics card. `?grasslit=0` is the unlit grass.
  const LIT = !/[?&](grasslit|rich)=0/.test(location.search);
  const clock = { value: 0 }, tipU = { value: tip };
  const mat = LIT ? new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }) : new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
  if (LIT) {
    mat.onBeforeCompile = (sh) => {
      if (WINDY) sh.uniforms.uWind = WIND;
      sh.uniforms.uTime = clock; sh.uniforms.uDew = DAMP.dew; sh.uniforms.uGrassFx = GRASS_FX; sh.uniforms.uTip = tipU;
      if (TREE_PIC) treeShadeUniforms(sh);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', `#include <common>${WINDY ? WIND_GLSL : ''}\n        uniform float uTime;\n        uniform float uGrassFx;\n        varying float vTip;${TREE_PIC ? '\n        varying vec3 vTuft;' : ''}\n        #define THIN_NEAR ${THIN.near.toFixed(1)}\n        #define THIN_FAR ${THIN.far.toFixed(1)}\n        #define THIN_KEEP ${THIN.keep.toFixed(2)}\n        #define THIN_END ${WITHIN.toFixed(1)}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
        vTip = clamp(position.y / 0.15, 0.0, 1.0);
        #ifdef USE_INSTANCING
        {
          vec2 at = instanceMatrix[3].xz;${TREE_PIC ? '\n          vTuft = instanceMatrix[3].xyz;' : ''}
          // (fewer and wider tufts further off: see THIN at the top)
          float off_ = length((modelViewMatrix * instanceMatrix[3]).xyz), far_ = smoothstep(THIN_NEAR, THIN_FAR, off_);
          bool gone = fract(at.x * 0.7548777 + at.y * 0.5698403) > (1.0 - (1.0 - THIN_KEEP) * far_) * uGrassFx;
          transformed.xz *= 1.0 + 0.8 * far_ + 0.5 * (1.0 - uGrassFx);      // (and a little wider where the level keeps fewer)
          float ph = uTime * 1.3 + at.x * 0.21 + at.y * 0.17;
          transformed.xz += position.y * (vec2(0.16, 0.11) * (sin(ph) + 0.5 * sin(ph * 2.3 + 1.7)) + 0.05 * vec2(sin(uTime * 3.7 + at.y * 2.1), cos(uTime * 3.1 + at.x * 1.9)));${WINDY ? '\n          transformed.xz += position.y * uWind.xy * 0.75 * gustAt(at);      // (a gust goes over the field: src/world/wind.js)' : ''}
          transformed.y *= 1.0 - smoothstep(THIN_END * 0.75, THIN_END, off_);
          if (gone || off_ > THIN_END) transformed = vec3(0.0);        // (all three corners at one point: nothing to draw)
        }
        #endif`);
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', `#include <common>\n        varying float vTip;\n        uniform float uDew;\n        uniform float uTip;${TREE_PIC ? '\nvarying vec3 vTuft;' + TREE_SHADE_DECL : ''}`)
        .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n        normal = normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz);')
        // (the blades' colours were set for an unlit blade, a little under the photo's: as bright as the ground here)
        .replace('#include <color_fragment>', '#include <color_fragment>\n        diffuseColor.rgb *= 1.4;')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        ${!TREE_PIC ? '' : `// (in the woods' long shadows where the sun's own does not reach: treeshade.js)
        {
          ${TREE_SHADE_OPEN}
          if (tpOpen > 0.0) reflectedLight.directDiffuse *= 1.0 - tpOpen * treePicShade(vTuft);
        }`}
        #if NUM_DIR_LIGHTS > 0
        {
          float back = max(0.0, dot(normalize(-vViewPosition), directionalLights[0].direction));
          reflectedLight.indirectDiffuse *= 1.7;        // (in the shade the ground keeps more light than a flat sum gives)
          reflectedLight.directDiffuse *= 1.0 + uTip * vTip * vTip * (0.35 + 2.2 * back * back) * vec3(1.0, 0.9, 0.62);
          // (dew, the look's dew: a damp blade's tip gives back the sky when seen flat, and the sun in a glint)
          vec3 vd = normalize(vViewPosition);
          float flat_ = 1.0 - max(dot(vd, normal), 0.0);
          float glint = pow(max(dot(normalize(vd + directionalLights[0].direction), normal), 0.0), 50.0);
          totalEmissiveRadiance += uDew * vTip * (vec3(0.62, 0.4, 0.78) * 0.05 * flat_ * flat_ * flat_ + directionalLights[0].color * vec3(1.0, 0.75, 0.5) * 0.12 * glint);
        }
        #endif`);
    };
    mat.customProgramCacheKey = () => `tall grass lit ${WITHIN}`;
    mat.onBeforeRender = function () { clock.value = (performance.now() / 1000) % 3600; if (own) this.color.fromArray(BLADE_TONE); };      // (`this`: the packed copies draw a twin of it)
  }
  const c = new THREE.Color();
  const rnd = rndOf(31);
  let tufts = 0;
  for (const side of [1, -1]) {
    for (let p0 = 0; p0 < N; p0 += PIECE) {
      const list = [];
      for (let i = p0; i < Math.min(N, p0 + PIECE); i++) {
        const j = (i + 1) % N, len = Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]);
        for (let k = Math.round(len * PER_M); k > 0; k--) {
          const f = rnd(), u = rnd(), s = i + f;
          const nx = (NORM[i][0] + (NORM[j][0] - NORM[i][0]) * f) * side, nz = (NORM[i][1] + (NORM[j][1] - NORM[i][1]) * f) * side;
          const b0 = begins(side, s);
          if (b0 === null) continue;                                                          // (none here: the track's own say)
          const d = b0 + BAND * u * u * u;                                                    // (thickest beside the edge)
          const hw = HW[i] + (HW[j] - HW[i]) * f + d;
          const x = P[i][0] + (P[j][0] - P[i][0]) * f + nx * hw, z = P[i][1] + (P[j][1] - P[i][1]) * f + nz * hw;
          const size = 0.9 + rnd() * 0.7, yaw = rnd() * 6.283, shade = TONE * (0.84 + rnd() * 0.3);
          // (only on grass: not where the paddock's or the pit lane's tarmac joins, nor on another stretch of the lap)
          const far = Math.max(0, b0 + 0.75 - d);
          if (world.surfaceAt(x + nx * far, z + nz * far) !== 0) continue;
          if (ok && !ok(x, z)) continue;
          under(x, z, shade);
          list.push(x, ground(x, z) + lift - 0.005, z, yaw, size, size * (0.8 + rnd() * 0.45), c.r, c.g, c.b);
        }
        if (jobs.late()) yield;
      }
      if (!list.length) continue;
      const im = thinned(shape, mat, list, own);
      im.name = 'tall grass'; im.userData.within = WITHIN; im.receiveShadow = LIT;
      group.add(im);
      tufts += list.length / F;
      yield;
    }
  }
  // ---- the rest of the clearing (Martin, 14 Dec 2026, of the band alone: "can you broaden the area the grass is on? it
  // can be with lower quality in the middle parts of the track that are more far away but currenlty it ends very
  // shaerply"): thin grass over all of it, wider tufts of fewer blades, in squares of CELL metres; the band above thins
  // out into it over its 7 m
  if (inside && box) {
    const PER_M2 = phone ? 0.4 : 1.6, wide = tuftShape(phone ? 5 : 7, 2.2, tip, tall), eps = 0.25;
    const grass = (x, z) => world.surfaceAt(x, z) === 0;
    for (let cx = box[0]; cx < box[2]; cx += CELL) for (let cz = box[1]; cz < box[3]; cz += CELL) {
      const list = [];
      for (let k = Math.round(CELL * CELL * PER_M2); k > 0; k--) {
        if ((k & 31) === 0 && jobs.late()) yield;        // (before a point is turned down: a square outside the clearing turns them all down)
        const x = cx + rnd() * CELL, z = cz + rnd() * CELL, size = 1 + rnd() * 0.6, yaw = rnd() * 6.283, tall = 0.8 + rnd() * 0.45, shade = TONE * (0.84 + rnd() * 0.3);
        if (!inside(x, z) || !grass(x, z) || !grass(x + eps, z) || !grass(x - eps, z) || !grass(x, z + eps) || !grass(x, z - eps)) continue;
        under(x, z, shade);
        list.push(x, ground(x, z) + lift - 0.005, z, yaw, size, tall, c.r, c.g, c.b);
      }
      if (!list.length) continue;
      const im = thinned(wide, mat, list);
      im.name = 'tall grass'; im.userData.within = WITHIN; im.receiveShadow = LIT;
      group.add(im);
      tufts += list.length / F;
      yield;
    }
  }
  px = null;          // (the material's own functions hold on to this whole build: 3.7 MB of Majoraadi's picture for the rest of the visit)
  return tufts;
}
