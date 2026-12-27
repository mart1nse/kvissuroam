// Number plates by country (Martin, 25 Nov 2026 and 27 Dec 2026: "cars should perhaps have location specific number plates"): a plate as text, what
// may be typed, and one country's plate in another's way. Estonia "123 ABC", Finland "ABC-123" (two or three letters, one to three figures, never a
// nought first), Latvia "AB-1234" (two letters, one to four figures). A player's own plate is typed in the garage on a computer (phones keep
// each car's own), sent once with the name and shown on that player's car to everyone.
// Shared by the page, the car worker and the server (worker/index.js), so all read a plate the same way. A country goes by the letters on the plate's band.

const LETTER = 'A-ZÕÄÖÜŠŽ', FI_LETTER = 'A-ZÅÄÖ', LV_LETTER = 'A-Z';
const FORM = {
  EST: { full: new RegExp(`^([0-9]{3}) ([${LETTER}]{3})$`, 'u'), letter: new RegExp(`^[${LETTER}]$`, 'u') },
  FIN: { full: new RegExp(`^([${FI_LETTER}]{2,3})-([1-9][0-9]{0,2})$`, 'u'), letter: new RegExp(`^[${FI_LETTER}]$`, 'u'), letters: 3, digits: 3 },
  LV: { full: new RegExp(`^([${LV_LETTER}]{2})-([1-9][0-9]{0,3})$`, 'u'), letter: new RegExp(`^[${LV_LETTER}]$`, 'u'), letters: 2, digits: 4 },
};
export const PLATE_OF = { ee: 'EST', fi: 'FIN', lv: 'LV' };            // (countryOf in src/city.js)
export const PLATE_LONGEST = 7;
// what the garage's box says of itself
export const PLATE_WORDS = { EST: '3 digits and 3 letters', FIN: '2 or 3 letters and up to 3 digits', LV: '2 letters and up to 4 digits' };

const tidy = (s) => s.normalize('NFC').toUpperCase().replace(/\s+/g, ' ').trim();

// a whole plate, of any of the three countries or of the one named, as the others may get it ('' if it is not one)
export function cleanPlate(s, country = null) {
  if (typeof s !== 'string') return '';
  const t = tidy(s);
  if (t.length > PLATE_LONGEST) return '';
  for (const c of country ? [country] : ['EST', 'FIN', 'LV']) if (FORM[c].full.test(t)) return t;
  return '';
}
// the letters of a plate (the server asks them for a bad word)
export const plateLetters = (t) => t.replace(/[^\p{L}]/gu, '');

// What the plate box shows while it is typed. Estonia: three digits first, then three letters, the space put in by itself ("123abc" and "123 a b c"
// are "123 ABC"; anything else, and letters before the digits, is left out). Finland and Latvia: the letters first, then the dash by itself.
export function typedPlate(s, country = 'EST') {
  const F = FORM[country];
  let digits = '', letters = '';
  for (const c of String(s ?? '').normalize('NFC').toUpperCase()) {
    if (c >= '0' && c <= '9') {
      if (country === 'EST') { if (digits.length < 3 && !letters) digits += c; }
      else if (letters.length >= 2 && digits.length < F.digits && (digits || c !== '0')) digits += c;
    } else if (F.letter.test(c)) {
      if (country === 'EST') { if (digits.length === 3 && letters.length < 3) letters += c; }
      else if (!digits && letters.length < F.letters) letters += c;
    }
  }
  if (country === 'EST') return letters ? `${digits} ${letters}` : digits;
  return digits ? `${letters}-${digits}` : letters;
}

// The game's own plates in Latvia, where three letters and three figures would be cut short (any other goes by the rule below)
const LV_OWN = {
  '190 EEE': 'EE-190', '200 QTR': 'QT-2000', '019 TDI': 'TD-1900', '207 CRV': 'CR-2007', '823 ENQ': 'EN-8230', '369 RAV': 'RV-3690', '006 MAZ': 'MZ-6006', '530 BMW': 'BM-5300', '444 BZX': 'BZ-4444',
  '333 BMW': 'BM-3333', '022 STI': 'ST-2222', '003 WRC': 'WR-2003', '040 FER': 'FR-4040', '001 POR': 'PR-1001', '480 LFA': 'LF-4800', '911 GTR': 'GT-9911', '666 LMB': 'LM-6660', '001 RKT': 'RK-1001',
};
const LATIN = { Õ: 'O', Ä: 'A', Ö: 'O', Ü: 'U', Š: 'S', Ž: 'Z', Å: 'A' };

// A plate of one country in another's way, the letters and the number kept as far as they fit: 213 TAO is TAO-213 in Finland and TA-213 in Latvia.
// What cannot be told, and a plate that is that country's already, stays as it is.
export function plateIn(country, text) {
  if (!text || FORM[country].full.test(text)) return text;
  if (country === 'LV' && LV_OWN[text]) return LV_OWN[text];
  let letters, digits;
  const m = text.match(FORM.EST.full);
  if (m) [, digits, letters] = m;
  else { const n = text.match(/^(\p{L}{2,3})-([0-9]{1,4})$/u); if (!n) return text; [, letters, digits] = n; }
  if (country === 'EST') return letters.length === 3 && digits.length <= 3 ? `${digits.padStart(3, '0')} ${letters.replace('Å', 'A')}` : text;
  // (a parked old car's number begins with a nought, as no real one does, and keeps it; 000 is no number at all)
  const d = m ? String(Number(digits) || 100) : digits;
  if (country === 'FIN') return `${letters.replace(/[ÕÜŠŽ]/g, (c) => LATIN[c])}-${d.slice(0, 3)}`;
  return `${letters.replace(/[^A-Z]/g, (c) => LATIN[c] || c).slice(0, 2)}-${d}`;
}
