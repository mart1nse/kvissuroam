// What steams in Hämeenlinna beside its covers, drains and chimneys, and where low mist lies: src/north/air.js draws it, src/cities/hameenlinna.js hands it over.
import { DATA } from '../city.js';
import { createNorthAir } from './air.js';
import { chimneyTops } from '../world/hml/houseparts.js';

const TILES = [['lida', 'lidc'], ['grate', 'grate', 'grater']];      // (the lid with a city's name is Helsinki's)

// (Ahvenisto: the food stalls by the paddock's south end and up on the drift day's top road, src/world/hml/life.js and driftday.js)
const OWN = [[118, null, 203, 'stall', 1, 2.7], [66.2, null, 316.4, 'stall', 1, 2.7], [75.8, null, 316.9, 'stall', 0.7, 2.5]];
// (Ahvenisto's pond has a low mist of its own, `pondMist` in src/main.js: only a little more there)
const HOLLOWS = [[-355, 277, 118, 0.1]];

export const createAmbience = (scene, page) => createNorthAir(scene, page, { base: DATA.replace(/\/$/, ''), own: OWN, tiles: TILES, chimneys: chimneyTops, hollows: HOLLOWS });
