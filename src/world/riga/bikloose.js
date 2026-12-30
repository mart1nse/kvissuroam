// What of the things beside Biķernieki's tracks a car knocks over instead of stopping dead at (Martin, 30 Dec 2026: "a few fairly heavy posts that dont move
// in riga. i think bikernieki might have had them too. make more of the road furniture and posts break and or move"): lamps, poles, flags, cabinets, signs
// and barriers that stand by themselves, and how heavy each is, kg. The tall masts, what holds a roof, a net or a wall, the gates in the fences stay firm.
import PLAN from './bikplan.js';

const KG = {
  lamp: 170, lamppole: 170, yardlamp: 130, woodpole: 160, powerpole: 220, pole: 90, speakerpole: 80, twinflood: 90, flagpole: 70, flagpole6: 40, rxwire: 180, signal: 60,
  cabinets: 120, whitebox: 60, orangebox: 45, boothred: 140, trestle: 16, crowdbar: 22, whiteboard: 20, redletters: 18, chequer: 45, chequerred: 40, stump1: 90, stump2: 140, stonepile: 420,
  rxflag1: 12, rxflag2: 12, rxlight: 55, rxfinish: 45, rxjump: 25, rxjet: 50, rxflex: 3, cone: 3, stake: 5, neonstake: 5,
};
const same = (s, t) => s[3] <= 1.8 && s[4] <= 0.6 && Math.abs(s[0] - t[1]) < 0.4 && Math.abs(s[1] - t[2]) < 0.4;
// a thing's line of the plan -> { kg, feet: [[along, through, reach], ...], reach }
export const LOOSE = new Map();
const taken = new Set();
for (const t of PLAN.things) {
  const kg = KG[t[0]];
  if (!kg) continue;
  const s = PLAN.solids.find((q) => same(q, t));
  if (s) taken.add(s);
  const hx = s ? s[3] : 0.12, r = s ? Math.max(0.08, s[4]) : 0.12;
  LOOSE.set(t, { kg, reach: Math.min(0.6, Math.max(hx * 0.6, r)), feet: hx > r + 0.12 ? [[-hx + r, 0, r], [0, 0, r], [hx - r, 0, r]] : undefined });
}
export const FIRM = PLAN.solids.filter((s) => !taken.has(s));
