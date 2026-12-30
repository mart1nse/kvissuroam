// The rooms behind the windows of Helsinki's and Hämeenlinna's houses, and which of them are lit (26 Dec 2026, Martin, of the northern
// lights look of both: "life behind windows", "warm windows and lanterns definitely, not too dramatic with the gold and red").
// `?rooms=0` the windows of before.
//  - one picture for both cities (tools/hel/blender/rooms.py): sixteen rooms at home, four shops, what hangs and stands in a window. Each
//    room was taken from a known place before it, so where the eye's way through the pane meets the room's box says which pixel of the
//    picture it sees: a room with depth for one read. The cloth and the things on the sill are two reads more, only from near.
//  - which windows are lit is a rule of whole numbers (the window's, the house's) and the clock, the same wherever it is asked: in the
//    houses' own programs and for the light such a window throws on the pavement (src/world/spill.js). Each window keeps its light on or off
//    for ten to forty minutes: along a whole house one goes on or off some four times a minute. (At one to five minutes, as first made, one went
//    every second or two wherever one looked, and Martin saw windows that flicker: 26 Dec 2026.)
//  - no drawing, no program and nothing a frame but the clock.
import * as THREE from 'three';
import { EE_MORE, HEL, HML, RIGA } from '../city.js';
import { jobs } from '../jobs.js';
import { canvasPage } from './packfront.js';

// (and Estonia's cities, calmer: their walls worn only a little: Martin, 26 Dec 2026, "lightly yes, and not too dirty"; a share of 0.4 lit since 30 Dec, 0.3 before: he, "move lit windows from 0.3 to 0.4")
// (and Riga, 27 Dec 2026: its plaster stays clean, so its walls are not worn; how many windows are lit follows its theme's `litwin`)
export const ROOMS = (HML || HEL || RIGA || EE_MORE) && !/[?&]rooms=0\b/.test(typeof location === 'undefined' ? '' : location.search);

const none = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
none.needsUpdate = true;
// (uRooms: the share of the windows that are lit, the clock in seconds, 1 where the picture is the small one, how worn the walls are: 0.7 since
// Martin's "reduce the dirtyness effect by a bit", 1 as first made; uFall: how much darker a street is towards its bottom)
export const ROOM = { tRooms: { value: none }, uRooms: { value: EE_MORE ? new THREE.Vector4(0.4, 0, 0, 0.35) : RIGA ? new THREE.Vector4(0.34, 0, 0, 0) : new THREE.Vector4(0.36, 0, 0, 0.7) }, uFall: { value: EE_MORE ? 0.5 : RIGA ? 0.3 : 1 } };

// the picture, once a page: a phone's half as fine
let asked = false;
export function askRooms(phone) {
  if (asked || !ROOMS) return;
  asked = true;
  let bmp;
  fetch(`${import.meta.env.BASE_URL}data/hel/rooms${phone ? '-s' : ''}.webp`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.blob(); }).then((b) => createImageBitmap(b))
    .then((b) => { bmp = b; }, (e) => { console.warn('rooms:', e.message); bmp = null; });
  jobs.add(function* () {
    while (bmp === undefined) yield 'wait';
    if (!bmp) return;
    const cv = document.createElement('canvas');
    cv.width = bmp.width; cv.height = bmp.height;
    cv.getContext('2d', { willReadFrequently: true }).drawImage(bmp, 0, 0);
    bmp.close();
    const tex = yield* canvasPage(cv);
    tex.anisotropy = 1;
    ROOM.tRooms.value = tex; ROOM.uRooms.value.z = phone ? 1 : 0;
  }, 'rooms behind windows');
}
const t0 = Math.random() * 600;
export function roomClock(now) { ROOM.uRooms.value.y = t0 + (now * 0.001) % 86400; }

