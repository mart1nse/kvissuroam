// The city's own circuit (src/city.js): Toomemägi in Tartu, Pirita-Kose-Kloostrimetsa in Tallinn (tools/race/build-pirita.py,
// Martin 28 Nov 2026: "it will have all the same logic as the toomemäe circuit"). Both have the same shape (points every
// 2 m, half widths, checkpoints, spawn), so the lap, its gates, the race and the server's checks take either as they are.
// Inside the game and on the server Pirita-Kose keeps Toomemägi's ids ('toome', 'toomemagi'): Tallinn's laps live in
// Tallinn's own lobby, so the names never meet. Only what the players read is the circuit's own (CIRCUIT_NAME).
import TOOME from './track.json';
import PIRITA from './pirita.json';
import AUDRU from './audru.json';
import RAPLA_LAP from './rapla.json';
import AHVENISTO from './ahvenisto.json';
import THUNDER from './thunder.json';
import BIKERNIEKI from './bikernieki.json';
import { TALLINN, PARNU, RAPLA, HML, HEL, RIGA } from '../city.js';

export { TOOME, PIRITA, AUDRU, RAPLA_LAP, AHVENISTO, THUNDER, BIKERNIEKI };
// (Pärnu's is the Audru circuit, tools/race/build-audru.py, Martin 5 Dec 2026; under Toomemägi's ids in its own room too)
// (Rapla's is the EST1 Karting kart track at Ridaküla, traced off the air photo, Martin 12 Dec 2026; under the same ids in its room)
export const TRACK = TALLINN ? PIRITA : PARNU ? AUDRU : RAPLA ? RAPLA_LAP : HML ? AHVENISTO : HEL ? THUNDER : RIGA ? BIKERNIEKI : TOOME;      // (Hämeenlinna's is the Ahvenisto circuit, tools/fin/ahvenisto-lap.py, 20 Dec 2026; Helsinki's the Helsinki Thunder street circuit of 1997)
export const CIRCUIT_NAME = TALLINN ? 'PIRITA-KOSE' : PARNU ? 'AUDRU CIRCUIT' : RAPLA ? 'KART' : HML ? 'AHVENISTO' : HEL ? 'HELSINKI THUNDER' : RIGA ? 'BIKERNIEKI' : 'TOOMEMÄGI';
