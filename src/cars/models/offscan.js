// Scanned bodies shown only in stealth mode (?off=100) until Martin says they are ready (6 Dec 2026: the F40's first).
// A model ends its builder with `if (!scan || !offScan) return car;` before its useGlbBody, and keeps its modelled
// body everywhere else. The car worker cannot read the page's address, so the page tells it (index.js posts
// `offScan` with the city, worker.js calls setOffScan).
import { STEALTH } from '../../net/stealth.js';

export let offScan = typeof window !== 'undefined' && STEALTH;
export const setOffScan = (on) => { offScan = !!on; };
