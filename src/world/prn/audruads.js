// Sponsors' banners round the Audru circuit (Pärnu, ?audru=1; Martin 9 Dec 2026, with stills of his onboard video and the
// Land Board's air photos):
//  - "make the plank in this right side here a bit higher and add andersons banners to the plank, repeating. perhaps
//    again clickable, logged and added to andersons stats": the black belt barrier along the right of the long straight
//    after the hairpin, a little higher, Anderson's banners all along its track face (src/world/prn/audru.js marks it);
//  - "in the fast lefthander there should be a metal barrier on the outside (right of the corner) in one long piece and
//    behind it 3 higher long wooden planks with larger banners on it ... add andersons banners there, with usual loggin
//    etc. you can count the barrier sightings and time into one category": the three tall plank boards of the fast
//    left-hander before the long back straight; Anderson's on them (TOREPOOD's poster on one where he asks for it:
//    "in the middle of the right hand side of the lefthander ... add some torepood banners");
//  - "in the middle of that barrier (in green), add winbaum logos and text repeating ... there are some higher banner
//    right after the black lower barrier. add winbaum logos there too": Winbaum's sign on the angled steel rail after
//    the left-hander at the end of the back straight, and on higher boards past the low black barrier by the sand trap.
// Every Anderson's banner here is one advert for the counts, 'aa' (src/adviews.js, /andersons): seen when any of its
// sample points is on screen within REACH and the camera is in front of its face; a tap on any opens andersonbeer.com
// and counts as its tap. TOREPOOD's and Winbaum's open their sites (their taps by site, as the shelters' posters).
//
// Cost: one small picture per sponsor (Anderson's 1024 x 256, Winbaum's 1024 x 200, TOREPOOD's 384 x 512, all times
// paintScale), repeated along the faces by their picture coordinates; one mesh of banners per sponsor and one of the
// boards' wood and posts, built in the circuit's own queued build; a few dozen points put through the camera a frame
// while the circuit is near.
import * as THREE from 'three';
import { paintScale } from '../paintscale.js';
import { DROP, FONT, drawMark, loadFont } from '../hologram.js';
import { POSTER_URL } from '../adverts.js';
import { pastel } from '../pastel.js';
import { drawWinbaumSign } from '../winbaum.js';
import { PARNU } from '../../city.js';

export const ANDERSONS_URL = 'https://andersonbeer.com/';
export const WINBAUM_URL = 'https://www.winbaum.ee/';
const REACH = 140;          // m: an Anderson's banner within this of the camera can be seen (lettering ~0.6 m tall on the wall)

// ---------------------------------------------------------------- the pictures (painted once, outside the pastel rule:
// a sponsor's own colours)
const unpastel = (paint) => { const was = pastel.on; pastel.on = false; try { return paint(); } finally { pastel.on = was; } };
const canvasTex = (c, wrap = true) => {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (wrap) t.wrapS = THREE.RepeatWrapping;
  t.anisotropy = 4;
  return t;
};

