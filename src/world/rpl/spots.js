// Rapla's map spots (?rapla=1, Martin 12 Dec 2026): the same stars and cards as the other cities' (src/world/prn/spots.js,
// src/bigmap.js); the jump goes through main.js `dropAt`, so what the spot brings into view is sent to the graphics card
// while GETTING READY is up.
//  - Rapla kardirada: where the KART button puts the car, on the grid (`go: 'toome'`, the same way as the button; H and
//    START go to main.js RAPLA_RESET since 17 Dec 2026);
//  - the town (kaardista "create rapla city", 12 Dec): the Maarja-Magdaleena church from Tallinna mnt just over the
//    stone bridge, the railway station's turning circle, Okta Centrum from Mahlamäe, the steam engine by the shops at
//    the town's north end (src/world/rpl/centre.js, jaama.js, sights.js, north.js).
// A spot must pass respawn.js dryLevel 2 m round it, or dropAt puts the car on the nearest street instead. Each has a
// small picture, public/spots/<id>.webp (384x216): tools/spot-shots.mjs city=rapla.

const img = (id) => `${import.meta.env.BASE_URL}spots/${id}.webp`;
const yawTo = (s) => Math.atan2(s.to[0] - s.x, -(s.to[1] - s.z));

// kart: the kart track's start pose ({ x, z, yaw })
export function raplaSpots({ kart }) {
  const ahead = (p, d) => [p.x + Math.sin(p.yaw) * d, p.z - Math.cos(p.yaw) * d];
  const list = [
    { id: 'raplakirik', name: 'Rapla Church', sub: 'Rapla · Maarja-Magdaleena kirik', x: -2756, z: 1832, to: [-2765, 1803] },
    { id: 'raplajaam', name: 'Rapla Station', sub: 'Rapla · raudteejaam', x: -562, z: 3344, to: [-550, 3325] },
    { id: 'raplaokta', name: 'Okta Centrum', sub: 'Rapla · the octagon of 1977', x: -2538, z: 2739, to: [-2538, 2794] },
    { id: 'raplaloko', name: 'Steam Engine', sub: 'Rapla · lokomobiil, Tallinna mnt', x: -2669, z: 1512, to: [-2666, 1495] },
    kart && { id: 'raplakart', name: 'Rapla Kardirada', sub: 'EST1 Karting · on the grid', x: kart.x, z: kart.z, to: ahead(kart, 40), go: 'toome' },
  ].filter(Boolean);
  return list.map((s) => ({ ...s, yaw: yawTo(s), img: img(s.id) }));
}
