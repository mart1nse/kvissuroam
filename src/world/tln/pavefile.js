// Tallinn's pavements as the city's base map has them (tools/tln/pave.py; with TLN_PREVIEW), Helsinki's from both cities' (tools/hel/pave.py) and Riga's measured in the laser scan (tools/riga/pave.py): a map square's file, asked for with
// the square and kept on it (s.pave) while it is loaded. Its first part, the outlines of the streets laid in stone, is for the
// ground's painter (src/world/roadtex.js); the pavements and kerbs are drawn by src/world/tln/pave.js.
import TLN_LIST from './pavelist.json';
import HEL_LIST from '../hel/pavelist.json';
import RIGA_LIST from '../riga/pavelist.json';
import { BASEMAP, DATA, HEL, RIGA } from '../../city.js';

export const PAVE = BASEMAP && !(typeof location !== 'undefined' && /[?&]pave=0/.test(location.search));
const HAS = new Set(!PAVE ? [] : HEL ? HEL_LIST : RIGA ? RIGA_LIST : TLN_LIST);
export const paveSquares = () => [...HAS];

// { stone: [Int16Array of x, z in 2 cm from the square's corner], tiles: [{ tx, tz, at, end }], view } or null
export function askPave(sx, sz) {
  const key = `${sx}_${sz}`;
  if (!HAS.has(key)) return null;
  return fetch(`${DATA}pave/${key}.bin`).then((r) => (r.ok ? r.arrayBuffer() : null)).then((buf) => {
    if (!buf) return null;
    const v = new DataView(buf), n = v.getUint16(0, true), stone = [], tiles = [];
    let o = 4;
    for (let i = 0; i < n; i++) { const m = v.getUint16(o, true); stone.push(new Int16Array(buf, o + 2, m * 2)); o += 2 + m * 4; }
    const nt = v.getUint16(o, true);
    o += 2;
    for (let i = 0; i < nt; i++) { const at = o; o += 14 + v.getUint32(at + 10, true); tiles.push({ tx: v.getUint8(at), tz: v.getUint8(at + 1), at, end: o }); }
    return { stone, tiles, view: v };
  }).catch((err) => { console.warn(`pavements ${key}: ${err.message}`); return null; });
}
