// The streets of stone, no two alike (Martin, 26 Dec 2026, with three photographs of real ones: "perhaps also some more depth and variance.
// different gaps. different levels of worness and depth between the rocks ... double tracks a bit worn in in the most heavy traffic places ... some
// repaired patches and a very few stones missing here and there ... a bit of a domed shape ... also a few very new ones like now which are more or less
// perfect", then of eight more ideas "you can do all! not too dramatic with some of them but what makes a nice balance!").
// How a street was laid and worn is settkinds.js; roadtex.js paints it into the tone picture, one dot of a metre or two at a time; here are the lines of the
// ground's program (terrain.js) that read it and draw the stones. No picture, no program and no shape more, and one read of the noise sheet for four fewer texels:
//   settStreet   what street this is, how far the point is from its middle, its wheels' tracks, its patches of tarmac, the dips round its covers
//   settCell     which stone a point is on, in rows or in arcs (the segments of a circle pavers lay between two strings)
//   settHigh     how high that stone stands there; stone3d.js follows the eye's way down to it
//   settLook     the stone's colour, its joint, its moss and its shine
// Only pages whose stones stand up (STONE_3D) and whose streets are laid in rows; the live Estonian cities keep the lines of before in terrain.js.
import * as THREE from 'three';
import { RIGA } from '../city.js';
import { SETT_DEEP, settMarch } from './stone3d.js';

// The covers nearest the camera, for the soft dip in the stones round each (lids.js and irons.js say where they are): x, z, how deep in m, how much
// water stands in it. Eight; one that is only just the eighth nearest has no dip yet, so none comes at once.
// And the same eight places once more as four lists of four (x, z, x, z), which a pixel asks all at once whether any is near: most have none, and one after another
// they were a tenth of a stone street's drawing.
export const DIPS = { value: Array.from({ length: 12 }, () => new THREE.Vector4(0, 0, 0, 0)) };
const at = [];       // x, z, deep, water of every cover that lies near and has one
export function dipsClear() { at.length = 0; }
export function dipsAdd(x, z) {
  const a = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453, u = a - Math.floor(a);
  if (u < 0.62) at.push(x, z, 0.018 + 0.05 * (0.62 - u), u < 0.27 ? 0.6 + u : 0);
}
const order = new Float64Array(9);
export function dipsPut(px, pz) {
  const n = at.length, D = DIPS.value;
  order.fill(Infinity);
  for (let i = 0; i < n; i += 4) {
    let d = (at[i] - px) * (at[i] - px) + (at[i + 1] - pz) * (at[i + 1] - pz);
    for (let k = 0; k < 9; k++) if (d < order[k]) { const o = order[k]; order[k] = d; d = o; }
  }
  const far = Math.min(1600, order[8]), near = 0.55 * far;
  let k = 0;
  for (let i = 0; i < n && k < 8; i += 4) {
    const d = (at[i] - px) * (at[i] - px) + (at[i + 1] - pz) * (at[i + 1] - pz);
    if (d < far) D[k++].set(at[i], at[i + 1], at[i + 2] * Math.min(1, (far - d) / (far - near)), at[i + 3]);
  }
  for (; k < 8; k++) D[k].set(1e5, 1e5, 0, 0);
  for (let i = 0; i < 4; i++) { const o = i < 2 ? 0 : 4, c = i % 2 ? 'y' : 'x'; D[8 + i].set(D[o][c], D[o + 1][c], D[o + 2][c], D[o + 3][c]); }
}

