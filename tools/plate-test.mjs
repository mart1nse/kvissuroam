// Number plates (src/net/plates.js) and the filter the server puts them through (worker/index.js okPlate).
// node tools/plate-test.mjs (no server needed).
import { cleanPlate, typedPlate, plateIn, plateLetters } from '../src/net/plates.js';
import { badName } from '../worker/badnames.js';

const okPlate = (s) => { const p = cleanPlate(s); return p && !badName(p) && !badName(plateLetters(p)) ? p : ''; };
const typed = [
  ['123abc', '123 ABC'], ['123 a b c', '123 ABC'], ['ab12', '12'], ['1234', '123'], ['123 õäö', '123 ÕÄÖ'], ['123ABCD', '123 ABC'], ['019 tdi', '019 TDI'], ['001abc', '001 ABC'], ['00', '00'], ['000 xyz', '000 XYZ'], ['12a', '12'],
  ['tao213', 'TAO-213', 'FIN'], ['TAO-', 'TAO', 'FIN'], ['ab1', 'AB-1', 'FIN'], ['a1', 'A', 'FIN'], ['abc0123', 'ABC-123', 'FIN'], ['abcd12345', 'ABC-123', 'FIN'], ['abc12d3', 'ABC-123', 'FIN'], ['åäö 5', 'ÅÄÖ-5', 'FIN'],
  ['ab1234', 'AB-1234', 'LV'], ['abc12345', 'AB-1234', 'LV'], ['ä b 0 7', 'B', 'LV'], ['ta-213', 'TA-213', 'LV'],
];
const good = ['123 ABC', '019 TDI', '777 ŽÜÄ', '000 ÕÕÕ', '001 ABC', '420 BHR', 'ABC-123', 'AB-1', 'ÅÄÖ-999', 'TA-213', 'AB-1234'];
const bad = ['123 SEX', '666 FUK', '000 NIG', '100 KKK', '123 FCK', 'SEX-123', 'KKK-1', '12 ABC', '123 AB', '1234 ABC', '123 A1C', 'ABC 123', 'ABC-012', 'ABC-1234', 'AB-12345', 'A-1', 'AB-', '', null, 7];
// one country's plate in another's way: a plate that is that country's already stays, and one that cannot be told
const moved = [
  ['FIN', '213 TAO', 'TAO-213'], ['LV', '213 TAO', 'TA-213'], ['FIN', '007 BND', 'BND-7'], ['FIN', '000 ABC', 'ABC-100'], ['LV', '333 BMW', 'BM-3333'], ['LV', '123 ÕÄÖ', 'OA-123'], ['FIN', '123 ÕÄÖ', 'OÄÖ-123'],
  ['EST', 'TAO-213', '213 TAO'], ['EST', 'BND-7', '007 BND'], ['EST', 'AB-1234', 'AB-1234'], ['EST', '213 TAO', '213 TAO'], ['FIN', 'HSL-155', 'HSL-155'], ['LV', 'RS-2201', 'RS-2201'], ['LV', 'EMC-036', 'EM-036'], ['FIN', 'EMC-036', 'EMC-036'], ['FIN', '', ''],
];
let fail = 0;
for (const [i, o, c] of typed) if (typedPlate(i, c) !== o) { fail++; console.log('typed', c || 'EST', i, '->', typedPlate(i, c), 'not', o); }
for (const p of good) if (okPlate(p) !== p) { fail++; console.log('refused', p); }
for (const p of bad) if (okPlate(p)) { fail++; console.log('taken', p); }
for (const [c, i, o] of moved) if (plateIn(c, i) !== o) { fail++; console.log(c, i, '->', plateIn(c, i), 'not', o); }
if (cleanPlate('123 ABC', 'FIN') || cleanPlate('ABC-123', 'EST') || !cleanPlate('ab-12', 'LV')) { fail++; console.log('a country takes another one\'s plate'); }
console.log(fail ? `${fail} wrong` : 'plates ok');
process.exit(fail ? 1 : 0);
