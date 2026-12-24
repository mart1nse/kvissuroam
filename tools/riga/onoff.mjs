// How smoothly each road runs onto a bridge and off it again (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back"):
//   node tools/overpass-test.mjs city=riga --onoff [x z radius]     (a minute or two; no browser)
// Every place where a road's way changes between the ground and a deck, or from one deck to the next, is walked every 0.25 m from 14 m before it to
// 14 m after it, along the road's middle and both wheel tracks (0.8 m to each side). Three figures a place:
//   step   how much the way jumps within a quarter of a metre more than its own slope there (cm); a wheel feels 3
//   kink   how much the slope changes from the 2 m before a point to the 2 m after it (per cent of grade); a ramp's foot eased over some metres stays under 5
//   twist  how much the road's tilt from side to side jumps within a metre (per cent)
// and `gap`: a wheel track that has no deck under it where the middle has one (the deck turns off or is narrower than the street there).
export const LIMITS = { step: 4, kink: 7, twist: 5 };
const UP = 0.4, D = 0.25, R = 14, T = 0.8;

export async function smooth({ world, roads, near, resample, DRIVABLE, best }) {
  const found = [];
  let places = 0;
  for (const r of roads) {
    if (!DRIVABLE(r) || r.pts.length < 2 || r.w < 2.4) continue;
    const line = resample(r.pts, D);
    const m = best(line, 0, 0, r.e || 0);
    if (!m) continue;
    const Y = m.Y, on = line.map(([x, z], i) => { if (Y[i] !== Y[i]) return null; const d = world.deckUnder(x, z, Y[i] + 0.1); return d && Y[i] > world.heightAt(x, z) + 0.02 ? d : 0; });
    for (let i = 1; i < line.length; i++) {
      if (on[i] === on[i - 1] || on[i] === null || on[i - 1] === null) continue;
      const [x, z] = line[i];
      if (!near(x, z)) continue;
      places++;
      const a = Math.max(0, i - R / D), b = Math.min(line.length - 1, i + R / D), n = b - a + 1;
      const H = [0, 1, -1].map((s) => {
        const h = new Float64Array(n);
        // (a track begins at the middle's own height, so that it is not taken for the street under the bridge)
        for (let k = 0; k < n; k++) {
          const [px, pz, tx, tz] = line[a + k], y = Y[a + k];
          h[k] = y === y ? world.groundAt(px - tz * T * s, pz + tx * T * s, y + UP) : NaN;
        }
        return h;
      });
      const got = { step: 0, kink: 0, twist: 0, gap: 0, x, z, road: `${r.type} ${r.name}`.trim(), lv: r.e || 0, up: on[i] && on[i - 1] ? 'deck to deck' : on[i] ? 'onto' : 'off' }, at = {};
      const put = (k, v, q) => { if (v > got[k]) { got[k] = v; at[k] = line[a + q]; } };
      for (const h of H) {
        for (let k = 2; k < n - 1; k++) {
          const s = (h[k + 1] - h[k]) - ((h[k] - h[k - 2]) / 2);                 // (more than the slope it had)
          if (s === s) put('step', Math.abs(h[k + 1] - h[k]) < 0.03 ? 0 : Math.abs(s) * 100, k);
        }
        const g = 2 / D;
        for (let k = g; k < n - g; k++) { const s = (h[k + g] - 2 * h[k] + h[k - g]) / 2 * 100; if (s === s) put('kink', Math.abs(s), k); }
      }
      const e = 1 / D;
      for (let k = e; k < n; k++) {
        const s = Math.abs((H[1][k] - H[2][k]) - (H[1][k - e] - H[2][k - e])) / (2 * T) * 100;
        if (s === s) put('twist', s, k);
        const low = Math.min(H[1][k], H[2][k]) - H[0][k];
        if (low < -0.25) put('gap', -low * 100, k);
      }
      if (got.step < LIMITS.step && got.kink < LIMITS.kink && got.twist < LIMITS.twist && got.gap < 25) continue;
      got.bad = got.step / LIMITS.step + got.kink / LIMITS.kink + got.twist / LIMITS.twist + got.gap / 25;
      const w = at.gap || (got.step > LIMITS.step ? at.step : got.kink > LIMITS.kink ? at.kink : at.twist);
      got.x = w[0]; got.z = w[1];
      if (process.env.TRACE) for (let k = 0; k < n; k += 2) console.log(`   ${((k - n / 2) * D).toFixed(1)} m (${line[a + k][0].toFixed(1)}, ${line[a + k][1].toFixed(1)}) ${H.map((h) => h[k].toFixed(2)).join(' ')} ${on[a + k] ? 'deck' : ''}`);
      const same = found.find((f) => Math.hypot(f.x - got.x, f.z - got.z) < 8);
      if (!same) found.push(got); else if (same.bad < got.bad) Object.assign(same, got);
    }
  }
  found.sort((p, q) => q.bad - p.bad);
  for (const f of found) console.log(`${f.up.padEnd(12)} (${f.x.toFixed(0)}, ${f.z.toFixed(0)})  step ${f.step.toFixed(0).padStart(3)} cm  kink ${f.kink.toFixed(0).padStart(3)} %  twist ${f.twist.toFixed(0).padStart(3)} %${f.gap ? `  gap ${f.gap.toFixed(0)} cm` : ''}  ${f.road} level ${f.lv}`);
  console.log(`${places} places where a road comes onto a bridge or leaves it, ${found.length} not smooth (step over ${LIMITS.step} cm, kink over ${LIMITS.kink} %, twist over ${LIMITS.twist} %, a wheel over a gap)`);
}
