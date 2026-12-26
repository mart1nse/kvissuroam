// The spectators' yellow tape of the Pirita-Kose lap, breakable as the Majoraadi stage's (src/race/tape.js; Martin,
// 29 Nov 2026: "make the tape breakable as well as in raadi"). A car through a span cuts it and the ends fly and
// hang from their stakes; a stake that is hit goes over. Each stretch of tape is its own small tape (built with
// its stretch of the lap as the car comes), drawn only when in view, and tied up again once the car is 300 m away.
//   lapTape(world, group, wood) -> { build(lines), update(car) }   lines: lists of [x, z] stake points
import { createTape } from '../../race/tape.js';

const OPTS = { step: 6.25, stick: 1.1, tie: 0.895, wide: 0.07, stickSize: [0.05, 0.05], stickColour: 0x5a4a3a, colour: 0xf2d23c, cull: true };
const AWAY = 300;

export function lapTape(world, group, wood) {
  const tape = createTape({ world, group, wood, ...OPTS });
  let last = 0;
  return {
    tape,
    // (stake: Blender's shape of it, lapshapes.js, or none: the plain stick)
    build(lines, stake) { if (lines.length) tape.build(lines, () => true, stake); },
    update(car) {
      if (!tape.built) return;
      const now = performance.now(), dt = Math.min(0.05, (now - (last || now)) / 1000);
      last = now;
      const [cx, cz, cr] = tape.centre;
      if (tape.dirty && Math.hypot(car.x - cx, car.z - cz) > cr + AWAY) tape.reset();
      tape.update(car, dt);
    },
  };
}