// ------------------------------------------------------------------ the rule
// (whole numbers: the houses' program and the light on the pavement must say the same of the same window)
export const LIT_GLSL = /* glsl */ `
  uniform vec4 uRooms;
  int rH(int a, int b) { uint x = uint(a) * 374761393u + uint(b) * 668265263u; x = (x ^ (x >> 13)) * 1274126177u; return int((x ^ (x >> 16)) & 1023u); }
  // how lit window \`win\` of house \`house\` is now, 0 to 1; what it is: 0 a home's, 1 an office's, 2 the stairs', 3 a shop's
  float roomLit(int win, int house, int kind) {
    float h = float(rH(win + 3, house * 7 + 5)) / 1024.0;
    if (kind == 3) return h < 0.8 ? 1.0 : 0.12;
    float share = uRooms.x * (kind == 1 ? 0.45 : kind == 2 ? 1.3 : 0.5 + float(rH(house, 77)) / 1024.0) * 1024.0;
    float P = 600.0 + 1800.0 * h, t = uRooms.y / P + h * 37.0, e = floor(t);
    int n = int(e) & 255;
    return mix(step(float(rH(win + ((n + 255) & 255) * 29, house * 5 + 1)) + 0.5, share), step(float(rH(win + n * 29, house * 5 + 1)) + 0.5, share), smoothstep(0.0, 0.9, (t - e) * P));
  }`;
// (a mark among the houses' parts, src/world/partkit.js: no part, but a light of the house for src/world/alive.js. Its figures: place, the
// wall's way, the window's low number, the house's, its width, its LAMP, a colour, less the wall's length in cm)
export const GLOW = 99, LAMP = { home: 0, office: 1, stairs: 2, shop: 3, lantern: 4, wall: 6 };
export function hash(a, b) { let x = (Math.imul(a, 374761393) + Math.imul(b, 668265263)) >>> 0; x = Math.imul(x ^ (x >>> 13), 1274126177) >>> 0; return (x ^ (x >>> 16)) & 1023; }