// Anderson's: the drag arch banner's look (src/race/dragad.js), a black vinyl banner with the drop and ANDERSON'S in
// neon, a dark seam at each end so the repeats read as banners side by side
// (Martin 9 Dec 09:25: "remove the upper and lower border ... add gaps inbetween the logos so they are just a bit more
// spread out": no neon rules, and the banner a bare GAP of wall between repeats: the picture's ends see-through)
const A_GAP = 300;
// (the lettering larger, the banner wider for it: Martin 9 Dec 11:05 "increase the font size of the andersons text")
function andersonsPicture() {
  const W0 = 1440, W = W0 + A_GAP, H = 256, k = paintScale(), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(c.width / W, c.height / H);
  g.translate(A_GAP / 2, 0);
  g.fillStyle = '#0d0e12'; g.fillRect(0, 0, W0, H);
  const f = g.createLinearGradient(0, 0, 0, H);
  f.addColorStop(0, 'rgba(30,90,80,0)'); f.addColorStop(0.5, 'rgba(30,90,80,0.18)'); f.addColorStop(1, 'rgba(30,90,80,0)');
  g.fillStyle = f; g.fillRect(0, 0, W0, H);
  const gap = 34, s = (H - 72) / (1120 - DROP.tip), markW = 2 * DROP.R * s * 1.05;
  let size = 162;
  const font = (wt) => `${wt} ${size}px ${FONT}, "Montserrat", "Avenir Next", "Futura", "Century Gothic", Arial, sans-serif`;
  g.font = font(800);
  if ('letterSpacing' in g) g.letterSpacing = '4px';
  let w1 = g.measureText("ANDERSON'S").width;
  const room = W0 - 100 - markW - gap;                  // (the word fitted between the seams with a margin)
  if (w1 > room) { size *= room / w1; g.font = font(800); w1 = g.measureText("ANDERSON'S").width; }
  const x0 = (W0 - (markW + gap + w1)) / 2;
  g.save();
  g.translate(x0 + markW / 2 - DROP.cx * s, 36 - DROP.tip * s * 0.9);
  g.scale(s, s);
  drawMark(g, s * 2.2 * k);
  g.restore();
  g.save();
  g.font = font(800); g.textAlign = 'left'; g.textBaseline = 'middle';
  if ('letterSpacing' in g) g.letterSpacing = '4px';
  const xt = x0 + markW + gap, yt = H / 2 + 4;
  for (const [col, blur, lw] of [['rgba(40,240,190,0.45)', 18, 8], ['rgba(60,255,206,0.9)', 8, 3.5]]) { g.shadowColor = 'rgba(40,255,200,1)'; g.shadowBlur = blur * k; g.strokeStyle = col; g.lineWidth = lw; g.strokeText("ANDERSON'S", xt, yt); }
  g.shadowBlur = 7 * k; g.fillStyle = '#bffff0'; g.fillText("ANDERSON'S", xt, yt);
  g.restore();
  return { tex: canvasTex(c), aspect: W / H };
}

// Winbaum: its roof sign from Kaubamaja (src/world/winbaum.js), the W over M mark and WINBAUM.EE. On the steel rail
// plain (Martin 9 Dec 09:25: "remove the border, remove the underline. add a bit more space between each iteration":
// the rail shows between repeats); the whole sign on the tall boards
const W_GAP = 260;
function winbaumPicture(plain = true) {
  const W0 = 1024, W = W0 + (plain ? W_GAP : 0), H = 200, k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  // (the gaps black as the sign, one continuous black band along the rail: Martin 9 Dec 09:53 "fill the winbaum logo
  // gaps actually with black continued wall")
  if (plain) { g.fillStyle = '#121217'; g.fillRect(0, 0, W, H); g.translate(W_GAP / 2, 0); }
  drawWinbaumSign(g, W0, H, plain ? { frame: false, underline: false, darkMark: true } : { darkMark: true });
  return { tex: canvasTex(c), aspect: W / H };
}

// TOREPOOD: the shop's poster from the bus shelters (public/yaga-torepood.webp) on a white board, a margin round it
// (asked for when the page loads, before the map's squares fill the network: the circuit is built in the first seconds)
let posterImg = null, posterOk = false;
if (PARNU && typeof Image !== 'undefined') {
  posterImg = new Image();
  posterImg.src = '/yaga-torepood.webp';
  posterImg.decode().then(() => { posterOk = true; }, () => { posterOk = true; posterImg = null; });
}
function torepoodPicture() {
  const W = 384, H = 512, k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  g.fillStyle = '#f3f1ee'; g.fillRect(0, 0, W, H);
  if (posterOk) { const ph = H - 28, pw = ph * 416 / 592; g.drawImage(posterImg, (W - pw) / 2, 14, pw, ph); }
  return { tex: canvasTex(c), aspect: W / H };
}

