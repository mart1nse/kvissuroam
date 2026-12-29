// What lies loose on the speedway's shale and flies as a car goes over it (Martin, 29 Dec 2026: "add speedway worn ideal line and gravel and sand thron out of the
// csar tracks"): stones, pebbles, crumbs and clods of shale, thickest in the ridges beside the worn line, out in the bends and along the fence. Where each lies is told by the
// very field the picture of the wear was lit from (tools/riga/speedway/blender/worn.py), four bytes a bit; how a tyre throws it is src/race/litter.js, as on every track.
// Only for the eye: no wheel, grip or lap knows of it.
import { jobs } from '../../jobs.js';
import { LITTER, BITS, createLitter } from '../../race/litter.js';

const NAMES = ['stone', 'pebble', 'clod', 'soil'], SIZE = [[0.7, 1.9], [0.7, 1.9], [1.5, 2.8], [0.8, 2.4]];
// (all of it the shale's own colour, a little paler than the packed ground it lies on; its clods are lumps of that: the tracks' own are torn-up turf)
// (`pale` takes the models' own grey off it, or a lump is half as light as what it broke from and stands there as a black spot against the sun)
const PALE = { see: 26, pale: 2.1, glow: 0.4, shade: 0.55, tint: [0xe6cfb4, 0xc2a688] };
const KINDS = { stone: { ...BITS.stone, ...PALE }, pebble: { ...BITS.pebble, ...PALE }, clod: { ...BITS.clod, of: 'stone', rough: 'lump', ...PALE, see: 36 }, soil: { ...BITS.soil, ...PALE } };

// at(s, q): the place s (0 to 1 of the lap) along and q metres out from the white strip, [x, z]; may(x, z): whether a bit may come down there
export function createSpeedLoose({ world, phone = false, sun, at, may }) {
  const litter = LITTER && sun ? createLitter({ world, phone, sun, kinds: KINDS, mayLand: may }) : null;
  let list = null;
  function lay(b, from, to, bits) {
    for (let i = from; i < to; i++) {
      const o = i * 4, k = b[o + 3] >> 6, f = (b[o + 3] & 63) / 63, [x, z] = at((b[o] | (b[o + 1] << 8)) / 65536, b[o + 2] / 16), S = SIZE[k], y = world.heightAt(x, z);
      bits.put(NAMES[k], x, y + 0.004, z, (i * 2.399) % 6.283, S[0] + (S[1] - S[0]) * f, ((i * 7) % 16) / 16, world.heightAt(x + 0.5, z) * 2 - y * 2, world.heightAt(x, z + 0.5) * 2 - y * 2);
    }
  }
  return {
    *build(group) {
      if (!litter) return;
      let got;
      fetch(`${import.meta.env.BASE_URL}data/riga/bake/speedway-loose.bin`).then((r) => (r.ok ? r.arrayBuffer() : null)).then((a) => { got = a; }, () => { got = null; });
      while (got === undefined) yield 'wait';
      if (!got) return;
      const b = new Uint8Array(got), n = b.length >> 2;
      list = litter.list();
      for (let i = 0; i < n; i += 200) { lay(b, i, Math.min(n, i + 200), list); if (jobs.late()) yield; }
      yield* litter.build(group, list, null);
      list = null;
    },
    update: (round, own, dt, others) => litter?.update(round, own, dt, others),
    info: () => litter?.info() || null,
  };
}
