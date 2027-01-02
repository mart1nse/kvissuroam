// How sharply a car's paint mirrors, every car's (Martin, 2 Jan 2027, of a silver Carrera GT under Riga's star sky: "there seems to be something more flat/hazy still ... see the mirroring of the sky
// milky way how it is blurry a bit", then of a trial with these figures "this looks very nice! ... if it costs nothing feel free to implement right away on all cars"). The paint was a rough metal
// under a lacquer, so most of what it showed came from a small blurred copy of the surroundings. It is smooth now and reads the sharp copies that the card has anyway: the same reads in the same
// program, no picture more. How strong the lacquer is stays each car's own: a whole one on the scans made mirrors of their black bumpers and windows, which are in the same picture.
// For the cars one drives, other players' too. Matt parts, plates, badges, lamps and pipes keep their own. `?paintshine=0` as before.
const ON = typeof location === 'undefined' || !/[?&]paintshine=0/.test(location.search);
export function shinePaint(m) {
  if (!ON || !m.clearcoat) return m;
  m.roughness = Math.min(m.roughness, 0.12); m.clearcoatRoughness = Math.min(m.clearcoatRoughness, 0.03);
  return m;
}