// TOREPOOD's own horizontal banner (Martin 9 Dec 09:29: "design a new horizontal torepood banner, with less elements.
// perhaps just yaga.ee/torepood-2 text with "yaga" and "torepood" highlighted in different color or style"): the address
// alone, four looks to pick from (variant 'a'..'d')
export function drawTorepoodBanner(g, W, H, variant = 'a') {
  const font = (wt, px) => `${wt} ${px}px ${FONT}, "Montserrat", "Avenir Next", Arial, sans-serif`;
  const rr = (x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  // the address in parts: [text, weight, colour, glow]; sized to fill the width less the margins
  const line = (parts, { y = H / 2, size = H * 0.42, room = W * 0.86, spacing = 2 } = {}) => {
    if ('letterSpacing' in g) g.letterSpacing = `${spacing}px`;           // (measureText counts it)
    const fit = () => { let w = 0; for (const p of parts) { g.font = font(p[1], size * (p[4] || 1)); w += g.measureText(p[0]).width; } return w; };
    let w = fit();
    if (w > room) { size *= room / w; w = fit(); }
    let x = (W - w) / 2;
    g.textBaseline = 'middle'; g.textAlign = 'left';
    for (const [t, wt, col, glow, k, stroke] of parts) {
      g.font = font(wt, size * (k || 1));
      if (glow) { g.shadowColor = glow; g.shadowBlur = H * 0.08; }
      if (stroke) { g.lineJoin = 'round'; g.lineWidth = H * 0.035; g.strokeStyle = stroke; g.strokeText(t, x, y); }
      g.fillStyle = col; g.fillText(t, x, y);
      g.shadowBlur = 0;
      x += g.measureText(t).width;
    }
    if ('letterSpacing' in g) g.letterSpacing = '0px';
  };
  if (variant === 'a') {
    // the poster's purple, the name in white, yaga in the poster's cyan
    const bg = g.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#3a1c8c'); bg.addColorStop(1, '#7a2fa8');
    g.fillStyle = bg; g.fillRect(0, 0, W, H);
    line([['yaga', 800, '#5ff3ff', 'rgba(95,243,255,0.7)'], ['.ee/', 600, '#d9c8ff'], ['torepood', 900, '#ffffff', 'rgba(255,120,220,0.8)'], ['-2', 600, '#d9c8ff']]);
  } else if (variant === 'b') {
    // light: a cream board, yaga in purple, torepood in the poster's pink, the rest grey
    g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, W, H);
    line([['yaga', 900, '#4b2bb3'], ['.ee/', 500, '#8a8496'], ['torepood', 900, '#d8268f'], ['-2', 500, '#8a8496']]);
  } else if (variant === 'c') {
    // the poster's yellow button: dark purple letters, torepood in pink
    g.fillStyle = '#2a1460'; g.fillRect(0, 0, W, H);
    const bt = g.createLinearGradient(0, 0, 0, H);
    bt.addColorStop(0, '#fff27a'); bt.addColorStop(1, '#ffc531');
    rr(W * 0.03, H * 0.1, W * 0.94, H * 0.8, H * 0.22); g.fillStyle = bt; g.fill();
    line([['yaga', 900, '#2a1460'], ['.ee/', 600, '#6a5a8a'], ['torepood', 900, '#c41c86'], ['-2', 600, '#6a5a8a']], { room: W * 0.82 });
  } else if (variant[0] === 'e') {
    // day neon (Martin 9 Dec 09:54, on D: "lets try day neon? so replace black w white and make sure the font colors
    // stand out"): white, the sunset stripes low down, the neon colours deepened for a light ground; e1 a glow of their
    // own, e2 a dark purple rim round the letters, e3 magenta and electric blue
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
    const sun = g.createLinearGradient(0, H * 0.62, 0, H);
    sun.addColorStop(0, 'rgba(255,120,200,0)'); sun.addColorStop(1, 'rgba(255,90,190,0.35)');
    g.fillStyle = sun; g.fillRect(0, H * 0.62, W, H * 0.38);
    for (let k = 0; k < 4; k++) { g.fillStyle = 'rgba(240,70,180,0.45)'; g.fillRect(0, H * (0.8 + k * 0.05), W, H * 0.012); }
    const v = variant[1] || '1', rim = v === '2' ? '#2a1460' : null;
    const [c1, c2] = v === '3' ? ['#ff0fa0', '#1d4dff'] : ['#ff1aa8', '#00b4d8'];
    const [g1, g2] = v === '2' ? [null, null] : [c1 + 'aa', c2 + 'aa'];
    line([['yaga', 900, c1, g1, 1, rim], ['.ee/', 600, '#5a4a86'], ['torepood', 900, c2, g2, 1, rim], ['-2', 600, '#5a4a86']], { y: H * 0.45 });
  } else {
    // night: dark, the poster's sunset stripes low down, yaga in neon pink, torepood in neon cyan
    g.fillStyle = '#120d24'; g.fillRect(0, 0, W, H);
    const sun = g.createLinearGradient(0, H * 0.62, 0, H);
    sun.addColorStop(0, 'rgba(255,120,90,0)'); sun.addColorStop(1, 'rgba(255,90,170,0.45)');
    g.fillStyle = sun; g.fillRect(0, H * 0.62, W, H * 0.38);
    for (let k = 0; k < 4; k++) { g.fillStyle = 'rgba(255,140,200,0.35)'; g.fillRect(0, H * (0.8 + k * 0.05), W, H * 0.012); }
    line([['yaga', 800, '#ff6fd8', 'rgba(255,80,200,0.9)'], ['.ee/', 500, '#a99bd0'], ['torepood', 900, '#6ff6ff', 'rgba(80,240,255,0.9)'], ['-2', 500, '#a99bd0']], { y: H * 0.45 });
  }
}

