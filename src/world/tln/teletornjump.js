// The jump off the TV tower (Martin, 1 Dec 2026: "in the viewing platform on the tower, create some kind of a cool jump options if i decide to jump off it"):
// how it works is src/world/towerjump.js, where it stands teletornlift.js.
import { createTowerJump } from '../towerjump.js';
import { SITE } from './teletornlift.js';

export const createTeletornJump = (scene, world, opts) => createTowerJump(SITE, scene, world, opts);
