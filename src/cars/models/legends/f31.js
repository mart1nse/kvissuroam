// BMW 320d Touring (F31) of 2012 in mineral grey: the lifter's on Jänese tänav (src/world/janese.js), and one of the cars that stand parked in Tartu,
// Pärnu, Tallinn and Helsinki in cyan, white, black or red. Never driven. Martin, 26 Dec 2026: "remake the local heroes. lifter and his equipment, his bmw 320d
// touring ... do it all in blender": the body is a surface fitted to photographs of the real car, cut and dressed in Blender (tools/cars/f31, which writes
// both files read by ./baked.js): the shapes, half the car with one wheel and its brake, and the one picture with the lamps, the kidneys' bars, the lower
// intakes, the plate, the badge and the roundel. MADE is their print: a new bake is fetched, and its far form wants making again (light-lint says so).
import { canvasTex, assembleCar, tintPaint } from '../kit.js';
import { bakedCar } from './baked.js';

const MADE = '57d8c189';
// the real car: 4624 x 1811 x 1459 mm, wheelbase 2810, track 1543 front and 1583 rear, 225/50 R17
const DIMS = { length: 4.624, width: 1.811, height: 1.459, wheelbase: 2.81, track: 1.56, wheelRadius: 0.328 };

// both files in, then the builder itself, which answers at once as every car's does (legendReady in ../index.js)
export async function readyF31() {
  const { parts, picture } = await bakedCar('f31', MADE);
  let art = null;
  return function buildF31() {
    art ||= canvasTex(1024, 512, (g) => { g.drawImage(picture, 0, 0); picture.close(); });
    const { wheel, caliper, ...body } = parts;
    // (the lamps glow by the same picture, so they are of the kinds of material that every car has: ../../carkinds.js)
    const car = assembleCar({ id: 'f31', dims: DIMS, parts: body, tex: { atlas: art, headMap: art, headGlow: art, tailMap: art, tailGlow: art }, wheel: { soup: wheel, fixed: caliper } });
    return tintPaint(car, 'f31', 0x4b4e53, { metalness: 0.7, roughness: 0.34 });
  };
}
