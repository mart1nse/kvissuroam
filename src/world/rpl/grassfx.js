// The share of the tall grass's tufts a graphics level keeps (src/world/rpl/tallgrass.js; `applyFx` in src/main.js sets
// it): 1 with all the effects, 0.8 and 0.55 on a computer's lower rungs (a phone's 0.9 and 0.7), the tufts left a little wider. The night of
// 19 Dec 2026: on the lowest level at Rapla the blades were a tenth of the card's frame, as thick as on the top one.
// A module of its own so the page's start does not load the grass for it.
export const GRASS_FX = { value: 1 };
// What a sky's light leaves of the green of the blades that keep their own (`own` in tallgrass.js), a share a channel: all of it by day. `skyTonePut` in
// src/main.js sets it: the northern lights' own light is green and blue, and beside a grey lawn such blades stood emerald.
export const BLADE_TONE = [1, 1, 1];
// The share of the other small pieces round the tracks a graphics level keeps (22 Dec 2026, Martin: "smooth playing on a
// variaety of devices"): the wood floor's ferns, bilberry and scrub (woodfloor.js, every city's laps) and how many of
// the wrapped bundles and blocks are drawn fine (wraps.js). LOW drew them all as HIGH does: with them 473 thousand triangles
// a frame at KART's start line, HIGH 592.
export const PIECE_FX = { value: 1 };
// Fewer, bigger pieces on a computer's bottom rungs (24 Dec 2026, as Tartu's new look went live: 174 pieces a frame at
// Majoraadi's start on the lowest level, 152 with the look before it, and there it is the pieces that a slow processor pays
// for: no sun's shadow and no mirror to draw a stretch of a street again). A square's houses and lamps (housecells.js) and a
// bridge or a street's fences (forge.js) are drawn whole, not by the parts in view, and the Blender street furniture
// (streetforms.js) stands nearer the car. `applyFx` in src/main.js sets it; what does not ask every frame is told (`heard`).
export const WHOLE_FX = { value: false, heard: new Set(), set(v) { if (v === this.value) return; this.value = v; for (const f of this.heard) f(); } };
