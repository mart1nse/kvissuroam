// How much of the mirror a car kind's whole back end takes (boot lid, rear deck, rear window, tail lamps, bumper), on
// top of carFacing's shares for every car (src/reflect.js). Martin, 15 Dec 2026: "lets add a 0.5x rear boot and lid
// and trunk (so the whole back end) mirror multiplier to some of the cars for which it makes the situation a bit worse:
// passat, mazda, crv, rav4, carrera gt, enyaq"; 16 Dec: "add the gt3 to the list" (the GT3 RS). `?carback=0` every car alike.
// A kind not listed takes 1. Read by the physical materials' shared hook as they are compiled (userData.carBack).

export const CAR_BACK = { passat: 0.5, mazda6: 0.5, crv: 0.5, rav4: 0.5, cgt: 0.5, enyaq: 0.5, gt3rs: 0.5, e61: 0.5 };   // (e61: an estate's upright back as the Passat's, dark paint)

// a built car of this kind: its physical materials say so; one shared by every car (the kit's paint and glass) is
// given a copy of this kind's own first, kept for its next build as the kit's tints are
const own = new Map();
export function markBack(group, id) {
  const k = CAR_BACK[id];
  if (k === undefined || !group) return;
  group.traverse((o) => {
    if (!o.isMesh) return;
    const one = (m) => {
      if (!m?.isMeshPhysicalMaterial) return m;
      if (m.userData.carBack === k) return m;
      if (m.userData.shared && m.userData.carBack === undefined && !m.userData.glb) {
        const key = id + ':' + m.uuid;
        if (!own.has(key)) { const c = m.clone(); c.userData.carBack = k; own.set(key, c); }
        return own.get(key);
      }
      m.userData.carBack = k;
      return m;
    };
    o.material = Array.isArray(o.material) ? o.material.map(one) : one(o.material);
  });
}