// ------------------------------------------------------------------ what is behind a pane
// (figures as in tools/hel/blender/rooms.py: a home is 3 by 3 m and 3.8 deep, seen from 3.2 m; a shop 6 by 3 and 5, from 4)
// (a dark room: black under the northern lights; before Estonia's bright evening a pane still has some of the sky's violet in it, or a street's fronts look full of holes)
const DARK = EE_MORE || RIGA ? 'vec3(0.062, 0.05, 0.115)' : 'vec3(0.022, 0.026, 0.034)';
export const ROOM_GLSL = /* glsl */ `${LIT_GLSL}
  uniform sampler2D tRooms;
  int kWin = 0, kHouse = 0, kKind = 0; float kLit = 0.0;      // (set by whoever asks for a window: which it is, whose, what kind of room)
  // a tile of the picture: its corner and its size in the whole picture's pixels, u to the right, v down
  vec3 rTap(vec2 at, vec2 size, vec2 uv, float lod) {
    float l = clamp(lod - uRooms.z, 0.0, 5.0), m = 0.5 * exp2(l + uRooms.z);
    vec2 p = at + clamp(uv * size, vec2(m), size - m);
    return textureLod(tRooms, vec2(p.x / 2048.0, 1.0 - p.y / 1024.0), l).rgb;
  }
  // q the point of the pane from its middle (m), hf its half sizes, d the eye's way a metre inwards, px metres a pixel; -> the light that
  // comes out, and in \`face\` what the sky's light shows of the cloth, the sill and the dark
  vec3 roomBehind(vec2 q, vec2 hf, vec2 d, float px, out vec3 face) {
    int h0 = rH(kWin, kHouse * 3 + 1), h1 = rH(kWin + 411, kHouse + 9), h2 = rH(kWin + 97, kHouse + 31);
    float r0 = float(h0) / 1024.0, r1 = float(h1) / 1024.0, tone = float(rH(kHouse, 5)) / 1024.0;
    bool shop = kKind == 3, far = px > 0.05;
    face = ${DARK};
    vec3 glow = vec3(0.0), warm = mix(vec3(1.0, 0.56, 0.23), vec3(1.0, 0.72, 0.42), r1);
    if (kLit > 0.004) {
      vec2 m = shop ? vec2(3.0, 1.5) : vec2(1.5);
      float s = max(1.0, max(hf.x / (m.x - 0.08), hf.y / 1.42)), D = (shop ? 5.0 : 3.8) * s, C = (shop ? 4.0 : 3.2) * s;
      m *= s;
      vec2 p = q + vec2((r0 * 2.0 - 1.0) * (m.x - hf.x) * 0.85, 0.03);
      float zx = d.x > 0.0 ? (m.x - p.x) / max(d.x, 1e-4) : (-m.x - p.x) / min(d.x, -1e-4), zy = d.y > 0.0 ? (m.y - p.y) / max(d.y, 1e-4) : (-m.y - p.y) / min(d.y, -1e-4);
      float z = clamp(min(zx, zy), 0.0, D), k = C / (C + z);
      vec2 uv = (p + d * z) / m * k * 0.5 + 0.5; uv.y = 1.0 - uv.y;
      if ((h2 & 1) == 1) uv.x = 1.0 - uv.x;
      int n = kKind == 1 ? 13 : kKind == 2 ? 14 : (h0 * 7 + h1) % 15; if (kKind == 0 && n == 13) n = 15;
      if (shop) n = rH(kHouse, 61) & 3;
      float l = log2(max(px, 1e-4) * 85.3 / s * k);
      glow = (shop ? rTap(vec2(float(n) * 512.0, 512.0), vec2(512.0, 256.0), uv, l) : rTap(vec2(float(n & 7), float(n >> 3)) * 256.0, vec2(256.0), uv, l));
      glow *= mix(vec3(1.32, 1.12, 0.92), vec3(1.4, 1.24, 1.1), tone);
      if (n == 7 && !shop) { float e = floor(uRooms.y * 0.7 + r0 * 50.0); glow *= 0.9 + 0.2 * mix(fract(sin(e * 12.99) * 437.5), fract(sin(e * 12.99 + 12.99) * 437.5), smoothstep(0.0, 1.0, fract(uRooms.y * 0.7 + r0 * 50.0))); }      // (a television's pictures)
      if (kKind == 2) glow *= 0.7;
      glow *= kLit;
    }
    if (!shop && kKind != 2) {
      // the cloth: two at the sides, two tied back, a thin one right over, a blind; in some nothing
      int c = kKind == 1 ? (r1 < 0.3 ? 3 : 9) : r1 < 0.34 ? 0 : r1 < 0.58 ? 1 : r1 < 0.7 ? 2 : r1 < 0.84 ? 3 : 9;
      if (c < 4) {
        vec2 a = (q + d * 0.05) / hf * 0.5 + 0.5;
        vec3 t = far ? (c == 2 ? vec3(0.5, 0.96, 0.4) : vec3(0.42, 0.42, 0.3)) : rTap(vec2(float(c) * 256.0, 768.0), vec2(256.0), vec2(a.x, 1.0 - a.y), log2(px * 128.0 / hf.x));
        vec3 dye = tone < 0.4 ? vec3(0.95, 0.92, 0.85) : tone < 0.6 ? vec3(0.86, 0.78, 0.62) : tone < 0.8 ? vec3(0.62, 0.72, 0.68) : vec3(0.8, 0.6, 0.52);
        face = mix(face, dye * t.b * 0.62, t.g);
        glow = mix(glow, warm * dye * (0.06 + 0.72 * t.r) * kLit + (c == 2 ? glow * 0.45 : vec3(0.0)), t.g);
      }
      // what stands on the sill; candles, a cord of bulbs and a paper star shine by themselves
      if (!far && kKind == 0 && h2 % 9 < 4 && hf.x > 0.36) {
        int k = (h0 + h2) & 7; float sc = clamp(hf.x / 0.62, 0.6, 1.0);
        vec2 b = q + d * 0.02; b = vec2(b.x / (1.4 * sc) + 0.5, 1.0 - (b.y - (k >= 6 ? hf.y - 0.72 * sc : -hf.y)) / (0.7 * sc));
        if (b.x > 0.0 && b.x < 1.0 && b.y > 0.0 && b.y < 1.0) {
          vec3 t = rTap(vec2(1024.0 + float(k & 3) * 256.0, 768.0 + float(k >> 2) * 128.0), vec2(256.0, 128.0), b, log2(px * 183.0 / sc));
          bool own = k == 1 || k >= 6;
          face = mix(face, vec3(0.5, 0.52, 0.5) * t.b * 0.55, t.g);
          glow = mix(glow, warm * t.r * (own ? 1.5 : 0.7 * kLit), t.g);
          if (own) glow += warm * 0.06;
        }
      }
    }
    return glow;
  }`;

