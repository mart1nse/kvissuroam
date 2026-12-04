// The Anderson's banner along the drag strip's start arch (Martin 4 Dec 2026: "an andersons banner on both sides of the
// drag start arc upper portion, clickable to their site"). It covers the arch's beam on both its faces, the one the
// cars drive up to and the one seen from down the strip: the taproom's drop in neon and ANDERSON'S TAPROOM, once over
// each lane. A tap on it opens andersonbeer.com, as the hologram on Küüni does (src/world/hologram.js); its views and
// taps are counted apart from the hologram's (id 'da', src/adviews.js).
//
// Cost: one mesh of two quads in the arch's own group (built in the strip's queued build, nothing while driving), one
// small picture (a half face, 1024 x 104 at full paint, repeated over the two lanes), an unlit material.
import * as THREE from 'three';
import { paintScale } from '../world/paintscale.js';
import { DROP, FONT, drawMark, loadFont } from '../world/hologram.js';

export const DRAG_AD_URL = 'https://andersonbeer.com/';
const W = 1024, H = 104;

let tex = null;
function picture() {
  if (tex) return tex;
  const k = paintScale(), w = Math.round(W * k), h = Math.round(H * k);
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.scale(w / W, h / H);
  // the black vinyl of the arch, a touch of the neon's colour lifting its middle
  g.fillStyle = '#0d0e12'; g.fillRect(0, 0, W, H);
  const f = g.createLinearGradient(0, 0, 0, H);
  f.addColorStop(0, 'rgba(30,90,80,0)'); f.addColorStop(0.5, 'rgba(30,90,80,0.16)'); f.addColorStop(1, 'rgba(30,90,80,0)');
  g.fillStyle = f; g.fillRect(0, 0, W, H);
  // a thin neon rule along the top and the foot
  for (const y of [5, H - 6]) { g.fillStyle = 'rgba(60,255,206,0.55)'; g.fillRect(0, y, W, 1.5); }
  // the lettering first, measured, so the drop and the words sit together in the middle
  const size = 60, gap = 26;
  const font = (wt) => `${wt} ${size}px ${FONT}, "Montserrat", "Avenir Next", "Futura", "Century Gothic", Arial, sans-serif`;
  g.font = font(800);
  if ('letterSpacing' in g) g.letterSpacing = '3px';
  const w1 = g.measureText("ANDERSON'S ").width;
  g.font = font(600);
  if ('letterSpacing' in g) g.letterSpacing = '6px';
  const w2 = g.measureText('TAPROOM').width;
  const s = (H - 22) / (1120 - DROP.tip), markW = 2 * DROP.R * s * 1.05;
  const x0 = (W - (markW + gap + w1 + w2)) / 2;
  g.save();
  g.translate(x0 + markW / 2 - DROP.cx * s, 11 - DROP.tip * s * 0.9);
  g.scale(s, s);
  drawMark(g, s * 2.2);
  g.restore();
  const word = (txt, x, wt, sp, fill) => {
    g.save();
    g.font = font(wt); g.textAlign = 'left'; g.textBaseline = 'middle';
    if ('letterSpacing' in g) g.letterSpacing = `${sp}px`;
    for (const [col, blur, lw] of [['rgba(40,240,190,0.45)', 12, 5], ['rgba(60,255,206,0.9)', 6, 2.4]]) { g.shadowColor = 'rgba(40,255,200,1)'; g.shadowBlur = blur * k; g.strokeStyle = col; g.lineWidth = lw; g.strokeText(txt, x, H / 2 + 2); }
    g.shadowBlur = 5 * k; g.fillStyle = fill; g.fillText(txt, x, H / 2 + 2);
    g.restore();
  };
  const xt = x0 + markW + gap;
  word("ANDERSON'S", xt, 800, 3, '#bffff0');
  word('TAPROOM', xt + w1, 600, 6, '#f2fffb');
  tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}

// the font before the picture (a queued build: `yield` while this is false, a few seconds at most)
let fontOk = false, fontAsked = 0;
export function dragAdReady() {
  if (fontOk) return true;
  if (!fontAsked) { fontAsked = performance.now(); loadFont().then(() => { fontOk = true; }); }
  return performance.now() - fontAsked > 4000;
}

// the banner on the arch: `arch` as buildArch returned it, `depth` the beam's depth (both faces at half of it)
export function dragBanner(arch, depth) {
  const [x0, y0, x1, y1] = arch.panels.beam;
  const face = (back) => {
    const p = new THREE.PlaneGeometry(x1 - x0, y1 - y0);
    const uv = p.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 2);       // (the picture once over each lane)
    if (back) p.rotateY(Math.PI);
    p.translate((x0 + x1) / 2, (y0 + y1) / 2, (back ? -1 : 1) * (depth / 2 + 0.012));
    return p;
  };
  const a = face(false), b = face(true);
  const geo = new THREE.BufferGeometry();
  for (const name of ['position', 'normal', 'uv']) {
    const A = a.attributes[name], B = b.attributes[name];
    geo.setAttribute(name, new THREE.Float32BufferAttribute([...A.array, ...B.array], A.itemSize));
  }
  geo.setIndex([...a.index.array, ...b.index.array.map((i) => i + a.attributes.position.count)]);
  a.dispose(); b.dispose();
  const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: picture(), fog: true }));
  mesh.name = 'andersons-drag-banner';
  arch.group.add(mesh);
  return mesh;
}

// a tap on the banner (a short press that does not move, as on the hologram) opens the site through open(url)
export function bindDragBanner(getMesh, camera, el, open) {
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), cam = new THREE.Vector3(), at = new THREE.Vector3();
  const hit = (cx, cy) => {
    const m = getMesh();
    if (!m) return false;
    for (let o = m; o; o = o.parent) { if (!o.visible) return false; if (o.isScene) break; }
    camera.getWorldPosition(cam);
    m.getWorldPosition(at);
    if (cam.distanceTo(at) > 400) return false;
    const r = el.getBoundingClientRect();
    ndc.set(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    return ray.intersectObject(m, false).length > 0;
  };
  let down = null, hoverT = 0, mine = false;   // (mine: the pointer cursor is ours to take away, not the hologram's)
  el.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  el.addEventListener('click', (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 12 || performance.now() - down.t > 800) return;
    if (hit(e.clientX, e.clientY)) open(DRAG_AD_URL);
  });
  el.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    const now = performance.now();
    if (now - hoverT < 120) return;
    hoverT = now;
    const on = hit(e.clientX, e.clientY);
    if (on) el.style.cursor = 'pointer';
    else if (mine) el.style.cursor = '';
    mine = on;
  }, { passive: true });
}
