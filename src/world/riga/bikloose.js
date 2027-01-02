// What of the things beside Biķernieki's tracks a car knocks over instead of stopping dead at (Martin, 30 Dec 2026: "a few fairly heavy posts that dont move
// in riga. i think bikernieki might have had them too. make more of the road furniture and posts break and or move"): lamps, poles, flags, cabinets, signs
// and barriers that stand by themselves, and how heavy each is, kg. The tall masts, what holds a roof, a net or a wall, the gates in the fences stay firm.
import PLAN, { SETS } from './bikplan.js';

const KG = {
  lamp: 170, lamppole: 170, yardlamp: 130, woodpole: 160, powerpole: 220, pole: 90, speakerpole: 80, twinflood: 90, flagpole: 70, flagpole6: 40, rxwire: 180, signal: 60,
  cabinets: 120, whitebox: 60, orangebox: 45, boothred: 140, trestle: 16, crowdbar: 22, whiteboard: 20, redletters: 18, chequer: 45, chequerred: 40, stump1: 90, stump2: 140, stonepile: 420,
  rxflag1: 12, rxflag2: 12, rxlight: 55, rxfinish: 45, rxjump: 25, rxjet: 50, rxflex: 3, cone: 3, stake: 5, neonstake: 5,
  dmcone: 4, dmconeo: 4, dmext: 9, dmwedge1: 7, dmwedge2: 7, dmwedge3: 7, dmflag: 12, dmtree: 45, dmlounge: 40, dmball: 60, dmcan: 75,   // (the drift event's; what is blown up stands on its guys)
  rxtent: 85, rxtentw: 85, rxcage: 160, booth: 230, booth4: 150, campole: 60,
};
// what stands on several feet, or whose boxes in the plan lie round its place and not at it: where a car meets it, [along, away from the road, how near] m
// (the rallycross's tents on their four legs, their table between; the years' boards by the start, which stop nobody and lay in the way of nothing)
const legs = [-1.5, 0, 1.5].flatMap((u) => [0, 1.5, 3].map((v) => [u, v, u || v !== 1.5 ? 0.16 : 0.5]));
const FEET = { dmball: [[0, 0, 1.4]], dmcan: [[-0.7, 0.7, 0.7], [0, 0.7, 0.7], [0.7, 0.7, 0.7]], rxtent: legs, rxtentw: legs, rxcage: [[-0.45, 0.6, 0.5], [0.45, 0.6, 0.5]], booth: [[-0.4, 0, 0.7], [0.4, 0, 0.7]], cloth: [[-1.05, 0, 0.12], [-0.35, 0, 0.12], [0.35, 0, 0.12], [1.05, 0, 0.12]] };
const kgOf = (n) => KG[n] || (n.startsWith('cloth') ? 28 : 0), feetOf = (n) => FEET[n.startsWith('cloth') ? 'cloth' : n];
// (its own boxes: turned as it is, their middle within its feet)
const owns = (s, t, feet) => {
  if (Math.abs(s[2] - t[3]) > 0.002) return false;
  const dx = s[0] - t[1], dz = s[1] - t[2], c = Math.cos(t[3]), n = Math.sin(t[3]), u = dx * c - dz * n, v = dx * n + dz * c;
  return feet.some((f) => Math.hypot(f[0] - u, f[1] - v) < 0.75) && s[3] < 1.3 && s[4] < 0.9;
};
const same = (s, t) => s[3] <= 1.8 && s[4] <= 0.6 && Math.abs(s[0] - t[1]) < 0.4 && Math.abs(s[1] - t[2]) < 0.4;
// a thing's line of the plan -> { kg, feet: [[along, through, reach], ...], reach }
export const LOOSE = new Map();
const taken = new Set();
for (const t of PLAN.things) {
  const kg = kgOf(t[0]), feet = feetOf(t[0]), all = t[5] ? SETS[t[5]] : PLAN.solids;      // (a thing that comes and goes has its boxes with its set)
  if (!kg) continue;
  if (feet) {
    for (const s of all) if (owns(s, t, feet)) taken.add(s);
    LOOSE.set(t, { kg, reach: 0.5, feet });
    continue;
  }
  const s = all.find((q) => same(q, t));
  if (s) taken.add(s);
  const hx = s ? s[3] : 0.12, r = s ? Math.max(0.08, s[4]) : 0.12;
  LOOSE.set(t, { kg, reach: Math.min(0.6, Math.max(hx * 0.6, r)), feet: hx > r + 0.12 ? [[-hx + r, 0, r], [0, 0, r], [hx - r, 0, r]] : undefined });
}
export const FIRM = PLAN.solids.filter((s) => !taken.has(s));
export const FIRM_OF = Object.fromEntries(Object.entries(SETS).map(([k, l]) => [k, l.filter((s) => !taken.has(s))]));
