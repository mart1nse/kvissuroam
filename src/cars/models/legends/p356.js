// Porsche 356 B cabriolet of 1962, roof down, parked before Kvissentali tee 10 (Martin, 25 Dec 2026: "perhaps a new take on the 356 porsche model
// ... to make it more realistic. cabrio"). The other legends are drawn out of figures by classic.js; this one's body is all one curve, so it is a
// surface fitted to photographs of the real car and cut and dressed in Blender: tools/cars/p356 writes both files read here (./baked.js), the shapes (half of
// the car, the rest is its mirror image, and one wheel) and the one picture with the cockpit's leather and cloth, their soft shade laid in, the
// plate, the lamps' glass and the dials. Two sources, one print: MADE is theirs, so a new bake is fetched and its far form made again (light-lint).
// No name, crest or lettering on it, and a plate that begins with a nought, as no real one does.
import * as THREE from 'three';
import { canvasTex, assembleCar, tintPaint } from '../kit.js';
import { bakedCar } from './baked.js';

const MADE = '324e92de';
const NAVY = 0x1b2349;

// both files in, then the builder itself, which answers at once as every car's does (legendReady in ../index.js)
export async function readyP356() {
  const { parts, picture } = await bakedCar('p356', MADE);
  let atlas = null;
  return function buildP356({ paint = NAVY } = {}) {
    atlas ||= canvasTex(512, 512, (g) => { g.drawImage(picture, 0, 0); picture.close(); });
    const { wheel, ...body } = parts;
    const car = assembleCar({
      id: 'p356', parts: body, tex: { atlas }, wheel: { soup: wheel },
      dims: { length: 4.0, width: 1.67, height: 1.17, wheelbase: 2.1, track: 1.3, trackFront: 1.326, wheelRadius: 0.318 },
    });
    tintPaint(car, 'p356', paint, { roughness: 0.3 });
    // (clear glass, not the kit's near-black: one looks through the screen into the cockpit. The kind the F40's glass over its lamps is, ../../carkinds.js)
    const glass = car.group.getObjectByName('p356_glass'), leather = car.group.getObjectByName('p356_atlas');
    glass.material = new THREE.MeshStandardMaterial({ color: 0xdfe8ea, transparent: true, opacity: 0.2, roughness: 0.04, metalness: 0 });
    glass.castShadow = false;
    leather.material.roughness = 0.62; leather.material.metalness = 0; leather.receiveShadow = true;
    return car;
  };
}
