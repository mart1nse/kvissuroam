// Biķernieki's own look (Martin, 29 Dec 2026: "new defaults to bikernieki race track and a few hundred meters to each side of it", with his
// sliders' line, and "leav rest of riga as is"). The line whole, as he sent it, so that a later change of the city's values does not move the
// circuit's. Worn whole to FULL m outside the circuit's own road and all of it inside (the rallycross and the speedway with it), gone at NONE m;
// src/placelook.js takes the page from the one to the other by where the view is.
// The line is his of 2 Jan 2027 ("new bikernieki defaults (leave rest of riga still separate)"), made under STAR SILK, which opens the page; its
// sky:13 and skyold:0.6 are left out: which sky is on is the page's, never a place's.
// Later the same day ("new bikernieki only defsaults"): the cars' lamps alone, clights 1 to 0.4 and clrays 1 to 3.
import BIK from '../../race/bikernieki.json';
import { createPlaceLook } from '../../placelook.js';

const LINE = 'curve:0.36,sat:0.98,green:0.1,print:0,dusk:0,vig:0.66,grain:0.012,filmg:0,fringe:0,glow:0.35,knee:0.86,spread:0,halo:0,lens:0,blur:0.65,dof:0.15,lenstype:0,btone:0.5,bgrain:2,bgsize:1,droad:6,dahead:0.6,dside:0.6,amber:0.2,cloud:1,bow:0,sunh:13,shaft:0.3,srays:1.1,crays:0.95,mrays:3,airsun:0.5,lowc:0.12,lowh:71,lowt:0,lowsat:0.8,g_roll:0,ccum:0.7,g_wave:0,calto:0.62,g_jelly:0,ccir:0.75,g_mares:0,g_storm:0,g_mother:0,g_nacre:0,haze0:220,haze1:530,haze2:530,ftone:0.95,bhaze:1.1,bcool:0.12,mist:0,fdark:0.55,fsat:1,fgrain:0,fshadow:0,fslit:0.4,gmist:0.1,gmsize:3,gmwide:2.3,gmmid:0.15,gmmidh:5,gmmidv:1.2,gmmidsz:3,mdark:0.25,msat:1.25,creep:0.5,airdeep:0.25,airlight:0.3,carmist:1,roofmist:0.35,river:1,steam:0.5,lamps:1.6,leafy:0.55,litwin:0.9,rooms:0.52,flood:1,dapple:1.3,cshade:1,corner:0.8,feet:0.95,along:1,wear:0.05,mirror:2.5,rroad:1.5,sroad:2.8,froad:3.2,topsky:1.5,clights:0.4,clworld:1,clstone:1,clrays:3,cdapple:0.85,carao:0.7,carlow:2,carshade:0.35,gloss:0.7,streak:2,film:0.3,line:0,rough:0.7,patch:0.4,stone:1,rwear:1,rpaint:1,rwater:0.85,gpatch:1,rain:1,wetk:1.3,wets:1,wleaf:1,tcon:0.6,tsat:0.7,tfit:0.12,autumn:0.7,bare:1.4,wfloor:1,mfloor:1,leaves:1,dust:1,speck:0.35';
// (so it is whole under that sky. Under AFTER RAIN the sun, the clouds and the light stay that sky's own; under any other theme the page is the theme's everywhere)
const RAIN_KEEPS = new Set(['sunh', 'dusk', 'amber', 'cloud', 'bow', 'shaft', 'srays', 'crays', 'lowc', 'lowh', 'lowt', 'lowsat', 'ccum', 'calto', 'ccir', 'g_roll', 'g_wave', 'g_jelly', 'g_mares', 'g_storm', 'g_mother', 'g_nacre', 'fdark', 'fsat', 'roofmist', 'airdeep', 'lamps', 'glow', 'sat']);
const SKIES = { 'STAR SILK': null, 'AFTER RAIN': RAIN_KEEPS };
const PHONE_KEEPS = new Set(['rroad', 'topsky', 'cdapple']);      // (a phone's car mirror as it was, as with his line for the whole city, 28 Dec 2026)
const FULL = 300, NONE = 600;

// the circuit's middle line, a point every 20 m
const RING = Float64Array.from(BIK.pts.filter((_, i) => i % 10 === 0).flat()), N = RING.length;
let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
for (let i = 0; i < N; i += 2) { x0 = Math.min(x0, RING[i]); x1 = Math.max(x1, RING[i]); z0 = Math.min(z0, RING[i + 1]); z1 = Math.max(z1, RING[i + 1]); }
// how much of the look is worn at a place, 0 to 1
export function bikLookAt(x, z) {
  if (x < x0 - NONE || x > x1 + NONE || z < z0 - NONE || z > z1 + NONE) return 0;
  let best = Infinity, within = false;
  for (let i = 0, j = N - 2; i < N; j = i, i += 2) {
    const ax = RING[j], az = RING[j + 1], ex = RING[i] - ax, ez = RING[i + 1] - az;
    if ((RING[i + 1] > z) !== (az > z) && x < ax + (z - az) * ex / ez) within = !within;
    const t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))), dx = x - ax - ex * t, dz = z - az - ez * t, d = dx * dx + dz * dz;
    if (d < best) best = d;
  }
  if (within) return 1;
  const k = Math.min(1, Math.max(0, (NONE - Math.sqrt(best)) / (NONE - FULL)));
  return k * k * (3 - 2 * k);
}
export const createBikLook = (o) => createPlaceLook({ ...o, line: LINE, at: bikLookAt, skies: SKIES, leave: o.phone ? PHONE_KEEPS : null });