// Wear on the pit wall's track face, its last stretch toward the first corner (Martin 9 Dec 10:01: "add a little bit of
// wear to the end part of concrete inside wall on the start straight. sometimes cars may get loose there and touch the
// inside. so some scrapes and overall slight wear and texture"): see-through, laid over the white paint. 16 m of wall a
// tile: road grime up from the foot, faint blotches and rain runs, rubber scrapes at bumper and wheel height (some in
// clusters, some sloped), the paint chipped through to grey concrete here and there. One picture, seeded: the same
// every time.
const WEAR_W = 2048, WEAR_H = 128, WEAR_M = 16;
function pitWearPicture() {
  const k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(WEAR_W * k); c.height = Math.round(WEAR_H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  let seed = 9071;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const W = WEAR_W, H = WEAR_H, ppm = W / WEAR_M, yAt = (m) => H - (m - 0.09) / 0.91 * H;     // (the face from 0.09 to 1.0 m)
  // grime up from the foot, uneven along
  for (let x = 0; x < W; x += 16) {
    const a = 0.10 + 0.08 * Math.sin(x * 0.011) + 0.06 * rnd(), top = H * (0.55 + 0.25 * rnd());
    const gr = g.createLinearGradient(0, H, 0, top);
    gr.addColorStop(0, `rgba(92,86,76,${a.toFixed(3)})`); gr.addColorStop(1, 'rgba(92,86,76,0)');
    g.fillStyle = gr; g.fillRect(x, top, 16, H - top);
  }
  // faint blotches all over
  for (let n = 0; n < 120; n++) {
    const x = rnd() * W, y = rnd() * H, r = 8 + rnd() * 22;
    g.fillStyle = `rgba(110,104,96,${(0.015 + rnd() * 0.03).toFixed(3)})`;
    g.beginPath(); g.ellipse(x, y, r * (1.5 + rnd() * 2), r, 0, 0, Math.PI * 2); g.fill();
  }
  // rain runs from the top
  for (let n = 0; n < 40; n++) {
    const x = rnd() * W, l = H * (0.15 + rnd() * 0.45);
    const gr = g.createLinearGradient(0, 0, 0, l);
    gr.addColorStop(0, 'rgba(100,96,90,0.10)'); gr.addColorStop(1, 'rgba(100,96,90,0)');
    g.fillStyle = gr; g.fillRect(x, 0, 2 + rnd() * 3, l);
  }
  // rubber scrapes: long thin strokes at bumper and wheel height, tapering, in clusters
  g.lineCap = 'round';
  for (let cl = 0; cl < 9; cl++) {
    const cx = rnd() * W, cy = 0.22 + rnd() * 0.4, len = (0.8 + rnd() * 3.2) * ppm, tilt = (rnd() - 0.5) * 0.06;
    const strokes = 3 + Math.floor(rnd() * 7);
    for (let n = 0; n < strokes; n++) {
      const x0 = cx + (rnd() - 0.3) * len * 0.4, l = len * (0.3 + rnd() * 0.7), y0 = yAt(cy + (rnd() - 0.5) * 0.12);
      const a = 0.25 + rnd() * 0.5, w = 0.8 + rnd() * 2.6;
      for (const dx of [0, -W, W]) {
        const gr = g.createLinearGradient(x0 + dx, 0, x0 + dx + l, 0);
        gr.addColorStop(0, `rgba(28,26,30,0)`); gr.addColorStop(0.2, `rgba(28,26,30,${a.toFixed(2)})`); gr.addColorStop(1, `rgba(28,26,30,0)`);
        g.strokeStyle = gr; g.lineWidth = w;
        g.beginPath(); g.moveTo(x0 + dx, y0); g.lineTo(x0 + dx + l, y0 + l * tilt); g.stroke();
      }
    }
    // a smear round the hardest touch
    const sx = cx + len * 0.1, sy = yAt(cy);
    const sm = g.createRadialGradient(sx, sy, 0, sx, sy, 0.6 * ppm);
    sm.addColorStop(0, 'rgba(40,38,40,0.22)'); sm.addColorStop(1, 'rgba(40,38,40,0)');
    g.fillStyle = sm; g.beginPath(); g.ellipse(sx, sy, 0.9 * ppm, 0.14 * H, 0, 0, Math.PI * 2); g.fill();
  }
  // the paint scraped through: grey concrete scratches and chips
  for (let n = 0; n < 70; n++) {
    const x = rnd() * W, y = yAt(0.15 + rnd() * 0.6), l = (0.05 + rnd() * 0.7) * ppm;
    g.strokeStyle = `rgba(140,135,126,${(0.35 + rnd() * 0.4).toFixed(2)})`; g.lineWidth = 0.6 + rnd() * 1.4;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (rnd() - 0.5) * 4); g.stroke();
  }
  for (let n = 0; n < 18; n++) {
    const x = rnd() * W, y = yAt(0.15 + rnd() * 0.55), r = 0.8 + rnd() * 2;
    g.fillStyle = `rgba(150,144,134,${(0.4 + rnd() * 0.4).toFixed(2)})`;
    g.beginPath(); g.ellipse(x, y, r * (1 + rnd()), r, rnd() * 3, 0, Math.PI * 2); g.fill();
  }
  return { tex: canvasTex(c), aspect: WEAR_M / 0.91 };
}