export const SETTS_GLSL = /* glsl */ `
uniform vec4 uDips[12];
float sWear = 0.36, sMix = 0.5, sArc = 0.0, sTrack = 0.0, sQuiet = 0.6, sTar = 0.0, sWet = 0.0, sDip = 0.0, gPolish = 0.0;
vec2 sAl = vec2(0.0, 1.0), sAc = vec2(1.0, 0.0), sTp = vec2(0.0);
// (a street 10 km from the map's middle counts its stones by the ten thousand, where a card's sine says the same for all of them: so round and round in 1024)
float sHash(vec2 p) { vec3 q = fract(mod(p, 1024.0).xyx * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec4 sPatch = vec4(0.0, 0.0, 0.0, 9.0);            // (a stretch laid again: its middle, how it was laid, how far from its edge in m)

// a cover's dip and a wheel's track are hollows of a few centimetres over a hand or two: too fine for the ground's own shape, so they lean the light
void settStreet(vec2 uv, vec2 w, float mpt, float px) {
  // the four dots round here, and the one most of them agree with: at a street's edge a dot is half the ground's beside it and says nothing true
  vec2 c = uv * vec2(textureSize(uTone, 0)) - 0.5, f = fract(c);
  ivec2 i = ivec2(floor(c));
  vec4 A = texelFetch(uTone, i, 0), B = texelFetch(uTone, i + ivec2(1, 0), 0), C = texelFetch(uTone, i + ivec2(0, 1), 0), D = texelFetch(uTone, i + ivec2(1, 1), 0);
  vec4 b = floor(vec4(A.b, B.b, C.b, D.b) * 255.0 + 0.5), k = vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y);
  vec4 n = vec4(equal(b, b.yxxx)) + vec4(equal(b, b.zzyy)) + vec4(equal(b, b.wwwz)), s = step(222.5, b) * 1000.0 * (n + 1.0) + b + 0.9 * k;
  vec4 t = A; float m = s.x, code = b.x;
  if (s.y > m) { t = B; m = s.y; code = b.y; }
  if (s.z > m) { t = C; m = s.z; code = b.z; }
  if (s.w > m) { t = D; code = b.w; }
  sTone = t;
  float a = t.g * 3.14159265;
  sAl = vec2(cos(a), sin(a)); sAc = vec2(sAl.y, -sAl.x);
  vec2 wv = vec2(texture2D(uDetail, w * 0.0021).r, texture2D(uDetail, w.yx * 0.0021 + 0.3).r) * 2.0 - 1.5;
  sTp = vec2(dot(w, sAc), dot(w, sAl)) + 0.11 * wv;
  if (t.r < 0.35) return;                            // (a yard's paving stones: pavers in terrain.js)
  float n1 = texture2D(uDetail, w * 0.0063 + 0.19).r * 2.0 - 1.0, use = 0.0;
  if (code > 222.5 && code < 254.5) {
    code -= 223.0;
    use = floor(code / 8.0);
    float age = mod(code, 4.0);
    sMix = mod(floor(code / 4.0), 2.0);
    sWear = (age < 0.5 ? 0.06 : age < 1.5 ? 0.36 : age < 2.5 ? 0.68 : 0.95) + (age < 0.5 ? 0.05 : 0.34) * (n1 - 0.5);
    sArc = step(2.5, use);
    if (use > 0.5 && use < 2.5) {
      // how far from the middle, as each dot that is of this street would have it here
      vec4 q = k * vec4(equal(b, vec4(code + 223.0))), dx = vec4(-f.x, 1.0 - f.x, -f.x, 1.0 - f.x) * mpt, dz = vec4(-f.y, -f.y, 1.0 - f.y, 1.0 - f.y) * mpt;
      vec4 o = (vec4(A.r, B.r, C.r, D.r) * 255.0 - 185.5) * (14.0 / 139.0) * (1.0 - 2.0 * step(0.5, abs(vec4(A.g, B.g, C.g, D.g) - t.g))) - dx * sAc.x - dz * sAc.y;
      float off = dot(q, o) / max(dot(q, vec4(1.0)), 1e-4), l = abs(off), g = sign(off);
      if (use > 1.5) { l -= 1.75; g *= sign(l); l = abs(l); }
      l -= 0.78;
      sTrack = exp(-l * l * 14.0) * smoothstep(0.02, 0.35, sWear) * (0.55 + 0.6 * n1);
      gLean -= sAc * (g * l * 28.0 * 0.022 * sTrack);            // (22 mm deep at most)
      sQuiet = 0.35;
    } else sQuiet = 1.0;
  }
  // the covers near the camera: the stones round them have sunk a little, and water stays
  vec4 dx = w.x - uDips[8], dz = w.y - uDips[9], ex = w.x - uDips[10], ez = w.y - uDips[11];
  dx = min(dx * dx + dz * dz, ex * ex + ez * ez);
  if (min(min(dx.x, dx.y), min(dx.z, dx.w)) < 1.9) for (int j = 0; j < 8; j++) {
    vec4 L = uDips[j];
    vec2 e = w - L.xy;
    float r2 = dot(e, e);
    if (L.z > 0.0 && r2 < 1.9) {
      float h = exp(-r2 * 2.6);
      gLean -= e * (5.2 * L.z * h);
      sDip = max(sDip, h * L.z * 28.0);
      // (the water lies to one side of the cover, in the lowest stones, not in a ring round it)
      vec2 o = e - 0.36 * vec2(cos(L.w * 37.0), sin(L.w * 37.0));
      if (L.w > 0.0) sWet = max(sWet, L.w * smoothstep(0.50, 0.68, exp(-dot(o, o) * 3.6) + 0.42 * (textureLod(uDetail, w * 0.19, 1.0).r - 0.75)) * min(1.0, L.z * 40.0));
    }
  }
  // what was opened and closed again: here with stones of another day, there with tarmac. One place in a stretch of 13 m at most
  if (sWear > 0.2) {
    vec2 P = sTp / vec2(5.2, 13.0), I = floor(P);
    float e1 = sHash(I), e2 = fract(e1 * 57.31 + 0.17), e3 = fract(e1 * 91.7 + 0.41), e4 = fract(e1 * 137.9 + 0.23), e5 = fract(e1 * 211.3 + 0.67);
    float tar = 0.085 * smoothstep(0.3, 0.9, sWear), wide = e1 < tar ? 0.55 : 1.0;        // (a hole of the waterworks' in tarmac, not a lane of it)
    vec2 d = abs((fract(P) - 0.3 - 0.4 * vec2(e2, e3)) * vec2(5.2, 13.0)) - vec2(0.45 + 0.95 * wide * e4, 0.55 + 2.0 * wide * e5 * e5);
    float l = max(d.x, d.y);
    if (e1 < tar && l < 0.25) {
      float r = l + 0.16 * (texture2D(uDetail, w * 0.17 + 0.4).r * 2.0 - 1.5) + 0.05 * (texture2D(uDetail, w * 0.9).r * 2.0 - 1.5);
      sTar = 1.0 - smoothstep(-0.015 - px, 0.015 + px, r);
    } else if (e1 >= tar && e1 < tar + 0.2) sPatch = vec4(e2, e3, e4, l);
  }
}

// ---- one stone: which (sI), where in it (sM, metres from its middle), how big (sB, half of it), and its own way along (sX), all in the street's way
vec2 sI = vec2(0.0), sM = vec2(0.0), sB = vec2(0.1), sX = vec2(1.0, 0.0);
float sH1 = 0.0, sH3 = 0.0, sGone = 0.0;
vec2 sZ = vec2(1.0);                                // (2: two stones drawn as one, that way: settLook, further off)
void settCell(vec2 p) {
  if (sArc > 0.5) {
    // arcs 1.36 m from string to string, a quarter of a circle each; every course the one before moved on, so its stones narrow to the sides as they do in a street
    const float W = 1.36, R = 0.9617;
    float H = 0.112 * sZ.y;
    float u = p.x / W, col = floor(u), x = (u - col - 0.5) * W, th = asin(clamp(x / R, -1.0, 1.0)), ct = cos(th), st = x / R;
    float y = p.y - R * ct + 0.37 * W * mod(col, 2.0), r = floor(y / H), dy = y - r * H, n = 12.0 / sZ.x, l = 2.0 * 0.7854 * R / n;
    float h = sHash(vec2(r, col + 7.0)), along = (R * th - dy * st) / l + 0.5 * mod(r, 2.0) + 0.2 * (h - 0.5);
    sI = vec2(floor(along) + 31.0 * col, r);
    sB = 0.5 * vec2(l, H * ct);
    sM = vec2((fract(along) - 0.5) * l, (dy - 0.5 * H) * ct);
    sX = vec2(ct, -st);
  } else {
    // rows across the street: in an old one no two of a width, and none quite straight
    p.y += sWear * (0.030 * sin(p.y * 4.7 + 1.3) + 0.022 * sin(p.y * 11.9) + 0.012 * sin(p.x * 2.9 + p.y * 0.7));
    float k = 6.6 / sZ.y, r = floor(p.y * k), h = sHash(vec2(r, 3.0)), l = 5.4 / sZ.x * (0.78 + 0.5 * fract(h * 7.7));
    vec2 q = vec2(p.x * l + h, p.y * k);
    sI = floor(q);
    sB = 0.5 / vec2(l, k);
    sM = (fract(q) - 0.5) * 2.0 * sB;
    sX = vec2(1.0, 0.0);
  }
  sH1 = sHash(sI);
  sH3 = fract(sH1 * 61.7 + 0.73);
  float t = (fract(sH1 * 17.13 + 0.31) - 0.5) * (0.03 + 0.21 * sWear);
  sM = vec2(sM.x - t * sM.y, sM.y + t * sM.x);
  sGone = step(fract(sH1 * 47.3 + 0.9), 0.0034 * smoothstep(0.45, 0.95, sWear) * (1.0 - 0.7 * sTrack));      // (one in 300 of an old street's)
}
// how far a point is from its stone's edge, + in the joint: the gap, the corners' round. sN: which way its edge lies
vec2 sN = vec2(0.0);
float settEdge() {
  // (hewn by hand: no side of an old one quite straight beside its neighbour's, so a gap opens and closes along it)
  float r = 0.009 + 0.021 * sWear, h = fract(sH1 * 83.9 + 0.47);
  vec2 gap = 0.0045 + sWear * (0.0085 * (0.45 + 1.1 * vec2(h, sH3)) + 0.05 * sM.yx * (vec2(sH3, h) - 0.5) * sign(sM));
  sN = max(abs(sM) - sB + r + gap, 0.0);
  return length(sN) - r;
}
float settHigh(vec2 p) {
  settCell(p);
  if (sGone > 0.5) return 0.0;
  float e = clamp(1.0 + settEdge() / (0.011 + 0.026 * sWear), 0.0, 1.0), rough = sWear * (1.0 - 0.55 * sTrack);
  vec2 m = sM / sB;
  return (1.0 - e * e) * (1.0 - (0.04 + 0.26 * rough) * (1.0 - sH3) - (0.03 + 0.19 * rough) * dot(m, m));
}
${settMarch('settLaid', 'settHigh')}
// how deep this street's joints are, 1: a sett's of before
float settDeep() { return (0.62 + 0.85 * sWear) * (1.0 - 0.35 * sTrack); }
// what is between the stones and on them. p: where the eye meets them, w: on the map; near: how much of them stands up (stone3d.js)
// (sFw: how wide a pixel is on the ground, across the street and along it)
vec3 settLook(vec2 w, vec2 sFw, float grain, float kerbside, float foot, float near, out float shine, out vec2 lean, out float seen) {
  float W = max(sFw.x, sFw.y);
  seen = 1.0 - smoothstep(0.17, 0.38, W);
  // moss and grass where nobody drives: from the kerbs and the posts' feet inwards, and in a quiet street all over; an olive, no emerald before northern lights
  float ms = texture2D(uDetail, w * 0.031 + 0.61).r * 2.5 - 1.68 + 0.34 * kerbside + 0.36 * foot + ${RIGA ? '0.24' : '0.42'} * (sQuiet - 0.6) + 0.10 * (sWear - 0.4) - 0.7 * sTrack - 0.5 * (1.0 - smoothstep(0.08, 0.3, sWear));
  float again = sPatch.w < 8.0 ? 1.0 - smoothstep(-0.02, 0.02 + W, sPatch.w) : 0.0, top = 0.0;
  vec3 c, close = vec3(0.0);
  lean = vec2(0.0);
  // (the stones themselves only where one is still to be seen: some 25 m, and most of a street lies further off. Until 29 Dec 2026 they were let out from 10 m
  // and gone by 16, as a course is a pixel high there: a line across the street beside the car, detailed before it and one dark shade after (Martin: "possible to
  // extend ahead for like 10 more m or so the detailed part?"). Seen so flat a stone is ten times as wide as high: two courses drawn as one stand
  // for them further on, whole stone by whole stone, and nobody sees which is which)
  if (seen > 0.0) {
    vec2 big = smoothstep(0.09, 0.16, sFw);
    float bg = max(big.x, big.y);
    if (bg > 0.0) { sZ = 1.0 + step(bg, big); settCell(sTp); if (fract(sH1 * 7.31) >= bg) sZ = vec2(1.0); }
    if (bg <= 0.0 || sZ == vec2(1.0)) settCell(sTp);
    float h4 = fract(sH1 * 29.31 + 0.11), h5 = fract(sH1 * 83.9 + 0.47), h2 = fract(sH1 * 17.13 + 0.31), d = settEdge();
    // (how steep its round edge falls away there, less of it down at its foot, which stands in its neighbour's shade, and where a pixel is as wide as the edge: it sparkled)
    if (near > 0.0) {
      float e = clamp(1.0 + d / (0.011 + 0.026 * sWear), 0.0, 1.0);
      vec2 g = sN * sign(sM) * (-2.0 * e * (1.0 - e * e) * ${SETT_DEEP} * near * 0.02 / ((0.023 + 0.5 * W) * (0.011 + 0.026 * sWear) * max(length(sN), 1e-4)));
      gSt.xy = sX * g.x + vec2(-sX.y, sX.x) * g.y;
    }
    // (a stretch laid again, by whole stones: tighter and of another load)
    if (sPatch.w < 8.0) again = 1.0 - smoothstep(-0.02, 0.02 + W, sPatch.w - dot(sM, sX));
    top = (1.0 - smoothstep(-0.006 - 0.5 * W, 0.004 + 0.5 * W, d)) * (1.0 - sGone);
    top = mix(top, 0.85, smoothstep(0.14, 0.32, W));      // (a joint is no line there, or they come and go from frame to frame)
    // the granite: greys, warm and cool; in a mixed street pink, dark red and near black among them
    c = mix(vec3(0.298, 0.274, 0.252), vec3(0.262, 0.268, 0.285), smoothstep(0.35, 0.65, h4));
    float pink = mix(0.05, 0.27, sMix), red = mix(0.015, 0.085, sMix), dark = mix(0.05, 0.17, sMix);
    if (h5 < 0.10) c = vec3(0.41, 0.392, 0.365);
    else if (h5 > 1.0 - pink) c = mix(vec3(0.355, 0.255, 0.232), vec3(0.385, 0.30, 0.268), h4);
    else if (h5 > 1.0 - pink - red) c = vec3(0.262, 0.165, 0.15);
    else if (h5 > 1.0 - pink - red - dark) c = vec3(0.182, 0.184, 0.196);
    c *= mix(1.0, 0.72 + 0.56 * sH3, 0.35 + 0.65 * min(1.0, sWear + 0.2)) * mix(1.10, 0.95, sWear);
    c *= 1.0 + again * mix(-0.2, 0.2, sPatch.x);
    // (the round of its top, and which way it leans by itself)
    vec2 m = sM / sB, s = m * smoothstep(-0.05, 0.0, d) * (0.24 + 0.42 * sWear) + (vec2(h2, sH3) - 0.5) * (0.05 + 0.34 * sWear) * (1.0 - 0.5 * sTrack);
    s = sX * s.x + vec2(-sX.y, sX.x) * s.y;
    lean = sAc * s.x + sAl * s.y;
    c *= 1.0 + (0.8 - 0.6 * min(1.0, near)) * dot(lean, normalize(uSunDir.xz));
    // where the wheels go the stones are dark, smooth and all of a shade, and black in between
    c = mix(c, vec3(dot(c, vec3(0.3, 0.45, 0.25))) * vec3(0.93, 0.94, 0.98), 0.34 * sTrack) * (1.0 - 0.2 * sTrack);
    vec3 fill = mix(mix(vec3(0.15, 0.135, 0.118), vec3(0.098, 0.088, 0.078), min(1.0, sWear * 1.4)), vec3(0.06, 0.056, 0.055), sTrack);
    ms = smoothstep(0.46, 0.72, ms - 0.4 * again);
    fill = mix(fill, mix(vec3(0.062, 0.066, 0.023), vec3(0.122, 0.124, 0.043), grain), ms);
    top *= 1.0 - 0.85 * ms * smoothstep(-0.03, -0.004, d + 0.02 * (grain - 0.5));
    close = mix(fill, c, top) * (0.82 + 0.36 * (grain - 0.25) * (1.0 - 0.5 * sTrack));
  } else ms = smoothstep(0.46, 0.72, ms - 0.4 * again);
  // beyond the single stone: courses and patches of a metre, of four and of twenty; a new street is one even shade
  float q0 = 0.0, q1 = texture2D(uDetail, w * vec2(0.013, 0.027)).r * 2.0 - 1.0, q2 = texture2D(uDetail, w * 0.0041 + 0.4).r * 2.0 - 1.0, q3 = texture2D(uDetail, w * 0.0009 + 0.7).r * 2.0 - 1.0;
  if (seen < 1.0) q0 = textureLod(uDetail, w * vec2(0.055, 0.12) + 0.6, max(0.0, log2(W * 20.0))).r * 2.0 - 1.0;       // (near the car nothing asks for it: what the stones further on cost is given back there)
  float uneven = 0.45 + 0.55 * min(1.0, sWear * 1.5);
  vec3 far = vec3(0.248, 0.224, 0.21) * mix(0.98, 0.48 + 0.34 * q0 + 0.32 * q1 + 0.3 * q2, uneven) * mix(vec3(1.06), vec3(1.05, 0.965, 0.95), sMix) * (1.0 - 0.2 * sTrack) * (1.0 + again * mix(-0.2, 0.2, sPatch.x));
  far = mix(far, far * vec3(0.86, 0.95, 0.62), 0.5 * ms);
  c = mix(far, close * mix(1.0, 0.86 + 0.26 * q2, uneven), seen) * mix(1.0, 0.84 + 0.24 * q3, uneven) * mix(vec3(1.0), mix(vec3(1.05, 0.98, 0.95), vec3(0.96, 1.0, 1.05), q1), uneven);
  // the driven tops are polished like glass, the rest stay matt
  shine = mix(0.2 + 0.7 * q0, top * (0.3 + 1.1 * sH3), seen) * mix(1.0, 0.72, sWear) * (1.0 + 0.7 * sTrack);
  gPolish = sTrack * mix(0.55, top * (0.55 + 0.45 * sH3), seen);
  // (in a dip: damp and dark, and a little water that leaves the highest stones dry)
  float low = mix(0.7, 1.0 - 0.75 * top * (0.4 + 0.6 * sH3), seen);
  sWet *= smoothstep(0.25, 0.6, sWet * (0.5 + 0.8 * low));
  c *= (1.0 - 0.3 * min(1.0, sDip)) * (1.0 - 0.35 * sWet);
  lean *= 0.16 * seen * (1.0 - 0.5 * sTrack) * (1.0 - sWet);
  return c;
}
`;