// ------------------------------------------------------------------ walls and roofs that have stood in the rain (Martin, 26 Dec 2026, his pick: "rain
// streaks, green copper roofs and worn plaster catching the light"; the look's `wear`, WORN WALLS; 0 as new). Read by both cities' house
// programs, which bring hR, hNo and hBox. Kept light: a street of houses is lived in, not derelict.
// And first how a street's light falls (the same day, "do all 1-9 but ... reduce the bottom ogf the houses going that dark"; the look's `fall`
// STREETS DARKER BELOW): the sky's light reaches a tall house's upper floors and little of it the street's bottom. h over the ground floor,
// tall the wall's height: a two storey house in its garden has none of it.
export const WEAR_GLSL = /* glsl */ `
  uniform float uFall;
  vec3 wFall(float h, float tall) {
    float k = uFall * smoothstep(5.0, 13.0, tall), t = smoothstep(-2.0, clamp(tall, 8.0, 17.0), h);
    return 1.0 + k * mix(vec3(-0.4, -0.385, -0.34), vec3(0.1, 0.105, 0.14), t);
  }
  float wN(float x, float k) { float i = floor(x), f = x - i; return mix(hR(vec2(i, k)), hR(vec2(i + 1.0, k)), f * f * (3.0 - 2.0 * f)); }
  // what rain washed down from an edge: at u across, d under it, no longer than \`reach\`
  float wStreak(float u, float d, float reach, float k, float px) {
    if (d <= 0.0 || d >= reach) return 0.0;      // (the most of a wall lies under none: nothing is worked out there)
    float fine = 1.0 - smoothstep(0.02, 0.07, px), a = wN(u * 3.1, k) * 0.62 + (fine > 0.0 ? mix(0.5, wN(u * 17.0, k + 3.0), fine) : 0.5) * 0.38;
    return smoothstep(0.5, 0.78, a) * smoothstep(reach * (0.2 + 0.8 * wN(u * 1.3, k + 5.0)), 0.0, d) * step(0.0, d);
  }
  // kind: 0 plaster, 1 brick and stone, 2 boards, 3 sheets of metal; L: the wall's length, d: under the eaves, foot: over the ground
  vec3 wWall(vec3 c, vec3 base, float u, float L, float h, float d, float foot, float seed, float px, int kind, bool copper) {
    float w = uRooms.w, k = floor(seed * 255.0);
    if (w <= 0.0) return c;
    float s = wStreak(u, d, 3.6, k, px);
    c *= 1.0 - (kind == 0 ? 0.3 : kind == 1 ? 0.24 : 0.15) * w * s;
    if (copper) c = mix(c, c * vec3(0.6, 1.04, 0.88), min(1.0, 0.8 * w) * wStreak(u + 7.7, d, 2.6, k + 11.0, px));
    if (kind == 3) return c;
    // damp that has risen from the ground, its edge as uneven as the wall is (never over 1.21 m)
    if (foot < 1.21) {
      float tide = 0.18 + 0.75 * wN(u * 0.7, k + 9.0) + 0.16 * wN(u * 4.3, k + 13.0);
      c *= 1.0 - 0.2 * w * smoothstep(tide + 0.12, tide - 0.3, foot);
    }
    if (kind == 0 && L > 4.0 && fract(seed * 5.17 + 0.31) < 0.33 * w && px < 0.14) {
      // the top coat gone in places, most of it low down: an older, paler coat under it, bricks where that went too, and a lip that the low light finds
      // (a wall's ends stay whole, and a wall of a few metres altogether: a round tower is many of them, each beginning anew, and had one patch cut off six times over)
      vec2 q = vec2(u * 0.8 + k + floor(L * 7.0), h * 0.7);
      float n = hNo(q) * 0.62 + hNo(q * 4.3 + 3.0) * 0.28 + (px < 0.04 ? hNo(q * 17.0) : 0.5) * 0.1, t = 0.77 - 0.15 * exp(-max(foot, 0.0) * 0.45) + 0.3 * smoothstep(1.3, 0.2, min(u, L - u)), e = max(0.008, px * 0.6), m = smoothstep(t, t + e, n);
      if (n > t - 0.05) {
        vec3 un = mix(base, vec3(0.4, 0.375, 0.335), 0.6) * (0.86 + 0.2 * hNo(vec2(u, h) * 9.0));
        float deep = smoothstep(t + 0.075, t + 0.075 + e, n);
        if (deep > 0.0) { float r = floor(h / 0.075), x = u / 0.27 + mod(r, 2.0) * 0.5; un = mix(un, vec3(0.3, 0.13, 0.085) * (0.75 + 0.45 * hR(vec2(floor(x), r))) * (1.0 - 0.5 * max(hBox(fract(h / 0.075), 0.0, 0.13, px * 13.0), hBox(fract(x), 0.0, 0.05, px * 4.0)) * step(px, 0.04)), deep); }
        c = mix(c, un, m * 0.85);
        float up = hNo(q + vec2(0.0, 0.03)) * 0.62 + hNo((q + vec2(0.0, 0.03)) * 4.3 + 3.0) * 0.28 - (hNo(q) * 0.62 + hNo(q * 4.3 + 3.0) * 0.28), lip = smoothstep(t - 0.035, t, n) * smoothstep(t + 0.03, t, n) * (1.0 - smoothstep(0.02, 0.06, px));
        c *= 1.0 + lip * clamp(-up * 34.0, -0.5, 0.7);
      }
    }
    return c;
  }
  // from the ends of a window's sill, and less of it from between them: p from the window's middle, f its halves
  vec3 wSill(vec3 c, vec2 p, vec2 f, float k, float px) {
    float d = -p.y - f.y - 0.05;
    if (uRooms.w <= 0.0 || d < 0.0 || d > 1.7 || abs(p.x) > f.x + 0.07 + 2.0 * max(px, 0.02)) return c;
    float side = step(0.0, p.x), l = 0.35 + 1.3 * hR(vec2(k, side + 5.0)), e = max(px, 0.02);
    float s = hBox(abs(p.x), f.x - 0.03 - 0.05 * hR(vec2(k, side)), f.x + 0.07, e * 2.0) * smoothstep(l, 0.0, d) * step(0.3, hR(vec2(k, side + 9.0)));
    s = max(s, 0.5 * hBox(p.x, -f.x, f.x, e) * smoothstep(0.5, 0.8, wN(p.x * 9.0, k)) * smoothstep(l * 0.8, 0.0, d));
    return c * (1.0 - 0.26 * min(uRooms.w, 1.6) * s * smoothstep(0.0, 0.06, d));
  }
  // copper gone green: a along the eaves, s up the slope, g the roof's own mottle
  vec3 wCopper(vec3 c, float a, float s, float g, float seed, float px) {
    float st = wN(a * 2.3, seed * 91.0) * 0.6 + wN(a * 11.0, seed * 37.0) * 0.4 * (1.0 - smoothstep(0.05, 0.12, px)) + 0.2 * smoothstep(0.05, 0.12, px), l = dot(c, vec3(0.333)) / 0.16;
    vec3 v = mix(vec3(0.1, 0.25, 0.2), vec3(0.2, 0.44, 0.36), smoothstep(0.25, 0.75, st * 0.6 + g * 0.5));
    v = mix(v, vec3(0.115, 0.085, 0.06), smoothstep(0.62, 0.86, wN(s * 0.35 + a * 0.05, seed * 53.0) * 0.5 + g * 0.55) * 0.55);      // (still brown where water stands least)
    return mix(c, v, min(1.0, uRooms.w * 0.95));
  }`;
