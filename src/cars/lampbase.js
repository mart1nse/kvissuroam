// One base for the driven cars' lamps in all seven cities (Martin, 30 Dec 2026: "lets think of abaseline value that is universal for all ... then have perhaps just a few parameters change here
// and there?"). How strong the lamps are, their road, their beams, stones and red are `S` in carlights.js, the same everywhere; how their light goes on to the world is BASE here, the same everywhere.
// A city says only what it is, in CAR_LAMPS of its src/cities/<city>.js:
// - dark: how dark its evening is, 0 to 1 (left out: by the sky's own style, as under the northern lights)
// - lift: how much stronger than under the northern lights the light has to be to show on what stands there (Riga's evening is a bright one: 2.4); 0: lit lamps alone, no light on the road
// - front: how strong the head lamps are in all of it, road, world, air and glow (1; Rapla's a half: "reduce the intensity of the lights anyway by 50% in rapla"); the red behind stays
// - wet: the frame's alpha says how wet a place is (src/wetalpha.js), and the wet stones throw the light on; dry roads throw on `damp` of it
//
// gain: the light on the world and the road under the northern lights; more: what goes on from the road and the walls, beside the beams themselves; behind: how much of what an eye behind the car is not
// given of the beams it has after all; red: how much of the red behind a car; tint: the beams' white; damp: how much a dry road throws on; glass: a pane is darker than the first, no pane from the
// second on (an evening that wants more light has lighter panes too); burn: how much the lamps are seen to burn by whoever stands before the car
const BASE = { gain: 5, more: 3.3, behind: 0.4, red: 0.19, tint: [1.07, 1, 0.92], damp: 0.35, glass: [0.035, 0.105], burn: 0.6 };
export function lampsHere({ dark = null, lift = 1, front = 1, wet = false } = {}) {
  return { ...BASE, night: dark === null ? null : () => dark, front, wet, gain: BASE.gain * lift, damp: wet ? 0 : BASE.damp, glass: BASE.glass.map((v) => v * lift), burn: lift ? BASE.burn * lift ** 0.85 : 0 };
}
