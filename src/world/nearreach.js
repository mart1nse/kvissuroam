// How far off the small things near the car are drawn on a phone: a fifth less than each says of itself (Martin, 28 Dec 2026, of ten
// changes that may cost the eye up to 5 %: "do all"). House details, fences, street furniture's fine forms, borders and shrubs all ask
// this one figure, so a new kind of copies near the car does too: `reach * NEAR_REACH`. 1 on a computer.
// `?nearreach=1` as before, or any other share.
import { TOUCH } from '../touch.js';

const given = parseFloat(new URLSearchParams(typeof location === 'undefined' ? '' : location.search).get('nearreach'));
export const NEAR_REACH = given > 0 ? given : TOUCH ? 0.8 : 1;
