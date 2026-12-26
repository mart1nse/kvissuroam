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
import { PARNU, RAPLA, HML, HEL } from '../../city.js';
import { ledMat } from '../../fogblack.js';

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
// (the lettering larger, the banner wider for it: Martin 9 Dec 11:05 "increase the font size of the andersons text";
// 13:34 "still room to enlarge ... quite a lot of room below ... reduce a touch the boldness": the drop and the word
// filling the banner's height, weight 700, the banner as wide as they need)
function andersonsPicture() {
  const H = 256, k = paintScale(), c = document.createElement('canvas');
  const gap = 40, s = (H - 34) / (1120 - DROP.tip), markW = 2 * DROP.R * s * 1.05, size = 214, WT = 700;
  const font = () => `${WT} ${size}px ${FONT}, "Montserrat", "Avenir Next", "Futura", "Century Gothic", Arial, sans-serif`;
  const m = document.createElement('canvas').getContext('2d');
  m.font = font();
  if ('letterSpacing' in m) m.letterSpacing = '5px';
  const w1 = m.measureText("ANDERSON'S").width;
  const W0 = Math.ceil(markW + gap + w1 + 110), W = W0 + A_GAP;
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(c.width / W, c.height / H);
  g.translate(A_GAP / 2, 0);
  g.fillStyle = '#0d0e12'; g.fillRect(0, 0, W0, H);
  const f = g.createLinearGradient(0, 0, 0, H);
  f.addColorStop(0, 'rgba(30,90,80,0)'); f.addColorStop(0.5, 'rgba(30,90,80,0.18)'); f.addColorStop(1, 'rgba(30,90,80,0)');
  g.fillStyle = f; g.fillRect(0, 0, W0, H);
  const x0 = (W0 - (markW + gap + w1)) / 2;
  g.save();
  g.translate(x0 + markW / 2 - DROP.cx * s, 17 - DROP.tip * s * 0.9);
  g.scale(s, s);
  drawMark(g, s * 2.2 * k);
  g.restore();
  g.save();
  g.font = font(); g.textAlign = 'left'; g.textBaseline = 'middle';
  if ('letterSpacing' in g) g.letterSpacing = '5px';
  const xt = x0 + markW + gap, yt = H / 2 + 8;
  for (const [col, blur, lw] of [['rgba(40,240,190,0.45)', 20, 9], ['rgba(60,255,206,0.9)', 9, 4]]) { g.shadowColor = 'rgba(40,255,200,1)'; g.shadowBlur = blur * k; g.strokeStyle = col; g.lineWidth = lw; g.strokeText("ANDERSON'S", xt, yt); }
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

// LINNARING in place of Winbaum by the Pärnu track (Martin 9 Dec 13:30 "replace the pärnu trackside winbaum logos with
// linnaring logos"; 13:50 his pick of the second sheet: 4, aqua, the loading screen's lettering): on the rails a long
// aqua band, the logo every so often with a stretch of band between; on the tall boards the logo repeated
// (the plank's look: 'g' all aqua; 's1'..'s3' a sunset behind LINNA, Martin 9 Dec 16:49)
export const LINNARING_PLANK = 's4';                  // (16:53 his pick 2, the deep sunset, the cut straight up; 17:17 RING's colours, soft: s4)
// (how the cut between the two colours leans: the mock-up's slant; his pick straight up)
const SUN_SLANT = { s1: 0.24, s3: 0.24 };
const L_GAP = 90;                                     // (a short stretch of band between logos, Martin 9 Dec 14:42)
function linnaringPicture(rail = true) {
  const W0 = 1024, W = W0 + (rail ? L_GAP : 0), H = 200, k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  if (rail) { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#16b8c4'); gr.addColorStop(1, '#0b6f9a'); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.translate(L_GAP / 2, 0); }
  drawLinnaringBanner(g, W0, H, LINNARING_PLANK, { lead: rail ? L_GAP / 2 : 0 });
  return { tex: canvasTex(c), aspect: W / H };
}
// (W by H: how big the black is, LINNARING's own band 200 high and 2.6 m of the beam; draw: what stands on it in place of the sun and LINNARING)
export function linnaringGantryPicture(W = 1024, H = 200, draw = null) {
  const k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  return unpastel(() => {
    const g = c.getContext('2d');
    g.scale(k, k);
    if (draw) { g.fillStyle = '#121217'; g.fillRect(0, 0, W, H); draw(g, W, H); } else drawLinnaringBanner(g, W, H, 'k');
    return { tex: canvasTex(c, false), aspect: W / H, tall: 2.6 * H / 200 };
  });
}

// a big LINNARING on both faces of the black gantry's beam at the line (Martin 9 Dec 15:07: "add a big linnaring logo to
// the racetrack gantry"; 15:36 on black with the sun badge): its picture as tall as the beam's free face, in its middle, the black either side
// (`arch` as buildArch returned it, `depth` the beam's depth; after audruAdsReady, for the font)
// (pic: a gantry's own picture, linnaringGantryPicture's, `tall` m at most: Ahvenisto's, src/world/hml/gantry.js)
const gantrySign = (w, pic) => Math.min(pic?.tall ?? 2.6, w / (pic ?? picture('linnaringGantry')).aspect);
// how far the gantry's towers and truss go up over its beam (1.6 m) so the sign (its foot at the beam's) fits under them,
// for a gantry `half` m to each side of its middle (the beam's free face is 0.1 m in from the towers)
export const gantryLift = (half, pic) => Math.max(0, gantrySign(2 * half - 0.2, pic) - 1.6);
// glow: the sign drawn as a light of its own and lines of light along the beam's lower edges and up the towers' inner
// edges (Rapla's, Martin 19 Dec 2026: "make it glow too so if i drive underit, it mirrors"): the finish's glow takes
// what is bright, and the car's paint, the pools and the tarmac's film mirror them three times as bright (ledMat,
// LED_LOOK). Pink on the face the cars come to, cyan on the far one. One merged piece of eight boxes, one material.
const GLOW_A = new THREE.Color(0xff4fe0), GLOW_B = new THREE.Color(0x3ff4ff);
let glowMat = null;
function gantryLights(arch, depth) {
  const [bx0, by0, bx1] = arch.panels.beam, clear = by0 - 0.2, a = -bx0 + 0.1, TD = 1.2;
  const pos = [], col = [], idx = [];
  const box = (w, h, d, x, y, z, c) => {
    const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z);
    const o = pos.length / 3, p = g.attributes.position.array;
    pos.push(...p);
    for (let i = 0; i < p.length / 3; i++) col.push(c.r, c.g, c.b);
    idx.push(...g.index.array.map((i) => i + o));
    g.dispose();
  };
  for (const s of [-1, 1]) {
    const c = s > 0 ? GLOW_A : GLOW_B;
    box(bx1 - bx0 + 0.2, 0.07, 0.07, 0, clear - 0.035, s * (depth / 2 - 0.06), c);                  // the beam's lower edge
    for (const t of [-1, 1]) box(0.07, clear - 0.25, 0.07, t * (a - 0.04), 0.25 + (clear - 0.25) / 2, s * (TD / 2 - 0.12), c);  // up a tower's inner edge
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(idx);
  glowMat ||= ledMat(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, fog: true }));
  const mesh = new THREE.Mesh(geo, glowMat);
  mesh.name = 'gantry lights';
  return mesh;
}
let signGlowMat = null;
export function linnaringGantry(arch, depth, { glow = false, pic = picture('linnaringGantry') } = {}) {
  // (a sign on the beam as wide as its free face, taller than the beam: the part over its top on a black backing)
  // (15:03 "show the scaffolding again on top of the linnaring banner ... bring it down 10cm": the sign's foot level with
  // the beam's, the towers and truss raised over it by gantryLift)
  const [x0, , x1, y1] = arch.panels.beam, y0 = arch.panels.beam[1] - 0.2;
  const w = x1 - x0, h = gantrySign(w, pic), geos = [], beamTop = y1 + 0.15;
  for (const back of [false, true]) {
    const p = new THREE.PlaneGeometry(w, h);
    if (back) p.rotateY(Math.PI);
    p.translate((x0 + x1) / 2, y0 + h / 2, (back ? -1 : 1) * (depth / 2 + 0.012));
    geos.push(p);
  }
  const geo = new THREE.BufferGeometry();
  for (const name of ['position', 'normal', 'uv']) geo.setAttribute(name, new THREE.Float32BufferAttribute([...geos[0].attributes[name].array, ...geos[1].attributes[name].array], geos[0].attributes[name].itemSize));
  geo.setIndex([...geos[0].index.array, ...geos[1].index.array.map((i) => i + geos[0].attributes.position.count)]);
  geos.forEach((g) => g.dispose());
  const mat = glow ? (signGlowMat ||= ledMat(new THREE.MeshBasicMaterial({ map: pic.tex, toneMapped: false, fog: true }))) : new THREE.MeshBasicMaterial({ map: pic.tex, color: 0xeeeeee, fog: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'audru-gantry-linnaring';
  arch.group.add(mesh);
  if (glow) arch.group.add(gantryLights(arch, depth));
  if (y0 + h > beamTop) {
    const bh = y0 + h - beamTop + 0.05, back = new THREE.Mesh(new THREE.BoxGeometry(w, bh, depth), new THREE.MeshLambertMaterial({ color: 0x1c1c1f }));
    back.position.set((x0 + x1) / 2, beamTop - 0.05 + bh / 2, 0);
    back.updateMatrix(); back.matrixAutoUpdate = false;
    arch.group.add(back);
  }
  return mesh;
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
export function drawTorepoodBanner(g, W, H, variant = 'a', fitTo = {}) {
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
    line([['yaga', 900, c1, g1, 1, rim], ['.ee/', 600, '#5a4a86'], ['torepood', 900, c2, g2, 1, rim], ['-2', 600, '#5a4a86']], { y: H * 0.45, ...fitTo });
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
// Two layers (Martin 9 Dec 13:31: "where they currently come in, just leave a few of the scratches and dents, and feed
// them in over a longer period, also at the end, replace a few ones with longer ones"): 'light' only a few scratches,
// dents and short rubber marks, laid along the whole worn stretch; 'heavy' the grime and the scrapes, long ones among
// them, faded in along the stretch by the strip's `fade` (src/world/prn/audru.js)
function pitWearPicture(heavy = true) {
  const k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(WEAR_W * k); c.height = Math.round(WEAR_H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  let seed = heavy ? 9071 : 4417;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const W = WEAR_W, H = WEAR_H, ppm = W / WEAR_M, yAt = (m) => H - (m - 0.09) / 0.91 * H;     // (the face from 0.09 to 1.0 m)
  if (heavy) {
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
  }
  // rubber scrapes: thin strokes at bumper and wheel height, tapering, in clusters; on the heavy layer some long (a car
  // that slid along the wall for metres), on the light one a few short touches
  g.lineCap = 'round';
  const clusters = heavy ? 8 : 3;
  for (let cl = 0; cl < clusters; cl++) {
    const long = heavy && cl % 2 === 0;
    const cx = rnd() * W, cy = 0.22 + rnd() * 0.4, tilt = (rnd() - 0.5) * (long ? 0.025 : 0.06);
    const len = (long ? 3.5 + rnd() * 4.5 : heavy ? 0.8 + rnd() * 2.4 : 0.3 + rnd() * 0.9) * ppm;
    const strokes = long ? 2 + Math.floor(rnd() * 3) : heavy ? 3 + Math.floor(rnd() * 5) : 1 + Math.floor(rnd() * 3);
    for (let n = 0; n < strokes; n++) {
      const x0 = cx + (rnd() - 0.3) * len * 0.3, l = len * (0.5 + rnd() * 0.5), y0 = yAt(cy + (rnd() - 0.5) * (long ? 0.06 : 0.12));
      const a = (heavy ? 0.25 : 0.2) + rnd() * 0.45, w = 0.8 + rnd() * (long ? 2 : 2.6);
      for (const dx of [0, -W, W]) {
        const gr = g.createLinearGradient(x0 + dx, 0, x0 + dx + l, 0);
        gr.addColorStop(0, 'rgba(28,26,30,0)'); gr.addColorStop(0.15, `rgba(28,26,30,${a.toFixed(2)})`); gr.addColorStop(0.7, `rgba(28,26,30,${(a * 0.7).toFixed(2)})`); gr.addColorStop(1, 'rgba(28,26,30,0)');
        g.strokeStyle = gr; g.lineWidth = w;
        g.beginPath(); g.moveTo(x0 + dx, y0); g.lineTo(x0 + dx + l, y0 + l * tilt); g.stroke();
      }
    }
    if (heavy) {
      // a smear round the hardest touch
      const sx = cx + len * 0.1, sy = yAt(cy);
      const sm = g.createRadialGradient(sx, sy, 0, sx, sy, 0.6 * ppm);
      sm.addColorStop(0, 'rgba(40,38,40,0.22)'); sm.addColorStop(1, 'rgba(40,38,40,0)');
      g.fillStyle = sm; g.beginPath(); g.ellipse(sx, sy, 0.9 * ppm, 0.14 * H, 0, 0, Math.PI * 2); g.fill();
    }
  }
  // the paint scraped through: grey concrete scratches, and dents (a chip with its shadow)
  for (let n = 0; n < (heavy ? 60 : 14); n++) {
    const x = rnd() * W, y = yAt(0.15 + rnd() * 0.6), l = (0.05 + rnd() * (heavy ? 0.7 : 0.4)) * ppm;
    g.strokeStyle = `rgba(140,135,126,${(0.35 + rnd() * 0.4).toFixed(2)})`; g.lineWidth = 0.6 + rnd() * 1.4;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (rnd() - 0.5) * 4); g.stroke();
  }
  for (let n = 0; n < (heavy ? 14 : 8); n++) {
    const x = rnd() * W, y = yAt(0.15 + rnd() * 0.55), r = 0.8 + rnd() * 2.2, e = 1 + rnd();
    g.fillStyle = 'rgba(70,66,62,0.45)'; g.beginPath(); g.ellipse(x + 0.8, y + 0.8, r * e, r, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = `rgba(150,144,134,${(0.5 + rnd() * 0.35).toFixed(2)})`; g.beginPath(); g.ellipse(x, y, r * e, r, 0, 0, Math.PI * 2); g.fill();
  }
  return { tex: canvasTex(c), aspect: WEAR_M / 0.91 };
}

// LINNARING's own banner in place of Winbaum's round Audru (Martin 9 Dec 13:30: "replace the pärnu trackside winbaum
// logos with linnaring logos. give a few options"): the game's sunset mark (public/favicon.svg), its race lettering
// (Russo One) and its cyan-violet-pink; variant 'a'..'d'
const RUSSO = 'LinnaringRusso';
let russoP = null;
export function loadRusso() {
  if (!russoP) russoP = (typeof FontFace === 'undefined' ? Promise.resolve() : new FontFace(RUSSO, `url(${import.meta.env.BASE_URL}fonts/russo-one-latin.woff2) format('woff2')`).load().then((f) => { document.fonts.add(f); }, () => {}));
  return russoP;
}
export function drawSunMark(g, x, y, s, { tile = '#1a0b3b', round = true } = {}) {
  // (the favicon: a 32-unit square, the sun's disc cut by three bands)
  g.save(); g.translate(x, y); g.scale(s / 32, s / 32);
  if (tile) { g.fillStyle = tile; g.beginPath(); if (round && g.roundRect) g.roundRect(0, 0, 32, 32, 6); else g.rect(0, 0, 32, 32); g.fill(); }
  g.save();
  g.beginPath(); g.rect(0, 0, 32, 18); g.rect(0, 19.6, 32, 1.6); g.rect(0, 23.4, 32, 1.6); g.rect(0, 28, 32, 4); g.clip();
  const sun = g.createLinearGradient(0, 7, 0, 27);
  sun.addColorStop(0.1, '#ffd45e'); sun.addColorStop(0.6, '#ff5fa2'); sun.addColorStop(1, '#ff2bd6');
  g.fillStyle = sun; g.beginPath(); g.arc(16, 17, 10, 0, Math.PI * 2); g.fill();
  g.restore();
  g.restore();
}
export function drawLinnaringBanner(g, W, H, variant = 'a', { lead = 0 } = {}) {
  const russo = (px) => `${px}px ${RUSSO}, "Russo One", ${FONT}, Arial, sans-serif`;
  const word = (t, x, y, size, fill, glow, spacing = 4) => {
    g.font = russo(size); g.textAlign = 'left'; g.textBaseline = 'middle';
    if ('letterSpacing' in g) g.letterSpacing = `${spacing}px`;
    if (glow) { g.shadowColor = glow; g.shadowBlur = H * 0.09; }
    g.fillStyle = fill; g.fillText(t, x, y);
    g.shadowBlur = 0;
    const w = g.measureText(t).width;
    if ('letterSpacing' in g) g.letterSpacing = '0px';
    return w;
  };
  const measure = (t, size, spacing = 4) => { g.font = russo(size); if ('letterSpacing' in g) g.letterSpacing = `${spacing}px`; const w = g.measureText(t).width; if ('letterSpacing' in g) g.letterSpacing = '0px'; return w; };
  const grad = (x0, x1) => { const gr = g.createLinearGradient(x0, 0, x1, 0); gr.addColorStop(0, '#2ff3ff'); gr.addColorStop(0.55, '#c08bff'); gr.addColorStop(1, '#ff2bd6'); return gr; };
  // the mark and a word side by side, centred, the word fitted
  const lockup = (t, size, markK, fill, glow, { tile, y = H / 2, gap = H * 0.12, spacing = 4 } = {}) => {
    const ms = H * markK;
    let tw = measure(t, size, spacing);
    const room = W * 0.9 - ms - gap;
    if (tw > room) { size *= room / tw; tw = measure(t, size, spacing); }
    const x0 = (W - (ms + gap + tw)) / 2;
    drawSunMark(g, x0, y - ms / 2, ms, { tile });
    const xt = x0 + ms + gap;
    word(t, xt, y + size * 0.04, size, typeof fill === 'function' ? fill(xt, xt + tw) : fill, glow, spacing);
  };
  // the loading screen's logo (src/style.css .logo): LINNA in chrome (white to cyan, a blue break, pale cyan) with a hot
  // pink drop, RING in the sun's yellow to pink to violet with a dark violet drop; heavy italic, the two run together
  const logo = (y, size, { mark = false, markTile = '#1a0b3b', dropA = '#ff2bd6', dropB = '#2b0a5c', glow = true, under = null, dim = false } = {}) => {
    const f = `italic 900 ${size}px ${FONT}, "Montserrat", "Avenir Next", Arial, sans-serif`;
    g.font = f; if ('letterSpacing' in g) g.letterSpacing = `${size * 0.04}px`;
    let wa = g.measureText('LINNA').width, wb = g.measureText('RING').width;
    const ms = mark ? size * 1.05 : 0, mg = mark ? size * 0.28 : 0;
    const room = W * 0.9;
    if (ms + mg + wa + wb > room) { const k = room / (ms + mg + wa + wb); return logo(y, size * k, { mark, markTile, dropA, dropB, glow, under, dim }); }
    const x0 = (W - (ms + mg + wa + wb)) / 2;
    if (mark) drawSunMark(g, x0, y - ms / 2, ms, { tile: markTile });
    const xa = x0 + ms + mg, xb = xa + wa, top = y - size * 0.5, bot = y + size * 0.5;
    if (under) under(xb, size);
    g.textAlign = 'left'; g.textBaseline = 'middle';
    const d = size * 0.045;
    const part = (t, x, fill, drop, haze) => {
      g.fillStyle = drop; g.fillText(t, x + d, y + d);
      if (glow) { g.shadowColor = haze; g.shadowBlur = size * 0.22; }
      g.fillStyle = fill; g.fillText(t, x, y);
      g.shadowBlur = 0;
    };
    const chrome = g.createLinearGradient(0, top, 0, bot);
    // (dim: the plank's, a touch darker, Martin 9 Dec 20:25 "make the LINNA text a touch darker")
    if (dim) { chrome.addColorStop(0.1, '#dde7f2'); chrome.addColorStop(0.48, '#1fc9da'); chrome.addColorStop(0.52, '#2150cc'); chrome.addColorStop(1, '#a3dcea'); }
    else { chrome.addColorStop(0.1, '#ffffff'); chrome.addColorStop(0.48, '#2ff3ff'); chrome.addColorStop(0.52, '#2b6bff'); chrome.addColorStop(1, '#c9f9ff'); }
    const sun = g.createLinearGradient(0, top, 0, bot);
    sun.addColorStop(0.15, '#ffd45e'); sun.addColorStop(0.55, '#ff5fa2'); sun.addColorStop(1, '#8a3ffc');
    part('LINNA', xa, chrome, dropA, 'rgba(47,243,255,0.55)');
    part('RING', xb, sun, dropB, 'rgba(255,95,162,0.6)');
    if ('letterSpacing' in g) g.letterSpacing = '0px';
  };
  const band = (stops, dir = 'v') => { const gr = dir === 'v' ? g.createLinearGradient(0, 0, 0, H) : g.createLinearGradient(0, 0, W, 0); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, W, H); };
  const grid = (col, from = 0.72) => {
    g.strokeStyle = col; g.lineWidth = 2;
    for (let k = 0; k < 4; k++) { const yy = H * (from + k * (1 - from) / 4 + 0.02); g.beginPath(); g.moveTo(0, yy); g.lineTo(W, yy); g.stroke(); }
  };
  if (variant === 'e') {
    // the loading screen's own sky: night violet into magenta into the orange of the horizon, the grid low down
    band([[0, '#3a1470'], [0.55, '#b0348f'], [1, '#ff8a5c']]);
    grid('rgba(47,243,255,0.35)', 0.78);
    logo(H * 0.47, H * 0.62);
    return;
  }
  if (variant === 'f') {
    // hot: magenta to violet across, the sun mark before the word
    band([[0, '#ff2bd6'], [1, '#6a2bd9']], 'h');
    logo(H * 0.5, H * 0.6, { mark: true, dropA: '#2b0a5c' });
    return;
  }
  if (variant === 'k') {
    // the gantry's (Martin 9 Dec 15:36: "use a black background and add the sun logo too"): black as the beam, the sun
    // badge before the word
    g.fillStyle = '#121217'; g.fillRect(0, 0, W, H);
    logo(H * 0.5, H * 0.62, { mark: true, markTile: '#24104f', dropA: '#ff2bd6', dropB: '#2b0a5c' });
    return;
  }
  if (variant === 'kw') { logo(H * 0.5, H * 0.62, { dropA: '#ff2bd6', dropB: '#2b0a5c' }); return; }       // (its letters alone, on what is there)
  if (variant[0] === 's') {
    // aqua behind RING, a sunset behind LINNA (Martin 9 Dec 16:49: "make half of the background something peachy/sunsetty
    // ... behind text LINNA add something like a darker sunset"): the change in the middle of the gap between two logos
    // (lead: how far the picture runs on before x 0, half that gap) and slanted with the letters between A and R
    band([[0, '#16b8c4'], [1, '#0b6f9a']]);
    g.fillRect(-lead, 0, W + 2 * lead, H);
    const SUN = {
      s1: [[0, '#3a1470'], [0.55, '#b0348f'], [1, '#ff8a5c']],
      s2: [[0, '#5a1a52'], [0.5, '#c43c6c'], [1, '#ff9a52']],
      s3: [[0, '#a3306a'], [0.55, '#ff7a59'], [1, '#ffb37a']],
      // (Martin 9 Dec 17:17: "use the gradient color scheme from the letters of RING and add it as background. However make
      // the fade a lot more less dramatic so more unified color": RING's yellow, pink and violet, pulled in toward its pink)
      s4: [[0, '#ec7f74'], [0.5, '#e2588e'], [1, '#b64aa6']],
    }[variant] || [[0, '#3a1470'], [1, '#ff8a5c']];
    logo(H * 0.5, H * 0.62, {
      dropA: '#ff2bd6', dropB: '#2b0a5c', dim: variant === 's4',
      under: (xb, size) => {
        const sl = SUN_SLANT[variant] ?? 0, cut = xb + size * 0.04;
        const gr = g.createLinearGradient(0, 0, 0, H); SUN.forEach(([o, c]) => gr.addColorStop(o, c));
        g.fillStyle = gr;
        g.beginPath(); g.moveTo(-lead, 0); g.lineTo(cut + sl * H / 2, 0); g.lineTo(cut - sl * H / 2, H); g.lineTo(-lead, H); g.closePath(); g.fill();
        if (variant === 's1') { g.save(); g.clip(); g.strokeStyle = 'rgba(47,243,255,0.35)'; g.lineWidth = 2; for (let k = 0; k < 3; k++) { const yy = H * (0.8 + k * 0.065); g.beginPath(); g.moveTo(-lead, yy); g.lineTo(cut + 20, yy); g.stroke(); } g.restore(); }
      },
    });
    return;
  }
  if (variant === 'g') {
    // aqua: teal to deep turquoise, the cyan of the logo set off by its pink drop
    band([[0, '#16b8c4'], [1, '#0b6f9a']]);
    logo(H * 0.5, H * 0.62, { dropA: '#ff2bd6', dropB: '#2b0a5c' });
    return;
  }
  if (variant === 'h') {
    // sunny: the sun's yellow into orange, the logo's drops dark violet
    band([[0, '#ffe066'], [1, '#ff9a3c']]);
    logo(H * 0.5, H * 0.62, { mark: true, dropA: '#2b0a5c', dropB: '#2b0a5c', glow: false });
    return;
  }
  if (variant === 'i') {
    // pastel sunset (the C he liked) in the loading screen's lettering
    band([[0, '#ff9ad5'], [1, '#ffc9a3']]);
    logo(H * 0.5, H * 0.62, { mark: true, markTile: '#2a1460', dropA: '#2b0a5c', dropB: '#2b0a5c', glow: false });
    return;
  }
  if (variant === 'a') {
    // night: the dark band, the sun on its own tile, LINNARING in the race button's gradient
    g.fillStyle = '#120a26'; g.fillRect(0, 0, W, H);
    lockup('LINNARING', H * 0.56, 0.66, grad, 'rgba(192,139,255,0.75)', { tile: '#1a0b3b' });
  } else if (variant === 'b') {
    // night, the address: white letters with a pink glow
    g.fillStyle = '#120a26'; g.fillRect(0, 0, W, H);
    lockup('LINNARING.COM', H * 0.5, 0.62, '#ffffff', 'rgba(255,43,214,0.9)', { tile: null });
  } else if (variant === 'c') {
    // sunset: the band itself the sky's pastel pink to peach, the word in the night's dark violet
    const sky = g.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0, '#ff9ad5'); sky.addColorStop(1, '#ffc9a3');
    g.fillStyle = sky; g.fillRect(0, 0, W, H);
    lockup('LINNARING', H * 0.56, 0.66, '#2a1460', null, { tile: '#2a1460' });
  } else {
    // night with the horizon: a grid line glow low down, LINNARING in cyan and the cities under it small
    g.fillStyle = '#0e0820'; g.fillRect(0, 0, W, H);
    const hz = g.createLinearGradient(0, H * 0.7, 0, H);
    hz.addColorStop(0, 'rgba(255,43,214,0)'); hz.addColorStop(1, 'rgba(255,43,214,0.35)');
    g.fillStyle = hz; g.fillRect(0, H * 0.7, W, H * 0.3);
    const ms = H * 0.7, size0 = H * 0.46, sub = 'TARTU · TALLINN · PÄRNU';
    let tw = measure('LINNARING', size0, 6), size = size0;
    const room = W * 0.9 - ms - H * 0.12;
    if (tw > room) { size *= room / tw; tw = measure('LINNARING', size, 6); }
    const x0 = (W - (ms + H * 0.12 + tw)) / 2, xt = x0 + ms + H * 0.12;
    drawSunMark(g, x0, (H - ms) / 2, ms, { tile: '#1a0b3b' });
    word('LINNARING', xt, H * 0.4, size, '#6ff6ff', 'rgba(47,243,255,0.9)', 6);
    const ss = size * 0.36, sw = measure(sub, ss, 3);
    word(sub, xt + (tw - sw) / 2, H * 0.77, ss, '#ff9be6', 'rgba(255,43,214,0.6)', 3);
  }
}

// the one on the boards (his pick)
export const TOREPOOD_LOOK = 'e1';                   // (Martin 9 Dec 11:06: E1, the pink and teal with their own glow)
// (one big address on each board, Martin 9 Dec 13:35: "have each panel show one BIG torepood text instead. so 3 board w 3
// logos total": one picture the length of a board's banner, its plain edges drawn on to the board's ends)
function torepoodBannerPicture() {
  // (6.5:1, a little longer than the shortest board's banner (18 m by 3.1 m, squeezed 11% there), centred on the others)
  const W = 1664, H = 256, k = Math.max(0.5, paintScale()), c = document.createElement('canvas');
  c.width = Math.round(W * k); c.height = Math.round(H * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  drawTorepoodBanner(g, W, H, TOREPOOD_LOOK, { room: W * 0.93, size: H * 0.7 });
  return { tex: canvasTex(c, false), aspect: W / H };
}

const KINDS = {
  andersons: { paint: andersonsPicture, url: ANDERSONS_URL, id: 'aa' },
  winbaum: { paint: () => winbaumPicture(true), url: WINBAUM_URL },
  winbaumBoard: { paint: () => winbaumPicture(false), url: WINBAUM_URL },
  linnaring: { paint: () => linnaringPicture(true), url: null },
  linnaringBoard: { paint: () => linnaringPicture(false), url: null },
  linnaringGantry: { paint: () => linnaringGantryPicture(), url: null },
  torepood: { paint: torepoodPicture, url: POSTER_URL },
  torepoodBanner: { paint: torepoodBannerPicture, url: POSTER_URL },
  pitwear: { paint: () => pitWearPicture(true), wear: true },
  pitwearLight: { paint: () => pitWearPicture(false), wear: true },
};
const pics = {};
const picture = (kind) => (pics[kind] ||= unpastel(KINDS[kind].paint));

// the font and the poster before the pictures (a queued build: `yield 'wait'` while this is false, src/jobs.js; a few
// seconds at most). Asked for as the page loads, as the poster is: the circuit is built in the garage's first frame.
let asked = 0, fontOk = false;
export function audruAdsReady() {
  if (!asked) {
    asked = performance.now();
    loadFont().then(() => { fontOk = true; });
  }
  return (fontOk && (posterOk || !PARNU)) || performance.now() - asked > 12000;      // (Rapla's and Ahvenisto's gantries need the font alone)
}
if ((PARNU || RAPLA || HML || HEL) && typeof document !== 'undefined') audruAdsReady();

// ---------------------------------------------------------------- the banners
// One sponsor's banners: faces added along lines with `strip`, then `mesh()` makes the one mesh of them.
export function bannerSet(kind) {
  const pos = [], uv = [], idx = [], spots = [], cols = [];
  return {
    kind,
    spots,
    // along the line pts ([x, z]) standing on ys (the foot's height at each point), from lo to hi m over it, out m in
    // front of the line on the side `side` (+1: the line's left as it runs), the picture repeated every `tile` m (its
    // height times its picture's shape unless given), fitted to a whole number of repeats when `fit`
    // (fade(t), t 0..1 along the line: how strongly it shows there, 0 to 1, for the wear's see-through layers)
    // (whole: only whole repeats, as many as fit, centred along the line: no banner cut off at either end, Martin 9 Dec
    // 13:34 "make sure the logos end with a full logo and not half broken")
    strip(pts, ys, { lo, hi, out = 0.02, side = 1, tile = 0, fit = false, from = 0, fade = null, whole = false, centre = false }) {
      let n = pts.length;
      if (n < 2) return;
      let L = [0];
      for (let j = 1; j < n; j++) L.push(L[j - 1] + Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]));
      let T = tile || (hi - lo) * picture(kind).aspect;
      // (centre: one picture in the middle of the line, its edges drawn on out to the ends: a picture that does not
      // repeat, ClampToEdge; on a line shorter than it, squeezed to fit)
      if (centre) { if (L[n - 1] > T) from = -(L[n - 1] - T) / 2; else T = L[n - 1]; }
      if (whole) {
        const k = Math.floor(L[n - 1] / T);
        if (k < 1) return;
        const d0 = (L[n - 1] - k * T) / 2, d1 = d0 + k * T;
        const at = (d) => { let j = 1; while (j < n - 1 && L[j] < d) j++; const f = (d - L[j - 1]) / ((L[j] - L[j - 1]) || 1); return [[pts[j - 1][0] + (pts[j][0] - pts[j - 1][0]) * f, pts[j - 1][1] + (pts[j][1] - pts[j - 1][1]) * f], ys[j - 1] + (ys[j] - ys[j - 1]) * f]; };
        const P2 = [], Y2 = [];
        const [p0, y0] = at(d0); P2.push(p0); Y2.push(y0);
        for (let j = 0; j < n; j++) if (L[j] > d0 + 0.01 && L[j] < d1 - 0.01) { P2.push(pts[j]); Y2.push(ys[j]); }
        const [p1, y1] = at(d1); P2.push(p1); Y2.push(y1);
        pts = P2; ys = Y2; n = pts.length;
        L = [0];
        for (let j = 1; j < n; j++) L.push(L[j - 1] + Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]));
      }
      if (fit) T = L[n - 1] / Math.max(1, Math.round(L[n - 1] / T));
      const nrm = (j) => {
        const a = pts[Math.max(0, j - 1)], b = pts[Math.min(n - 1, j + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
        return [-(b[1] - a[1]) / l * side, (b[0] - a[0]) / l * side];
      };
      const o = pos.length / 3;
      for (let j = 0; j < n; j++) {
        const [nx, nz] = nrm(j), x = pts[j][0] + nx * out, z = pts[j][1] + nz * out, u = (L[j] + from) / T;
        // (the picture reads left to right as seen from the front: on the line's left side that is along the line)
        const uu = side > 0 ? u : 1 - u;          // (1 - u, not -u: the same on a repeating picture, and right on a clamped one)
        pos.push(x, ys[j] + lo, z, x, ys[j] + hi, z);
        uv.push(uu, 0, uu, 1);
        if (fade) { const f = Math.max(0, Math.min(1, fade(L[j] / L[n - 1]))); cols.push(1, 1, 1, f, 1, 1, 1, f); } else if (cols.length) cols.push(1, 1, 1, 1, 1, 1, 1, 1);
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
      const faded = cols.length === pos.length / 3 * 4;
      if (faded) g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 4));
      g.setIndex(idx);
      g.computeBoundingSphere();
      // (unlit, as the drag arch's banner: printed vinyl that reads in the sunset light; a touch under white)
      const m = new THREE.Mesh(g, KINDS[kind].wear
        // (wear: soft see-through marks over the wall's paint, nothing written to depth)
        ? new THREE.MeshBasicMaterial({ map: picture(kind).tex, transparent: true, depthWrite: false, vertexColors: faded, fog: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })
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