// the one on the boards (his pick)
export const TOREPOOD_LOOK = 'e1';                   // (Martin 9 Dec 11:06: E1, the pink and teal with their own glow)
function torepoodBannerPicture() {
  const W = 1024, H = 256, k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  drawTorepoodBanner(g, W, H, TOREPOOD_LOOK);
  return { tex: canvasTex(c), aspect: W / H };
}

const KINDS = {
  andersons: { paint: andersonsPicture, url: ANDERSONS_URL, id: 'aa' },
  winbaum: { paint: () => winbaumPicture(true), url: WINBAUM_URL },
  winbaumBoard: { paint: () => winbaumPicture(false), url: WINBAUM_URL },
  torepood: { paint: torepoodPicture, url: POSTER_URL },
  torepoodBanner: { paint: torepoodBannerPicture, url: POSTER_URL },
  pitwear: { paint: pitWearPicture, wear: true },
};
const pics = {};
const picture = (kind) => (pics[kind] ||= unpastel(KINDS[kind].paint));

// the font and the poster before the pictures (a queued build: `yield` while this is false; a few seconds at most)
let asked = 0, fontOk = false;
export function audruAdsReady() {
  if (!asked) {
    asked = performance.now();
    loadFont().then(() => { fontOk = true; });
  }
  return (fontOk && posterOk) || performance.now() - asked > 12000;
}

