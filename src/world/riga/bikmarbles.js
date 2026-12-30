// The rubber beside the worn line of Biķernieki's circuit and its rallycross track (Martin, 30 Dec 2026: "lets add marbles to autocross and bikernieki track too"): the laps' own bits
// (src/world/ee/lapbits.js, how much in its `MUCH`), laid 16 m at a time as the car comes, painted on the road ahead (farbits.js), thrown by the wheels (src/race/litter.js). Near black, as
// the cars' lamps make stones of paler ones. Only for the eye: no grip and no lap knows of it. `?lapbits=0` without.
import { jobs } from '../../jobs.js';
import { LITTER, createLitter } from '../../race/litter.js';
import { LAP_BITS, LAP_KINDS, LAP_ROOM, createLapBits } from '../ee/lapbits.js';
import { CIRCUIT, RXT } from './biktrack.js';
import { onPale } from './bikrx.js';

const { stone, pebble, ...RUBBER } = LAP_KINDS;          // (none of its stones there)
// one track's rubber keeps off the other's road where they cross; on the rallycross's pale bed a quarter of it: tyres rub off there too, but its dust takes most
const may = (label, x, z) => (label === 'bikernieki line' ? (RXT.find(x, z).out < 0 ? 0.35 : 1) : CIRCUIT.find(x, z).out < 0.2 ? 0 : onPale(x, z) ? 0.25 : 1);

export function createBikMarbles(group, world, { phone = false, sun }) {
  if (!LAP_BITS || !LITTER || !sun) return null;
  const litter = createLitter({ world, phone, sun, kinds: RUBBER, room: LAP_ROOM(phone), most: phone ? 24 : 50 }), bits = createLapBits(litter, world, phone, group, may);
  let asked = false, ready = false;
  return {
    update(car) {
      if (!asked) { asked = true; jobs.add(function* () { yield* litter.build(group, litter.list()); ready = true; }, 'bikernieki rubber, shapes'); }
      if (ready) bits.update(car);
    },
    // once a frame: round whom, our own car or null, the time, the other cars
    drive(at, own, dt, others) { if (ready && at) litter.update(at, own, dt, others); },
    info: () => ({ ready, ...bits.info(), litter: litter.info() }),
  };
}
