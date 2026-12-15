// DRAFT (greenlab only): the wood's floor. Ferns (one painted frond picture, a plant of 7 arching fronds, 42 triangles),
// a forest floor picture (needles, moss, fallen leaves), mossy boulders, moss climbing the trunks, low mist sheets.
import * as THREE from 'three';

function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

// two fronds side by side, 256 x 512 each: a stem and pinnae that shorten to the tip, each pinna cut into pinnules
export function fernTexture() {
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
          const light = 40 + 14 * r() + 8 * (1 - t), hue = 84 + 16 * r() - 8 * t;
          const col = `hsl(${hue},${46 + 12 * r()}%,${light}%)`;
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

// one fern: 7 fronds rising and arching out, each a strip of 3 pieces; uv x picks the frond picture
export function fernGeometry() {
  const pos = [], uv = [], nor = [], col = [], idx = [], r = rng(3);
  for (let f = 0; f < 7; f++) {
    const yaw = (f / 7) * Math.PI * 2 + r() * 0.5, L = 0.75 + 0.45 * r(), W = 0.34 * L, rise = 0.9 + 0.5 * r();
    const ca = Math.cos(yaw), sa = Math.sin(yaw), u0 = (f % 2) * 0.5;
    const o = pos.length / 3;
    for (let s = 0; s <= 3; s++) {
      const t = s / 3, out = L * (0.15 + 0.85 * t), up = L * (rise * t - 1.15 * t * t) * 0.9 + 0.02;
      for (const e of [-1, 1]) {
        const w = W * e * 0.5;
        pos.push(ca * out - sa * w, up, sa * out + ca * w);
        uv.push(u0 + (e > 0 ? 0.5 : 0), t);
        nor.push(ca * 0.3, 1, sa * 0.3);
        const c = 0.55 + 0.45 * t; col.push(c, c, c);
      }
    }
    for (let s = 0; s < 3; s++) { const a = o + s * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(idx);
  return geo;
}

// the forest floor: dark earth, needles, moss cushions, fallen birch and maple leaves, twigs (512 px over 4 m)
export function floorTexture(kind = 'mixed') {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d'), r = rng(11);
  const K = { mixed: [60, 2600, 420, '#3a3122'], moss: [140, 1400, 60, '#33361f'], leaf: [30, 1200, 2600, '#3d2f1f'], needle: [35, 4200, 80, '#3f2e1e'] }[kind];
  g.fillStyle = K[3]; g.fillRect(0, 0, 512, 512);
  const wrap = (fn) => { for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) fn(dx, dy); };
  for (let k = 0; k < K[0]; k++) { const x = r() * 512, y = r() * 512, R = 20 + r() * 50, c = `hsla(${80 + r() * 20},${35 + r() * 20}%,${18 + r() * 10}%,0.55)`; wrap((dx, dy) => { g.fillStyle = c; g.beginPath(); g.ellipse(x + dx, y + dy, R, R * (0.6 + 0.4 * r()), r() * 3, 0, 7); g.fill(); }); }
  for (let k = 0; k < K[1]; k++) { const x = r() * 512, y = r() * 512, a = r() * 7, l = 5 + r() * 7; g.strokeStyle = `hsl(${22 + r() * 16},${40 + r() * 25}%,${18 + r() * 22}%)`; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  for (let k = 0; k < K[2]; k++) { const x = r() * 512, y = r() * 512, s = 3 + r() * 5; g.fillStyle = r() < 0.6 ? `hsl(${40 + r() * 14},${60 + r() * 25}%,${38 + r() * 18}%)` : `hsl(${16 + r() * 14},${55 + r() * 20}%,${30 + r() * 12}%)`; g.beginPath(); g.ellipse(x, y, s, s * 0.6, r() * 3, 0, 7); g.fill(); }
  for (let k = 0; k < 900; k++) { const x = r() * 512, y = r() * 512; g.fillStyle = `hsla(${85 + r() * 25},${40 + r() * 20}%,${26 + r() * 16}%,0.8)`; g.fillRect(x, y, 2, 2); }
  for (let k = 0; k < 24; k++) { const x = r() * 512, y = r() * 512, a = r() * 7, l = 20 + r() * 40; g.strokeStyle = '#2a2018'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8;
  return tex;
}

// moss up the trunks: on every bark surface low down, and on one side higher up (lines added to the tree's own program)
export function mossTrunks(mat, { reach = 0.35 } = {}) {
  const prev = mat.onBeforeCompile, key = mat.customProgramCacheKey;
  mat.onBeforeCompile = (sh, r) => {
    prev.call(mat, sh, r);
    sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
      if (vLeaf < 0.5) {
        float ang = atan(vObj.z, vObj.x);
        float n = sin(vObj.y * 60.0 + 3.0 * sin(ang * 3.0)) * sin(ang * 5.0 + vObj.y * 23.0);
        float side = smoothstep(-0.2, 0.9, cos(ang - 1.2));
        float m = (1.0 - smoothstep(0.03, ${reach.toFixed(2)}, vObj.y - 0.3 * side * ${reach.toFixed(2)})) * smoothstep(-0.5, 0.4, n + side * 0.6);
        float l = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.20, 0.27, 0.09) * (0.6 + 1.2 * l), clamp(m, 0.0, 0.85));
      }`);
  };
  mat.customProgramCacheKey = () => key() + ':moss';
  mat.needsUpdate = true;
}

export function boulderGeometry() {
  const geo = new THREE.IcosahedronGeometry(1, 2), p = geo.attributes.position, col = [], r = rng(5);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 0.85 + 0.3 * Math.sin(x * 4.1 + z * 2.3) * Math.sin(y * 3.7);
    p.setXYZ(i, x * k * 1.3, Math.max(-0.2, y) * k * 0.7, z * k);
    const moss = Math.max(0, y) > 0.35 ? 1 : 0;
    col.push(moss ? 0.32 : 0.44, moss ? 0.42 : 0.42, moss ? 0.14 : 0.40);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  return geo;
}

// a soft sheet of mist (noise, faded at its edges), drawn turned to the camera
export function mistTexture() {
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 128;
  const g = cv.getContext('2d'), r = rng(19);
  for (let k = 0; k < 220; k++) {
    const x = 60 + r() * 136, y = 58 + r() * 30, R = 10 + r() * 22;
    const gr = g.createRadialGradient(x, y, 0, x, y, R); gr.addColorStop(0, 'rgba(255,255,255,0.10)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(x - R, y - R, 2 * R, 2 * R);
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// a wood-grown spruce: in a stand the lower boughs die for want of light, so the crown starts a third of the way up and
// the stem below carries dry twiggy stubs. The leafy cards under `cut` (unit tree) are left out of the same model.
export function woodGrown(geo, cut = 0.36) {
  const p = geo.attributes.position, uv = geo.attributes.uv, src = geo.index.array, keep = [];
  for (let t = 0; t < src.length; t += 3) {
    const a = src[t], b = src[t + 1], c = src[t + 2];
    const leaf = uv.getX(a) < 0.51 && uv.getX(b) < 0.51 && uv.getX(c) < 0.51;
    const top = Math.max(p.getY(a), p.getY(b), p.getY(c));
    if (leaf && top < cut + 0.04 * Math.sin(p.getX(a) * 40)) continue;
    keep.push(a, b, c);
  }
  const g = geo.clone(); g.setIndex(keep); g.userData = geo.userData;
  return g;
}

// dry stubs on the bare stem: 3-sided thin cones, 22 a tree (132 triangles), in the unit tree (height 1, width 1)
export function stubGeometry(cut = 0.36, refH = 22, refC = 6.6) {
  const pos = [], idx = [], r = rng(77);
  for (let k = 0; k < 26; k++) {
    const y = 0.08 + r() * (cut + 0.05 - 0.08), az = r() * 6.283, len = (0.5 + r() * 1.3) / refC, drop = (0.1 + r() * 0.5) / refH;
    const ca = Math.cos(az), sa = Math.sin(az), w = 0.035 / refC, o = pos.length / 3;
    const R0 = 0.012 + 0.2 * (1 - y) / refC * 0.5;
    for (let s = 0; s < 3; s++) { const a = az + 1.571 + (s / 3) * 6.283; pos.push(ca * R0 + Math.cos(a) * w, y + Math.sin(a) * w * (refC / refH), sa * R0 + Math.sin(a) * w); }
    pos.push(ca * (R0 + len), y - drop, sa * (R0 + len));
    for (let s = 0; s < 3; s++) idx.push(o + s, o + (s + 1) % 3, o + 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