// ---------------------------------------------------------------- the banners
// One sponsor's banners: faces added along lines with `strip`, then `mesh()` makes the one mesh of them.
export function bannerSet(kind) {
  const pos = [], uv = [], idx = [], spots = [];
  return {
    kind,
    spots,
    // along the line pts ([x, z]) standing on ys (the foot's height at each point), from lo to hi m over it, out m in
    // front of the line on the side `side` (+1: the line's left as it runs), the picture repeated every `tile` m (its
    // height times its picture's shape unless given), fitted to a whole number of repeats when `fit`
    strip(pts, ys, { lo, hi, out = 0.02, side = 1, tile = 0, fit = false, from = 0 }) {
      const n = pts.length;
      if (n < 2) return;
      const L = [0];
      for (let j = 1; j < n; j++) L.push(L[j - 1] + Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]));
      let T = tile || (hi - lo) * picture(kind).aspect;
      if (fit) T = L[n - 1] / Math.max(1, Math.round(L[n - 1] / T));
      const nrm = (j) => {
        const a = pts[Math.max(0, j - 1)], b = pts[Math.min(n - 1, j + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
        return [-(b[1] - a[1]) / l * side, (b[0] - a[0]) / l * side];
      };
      const o = pos.length / 3;
      for (let j = 0; j < n; j++) {
        const [nx, nz] = nrm(j), x = pts[j][0] + nx * out, z = pts[j][1] + nz * out, u = (L[j] + from) / T;
        // (the picture reads left to right as seen from the front: on the line's left side that is along the line)
        const uu = side > 0 ? u : -u;
        pos.push(x, ys[j] + lo, z, x, ys[j] + hi, z);
        uv.push(uu, 0, uu, 1);
        if (j && (L[j] - L[j - 1]) > 0.01) {
          const a = o + (j - 1) * 2, b = o + j * 2;
          if (side > 0) idx.push(a, b, a + 1, b, b + 1, a + 1); else idx.push(a, a + 1, b, b, a + 1, b + 1);
        }
        // a point to see it by every 8 m or so, with its face's way out
        if (j === 0 || L[j] - spots.lastL >= 8 || j === n - 1) { spots.push([x, ys[j] + (lo + hi) / 2, z, nx, nz]); spots.lastL = L[j]; }
      }
    },
    mesh() {
      if (!idx.length) return null;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setIndex(idx);
      g.computeBoundingSphere();
      // (unlit, as the drag arch's banner: printed vinyl that reads in the sunset light; a touch under white)
      const m = new THREE.Mesh(g, KINDS[kind].wear
        // (wear: soft see-through marks over the wall's paint, nothing written to depth)
        ? new THREE.MeshBasicMaterial({ map: picture(kind).tex, transparent: true, depthWrite: false, fog: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })
        : new THREE.MeshBasicMaterial({ map: picture(kind).tex, color: 0xeeeeee, fog: true, alphaTest: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }));
      m.name = `audru-ads-${kind}`;
      m.matrixAutoUpdate = false;
      m.userData.ad = { url: KINDS[kind].url, id: KINDS[kind].id || null };
      return m;
    },
  };
}

