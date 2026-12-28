// A calmer first half minute on the road (28 Dec 2026; Martin, of ten ideas for smoothness: "do all"; `?calmin=0`). Four hitches in ten that players
// have come in the 30 s after DRIVE, most of them the graphics card's with nothing new in the frame before: it still has the start's pictures and
// programs to put in order. So what draws the place a second time comes up to its full rate one after the other then, not all of it from the first
// metre: the water's true mirror has two pictures a second for 20 s and the car's look round half its rounds for 30. Both fade from picture to picture,
// so nobody sees it. After a jump across the map, which brings as much that is new, half as long. A device whose card is late anyway keeps them so (HOLD in main.js).
export const WATER_MS = 20000, MIRROR_MS = 30000;

export function createCalmIn({ on = true } = {}) {
  const api = {
    water: false, mirror: false,
    // driving: on the road, no bar or GETTING READY over it; opened, placed: when the road opened and when the car was last put somewhere (ms). True when the mirror's rate changes
    step(driving, now, opened, placed) {
      const left = driving && on ? Math.max(MIRROR_MS - (now - opened), MIRROR_MS / 2 - (now - placed)) : 0, was = api.mirror;
      api.mirror = left > 0; api.water = left > MIRROR_MS - WATER_MS;
      return api.mirror !== was;
    },
  };
  return api;
}
