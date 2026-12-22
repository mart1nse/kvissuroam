// The floating neon pills over a start (Tallinn's spawn by Rummu tee, src/world/tln/velodroom.js; Audru's, src/world/prn/
// audruhome.js): a dark translucent pill with a striped sun in one end, the name, a smaller word under it, and an arrow
// in the other end turned the way the track goes. paintPill draws one into a 2D canvas context scaled to 256-high rows.
import { AlwaysDepth, LessEqualDepth } from 'three';
import { BUILT_UP } from '../city.js';

const FONT = 'italic 800 {}px "Avenir Next", "Futura", "Trebuchet MS", sans-serif';

// the sun and the arrow each in one end of the pill (sun: 'L' or 'R', the arrow the other end), the name between
// them with HOTLAP centred under it (Martin 1 Dec: "center the hotlap text on both pills. move the velodrome arrow to
// the right on the velodrome pill. on the pirita-kose-kl.. pill move the arrow to the left ... and move the sun logo
// to the right of the text")
export function paintPill(g, y0, W, col, name, turn, sunEnd, sub = 'HOTLAP') {
  const H = 256, m = 10, r = (H - 2 * m) / 2;
  g.beginPath(); g.moveTo(m + r, y0 + m); g.lineTo(W - m - r, y0 + m); g.arc(W - m - r, y0 + H / 2, r, -Math.PI / 2, Math.PI / 2);
  g.lineTo(m + r, y0 + H - m); g.arc(m + r, y0 + H / 2, r, Math.PI / 2, Math.PI * 1.5); g.closePath();
  const bg = g.createLinearGradient(0, y0, 0, y0 + H);
  bg.addColorStop(0, 'rgba(36,22,70,0.86)'); bg.addColorStop(1, 'rgba(52,26,82,0.86)');
  g.fillStyle = bg; g.fill();
  const endL = 150, endR = W - 150;
  // the sun: a disc fading peach to pink, cut by bands
  const cx = sunEnd === 'R' ? endR : endL, cy = y0 + 142, R = 66;
  g.save(); g.beginPath(); g.arc(cx, cy, R, Math.PI, 0); g.lineTo(cx + R, cy + 28); g.lineTo(cx - R, cy + 28); g.closePath(); g.clip();
  const sun = g.createLinearGradient(0, cy - R, 0, cy + 28);
  sun.addColorStop(0, '#ffd3a8'); sun.addColorStop(1, '#ff7ccf');
  g.fillStyle = sun; g.fillRect(cx - R, cy - R, 2 * R, R + 28);
  g.globalCompositeOperation = 'destination-out';
  for (let b = 0; b < 5; b++) g.fillRect(cx - R, cy - 22 + b * 11, 2 * R, 2.5 + b * 1.4);
  g.restore();
  // the name between the two ends, HOTLAP centred under it
  const x0 = 250, x1 = W - 250, tx = (x0 + x1) / 2, room = x1 - x0;
  let fs = 104;
  g.font = FONT.replace('{}', fs);
  const wide = g.measureText(name).width;
  if (wide > room) { fs = Math.floor((fs * room) / wide); g.font = FONT.replace('{}', fs); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.shadowColor = col; g.shadowBlur = 16; g.fillStyle = col; g.fillText(name, tx + 2, y0 + 104);
  g.shadowBlur = 0; g.fillStyle = 'rgba(255,255,255,0.92)'; g.fillText(name, tx, y0 + 102);
  g.font = FONT.replace('{}', 48); g.letterSpacing = '8px'; g.textAlign = 'center';
  g.shadowColor = col; g.shadowBlur = 10; g.fillStyle = col; g.fillText(sub, tx + 4, y0 + 190);
  g.letterSpacing = '0px'; g.shadowBlur = 0; g.textAlign = 'left';
  // the arrow in the other end, turned by `turn` from straight on (+ to the right)
  const ax = sunEnd === 'R' ? endL : endR, ay = y0 + 128, c = Math.cos(turn), sn = Math.sin(turn);
  const P = (u, v) => [ax + u * c - v * sn, ay + u * sn + v * c];       // (v up the arrow: -y)
  g.lineJoin = 'round'; g.lineCap = 'round';
  for (const [blur, cc, w] of [[16, col, 15], [0, 'rgba(255,255,255,0.92)', 6]]) {
    g.shadowColor = col; g.shadowBlur = blur; g.strokeStyle = cc; g.lineWidth = w;
    g.beginPath(); g.moveTo(...P(0, 50)); g.lineTo(...P(0, -50)); g.moveTo(...P(-34, -16)); g.lineTo(...P(0, -50)); g.lineTo(...P(34, -16)); g.stroke();
  }
  g.shadowBlur = 0;
}

// the signs are seen small from the start (the name some 20 pixels high on a phone), where the mipmaps' blend of the
// two smaller levels smeared them (Martin 1 Dec: "can the pill texts be sharper from spawn place, at least on mobile"):
// the picture is read about one level sharper than the mipmaps would pick, no bigger picture needed
const SHARP_BIAS = -0.9;
export function sharpSign(mat) {
  mat.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('texture2D( map, vMapUv )', `texture2D( map, vMapUv, ${SHARP_BIAS.toFixed(2)} )`);
  };
  mat.customProgramCacheKey = () => 'sharpSign';
  mat.userData.dofSharp = true;          // (and out of the lens blur: src/look.js, Martin 19 Dec 2026)
  if (BUILT_UP) mat.depthWrite = true;   // (its own distance kept: a picture built up over several frames goes by it, src/temporal.js)
  return mat;
}
// drawn over everything (`over`) or in the scene's depth; built up over several frames it writes its own distance either way
export function signOver(mat, over) {
  if (!BUILT_UP) { mat.depthTest = !over; return; }
  mat.depthTest = true; mat.depthFunc = over ? AlwaysDepth : LessEqualDepth;
}