// ---------------------------------------------------------------- the tall boards: planks on posts
// Boards along lines pts (each [x, z], ys their foot heights): weathered planks across, the back bare wood, the front
// a white face a banner goes on, posts behind every 3 m. Into pos/col/idx (plain colours, one mesh with the rest).
const WOOD = [0x6f6358, 0x7a6d61, 0x665a50], FACE = 0xeeece8, POSTC = 0x5b5048;
export function boardFaces(pos, col, idx, pts, ys, { lo, hi, side = 1, t = 0.07 }) {
  const n = pts.length, wood = WOOD.map((c) => new THREE.Color(c)), face = new THREE.Color(FACE), postc = new THREE.Color(POSTC);
  const quad = (q, c) => { const o = pos.length / 3; for (const p of q) { pos.push(p[0], p[1], p[2]); col.push(c.r, c.g, c.b); } idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); };
  const box = (x, y0, z, hx, hy, hz, yaw, c) => {
    const cs = Math.cos(yaw), sn = Math.sin(yaw), o = pos.length / 3;
    for (const [a, b, e] of [[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]]) { pos.push(x + a * hx * cs + e * hz * sn, y0 + b * hy, z - a * hx * sn + e * hz * cs); col.push(c.r, c.g, c.b); }
    for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
  };
  const PL = Math.max(3, Math.round((hi - lo) / 0.38));
  let carry = 0;
  for (let j = 0; j + 1 < n; j++) {
    const a = pts[j], b = pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
    if (len < 0.01) continue;
    const nx = -dz / len * side, nz = dx / len * side;        // (toward the front)
    const ya = ys[j], yb = ys[j + 1];
    const P = (q, y, o) => [q[0] + nx * o, y, q[1] + nz * o];
    // the front: one white face (the banner lies on it)
    quad([P(a, ya + lo, 0), P(b, yb + lo, 0), P(a, ya + hi, 0), P(b, yb + hi, 0)], face);
    // the back: the planks, each its own shade of old wood
    for (let k = 0; k < PL; k++) {
      const y0 = lo + (hi - lo) * k / PL, y1 = lo + (hi - lo) * (k + 1) / PL - 0.015;
      quad([P(b, yb + y0, -t), P(a, ya + y0, -t), P(b, yb + y1, -t), P(a, ya + y1, -t)], wood[(k * 7 + j * 3) % 3]);
    }
    // its top and the ends' edges
    quad([P(a, ya + hi, 0), P(b, yb + hi, 0), P(a, ya + hi, -t), P(b, yb + hi, -t)], wood[0]);
    if (j === 0) quad([P(a, ya + lo, -t), P(a, ya + lo, 0), P(a, ya + hi, -t), P(a, ya + hi, 0)], wood[1]);
    if (j === n - 2) quad([P(b, yb + lo, 0), P(b, yb + lo, -t), P(b, yb + hi, 0), P(b, yb + hi, -t)], wood[1]);
    // posts behind, every 3 m and at both ends
    const yaw = Math.atan2(-dz, dx);
    for (let d = carry; d <= len + 1e-6; d += 3) {
      const x = a[0] + dx * d / len - nx * (t + 0.06), z = a[1] + dz * d / len - nz * (t + 0.06), y = ya + (yb - ya) * d / len;
      box(x, y - 0.3, z, 0.06, hi + 0.35, 0.06, yaw, postc);
    }
    carry = ((carry - len) % 3 + 3) % 3;
    if (j === n - 2 && carry > 0.4) box(b[0] - nx * (t + 0.06), yb - 0.3, b[1] - nz * (t + 0.06), 0.06, hi + 0.35, 0.06, yaw, postc);
  }
}

// ---------------------------------------------------------------- seen: any of the Anderson's banners' points on screen
const q = new THREE.Vector3();
export function anySeen(spots, camera) {
  const cx = camera.position.x, cz = camera.position.z;
  for (const s of spots) {
    const dx = cx - s[0], dz = cz - s[2];
    if (dx * dx + dz * dz > REACH * REACH || dx * s[3] + dz * s[4] <= 0) continue;
    q.set(s[0], s[1], s[2]).project(camera);
    if (q.z > -1 && q.z < 1 && Math.abs(q.x) < 1 && Math.abs(q.y) < 1) return true;
  }
  return false;
}

// ---------------------------------------------------------------- taps: a short press that does not move, as on the
// drag arch's banner; open(id, url): the Anderson's ones by their id, the others by their sites
export function bindAudruAds(getMeshes, camera, el, open) {
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  ray.far = 300;
  const shown = (o) => { for (; o; o = o.parent) { if (!o.visible) return false; if (o.isScene) return true; } return false; };
  const hit = (cx, cy) => {
    const ms = getMeshes()?.filter(shown);
    if (!ms?.length) return null;
    const r = el.getBoundingClientRect();
    ndc.set(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const h = ray.intersectObjects(ms, false)[0];
    return h ? h.object.userData.ad : null;
  };
  let down = null, hoverT = 0, mine = false;
  el.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  el.addEventListener('click', (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 12 || performance.now() - down.t > 800) return;
    const ad = hit(e.clientX, e.clientY);
    if (ad) open(ad.id, ad.url);
  });
  el.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    const now = performance.now();
    if (now - hoverT < 120) return;
    hoverT = now;
    const on = !!hit(e.clientX, e.clientY);
    if (on) el.style.cursor = 'pointer';
    else if (mine) el.style.cursor = '';
    mine = on;
  }, { passive: true });
}
