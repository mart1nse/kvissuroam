// Vehicle dynamics: a planar single-track ("bicycle") model with load transfer,
// a sprung body that can leave the ground, friction circles, a simple automatic gearbox and SDF collisions. Pure logic,
// no rendering, so it also runs in Node for the performance calibration test.
//
// Frames: world x = east, z = south, y = up. Heading `yaw` is clockwise from
// north. Body frame: vx forward, vy to the right, yawRate clockwise positive.

import { stoneWheels, stoneForces, stoneEdges, stoneKick } from './stones.js';
import { tyreContacts, tyreThrow } from './tyrestacks.js';
import { tyreWallContacts } from './tyrewall.js';
import { hopBushHits } from './bushhop.js';
import { rocketState, rocketStep } from './thrust.js';
import { swims, swim, swimFloor, swimSunk } from './swim.js';
import { bonnetStep } from './bonnet.js';
import { crashHit, crashStep } from './crash.js';
import { PAD, ARM, RUB, giveOf, deep, find, cushion, tailSlides } from './softwall.js';
import { snagStep } from './snag.js';
import { HANG, CLEAR, TIPPED, edgeStart, edgeStep, edgeFly } from './tip.js';

const G = 9.81;
const LAT_KEEP = 0.4;            // sideways grip a spinning tyre always keeps (share of peak)
const SHAFT_DECAY = 0.8;         // turbine spin-down after a lift (1/s)
const CATCH = 0.55;               // how much of the opposite lock eases off as a caught slide swings back
const CATCH_T = 0.3;             // ...looking this far ahead (s)
const CATCH_FLICK_KMH = 45;      // ...but not below about this speed on spinning rear wheels under throttle (a figure eight)
const TC_BEND_KMH = 90, TC_BEND_SPAN = 30;   // a light setting (spec.tcBend) grows from this speed on to spec.tcHigh, this many km/h higher...
const TC_BEND_NOFANS_KMH = 60, TC_NOFANS_SPAN = 60;   // ...and with the fans off from this one to all of it (the Rocket's rears hold far less then: it stepped out and round at 110 to 170)
const FAST_KEEP_KMH = 150;   // ...and from this speed its stability control keeps the fronts to what the rears balance (see latCapF)
const TC_FLOOR_KMH = 40;          // traction control lets the floored tyres spin below this speed (fully back 10 km/h higher)
const LAUNCH_FAN_KMH = 40, LAUNCH_FAN_STEER = [0.01, 0.04], LAUNCH_FAN_SLIP = [0.03, 0.08];   // spec.fanLaunch: up to this speed; all of it with the wheel inside the first, none past the second (steer share; body slip, rad)
// Drag strip launches (src/race/drag.js, car.dropRpm; Martin 2026-12-03: a rear-driven car launched the same off any revs):
// a spinning tread's grip falls by up to DRAG_SMOKE as its slide over the road grows across DRAG_SMOKE_V (m/s)
const DRAG_SMOKE = 0.25, DRAG_SMOKE_V = [5, 20];
// ...and the clutch dropped under DRAG_LUG of the way from idle to the shift point bogs, down to DRAG_LUG_LOW of the pull off idle
const DRAG_LUG = 0.35, DRAG_LUG_LOW = 0.4;   // (on the engine's revs at the moment, so a car already in first and floored off idle lugs until they climb)
// ...and in first off the throttle the idle pulls it along at up to this much throttle
const DRAG_CREEP = 0.25;
// ...and once the clutch is in, the spin let back over this long (s) from this much tread over the road to this much (m/s)
const DRAG_EASE_T = 1.8, DRAG_EASE_SLIP = [1, 6];
// ...and the pedal going down in first under this speed (m/s; the idle's creep is about 2-3) is a launch too
const DRAG_ROLL_V = 4;
// The drag strip's shift window (Martin 2026-12-03: "emphasize this a bit more so the skill would come out", option A of the
// shift-point sims): each car's quickest shift point (engine.dragShift, else the redline: off the limiter is quickest in the
// rear-drive cars, the Focus WRC's restricted engine is quickest near 6000) and the DRAG_WIN rpm under it. An upshift from
// under the window takes DRAG_EARLY s longer for each DRAG_EARLY_STEP rpm it was early (at most DRAG_EARLY_MAX): a shift
// 500 rpm early costs about 0.1-0.15 s over the quarter mile, 1000 rpm about 0.25-0.45 s (was 0.1-0.6 s on its own).
// Drag strip only (car.stick). The shift light shows the window (src/race/drag.js).
const DRAG_WIN = 300, DRAG_EARLY = 0.08, DRAG_EARLY_STEP = 250, DRAG_EARLY_MAX = 0.5;
export const dragWindow = (spec) => { const top = spec.engine.dragShift ?? spec.engine.redline; return [top - DRAG_WIN, top]; };
const RECOVER = 0.8;             // how much of the automatic opposite lock goes once a slide starts coming back
const CASTER = 0.45;             // how far a released wheel follows the slide
const HB_REV_UP = 9000;         // rpm/s: how fast a free engine (clutch in on the race grid's launch control) revs up at full throttle
const WHEEL_I = 2.5;            // kg m2: a pair of wheels with their brakes and shafts, as felt at the axle
const HB_DUMP = 0.6;            // share of the engine-over-wheels speed that turns into wheelspin when that clutch drops
const HB_DUMP_MAX = 6;          // m/s: ...and the most of it
const HOLD_FOLLOW = 0.15;        // ...and how far it still does while the driver keeps steering into the turn
// Turn-in give-way (Martin 2026-11-22, the default since he tried it as ?turnin=high; ?turnin=normal for the old fixed
// HOLD_FOLLOW): held into the turn as the tail steps out, the wheels start where a
// released wheel would be (CASTER) and give way to the driver over TURNIN_HOLD_T, ending at TURNIN_END, so a short
// hold still lets the car catch itself and a stubborn one gets nearly full lock into the turn; switched into the
// slide from opposite lock or from a released wheel they wind in over TURNIN_SWAP_T.
const TURNIN_HOLD_T = 1.0, TURNIN_SWAP_T = 0.5, TURNIN_END = 0.05;
let turnInHigh = true;
// ?inward=1 (Martin 2026-11-22, on trial): a key (or a stick pushed fully over) held into the turn (not against a slide) for longer than INWARD_WAIT
// turns the wheels past the speed's grip lock, up to full lock over INWARD_T, so a stubborn hold in understeer
// scrubs the nose round instead of stopping at the limit. A steering wheel is not affected.
const INWARD_WAIT = 0.6, INWARD_T = 1.2;
// ...up to no more than this lock at this speed (km/h, deg), never below the grip lock: drawn by Martin over the bZ4X
// plot (2026-11-23: the middle of his second and third drawings): full lock at 15 km/h, 29 deg at 60, 22.5 at 80,
// 12.5 at 100, 1.5 at 131
const INWARD_CAP = [[0, 34.4], [15, 34.4], [25, 34], [30, 33.7], [40, 32.8], [50, 31.5], [55, 30.6], [60, 29.2], [65, 27.9], [70, 26.1], [75, 24.4], [80, 22.5], [85, 20.6], [90, 18.2], [95, 15.4], [100, 12.5], [105, 9.4], [110, 6.6], [115, 4.8], [120, 3.5], [125, 2.6], [131, 1.5], [400, 0.5]];
const INWARD_BACK = 2;     // ...and the wheels come back from it this many times faster than from a crawl's full lock
const inwardCap = (kmh) => { for (let i = 1; i < INWARD_CAP.length; i++) { const v1 = INWARD_CAP[i][0], a1 = INWARD_CAP[i][1]; if (kmh <= v1) { const v0 = INWARD_CAP[i - 1][0], a0 = INWARD_CAP[i - 1][1]; return (a0 + (a1 - a0) * (kmh - v0) / (v1 - v0)) * Math.PI / 180; } } return 0; };
let inwardOn = true;     // (the default since 2026-11-23, Martin; ?inward=0 turns it off)
export function setInward(on) { inwardOn = !!on; }
// Manual starts (Martin 2026-11-22, the default since he tried them as ?launch=1; ?launch=0 brings back the
// torque converter): every car with an engine pulls away like a manual
// instead of through the torque converter: no converter holding the engine at a stall speed and no torque
// multiplication; once the clutch is in the engine turns with the wheels.
// Floored from a standstill the clutch is dropped at LAUNCH_SHARE of the way from idle to the redline (about
// 3250 rpm on the F40; ?launch=<rpm> sets the revs): the flywheel's revs kick the rears into wheelspin at once
// (as the launch control's clutch does on the grid, HB_DUMP), and the clutch slips at those revs for CLUTCH_SLIP_T while it
// bites, so the turbos keep spooling, then over CLUTCH_FADE_T the engine is pulled down to the wheels.
// ?launch=idle is the gentler first try: as if creeping in first at idle with the clutch already in.
const LAUNCH_SHARE = 1 / 3, CLUTCH_SLIP_T = 0.6, CLUTCH_FADE_T = 0.8;
// engine.clutchSlip (the F40) (Martin 2026-11-22: a donut whose revs had sagged bogged and wound up slowly, as the launch
// did): floored in first the driver keeps slipping the clutch, so the engine never falls below the drop revs
// (for a turbo engine at least where its boost is full)
// while the wheels turn slower than that. Like the converter's stall speed, but with no torque multiplication.
let launchManual = true, launchRpm = null;    // launchRpm: null = a third of the way up, 0 = from idle
export function setLaunch(on, rpm = null) { launchManual = !!on; launchRpm = rpm; }
export function setTurnIn(mode) { turnInHigh = mode === 'high'; }
const LON_SHARE = 0.7;           // how much cornering eats into traction (1 = full friction circle)
// Over-revved by a downshift, the engine's drag on the driven wheels over their grip (see engDrag in substep): this share
// over it and they slide as locked, keeping OVER_LOCK_LAT of their sideways grip (the handbrake's 0.45)
const OVER_LOCK_SPAN = 0.3, OVER_LOCK_LAT = 0.45;
const SPIN_YAW = 0.04;          // left/right traction imbalance while the wheels spin
const LSD_K = 1, LSD_SLIDE = 0.15;   // ...all of the push its locking share gives, gone at this body slip (rad)
const LSD_FROM = 0.3;          // a limited-slip differential works from this share of the tyres' grip used sideways (spec.lsd)
const DONUT = 0.4;              // how firmly a held donut is kept going (share of m*g*L as yaw moment)
const DONUT_LO = 0.6, DONUT_HI = 1.1;    // ...the slide angle band it keeps the car in (rad)
const DONUT_WAIT = 0.3;          // ...and only starts pushing a car round this long after it is floored (s)
const DONUT_SWAY = 0.5;          // ...how much the hold wanders in between
const DONUT_LEAD = 0.3;          // ...judged this far ahead (s)
const DONUT_SPIN = 2.4;          // ...and pushes only while the car turns slower than this (rad/s; a held donut turns 90-120 deg/s)
const DONUT_PUSH_KMH = 6, DONUT_PUSH_RAMP = 12;   // ...and starts the tail round only above this speed, fully this much faster (km/h)...
const DONUT_TURNING = 0.6;       // ...unless the car already turns faster than this (rad/s): a donut that has slowed is kept going
const DONUT_START = 0.5, DONUT_RISE = 1;   // ...until a donut is under way, its push is this much gentler and rises at most this much a second
const DONUT_BOG_KMH = 5, DONUT_BOG_PUSH = 0.5, DONUT_BOG_RISE = 0.8, DONUT_BOG_T = 1.4;   // ...one that bogs below this pace restarts this gently, for this long after (s)...
const DONUT_BOG_YAW = 0.8;        // ...or turning slower than this (rad/s)
const DONUT_LIFT_T = 2;          // ...and after a lift mid donut it comes back softly, for this long (s)...
const LIFT_OVER = 0.2;           // ...pushed no faster than this above the rate it turned at before (rad/s)...
const LIFT_KICK = 0.6;           // ...and its whip limit (KICK_A) this much lower
const DONUT_BOG_FROM = 18;       // ...when the donut was begun from a run at more than this (km/h)
const DONUT_SETTLE = 0.15;       // ...a donut being under way once the tail has been out in its band this long, the same way round (s)
const KICK_A = 2.2, KICK_BAND = 1.0, KICK_TAU = 0.04;   // ...and it eases off while the car already swings its way faster than KICK_A, gone at KICK_A + KICK_BAND (rad/s2)
const DONUT_EASE = 4;            // ...its moment changing at most this much a second (share of DONUT)
const EV_SLIDE_REAR = 0.7;
// A two-motor EV that sets its split from the line it expects the car to take (spec.split, the bZ4X: Martin 7 Dec 2026)
const SPLIT_G = [0.1, 0.5];      // ...a bend counts from this sideways g the wheel and the speed ask for, all of it from the second
const SPLIT_RATE = 0.12;         // ...the wheel turned in (or out) this fast is all of a turn-in (an exit) (rad/s of road wheel)
const SPLIT_EASE = 10;           // ...the motors' torque follows the wanted split this quickly (1/s: 0.1 s)
const SPLIT_HOLD = 1.2;          // ...the exit's share lasts this long out of the bend, as the car pulls away (s)
const SPLIT_SLIP = [0.4, 1.5];   // ...the rear tread running this much faster than the front's (m/s) begins, and is all of, wheel slip
const VC_V = 2;                 // a viscous coupling has made its whole shift once one axle runs this far ahead (m/s)
const PIVOT_KMH = [10, 20];      // a four-wheel-drive hairpin pivot (handbrake, full lock, floored) is all there with the rear axle slower than this, gone past the second (km/h)
const PIVOT_PUSH = 0.16, PIVOT_YAW = 2.2, PIVOT_EASE = 0.8;   // ...its push (share of m*g*L as yaw moment), easing off over the last this much (rad/s) before the rate it turns towards
const PIVOT_FROM = 0.3, PIVOT_REVS = 0.85, PIVOT_RISE = 1.2;   // ...starting at this share of it, then coming in at up to 1.5 x this much a second with the revs up to this share of the shift point, half that from idle
const PIVOT_HOLD = 15, PIVOT_HOLD_KMH = [10, 20], PIVOT_HOLD_ACC = 12;   // ...about the inside rear wheel: its tread held still at this rate (1/s), slowed at most this much (m/s2), once it moves slower than the first (km/h), until the pivot ends or it is dragged past the second
const PIVOT_FREE = 1.5, PIVOT_BUILD = [2, 0.7];   // ...and round that wheel the car turns freely up to the first (rad/s), let up to it over this long from when the wheel is planted, slowly at first, or down to it if it came in turning faster (s)
const PIVOT_DRAG = [4, 16], PIVOT_DRAG_SLIP = [2, 5, 10];   // ...held back past that by this much of the rest (1/s), up to the second as the turn begins; less with the fronts slipping under the first (m/s), the beginning's more from the second to the third
// The donut helper (the yaw push that holds a donut in its band, with its ease-in, softening and wander, and the
// twin-motor EVs' rear shift in a slide) is off for every car since Martin drove them without it (2026-11-22: the
// manual cars light their tyres up, so the driver modulates a donut himself, and it felt more natural). ?donut=1
// brings it back for comparison.
let donutHelp = false;
export function setDonutHelp(on) { donutHelp = !!on; }
// A donut that goes on turning (everyone's since 30 Dec 2026, ?donutspin=0 without; Martin: "if both the wheels are turning there should not be a
// sudden straightening"). LAT_KEEP leaves a spinning rear axle 0.4 of its sideways grip where its own slide would leave 0.05 to
// 0.25, so once the tail was past 90 degrees that grip stopped the rotation (an M3 139 to 38 deg/s in 1.2 s, every 4 s). How far
// that floor goes, 0 to 1: in once the tail is out and the car turns fast at a donut's pace, then for as long as the rears spin,
// it is slow and still turning. No rear-driven car's launch, bend or slide at speed comes into it; not the Rocket, which swings round from a standstill with it.
let donutSpin = true;
export function setDonutSpin(on) { donutSpin = !!on; }
// The same for the rear axle of the four-wheel-drive cars (everyone's since 31 Dec 2026, ?donutawd=0 without). The front keeps its floor: both axles were free
// for an hour, then Martin: "rollback 4wd front axle but keep the side grip reduction on the rear".
let donutAwd = true;
export function setDonutAwd(on) { donutAwd = !!on; }
const SPIN_OUT = [40, 70], SPIN_TURN = [60, 85], SPIN_SLOW = [25, 35], SPIN_FAST = [6, 10], SPIN_SLIP = [3, 8], SPIN_LEFT = [15, 40];   // deg of slide, deg/s, km/h, km/h, the rears' slip m/s, deg/s it lets go under
const easeIn = (x, r) => { const q = Math.min(1, Math.max(0, (x - r[0]) / (r[1] - r[0]))); return q * q * (3 - 2 * q); };
function donutLoose(car) {
  const v = Math.sqrt(car.vx * car.vx + car.vy * car.vy) * 3.6, turn = Math.abs(car.yawRate) * 57.3, slow = 1 - easeIn(v, SPIN_SLOW);
  const now = slow * easeIn(Math.abs(Math.atan2(car.vy, car.vx)) * 57.3, SPIN_OUT) * easeIn(turn, SPIN_TURN) * easeIn(v, SPIN_FAST);
  car.loose = Math.min(slow * easeIn(Math.abs(car.slipVR || 0), SPIN_SLIP), Math.max(car.loose || 0, now));
  return car.loose * easeIn(turn, SPIN_LEFT);
}
// Burnouts (brake and throttle together in a rear-driven car under 30 km/h, Martin 2026-11-21)
const BURN_REAR = 0.4;           // how much less the rear brakes are held than in a stop...
const BURN_FEEL = 0.25;          // ...once the driver has felt for it this long (s)
const BURN_BITE = 0.3, BURN_BITE_T = 0.8;   // the brake's first squeeze, and how long it takes to hold fully (s)
const BURN_MELT = 0.45;          // how much grip the hot, smoking rear tread loses
const BURN_PRESS = 0.6;          // ...brake pedal from which it heats fully
const BURN_HEAT_T = 0.6, BURN_COOL_T = 0.4;   // ...how fast it heats and cools (s)
const BURN_SLIDE_V = 0.05;       // locked front tyres stick below this speed (m/s)
const BURN_SLIDE_KMH = 5, BURN_SLIDE_T = 9;   // ...and how much longer it takes sliding sideways at 5 km/h or more (s)
const BURN_STRAIGHT_KMH = 2, BURN_STRAIGHT_T = 0.4;   // ...the slow squeeze ending this soon after the car slides sideways slower than 1 + this km/h
const BURN_SETTLE_V = 1.2, BURN_SETTLE_T = 3;   // ...and the last of the slide fading out below this sideways speed (m/s), for this long after (s)
const SPIN_CARRY = 0.9;          // share of the walking-pace sideways damper taken off while the rear wheels spin under throttle
const BURN_SETTLE_DRAG = 0.9;    // ...where the walking-pace sideways damping is eased by this share
const BURN_SLIDE_HOLD = 1.0;     // the donut keeper lets go of a slide only as the brake reaches this (Martin 2026-11-21: slide on twice as long)
const REV_WAIT = 0.35;           // s the brake alone holds a rear-driven car at a standstill before reverse goes in
// Driven wheels off the ground, floored (Martin, 27 Dec 2026: "if the wheels which drive the car are off the ground and i
// floor it, the revs and wheelspeed should increase"). The cars with traction control (CGT, LFA, M3, 530d, GT3 RS) held
// their revs in the air as if on a road without grip, and the electric cars' front wheels turned with the road. After
// AIR_FREE s without ground the electronics let go and the wheels run up to the limiter; a hop over a crest is
// shorter, so a lap drives as it did. On an edge (tip.js) the axle that hangs runs up as well, while the car is still
// dragged along as by HUNG_PUSH of its grip at least: nobody is to be left lying on a roof's edge. Check: node tools/air-revs-test.mjs
const AIR_FREE = 0.12, HUNG_PUSH = 0.35;
const GEAR_SPIN_LAG = 1.5;       // how much more slowly spinning wheels build up per gear above first
const LOW_YAW_DAMP = 1.5;       // yaw damping at walking pace (1/s)
const ABS_HZ = 8;                // anti-lock pressure cycling (spec.abs: 0..1, how much of the lock-up it prevents)      // rear share a two-motor EV moves to while powersliding under 100 km/h
const RHO = 1.2;

// Body heave on the suspension, per kg of car: a 1.5 Hz spring with half-critical
// damping that can push the car up but never pull it down. STATIC is how far
// the springs are squeezed at rest, which is also how far the wheels can drop
// before they leave the road.
const SPRING = (2 * Math.PI * 1.5) ** 2;
const DAMP = 2 * 0.5 * Math.sqrt(SPRING);
const STATIC = G / SPRING;
const BUMP = STATIC + 0.09;      // travel where the bump stops start
const FLOOR = 0.13;              // the body never sits lower than this below its ride height
// a car let go over an edge by tip.js, until it stands on its wheels again:
const TIP_AIR_T = 0.6;           // its turning in the air dies away in this time (s)
const TIP_AIR_MAX = 1.25;        // and it leans no further than this (rad)
const TIP_BACK = 3.5, TIP_BACK_A = 7;   // down on its nose, it falls back onto its wheels: fastest (rad/s), gathering pace (rad/s2)
const FLY_GAP = 0.04;            // m a body tipping over an edge may rise clear of the line its wheels on top give before it flies on
const FLY_V = 1;                 // m/s up the body must be going for that (a car tipping slowly off a roof's edge is held as ever)
const TIP_SMALL = 0.2;          // come down leaning less than this (rad), the small dip of a fast car: it lands as from any jump
const RAIL_IN = 2.5;              // a car come onto a deck from beside it, past its railing, is eased inside it at this pace (m/s)
const RAIL_RUB = 10;             // a railing that scrubs (a deck's `scrub`) slows a car scraping along it this much a unit of scrub (m/s/s)
const TIP_WALL = 2.5;             // falling past the wall it went over, its tail is eased clear of it at this pace (m/s)
const LEAN_FREE = 0.2;           // m of lean the springs take before the body's end is what meets the ground
// coming down from a jump leaning (nose, tail or a side first): the wheels that meet the ground first take the car
// on their own springs and turn it down onto the others, instead of the car falling on until its middle is down
// (Martin, 29 Nov 2026: "it goes half way under ground first"). Only after this long in the air (s), so a take-off
// and the hops of an ordinary road are as before.
const LAND_AIR = 0.1;
const LAND_PUT = 3;              // ...and lifted out of the ground no faster than this (m/s)
const LIP = 0.2;                 // ...the body's ends this high above the wheels' bottoms (m)
const LAND_MAX = 0.6;            // ...as ever once down on all four, or at the latest this long after the first wheel was down (s)
const PITCH_K = 1.0, ROLL_K = 0.55;   // the body's pitch and roll inertia, as a share of the car's weight at half its wheelbase and half its track
const SUSP = { SPRING, DAMP, STATIC, BUMP };
// Raised kerbs (world.kerbAt): a wheel whose kerb height jumps by more than KERB_STEP in one step has met
// a kerb face. Climbing it takes up to KERB_KNOCK m/s of the wheel's speed into the kerb (per 15 cm above
// 5 cm) and jolts the body; met at less than KERB_GLANCE rad (per 15 cm) the tyre rubs along the face
// and is turned back off it instead.
const KERB_STEP = 0.07;
const KERB_KNOCK = 1.1;
const KERB_GLANCE = 0.1;

// grip, rolling resistance, tyre stiffness and bumpiness per surface class
// kp / tail describe traction under wheelspin: grip peaks at slip ratio kp and
// settles at `tail` of the peak when the wheel spins freely. Tarmac loses a
// good part of its bite, loose ground hardly any (the tyre digs in).
const SURF = [
  { mu: 0.62, crr: 0.075, b: 5.5, bump: 1.0, kp: 0.25, tail: 0.95 },   // grass
  { mu: 1.0, crr: 0.013, b: 10.0, bump: 0.0, kp: 0.12, tail: 0.87 },   // paved
  { mu: 0.72, crr: 0.03, b: 7.0, bump: 0.35, kp: 0.3, tail: 0.97 },    // gravel
  { mu: 0.62, crr: 0.045, b: 6.0, bump: 0.6, kp: 0.3, tail: 0.95 },    // dirt
  { mu: 0.4, crr: 0.3, b: 4.0, bump: 0.0, kp: 0.3, tail: 0.9 },        // water (shallows)
];
const WATER = 4;
const WIDE_LOOSE = 0.5;
// Suction fans off paving (Martin 27 Nov: "is the fan system as efficient on lumpy and uneven gravel as it is on
// tarmac?"; he picked 40 %): the skirts seal against a smooth road only. Over gravel, dirt and grass the air leaks in
// under them between the stones and ruts (two to three times the gap, and fans of a given power hold a suction that
// falls with the gap to about the two-thirds power), so each axle gets this share of its part of spec.fanDown there.
// The server's lap check holds the same share on a stage's gravel (src/race/plausible.js).
export const FAN_LOOSE = 0.4;
const FAN_SEAL_RATE = 12;        // ...eased in and out over about a twelfth of a second as an axle crosses the edge          // wide road tyres off paving: grip 1 - (spec.grip - 1) x this
// Gravel tyres (Martin 2026-11-23: road or gravel, picked in the garage or by the tyre icon on the tach):
// narrow, soft, deep blocks that dig into loose ground and squirm on tarmac. The same table with more
// bite on gravel, dirt and grass and less on paving, a softer, later-peaking tread on tarmac, and the
// wide performance rubber of spec.grip left in the garage (a gravel tyre is a gravel tyre on any car).
// car.tyres = 'gravel' picks it; anything else is the road tyre.
// (Martin 2026-11-23, after the first try: 5 % less on gravel and tarmac, 3 % less on dirt and grass;
// 2026-11-25: 2 % less again on gravel, dirt and grass, then 1 % of it back: 1 % less in all)
const GRAVEL_TYRE = [1.13 * 0.97 * 0.99, 0.85 * 0.95, 1.22 * 0.95 * 0.99, 1.2 * 0.97 * 0.99, 1.0];   // mu share per surface class
const SURF_G = SURF.map((o, i) => ({
  ...o,
  mu: o.mu * GRAVEL_TYRE[i],
  b: i === 1 ? o.b * 0.8 : o.b,                            // the blocks flex: a softer build-up of grip on tarmac
  kp: i === 1 ? 0.16 : o.kp,
  tail: i === 1 ? 0.83 : Math.min(0.98, o.tail + 0.01),    // a spinning block tread smears on tarmac, bites on gravel
}));
export const TYRE_GRIP = (tyres, cls) => (tyres === 'gravel' ? SURF_G : SURF)[cls]?.mu ?? 0;
// the grip of a point on a soft gravel edge: the gravel eased into the surface beside it (tarmac and water kept)
const EDGE_F = { ...SURF[2] }, EDGE_R = { ...SURF[2] };
// (world.gravelOverPaved: the gravel also eases over tarmac, the Audru rallycross's tarmac to gravel, src/world/prn/rallycross.js)
// (world.gravelHold: how much of the gravel's own loss of grip is left where it is packed hard, Biķernieki's rallycross, src/race/bikrxgrip.js)
function gravelEdge(world, x, z, cls, own, o, table) {
  if ((cls === 1 && !world.gravelOverPaved) || cls === WATER) return own;
  const t = world.gravelAt(x, z);
  if (t <= 0) return own;
  const g = table[2];
  for (const k in g) o[k] = own[k] + (g[k] - own[k]) * t;
  if (world.gravelHold > 0) o.mu = own.mu + (g.mu - own.mu) * t * world.gravelHold;
  return o;
}

function lerpTable(table, x) {
  if (x <= table[0][0]) return table[0][1];
  for (let i = 1; i < table.length; i++) {
    if (x <= table[i][0]) {
      const [x0, y0] = table[i - 1], [x1, y1] = table[i];
      return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
    }
  }
  return table[table.length - 1][1];
}

export function createCar(spec, pose) {
  const L = spec.wheelbase;
  return {
    spec,
    x: pose.x, z: pose.z, y: pose.y ?? 0, yaw: pose.yaw ?? 0,
    vx: 0, vy: 0, yawRate: 0, vyBody: 0,
    // vertical motion: hy is the body height the dynamics use (y is what gets drawn),
    // load is the weight on the tyres as a share of the car's own weight
    hy: pose.y ?? 0, vyUp: 0, lastGround: null, load: 1,
    airborne: false, airTime: 0, landed: 0,
    tip: null, tipped: 0,        // an end over an edge and tipping (tip.js); let go over one, until back on its wheels
    pitchRate: 0, rollRate: 0,
    pitch: 0, roll: 0, groundPitch: 0, groundRoll: 0,
    rocket: spec.thrusters ? rocketState(spec.id) : null, thrustN: 0,
    bonnet: spec.bonnet ? { state: 'shut', at: 0, drag: 0 } : null,
    steer: 0, wheelSpin: 0, wheelSpinF: 0, wheelSpinR: 0,
    slipV: 0, slipVF: 0, slipVR: 0, spin: 0, useF: 0, useR: 0,   // driven-wheel slip speed (m/s), 0..1 wheelspin, lateral grip in use
    gear: 1, shiftTimer: 0, rpm: spec.engine.idle ?? 0, reversing: false, boost: 0, shaft: 0, carry: 0, revCut: 0, csHold: 0, csDir: 0,
    throttle: 0, brake: 0,
    ax: 0, ay: 0,
    surface: 1,
    inWater: false, waterTime: 0, sunk: false, waterLevel: 0, waterIn: 0,   // (waterIn: how fast it was coming down as it went in, m/s, for the splash)
    hit: 0,                      // strength of the last impact (m/s), decays
    railV: 0,                    // speed into a railing that scrubs (a deck's `scrub`), for whoever draws its marks; they set it back to 0
    tyreV: 0,                    // how hard (m/s) the hit on a row of tyres it is in has been so far (tyrewall.js)
    snag: null,                  // the block of a wall it is on just now (snag.js)
    crash: null,                 // on its way onto its roof, or lying on it (crash.js), until resetCar
    a: L * spec.cgFront, b: L * (1 - spec.cgFront),
    iz: spec.mass * (0.5 * L) ** 2 * 1.15,
    halfLen: spec.halfLen ?? L / 2 + 0.85, halfWid: spec.halfWid ?? spec.track / 2 + 0.13,
    time: 0,
  };
}

export function speedKmh(car) {
  return Math.hypot(car.vx, car.vy) * 3.6;
}

// A gear picked by hand (keys A and Z): +1 up, -1 down. Returns false when the shift cannot be made.
// An upshift (short shifting a powerful car for traction) is held, without the automatic shifting back
// down, until that gear reaches the shift point; the automatic then carries on upwards. A downshift may
// go past the redline, at most two gears below the lowest one that fits, and then brakes the car on the
// engine with the revs pinned at the limiter; it is held until the car is driven back up to the shift point.
export function shiftGear(car, dir) {
  const s = car.spec, e = s.engine;
  if (e.type === 'ev' || car.reversing) return false;
  const g = car.gear + dir;
  if (g < 1 || g > s.gears.length) return false;
  const rpmIn = (k) => (Math.abs(car.vx) / s.wheelRadius) * s.gears[k - 1] * s.finalDrive * (60 / (2 * Math.PI));
  if (dir < 0) {
    let fit = car.gear;
    while (fit > 1 && rpmIn(fit - 1) <= e.redline) fit--;
    if (g < fit - 2) return false;
  }
  car.shiftUp = dir > 0;
  if (dir > 0) { car.locked = true; car.carry = 0; }
  car.gear = g; car.shiftTimer = Math.min(s.shiftTime, SHIFT_TIME); car.shiftLen = car.shiftTimer;
  car.manual = dir > 0 ? 1 : -1;
  return true;
}

// The drag strip's gearbox (Martin 24 Nov 2026: manual gears in drag mode only): car.stick on, the automatic never
// shifts, and the lever goes R - N - 1 - 2 - ... with A up (into gear from neutral) and Z down (1 to neutral, neutral to
// reverse). In neutral the engine revs freely; the clutch is dropped the moment A puts it into first, at the revs it
// has then (car.dropRpm): too few and it bogs, too many and the tyres go up in smoke. An electric car's lever is
// R - N - D. Returns the lever's new place ('R', 'N', 'D' or the gear), or false when it cannot go there (reverse
// only at a crawl).
// The same lever is the game-wide MANUAL gearbox of the options (car.hand, Martin 5 Dec 2026: "add a fully manual option
// too. R N 1 2 etc with A and Z"): the automatic never shifts, but none of the strip's own launch rules (the drop revs'
// tread cap, the early-shift cost, the idle's creep, traction control off) apply off the strip: first from neutral is the
// clutch dropped at the revs the engine was turning (car.free's kick), then the ordinary launch.
export function stickShift(car, dir) {
  const s = car.spec, e = s.engine, ev = e.type === 'ev';
  if (dir > 0) {
    if (car.stickRev) { car.stickRev = false; car.reversing = false; car.neutral = true; return 'N'; }
    if (car.neutral) {
      car.neutral = false; car.gear = 1; car.shiftTimer = 0; car.manual = 0; car.locked = false;
      if (!ev && car.stick) { car.dropRpm = car.free ?? car.rpm; car.dropIn = false; }
      return ev ? 'D' : 1;
    }
    if (ev || car.gear >= s.gears.length) return false;
    // (a needle bouncing off the limiter dips under the window between cuts: that is not an early shift)
    const w0 = dragWindow(s)[0], early = car.stick && car.rpm < w0 && car.revCut <= 0 && (car.cutAgo ?? 9) > 0.15 ? Math.min(DRAG_EARLY_MAX, DRAG_EARLY * Math.ceil((w0 - car.rpm) / DRAG_EARLY_STEP)) : 0;
    car.gear++; car.shiftUp = true; car.locked = true; car.carry = 0;
    car.shiftTimer = Math.min(s.shiftTime, SHIFT_TIME) + early; car.shiftLen = car.shiftTimer; car.shiftEarly = early;
    return car.gear;
  }
  if (car.stickRev) return false;
  if (car.neutral) {
    if (Math.abs(car.vx) > 1.5) return false;
    car.neutral = false; car.stickRev = true; car.reversing = true; car.gear = 1;
    return 'R';
  }
  if (ev || car.gear === 1) { car.neutral = true; car.free = car.rpm; car.dropRpm = undefined; return 'N'; }
  const rpmIn = (k) => (Math.abs(car.vx) / s.wheelRadius) * s.gears[k - 1] * s.finalDrive * (60 / (2 * Math.PI));
  if (rpmIn(car.gear - 1) > e.redline * 1.15) return false;
  car.gear--; car.shiftUp = false; car.shiftTimer = Math.min(s.shiftTime, SHIFT_TIME); car.shiftLen = car.shiftTimer;
  return car.gear;
}
// the lever's place for the dial: 'R', 'N', 'D' (an electric car) or the gear
export const stickAt = (car) => (car.stickRev ? 'R' : car.neutral ? 'N' : car.spec.engine.type === 'ev' ? 'D' : car.gear);

// rev limiter: the shortest ignition cut (s) and how far the revs must fall before it returns (rpm);
// an engine can set its own with revCut and revCutDrop
const SHIFT_TIME = 0.25;         // a quick manual change: clutch, lever, clutch (s)
const REV_CUT_TIME = 0.03, REV_CUT_DROP = 120;
// braking, the automatic shifts down once the lower gear lands under this share of the shift point (an
// engine's brakeDown, for the sports cars that keep their revs up)
const BRAKE_DOWN = 0.8;
const BRAKE_LIFT = 500;         // rpm (on a 7000 rpm engine, in proportion on others) more on top of that (Martin 2026-11-19)
const UP_HOLD = 1;              // s an automatic upshift on the throttle is kept before it may kick back down
// First gear on spinning tyres (Martin 2026-11-29: the cars sat on the limiter in first a long time): after LIM1_WAIT s
// bouncing off the limiter in first with the car still gaining speed, the automatic changes up as soon as second,
// with its tyres gripping, would pull at least as hard as first is pulling now, and not under LIM1_FLOOR of the shift point
// (Martin 29 Nov, an hour later: a touch more lax, the cars should not get that much quicker on the Majoraadi stage's
// many first-to-second changes. So second must pull 1.3 times what first does, and never under 75 % of the shift
// point: the limiter in first 1.49 s on average before, 0.79 s at 0.85 and 40 %, 1.29 s now; tarmac launches as
// before, the 22B and the Focus WRC on gravel within 0.3 s of before to 80 km/h. A front-driven car keeps first: its
// tyres lose weight as it speeds up, and the Mazda 6 came out slower on grass and dirt.)
const LIM1_WAIT = 0.3, LIM1_FLOOR = 0.75, LIM1_GAIN = 1.3;
// a repeatable 0..1 'random' number, so every car runs the same on every screen
const hash = (x) => { const h = Math.sin(x * 12.9898 + 78.233) * 43758.5453; return h - Math.floor(h); };

// An electric car's motors. Their push at the tread (N) at this wheel speed: full force from a standstill, then
// constant power, cut at the motors' and the car's speed limit.
// A car's speed limit (km/h) as it stands: a fan car with its fans switched off has a little more of it, when its
// spec says so (limiterNoFans. Martin 26 Nov, of the Roadster Rocket: "shouldn't it get a higher top speed when the
// fan is turned off? If yes, then leave it as an easter egg")
export const topKmh = (car) => (car.fanOff && car.spec.limiterNoFans) || car.spec.limiter;
// (top: the car's speed limit just then, km/h, where it is not the spec's: topKmh)
function evPush(s, wAbs, vAbs, reversing, top = s.limiter) {
  const e = s.engine;
  let f = Math.min(e.maxWheelForce, (e.maxPowerKw * 1000 * s.efficiency) / Math.max(wAbs, 0.5));
  // motor speed limit (wheel speed, m/s): with a speed limit, a little past it (it only bites on spinning wheels);
  // without one, the motors' own top revs through the reduction gear (engine.maxRpm), or 207 km/h
  const wLim = top ? top / 3.6 * 1.15 : e.maxRpm ? (e.maxRpm * Math.PI / 30 / s.gears[0]) * s.wheelRadius : 180 / 3.6 * 1.15;
  if (wAbs > wLim - 2) f *= Math.max(0, (wLim - wAbs) / 2);
  if (reversing && s.reverseG) f = Math.min(f, s.reverseG * s.mass * G);   // (a gentle reverse: see the Rocket's spec)
  const lim = reversing ? 30 : top;
  // (spec.topEase: the push fades over the last this many km/h to topEaseK of itself, smoothly; see the Rocket's spec)
  if (lim && s.topEase && !reversing) { const u = Math.min(1, Math.max(0, (lim - vAbs * 3.6) / s.topEase)); f *= s.topEaseK + (1 - s.topEaseK) * u * u * (3 - 2 * u); }
  if (lim && vAbs * 3.6 > lim - 2) f *= Math.max(0, (lim - vAbs * 3.6) / 2);
  return f;
}
// Regeneration with the pedal let go (N against the motion). With engine.regenG and regenKw the car slows as
// the real one does in its strongest setting (Martin 2026-11-25: his Enyaq shows up to -99.9 kW on lifting
// off; VW gives 0.13 g for lifting off in B and motors alone up to about 0.25 g on the brake pedal): that many
// g, as far as the battery takes the power, fading out under about 10 km/h so the car rolls the last metres
// as before. Without them: the old gentle drag.
const REGEN_PEDAL_G = 0.25;
const regenFade = (vAbs) => Math.min(1, Math.max(0, (vAbs - 0.5) / 2.5));
// (the car's stability control eases it back to that drag as the tyres near their cornering limit, as the real
// ones do: lifting off mid corner on the edge of grip must not pull the tail round. `use`: 0..1 of the
// cornering grip in use, the busier axle)
const regenEase = (use) => Math.min(1, Math.max(0, (0.95 - use) / 0.35));
// (and it comes in over a moment once the pedal is let go, as the real cars blend it in, so the car settles
// into its slowing and the dial's needle sweeps into the green instead of dropping there; Martin 2026-11-25:
// "a touch slower". `inK`: 0..1 of that blend, and the same for the brake pedal's share on the dial)
const REGEN_IN = 0.35, REGEN_PEDAL_IN = 0.25;      // s
function evRegen(s, vAbs, use = 0, inK = 1) {
  if (vAbs <= 0.5) return 0;
  const e = s.engine, gentle = Math.min(1800, 0.09 * s.mass * G * 0.35);
  if (!e.regenG) return gentle;
  return Math.max(gentle, Math.min(e.regenG * s.mass * G, (e.regenKw * 1000) / (s.efficiency * vAbs)) * regenFade(vAbs) * regenEase(use) * inK);
}
// What an electric car's battery gives (kW), or takes back (below zero), for the power dial. The brake pedal's
// first quarter g counts as the motors' on the dial, as on the real cars; the braking itself is not changed
// by it. Another player's car is worked out from the pedal, brake light and revs it sends (see spectate.js).
export function evKw(s, throttle, brake, wAbs, vAbs, reversing, use = 0, inK = 1, pedalK = 1, top = s.limiter) {
  const e = s.engine;
  if (throttle > 0) return (evPush(s, wAbs, vAbs, reversing, top) * throttle * wAbs) / (s.efficiency * 1000);
  let f = evRegen(s, vAbs, use, inK);
  if (brake > 0 && e.regenG) f += Math.max(0, Math.min(REGEN_PEDAL_G, e.regenG + brake * (s.brakeG ?? 1.05)) * s.mass * G * regenFade(vAbs) - f) * pedalK;
  return -Math.min(e.regenKw ?? 1e9, (f * vAbs * s.efficiency) / 1000);
}

// The bZ4X's turning control (spec.split, Toyota's own description, Martin 7 Dec 2026): it reads the line the driver
// means to take from the speed and the steering wheel's angle and sets each motor's torque to suit. As the wheel is
// turned in, more of the drive goes to the front wheels for a quicker turn-in; through the bend more to the rear, so
// the car follows the line the driver set rather than being pulled wide by its front tyres; out of the bend, the wheel
// unwinding with the throttle on, more to the rear again for traction; and when a wheel slips it puts stability first.
// Before, the split was 50:50 whatever happened (as the two motors are equal): floored in a 0.9 g bend at 60 km/h the
// fronts were asked for 7 kN while holding the car in the bend on 40 % of its weight, and the car stopped turning,
// 30 deg/s to 9 in half a second. sp: rear shares { turnIn, mid, exit, slip } (base, the motors' own, on a straight).
function splitShare(car, sp, base, throttle, L, dt) {
  const cl = (x) => Math.min(1, Math.max(0, x));
  const st = Math.abs(car.steer);
  const rate = (st - (car.splitSt ?? st)) / dt;
  car.splitSt = st;
  car.splitRate = (car.splitRate ?? 0) + (rate - (car.splitRate ?? 0)) * Math.min(1, dt * 15);
  // (the sideways g the line asks for: the wheel's angle at this speed, as on a car that grips)
  const v = Math.max(0, car.vx);
  const bend = cl((v * v * Math.tan(st) / (L * G) - SPLIT_G[0]) / (SPLIT_G[1] - SPLIT_G[0]));
  const turnIn = cl(car.splitRate / SPLIT_RATE) * bend;
  // (the exit: the wheel unwinding out of a bend with the throttle on, kept up while the car pulls away)
  const out = cl(-car.splitRate / SPLIT_RATE) * cl(throttle / 0.5) * cl(bend * 3);
  car.splitOut = Math.max(out, (car.splitOut ?? 0) - (throttle > 0.3 ? dt / SPLIT_HOLD : dt * 4));
  let want = base + (sp.mid - base) * bend;
  want += (sp.turnIn - want) * turnIn;
  want += (sp.exit - want) * car.splitOut;
  // (wheel slip: the rear tread spinning up ahead of the front's takes the rear's extra share back for stability)
  const slip = cl((car.slipVR - car.slipVF - SPLIT_SLIP[0]) / (SPLIT_SLIP[1] - SPLIT_SLIP[0]));
  if (want > sp.slip) want += (sp.slip - want) * slip;
  car.splitR = (car.splitR ?? base) + (want - (car.splitR ?? base)) * Math.min(1, dt * SPLIT_EASE);
  return car.splitR;
}

// Does this axle hang over an edge the car is tipping on (tip.js), for longer than a hop?
function axleHangs(car, front) {
  const t = car.tip;
  return !!t && t.ax === 0 && t.sg > 0 === front && car.time - t.from > AIR_FREE;
}

function engineForce(car, throttle, dt) {
  // Returns the drive force at the wheels (N, signed along vx) and updates rpm / gear.
  // The engine turns with the driven wheels, so under wheelspin the revs follow
  // the wheel speed (wAbs), not the road speed (vAbs). The gearbox shifts on
  // road speed, so it holds its gear while the wheels spin.
  const s = car.spec, e = s.engine;
  const v = car.vx;
  const dir = car.reversing ? -1 : 1;
  const vAbs = Math.abs(v);
  const wAbs = Math.abs(v + dir * car.slipV);
  if (e.type === 'ev') {
    car.rpm = (wAbs / s.wheelRadius) * s.gears[0] * (60 / (2 * Math.PI));
    car.gear = 1;
    // (held on the race grid: a four-wheel-drive EV has no clutch to slip, so it waits with its power held
    // back, launch mode, and goes at the lights)
    if ((car.gridHold && s.drive === 'awd') || car.neutral) { car.kw = 0; return 0; }
    // (for the power dial: what the battery gives, or takes back when slowing)
    const use = Math.max(car.useF, car.useR);
    car.regenIn = throttle <= 0 ? Math.min(1, (car.regenIn || 0) + dt / REGEN_IN) : 0;
    car.pedalIn = throttle <= 0 && car.brake > 0 ? Math.min(1, (car.pedalIn || 0) + dt / REGEN_PEDAL_IN) : Math.max(0, (car.pedalIn || 0) - dt / REGEN_PEDAL_IN);
    car.kw = evKw(s, throttle, car.brake || 0, wAbs, vAbs, car.reversing, use, car.regenIn, car.pedalIn, topKmh(car));
    // regeneration when lifting off
    if (throttle <= 0) return -Math.sign(v) * evRegen(s, vAbs, use, car.regenIn);
    return dir * evPush(s, wAbs, vAbs, car.reversing, topKmh(car)) * throttle;
  }
  const ratioOf = (g) => (car.reversing ? s.reverse : s.gears[g - 1]) * s.finalDrive;
  const rpmAt = (g) => (vAbs / s.wheelRadius) * ratioOf(g) * (60 / (2 * Math.PI));
  // A gear picked by hand is held until the road speed (not the wheelspin) brings that gear up to the
  // shift point, so second or third can be picked mid burnout or donut and kept while the tyres spin.
  // A downshift on the engine brake waits for the throttle. The gear is given up a second after the car
  // has come to a stop off the throttle.
  if (car.manual && !car.stick && !car.hand) {
    const road = rpmAt(car.gear);
    // (stopped off the throttle for a second, the gearbox goes back to automatic)
    car.manualStop = throttle <= 0 && vAbs < 1.5 ? (car.manualStop || 0) + dt : 0;
    // The road speed always trails the tread a little (the tyres creep even when they grip), so with the
    // engine on its limiter the road revs top out short of the shift point. The hold therefore ends at
    // 90 % of the shift point, or at 80 % once the engine has been bouncing off its limiter for half a second.
    const onLimiter = throttle > 0.3 && road * wAbs >= (e.redline - 80) * vAbs;
    car.manualLim = onLimiter ? (car.manualLim || 0) + dt : 0;
    const due = road >= e.shiftRpm * 0.9 || (car.manualLim > 0.5 && road >= e.shiftRpm * 0.8);
    // (a downshift is for braking into a corner: flooring it again hands the choice back to the automatic)
    if (car.reversing || car.manualStop > 1 || (car.manual < 0 && throttle >= 0.9) ||
        (due && road <= e.redline && (car.manual > 0 || throttle > 0.3))) car.manual = 0;
  }
  // (for first gear's limiter change below: how long since the ignition last cut, and the forward pull, smoothed)
  car.cutAgo = car.revCut > 0 ? 0 : (car.cutAgo ?? 9) + dt;
  car.pull = (car.pull ?? 0) + ((vAbs - (car.vWas ?? vAbs)) / dt - (car.pull ?? 0)) * Math.min(1, dt * 6);
  car.vWas = vAbs;
  if (car.reversing) car.gear = 1;
  else if (car.shiftTimer <= 0 && !car.manual && !car.stick && !car.hand) {
    // kick-down automatic: lowest gear that stays below the shift point
    let g = car.gear;
    // (it also shifts a little early rather than run into the rev limiter when the tyres are only just slipping)
    // (a car that keeps its clutch slipping, engine.clutchSlip, spins its tyres long enough to bounce off the limiter
    // with the car slewed a little off line, so its forward speed reads low: it counts from 80 % of the shift point
    // and from just below the redline, or the F40 sat on the limiter in first for 1.4 s at 88 km/h; Martin
    // 2026-11-22. Other cars keep 88 %: at 80 % the Mazda and the 190E changed back down on grass and gravel.)
    const slipper = launchManual && e.type === 'ice' && e.clutchSlip === true;
    const early = rpmAt(g) > e.shiftRpm * (slipper ? 0.8 : 0.88) && rpmAt(g) * wAbs >= (slipper ? e.redline - Math.max(REV_CUT_DROP, e.revCutDrop ?? REV_CUT_DROP) : e.redline) * vAbs;
    // (first gear on the limiter: car.lim1 is how long the engine has been held at the top in first, within 4 % of the
    // redline or cutting at least every 0.3 s, with the car gaining speed all along, not sliding more than 14 deg
    // off its line and turning under 23 deg/s: a donut, a power slide or a tight turn keeps first, Martin likes those.
    // Second's pull is reckoned at the revs its road speed gives, as if its tyres gripped: then it cannot bog, it only
    // takes over from first's spinning tyres. Check: node tools/first-limiter-test.mjs)
    car.lim1 = g === 1 && throttle > 0.5 && (car.cutAgo < 0.3 || car.rpm > e.redline * 0.96) && car.pull > 0.5 &&
      Math.abs(car.vy) < 0.25 * vAbs && Math.abs(car.yawRate) < 0.4 ? (car.lim1 || 0) + dt : 0;
    let lim1Up = false;
    if (car.lim1 > LIM1_WAIT && rpmAt(1) > e.shiftRpm * LIM1_FLOOR && s.gears.length > 1 && s.drive !== 'fwd') {
      const r2 = Math.max(rpmAt(2), e.idle ?? 750), full = lerpTable(e.torque, r2);
      // (a turbo's boost at second's revs, no more than it has now: changed up into revs under its boost the F40 bogged)
      const tb2 = e.turbo, u2 = tb2 ? Math.max(0, Math.min(1, (r2 - tb2.onRpm) / (tb2.fullRpm - tb2.onRpm))) : 1;
      const tq2 = tb2 ? lerpTable(tb2.torqueOff, r2) + (full - lerpTable(tb2.torqueOff, r2)) * Math.min(car.boost, u2 * u2 * (3 - 2 * u2)) : full;
      lim1Up = tq2 * ratioOf(2) * s.efficiency / s.wheelRadius >= LIM1_GAIN * s.mass * car.pull;
    }
    // Coming down: on the throttle it kicks down while the lower gear stays under 90 % of the shift point,
    // coasting it waits until the lower gear lands at 55 %, and braking (into a corner) it comes down early,
    // landing high in the revs, ready to pull out of the corner (Martin 2026-11-19: it came down late and low);
    // first gear is still left until the car is nearly down to a crawl (taken early, the next stab of the
    // throttle would have it bouncing between first and second on spinning tyres)
    const braking = g > 2 ? Math.min(1, (car.brake || 0) / 0.5) : 0;
    // (off the throttle each downshift comes at a different point, downJit, half as far off coasting as
    // under braking, so a long stop doesn't land on the same revs every time, Martin 2026-11-19/20)
    const brakeAt = Math.min(0.95, (e.brakeDown ?? BRAKE_DOWN) + BRAKE_LIFT * (e.redline / 7000) / e.shiftRpm);
    const downAt = throttle > 0.5 ? 0.9 : Math.min(0.97, 0.55 + (brakeAt - 0.55) * braking + (car.downJit || 0) * (0.5 + 0.5 * braking));
    // On the throttle the gearbox does not kick down while the driven wheels spin with the engine well up
    // in its revs (a lower gear would only spin them harder), nor for UP_HOLD after an upshift: on spinning
    // tyres, loose ground most of all, the early 1>2 above landed under the kick-down point, so it went
    // straight back to first and up again, heard as two upshifts in a row (Martin 2026-11-20). (The road
    // speed it shifts on is the forward one, which in a slide reads low, so it also kicked down mid slide.)
    const spinRevs = (wAbs / s.wheelRadius) * ratioOf(g) * (60 / (2 * Math.PI));
    // (nor, after first's limiter change, until the road speed has fallen back under that change's floor: second was
    // only taken when it pulled as hard as first did, so going back down would only spin the tyres up again)
    if (throttle <= 0.5 || g !== 2) car.lim1Up = false;
    const held = throttle > 0.5 && (car.upHold > 0 || (car.lim1Up && rpmAt(1) > e.shiftRpm * LIM1_FLOOR * 0.9) || (wAbs > vAbs * 1.1 + 0.3 && spinRevs > e.shiftRpm * 0.6));
    if ((rpmAt(g) > e.shiftRpm || early || lim1Up) && g < s.gears.length) g++;
    else if (g > 1 && !held && rpmAt(g - 1) < e.shiftRpm * downAt) g--;
    if (g !== car.gear) {
      // Shifted like a quick manual: an upshift under power cuts the ignition while the clutch is
      // out (the revs drop to the next gear's), then it bites again; a downshift blips the throttle.
      car.shiftUp = g > car.gear && throttle > 0.3;
      if (g > car.gear) { car.locked = true; car.carry = 0; }
      car.upHold = car.shiftUp ? UP_HOLD : 0;
      car.lim1Up = lim1Up && g === 2;
      car.gear = g; car.shiftTimer = Math.min(s.shiftTime, SHIFT_TIME); car.shiftLen = car.shiftTimer;
      // Where the next downshift comes, drawn afresh at each change (from the time, so a test drives the
      // same way every run): anywhere within 5 % of the shift point either way, and one time in three it
      // waits for the revs to drop about 500 rpm further (in proportion on other engines), so on a long
      // stop some changes come close together and then there is a longer gap (Martin 2026-11-20).
      const u = hash(car.time * 1.37 + g * 3.1), w = hash(car.time * 2.71 + g * 5.3 + 0.5);
      car.downJit = 0.05 * (2 * u - 1) - (w < 0.33 ? BRAKE_LIFT * (e.redline / 7000) / e.shiftRpm : 0);
    }
  }
  if (car.upHold > 0) car.upHold -= dt;
  if (car.shiftTimer > 0) {
    car.shiftTimer -= dt;
    // an upshift under power biting: the drive comes back all at once (the sound's bark and the body's
    // kick follow `bite`; it takes nothing from the pace)
    if (car.shiftTimer <= 0 && car.shiftUp && throttle > 0.3) { car.bite = throttle; car.biteAt = car.time; }
  }
  const wheelRpm = (wAbs / s.wheelRadius) * ratioOf(car.gear) * (60 / (2 * Math.PI));
  // torque converter: engine speed never drops below stall while the throttle is open
  // (rollStallRpm: once rolling, a flat-out stab lets the engine flare higher before the converter takes
  // hold, like dropping the clutch in a manual; a standing start keeps the gentler stallRpm)
  // (the drag strip's gearbox, car.stick, Martin 2026-12-03: a pad's trigger or a wheel's pedal feathered under half
  // way is still the launch, only a lift ends it; the idle's own pull, car.creep, is no launch at all)
  const lift = car.stick ? (car.creep ? 1.01 : 0.05) : 0.5;
  if (throttle < lift) car.stabV = vAbs;     // (the road speed when the pedal went down)
  const stallMax = e.rollStallRpm ? e.stallRpm + (e.rollStallRpm - e.stallRpm) * Math.min(1, (car.stabV ?? 0) / 3) ** 2 : e.stallRpm;
  // Once it has shifted up the gearbox drives like a manual with the clutch in: the engine turns with the
  // wheels, so an upshift drops the revs straight to the next gear's, with no converter slip holding them
  // up. The converter only takes over again for a start in first, or when the revs sag towards idle.
  if (car.locked && (car.gear === 1 || car.reversing || wheelRpm < (e.idle ?? 750) * 1.3)) car.locked = false;
  const manual = launchManual && e.type === 'ice';
  let stall = car.locked || manual ? e.idle : e.idle + (stallMax - e.idle) * throttle;
  // (the clutch drop: floored in first at a standstill, see LAUNCH_SHARE)
  if (manual && launchRpm !== 0) {
    // (the clutch is dropped at a third of the way up; the slipping clutch below holds a turbo engine where its
    // boost is full, or it bogs off boost: the F40 at 4300 rpm, Martin 2026-11-22)
    const third = e.idle + (e.redline - e.idle) * LAUNCH_SHARE;
    // (on the drag strip the driver revs it in neutral and drops the clutch at the lights: the clutch slips at the
    // revs it was dropped at, car.dropRpm, so the launch is as good as the revs picked; see stickShift)
    // (already in first on the strip when the pedal goes down, the clutch out: it is a launch off the revs the engine
    // turns at, idle or the creep's, so it bogs; Martin 2026-12-03)
    if (car.stick && !car.neutral && !car.reversing && car.gear === 1 && throttle >= lift && car.launchT === undefined &&
      (car.stabV ?? 0) < DRAG_ROLL_V && car.dropRpm === undefined) { car.dropRpm = Math.max(e.idle ?? 750, Math.min(car.rpm, e.redline)); car.dropIn = true; }
    // (dropped from neutral the clutch slips; floored with it already in, it doesn't: no cap on the tread, see dragCapV)
    if (car.dropRpm === undefined) car.dropIn = false;
    const L = car.dropRpm ?? launchRpm ?? third, Lslip = car.dropRpm ?? launchRpm ?? Math.max(third, e.turbo?.fullRpm ?? 0);
    // (held on the race grid the driver keeps the clutch slipping at those revs, wheels spinning as they did
    // with the converter, and drops it at the lights; four-wheel-drive cars wait clutch in, car.free below)
    if (car.gridHold || car.neutral) { car.launchT = undefined; if (car.gridHold && throttle > 0.5) stall = Math.max(stall, Lslip); }
    else if (throttle < lift || car.reversing || car.gear !== 1) { car.launchT = undefined; car.dropRpm = undefined; }
    else if (car.launchT === undefined && (car.stabV ?? 0) < (car.stick ? DRAG_ROLL_V : 2)) {
      car.launchT = 0;
      if (L > wheelRpm) car.dump = Math.min(HB_DUMP_MAX, HB_DUMP * throttle * (L - wheelRpm) / ratioOf(car.gear) * (2 * Math.PI / 60) * s.wheelRadius);
    }
    if (car.launchT !== undefined && car.launchT < CLUTCH_SLIP_T + CLUTCH_FADE_T) {
      stall = Math.max(stall, L - (L - e.idle) * Math.max(0, (car.launchT - CLUTCH_SLIP_T) / CLUTCH_FADE_T));
      car.launchT += dt;
    }
    // (engine.clutchSlip: the clutch kept slipping whenever it is floored in first,
    // and in a higher gear once the wheels have dragged the engine down near idle: the driver dips the clutch)
    // (a number instead of true is a lighter touch for a car that bogs less: the revs are held that share of the
    // way from the drop revs up to the shift point; 22B 0.15, 200 Avant 0.3, Martin 2026-11-23)
    const slipTo = e.clutchSlip === true ? Lslip : e.clutchSlip > 0 ? Math.max(Lslip, L + (e.shiftRpm - L) * e.clutchSlip) : 0;
    if (slipTo > 0 && (car.gear === 1 || wheelRpm < e.idle * 1.3) && !car.reversing && throttle > 0.5) stall = Math.max(stall, e.idle + (slipTo - e.idle) * Math.min(1, (throttle - 0.5) / 0.4));
    // (and in a hairpin pivot, car.pivot: held by its locked rear wheels the car hardly moves, so the driver keeps the
    // clutch slipping at the drop revs and the fronts keep spinning, where the engine would otherwise be dragged down
    // to idle once the launch's slip is over, the CR-V and the RAV4 with it)
    if (car.pivot > 0 && car.gear === 1 && !car.reversing) stall = Math.max(stall, e.idle + (Lslip - e.idle) * car.pivot);
    // (reversing every car slips its clutch at up to the drop revs as the throttle opens, or it crawled back off
    // idle, Martin 2026-11-23)
    if (car.reversing && throttle > 0) stall = Math.max(stall, e.idle + (L - e.idle) * throttle);
  }
  // (the drag strip's launch, car.dropRpm, Martin 2026-12-03: floored off the line in first the driver holds the engine at
  // the revs the clutch was dropped at and lets the clutch slip; a slipping clutch can't turn the wheels faster than the
  // engine, so the tread runs at most at those revs and the tyres spin only as hard as the revs picked. Too many: the
  // tread races far ahead of the road and goes up in smoke (DRAG_SMOKE in stepCar); too few: the engine bogs.)
  car.dragCapV = car.dropRpm !== undefined && car.stick && car.gear === 1 && !car.reversing && throttle >= lift && car.launchT !== undefined && car.launchT < CLUTCH_SLIP_T + CLUTCH_FADE_T
    ? Math.max(stall, car.dropRpm) / ratioOf(1) * (2 * Math.PI / 60) * s.wheelRadius : undefined;
  // (held at the drop revs all through the window, not the revs the clutch is easing down to: as the clutch came in the
  // cap followed them down, the tyres hooked up for a moment with the revs falling, then lit again; Martin 3 Dec, the M3
  // launched at the redline)
  // (and after that window, Martin 3 Dec 2026, no traction control on the strip: the driver eases the throttle in rather
  // than the tyres slamming open at once as the revs pass 5,000; the tread may run ahead of the road by a slack growing
  // from DRAG_EASE_SLIP[0] to [1] m/s over DRAG_EASE_T)
  const dragW = CLUTCH_SLIP_T + CLUTCH_FADE_T;
  car.dragT = car.dropRpm !== undefined && car.stick && car.gear === 1 && !car.reversing && throttle >= lift ? (car.dragT ?? 0) + dt : undefined;
  // (only on keys, car.analogIn false: on/off keys can't feather; a pad's trigger or a wheel's pedal is the driver's own)
  car.dragSlack = !car.analogIn && car.dragCapV === undefined && car.dragT !== undefined && car.dragT >= dragW && car.dragT < dragW + DRAG_EASE_T
    ? Math.max(DRAG_EASE_SLIP[0], car.dragSlip0 ?? 0) + (DRAG_EASE_SLIP[1] - DRAG_EASE_SLIP[0]) * (car.dragT - dragW) / DRAG_EASE_T : undefined;
  // (from however fast the tread was already running ahead at the end of the window: a launch off the redline keeps spinning
  // high until the road catches up, it is not pulled down to grip there; Martin 3 Dec 2026)
  if (car.dragCapV !== undefined || car.dragT === undefined) car.dragSlip0 = car.dragCapV !== undefined ? car.slipV : undefined;
  // (The handbrake no longer takes the drive off here (engine.hbRevs, 22 Nov to 26 Nov 2026): on a
  // four-wheel-drive car it opens the centre coupling instead and the engine keeps driving the fronts, see
  // `open` in substep.)
  // Launch control on the race grid (Martin 2026-11-22): a four-wheel-drive car with an engine waits on the
  // line with the clutch in, the throttle revving it against the limiter with the wheels still, and when
  // the lights go out (main.js lets go of car.gridHold) the clutch drops: the revs stored in the flywheel
  // come back as a kick that lights the tyres (car.dump, below). Rear- and front-driven cars keep their
  // burnouts on the grid.
  // (and in neutral on the drag strip, car.neutral, every car with an engine revs freely the same way)
  const launch = ((car.gridHold && s.drive === 'awd') || car.neutral) && !car.reversing;
  const free = launch;
  if (launch) {
    // (towards a little past the redline, so the limiter cuts it and it bounces; falling while cut)
    const from = car.free ?? car.rpm, idle = e.idle ?? 750;
    const to = car.revCut > 0 ? idle : idle + (e.redline + 300 - idle) * throttle;
    car.free = from < to ? Math.min(to, from + HB_REV_UP * throttle * dt) : Math.max(to, from - (e.revDrop ?? 3200) * dt);
  } else {
    // The clutch dropped with the engine turning faster than the wheels: the flywheel drags the tyres up
    // to its own speed before they can pull it down, so part of the difference becomes wheelspin at once
    // (car.dump, m/s of tread speed, shared out between the axles in stepCar).
    if (car.free !== undefined && throttle > 0.3 && car.free > wheelRpm) {
      car.dump = Math.min(HB_DUMP_MAX, HB_DUMP * throttle * (car.free - wheelRpm) / ratioOf(car.gear) * (2 * Math.PI / 60) * s.wheelRadius);
    }
    car.free = undefined;
  }
  const rpm = free ? car.free : Math.max(wheelRpm, stall);
  const sr = Math.min(1, wheelRpm / rpm);
  // Turbocharged engines: boost only builds once the exhaust flows enough to
  // spin the turbines, and it takes time to get there (turbo lag). It drops
  // almost at once when the throttle closes.
  const tb = e.turbo;
  // Lifting dumps the boost pressure at once, but the turbine wheels keep
  // spinning down for a second or two, so a quick lift and re-press builds
  // boost again almost straight away; only a long lift brings the lag back.
  if (tb) {
    const rEff = Math.max(rpm, car.carry);
    const u = Math.max(0, Math.min(1, (rEff - tb.onRpm) / (tb.fullRpm - tb.onRpm)));
    const want = throttle * u * u * (3 - 2 * u);
    const sk = want > car.shaft ? tb.spool * (0.25 + 0.75 * Math.min(1, rEff / e.redline)) : tb.keep ?? SHAFT_DECAY;   // (keep: anti-lag holds the turbine up on a lift, the Focus WRC)
    car.shaft += (want - car.shaft) * Math.min(1, dt * sk);
    // pressure follows the turbine speed quickly, and dumps at once on a lift
    const up = Math.min(want, car.shaft);
    car.boost += (up - car.boost) * Math.min(1, dt * (up > car.boost ? 25 : tb.dump));
  }
  const gain = manual ? 1 : 1 + (e.converterGain - 1) * (1 - sr) ** 2;
  // Engine inertia: after a lift the engine spins down at the rate its
  // flywheel and friction allow (revDrop rpm/s), not at once. Pressing again
  // before it has dropped picks up from those revs, and the torque converter
  // passes some of the stored flywheel energy on to the wheels as it pulls
  // the engine back down.
  const drop = e.revDrop ?? 3200;
  if (throttle <= 0) car.carry = car.lifted ? Math.max(0, car.carry - drop * dt) : Math.min(car.rpm, e.redline);
  else car.carry = Math.max(0, car.carry - drop * 1.2 * dt);
  car.lifted = throttle <= 0;
  if (free) car.carry = car.free;
  // Hard rev limiter, only reached with spinning wheels (shifts come earlier). At the redline the
  // ignition is cut for a moment and stays off until the revs have fallen back, so an engine held flat
  // out on spinning wheels (a donut, a burnout) bounces off the limiter instead of sitting on it.
  // revCut > 0 is the cut in progress; the sound follows it.
  // (On tyres that grip the engine cannot drop those revs by itself: it turns with the road, so at top speed it stayed off
  // until the whole car had slowed that far, the Murciélago for 7 s and 47 km/h. Martin, 25 Dec 2026: "starts dropping its
  // revs when it hits the limiter at the highest speed". So in top gear, gripping, a cut is over when its time is up, and
  // the revs stand at the limiter; the Focus keeps its own, revCutTopEven. The lower gears stay as they were: the MANUAL
  // lever would pull harder there than its laps were driven with. Check: node tools/top-limiter-test.mjs)
  const topHeld = !launch && !e.revCutTopEven && car.gear >= s.gears.length && !(car.spin > 0);
  if (throttle <= 0) car.revCut = 0;
  else if (car.revCut > 0) {
    car.revCut -= dt;
    if (car.revCut <= 0) car.revCut = (launch ? car.free : wheelRpm) > e.redline - (topHeld ? 0 : car.cutDrop) ? 1e-4 : 0;
  } else if ((launch ? car.free : wheelRpm) >= e.redline) {
    // No two bounces are alike: each cut lasts a little longer or shorter and lets the revs fall a
    // different way before the engine fires again, so the limiter stutters rather than buzzes.
    const r1 = hash(car.time * 7.31 + car.x * 0.13), r2 = hash(car.time * 3.17 + car.z * 0.11 + 5.2);
    car.revCut = (e.revCut ?? REV_CUT_TIME) * (0.7 + 0.9 * r1);
    car.cutDrop = Math.max(REV_CUT_DROP, e.revCutDrop ?? REV_CUT_DROP) * (0.5 + 2.2 * r2 * r2);
    // (engine.revCutTopEven: in top gear at top speed the limiter holds the speed evenly, the shortest cut and the
    // least fall every time: no bounce that throws 20 km/h away down a long straight. The Focus WRC, whose 6th
    // tops out at the redline, Martin 2026-11-28)
    if (e.revCutTopEven && !launch && car.gear >= s.gears.length) { car.revCut = (e.revCut ?? REV_CUT_TIME) * 0.7; car.cutDrop = REV_CUT_DROP; }
  }
  // (when the tyres let go the engine is suddenly unloaded and flares up ahead of the wheels a little)
  const rpmTo = Math.min(Math.max(rpm, car.carry, throttle > 0.5 ? stall + 1600 * (car.spin || 0) * throttle : 0), e.redline);
  // (the needle and the engine note follow the bounce closely)
  car.rpm += (rpmTo - car.rpm) * Math.min(1, dt * (wheelRpm > e.redline - 600 || car.shiftTimer > 0 ? 40 : 12));
  car.shiftCut = car.shiftTimer > 0 && car.shiftUp && throttle > 0;
  // Shifted down by hand past the redline: the engine is held on its limiter and the gearbox drags the
  // car down to the speed the redline allows in that gear, harder the further over it is.
  const overRev = !car.reversing && !car.neutral && wheelRpm > e.redline + 30 ? (wheelRpm - e.redline) / e.redline : 0;
  car.overRev = overRev;           // (the sound: an engine dragged past its redline howls and misfires)
  if (overRev > 0) {
    car.revCut = 0;
    return -Math.sign(v) * Math.min(0.5, 0.12 + overRev * 2) * s.mass * G;
  }
  if (free) return 0;
  if (throttle <= 0) {
    // engine braking through the converter
    // (engine.brakeTorque [Nm, Nm per rpm]: the engine's own drag with the throttle shut, friction and
    // pumping, sent through the gear it is in like the drive is. In the low gears it is several times the
    // gentle figure below: a lift slows the car as a real one does, moves weight onto the nose and takes
    // grip from the driven wheels, so lifting mid corner eases the tail out; Martin 2026-11-22)
    if (e.brakeTorque) return vAbs > 0.3 ? -Math.sign(v) * (e.brakeTorque[0] + e.brakeTorque[1] * wheelRpm) * ratioOf(car.gear) / s.wheelRadius : 0;
    return vAbs > 0.3 ? -Math.sign(v) * (180 + 0.045 * wheelRpm) * (ratioOf(car.gear) / 8) : 0;
  }
  if (car.revCut > 0 || (car.reversing && vAbs > 11)) return 0;
  // (no drive while the clutch is out, then it bites back in over the last part of the shift)
  const cut = car.shiftTimer > 0 ? (car.shiftUp ? Math.max(0, 1 - car.shiftTimer / (0.45 * car.shiftLen)) * 0.6 : 0.4) : 1;
  const rq = Math.max(rpm, car.carry);
  const full = lerpTable(e.torque, rq);
  const base = tb ? lerpTable(tb.torqueOff, rq) : full;
  const kick = 1 + 0.5 * Math.min(1, Math.max(0, (car.carry - rpm) / rpm));
  let tq = (base + (full - base) * (tb ? car.boost : 1)) * gain * throttle * cut * kick;
  // (the drag launch's clutch taking up the car's weight off low revs: the engine can't hold them, it droops and lugs, so
  // a launch just off idle bogs; full pull from DRAG_LUG of the way from idle to the shift point)
  if (car.dragCapV !== undefined) { const u = Math.min(1, Math.max(0, ((car.dropRpm ?? rpm) - e.idle) / (DRAG_LUG * (e.shiftRpm - e.idle)))); tq *= DRAG_LUG_LOW + (1 - DRAG_LUG_LOW) * u * u * (3 - 2 * u); }
  // electronic speed limiter
  if (s.limiter && !car.reversing && vAbs * 3.6 > s.limiter - 2) tq *= Math.max(0, (s.limiter - vAbs * 3.6) / 2);
  return (dir * tq * ratioOf(car.gear) * s.efficiency) / s.wheelRadius;
}

const tmpG = [0, 0];
const tmpA = [0, 0];
const tmpR = [0, 0, 0, 0];
// a bridge's pier against a car's nose and tail on the ground (moved): the deepest push, its direction in [0], [1], its
// depth in [2] (and returned), what it scrubs in [3]
const PIER_OUT = new Float64Array(4), pierR = [0, 0, 0, 0];
function pierEnds(car, world, y, hwid, hl, fx, fz) {
  PIER_OUT[2] = 0;
  for (let i = 0; i < 2; i++) {
    const k = i === 0 ? 0.6 : -0.6;
    if (world.pierAt(car.x + fx * hl * k, car.z + fz * hl * k, y, hwid + 0.25, pierR) && pierR[2] > PIER_OUT[2]) { PIER_OUT[0] = pierR[0]; PIER_OUT[1] = pierR[1]; PIER_OUT[2] = pierR[2]; PIER_OUT[3] = pierR[3]; }
  }
  return PIER_OUT[2];
}
const tmpT = [], tmpTT = [], tmpBB = [], tmpWV = [0, 0];
const tmpBL = [];
const CAR_TOP = 2.2;            // m over its wheels' level: as high as any car's roof (a box's low side counts above that)
// A car up in the air or on a roof (Martin, 26 Nov 2026: roofs to land on and drive over): from ROOF_HIGH over the
// ground what the distance field, a box or a tree has in its way stops it only where that stands more than
// ROOF_STEP above the car's wheels there, and what it comes down into (a wall between two roofs, the wall of the
// house it drove off) lets it out at ROOF_OUT m/s, not all at once.
const ROOF_HIGH = 1.2, ROOF_STEP = 0.3, ROOF_OUT = 3;
const DECK_HIGH = 2.5;   // a bridge's deck this far over the ground: what the obstacle field has under it is not in the way
// A car on its way up past the edge of a roof flies on over it (Martin, 30 Nov 2026, the steep bank below the house
// on the way from ERM: "if you come from an angle up the wall and brushing the edge of the roof, the car will fly
// freely and will not be blocked"; the house's wall stopped it dead, 18 m/s to 4, a metre or two below the eave):
// a wall is in its way only where it stands higher than the car will have risen in BRUSH_T (at most BRUSH_MAX), its
// raised end counted at its own height. For BRUSH_AIR s after the wheels last left the ground, where they touched the
// roof's edge on the way up. A car below that, or at the top of its flight, meets the wall as before.
const BRUSH_T = 0.15, BRUSH_MAX = 2, BRUSH_AIR = 0.25;
const ROOF_RISE = 1.5;            // the steepest a roof rises under a wheel for it to stay on it (m per m)
const DEEP = 1.5;                  // m a wheel's ground lies below the car's middle's for it to be over a drop, not on a slope
const ROOF_POP = 0.1, ROOF_LIFT = 2.5;   // m a body is put up at once on a roof before it is let up instead, and how fast (m/s)
const tmpW = [0, 0, 0, 0, 0, 0, 0, 0], tmpH = [0, 0, 0, 0], tmpE = [0, 0, 0, 0];
// The grass behind a circuit's kerbs, where the world has it (world.verge: the Audru circuit, src/race/audruverge.js; Martin
// 9 Dec 2026, "if you cut then it is not that beneficial"): each wheel reads its own ground there, [grip share, dip (m), more
// rolling drag] a wheel, FL FR RL RR, and its axle's grip is shared between its two wheels as their load is.
// Each wheel on its own ground without any such grass too, where the world says so (world.wheelGround, src/main.js: every
// city but Tartu and Tallinn; Martin, 14 Dec 2026, of Rapla's kart track: "yes it should be like audru, make this a
// default for future tracks too"): a wheel on the grass has the grass's grip, drag and shake, one on the tarmac the
// tarmac's, and two wheels over the white line cost what they would. Elsewhere the axle's middle speaks for both, as
// always (Tartu's and Tallinn's boards were driven so).
const TUG = new Float64Array(2), VG = new Float64Array(12), WHEEL_F = {}, WHEEL_R = {};
const VG_NONE = Float64Array.of(1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0);     // (no verge: every wheel's grip whole, no dip, no drag)
const VERGE_LT = 1;              // the share of the load the outer wheel takes in a bend: ay / g x cgHeight / track x this
const VERGE_SCRAPE = 0.05;       // drag (x the car's weight) while a low car's floor rides the kerb's top, a wheel down in a dip
// (a wheel's grip on the ground it is on: what spec.grip's wide rubber gives there, as tyreF below)
const tyreOn = (c, wide, looseWide, lg) => (c === 1 ? wide : c === WATER ? looseWide : looseWide * lg);
// an axle's surface from its two wheels' (a: left, b: right; wa the left's share of the load; ga, gb their grip shares, ca, cb
// their extra drag), into o
function wheelPair(a, b, wa, ga, gb, ca, cb, o) {
  const wb = 1 - wa;
  for (const k in a) o[k] = a[k] * wa + b[k] * wb;
  o.mu = a.mu * ga * wa + b.mu * gb * wb;
  o.crr += ca * wa + cb * wb;
  return o;
}
// is (x, z) close enough to a trunk that the distance field there is the trunk's?
function nearTrunk(t, x, z) {
  for (let i = 0; i < t.length; i += 3) {
    const r = t[i + 2] + 0.75, dx = t[i] - x, dz = t[i + 1] - z;
    if (dx * dx + dz * dz < r * r) return true;
  }
  return false;
}

const tmpB = [];
// signed distance from (x, z) to a solid box { x, z, yaw, hx, hz } (local x = (cos yaw, -sin yaw))
function boxDist(b, x, z) {
  const c = Math.cos(b.yaw), sn = Math.sin(b.yaw), px = x - b.x, pz = z - b.z;
  const qx = Math.abs(px * c - pz * sn) - b.hx, qz = Math.abs(px * sn + pz * c) - b.hz;
  return Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qz), 0);
}
// is (x, z) close enough to a thin box that the distance field there is the box's?
function nearBox(list, x, z) {
  for (let i = 0; i < list.length; i++) if (boxDist(list[i], x, z) < 0.5) return true;
  return false;
}
// What a wall that scrubs (a box's or a pier's `scrub`, k; Helsinki Thunder's) takes off the speed along it (vt, m/s, either way) in one step: as
// much as it is leant on (vn, m/s into it, under 0), more the harder it is hit (twice that at WALL_HARD, or its tyres were a slow car's quickest brake), and
// RAIL_RUB m/s/s for each unit of scrub for touching it at all, less of that under WALL_V, or a car set against the wall could not pull away
const WALL_V = 15, WALL_HARD = 8;
const wallScrub = (vt, k, vn, dt) => { const v = Math.abs(vt); return Math.min(v, k * (RAIL_RUB * dt * Math.min(1, v / WALL_V) - vn * (1 - vn / WALL_HARD))) * (vt < 0 ? -1 : 1); };
// A HARD hit on such a wall where the place says `world.wallSwing` (Helsinki Thunder; Martin, 26 Dec 2026: "Make it bounce or spin so the speed drop is
// not so severe, currently it makes the car stop unnaturally quickly without much else happening"). wallScrub alone took all its speed in a tenth of a
// second and laid it along the wall, still. Now a hit takes at once what a lean of SWING_LEAN does; the wall throws the car off (SWING_BACK on top of its
// 0.15) and with that round, its body rocks on its springs (no quicker round than SWING_YAW rad/s), and SWING_OWE of the speed it was spared goes in the next second, OWE_A m/s/s, while it
// slides about: as much as makes the wall no quicker way round a bend and no brake. How much of all that a hit is, 0 to 1: none under SWING_FROM m/s
// into the wall (leaning on it is as it was), whole SWING_SPAN over it.
const SWING_FROM = 2.5, SWING_SPAN = 5, SWING_LEAN = 2.5, SWING_BACK = 0.3, SWING_YAW = 4, SWING_OWE = 0.5, OWE_A = 8, OWE_MOST = 11;
const swingOf = (vn) => Math.max(0, Math.min(1, (vn - SWING_FROM) / SWING_SPAN));
// the hit's own part of it: (px, py) the point of the car's outline that met the wall; gives back what the wall takes at once
function wallSwing(car, vt, k, vn, dt, px, py, hl, hw) {
  const all = wallScrub(vt, k, vn, dt), now = wallScrub(vt, k, Math.max(vn, -SWING_LEAN), dt);
  car.wallOwe = Math.min(OWE_MOST, (car.wallOwe || 0) + SWING_OWE * Math.abs(all - now));
  car.yawRate = Math.max(-SWING_YAW, Math.min(SWING_YAW, car.yawRate));
  if (!(car.time - car.swungAt < 0.35)) { car.swungAt = car.time; tyreThrow(car, 0.8 - vn * 0.8, px, py, hl, hw); }
  return now;
}
// and what it still owes, paid off a step at a time out of whichever way it goes (never under a walking pace)
function payWall(car, dt) {
  const v = Math.sqrt(car.vx * car.vx + car.vy * car.vy), d = Math.min(car.wallOwe, OWE_A * dt), k = v > 3 ? Math.max(0, 1 - d / v) : 1;
  car.wallOwe = v > 3 && !car.airborne ? car.wallOwe - d : Math.max(0, car.wallOwe - 2 * OWE_A * dt);
  car.vx *= k; car.vy *= k;
}
// does another box of the list carry on from the end of b at (ex, ez)?
function joined(list, b, ex, ez) {
  for (let i = 0; i < list.length; i++) if (list[i] !== b && boxDist(list[i], ex, ez) < 0.05) return true;
  return false;
}
// one thin box against the car's body rectangle (half sizes hl, hw; forward f, right r): pushes the car out
// of it with contact() when they overlap
function boxContact(car, b, list, fx, fz, rx, rz, hl, hw, contact) {
  const bc = Math.cos(b.yaw), bs = Math.sin(b.yaw);
  const ux = bc, uz = -bs, vx = bs, vz = bc;                     // the box's own x and z axes
  const dx = car.x - b.x, dz = car.z - b.z;
  if (Math.abs(dx) > hl + hw + b.hx + b.hz || Math.abs(dz) > hl + hw + b.hx + b.hz) return;
  // the four axes: the box's thin side, its ends, the car's sides, the car's bumpers
  let best = Infinity, nx = 0, nz = 0, kind = 0;
  for (let a = 0; a < 4; a++) {
    const ax = a === 0 ? vx : a === 1 ? ux : a === 2 ? rx : fx, az = a === 0 ? vz : a === 1 ? uz : a === 2 ? rz : fz;
    const rc = hl * Math.abs(fx * ax + fz * az) + hw * Math.abs(rx * ax + rz * az);
    const rb = b.hx * Math.abs(ux * ax + uz * az) + b.hz * Math.abs(vx * ax + vz * az);
    const d = dx * ax + dz * az, pen = rc + rb - Math.abs(d);
    if (pen <= 0) return;                                          // apart along this axis: no contact
    // (a box's end only when nothing carries on from it; the car's own axes a little less readily than the
    // box's, so a car flat against a long barrier is pushed straight off it)
    const sg = d >= 0 ? 1 : -1;
    if (a === 1 && joined(list, b, b.x + ux * b.hx * sg, b.z + uz * b.hx * sg)) continue;
    const score = a >= 2 ? pen * 1.05 + 0.005 : pen;
    if (score < best) { best = score; nx = ax * sg; nz = az * sg; kind = a; }
  }
  if (best === Infinity) return;
  // how far along n to push, and where the contact is (the middle of the deepest points)
  let pen, px = 0, pz = 0;
  if (kind < 2) {
    // a box face: the car corners furthest into it
    const bf = b.hx * Math.abs(ux * nx + uz * nz) + b.hz * Math.abs(vx * nx + vz * nz);
    let lo = Infinity, cnt = 0;
    for (let q = 0; q < 4; q++) {
      const ox = fx * (q < 2 ? hl : -hl) + rx * (q % 2 ? hw : -hw), oz = fz * (q < 2 ? hl : -hl) + rz * (q % 2 ? hw : -hw);
      const s = (dx + ox) * nx + (dz + oz) * nz;
      if (s < lo - 0.02) { lo = s; px = ox; pz = oz; cnt = 1; }
      else if (s < lo + 0.02) { px += ox; pz += oz; cnt++; if (s < lo) lo = s; }
    }
    px /= cnt; pz /= cnt;
    pen = bf - lo;
  } else {
    // a car face: the box corners furthest into the car
    const cf = hl * Math.abs(fx * nx + fz * nz) + hw * Math.abs(rx * nx + rz * nz);
    let hi = -Infinity, cnt = 0;
    for (let q = 0; q < 4; q++) {
      const ox = ux * (q < 2 ? b.hx : -b.hx) + vx * (q % 2 ? b.hz : -b.hz), oz = uz * (q < 2 ? b.hx : -b.hx) + vz * (q % 2 ? b.hz : -b.hz);
      // (along n from the car's middle; the box is on the -n side, the car's face there at -cf)
      const s = (b.x + ox - car.x) * nx + (b.z + oz - car.z) * nz;
      if (s > hi + 0.02) { hi = s; px = b.x + ox - car.x; pz = b.z + oz - car.z; cnt = 1; }
      else if (s > hi - 0.02) { px += b.x + ox - car.x; pz += b.z + oz - car.z; cnt++; if (s > hi) hi = s; }
    }
    px /= cnt; pz /= cnt;
    pen = hi + cf;
    // (the contact on the car's face, not inside the car)
    const along = px * nx + pz * nz;
    px -= nx * (along + cf); pz -= nz * (along + cf);
  }
  if (pen > 0) contact(nx, nz, px, pz, pen, b.scrub);
}

// A car in the air with a wheel down to the ground under it (within its springs' droop): each wheel's spring and
// damper, a quarter of the car's, pushes up at that wheel, lifting the body and turning it about its middle; a
// wheel pushed up as far as the body's floor stops there, as the middle's does (FLOOR). Returns the upward
// acceleration; adds to the turning rates. car.landW: each wheel's spring travel a step ago.
function landWheels(car, L, hw, hFL, hFR, hRL, hRR, dt) {
  const cp = Math.cos(car.pitch), cr = Math.cos(car.roll);
  if (cp < 0.6 || cr < 0.6) { landOff(car); return 0; }   // (upside down or on its end: the middle as ever)
  const sp = Math.sin(car.pitch), sr = Math.sin(car.roll), l = L / 2;
  const kp = l * l * PITCH_K, kr = hw * hw * ROLL_K;
  const W = car.landW || (car.landW = new Float64Array(4).fill(NaN)), G = car.landG || (car.landG = new Float64Array(4).fill(NaN));
  const gMax = 1 + 0.5 * Math.hypot(car.vx, car.vy);
  let fy = 0, tp = 0, tr = 0, n = 0;
  for (let i = 0; i < 4; i++) {
    const lx = i < 2 ? l : -l, ly = i & 1 ? hw : -hw;
    const h = i === 0 ? hFL : i === 1 ? hFR : i === 2 ? hRL : hRR, h0 = G[i];
    G[i] = h;
    // (how fast the ground under it rises, as the car goes along a slope: no faster than a slope a car could drive,
    // so a step in it, a kerb or a roof's ridge, is not a throw)
    const vg = h0 === h0 ? Math.max(-gMax, Math.min(gMax, (h - h0) / dt)) : 0;
    const pen = h + STATIC - (car.hy + lx * sp - ly * sr);
    if (pen <= 0) { W[i] = NaN; continue; }
    n++;
    // (closing speed: from the step before, or on the first touch from how the body moves)
    const v = W[i] === W[i] ? (pen - W[i]) / dt : -(car.vyUp + lx * cp * car.pitchRate - ly * cr * car.rollRate);
    if (!car.landOn) { car.landOn = true; car.landT = 0; car.tipped = 0; if (car.airTime > 0.12) car.landed = Math.max(car.landed, v); }
    W[i] = pen;
    const over = pen - STATIC - FLOOR, a = lx * cp, b = -ly * cr;
    if (over > 0) {
      // (down to its floor: that corner stops, the body lifted and turned so it goes no lower; stopped from the
      // body's own fall, and a step in the ground under it, a kerb or a roof's ridge, met at a walking pace)
      const k = 1 / (1 + a * a / kp + b * b / kr), vb = vg - (car.vyUp + a * car.pitchRate + b * car.rollRate);
      if (vb > 0) { const j = vb * k; car.vyUp += j; car.pitchRate += j * a / kp; car.rollRate += j * b / kr; }
      const e = Math.min(over, LAND_PUT * dt) * k;
      car.hy += e; car.pitch += e * a / kp; car.roll += e * b / kr;
    }
    const p = Math.min(pen, STATIC + FLOOR);
    let f = SPRING * p + DAMP * Math.max(-4, Math.min(4, v));
    if (p > BUMP) f += 6 * SPRING * (p - BUMP);
    if (f <= 0) continue;
    f *= 0.25;
    fy += f; tp += f * lx * cp; tr -= f * ly * cr;
  }
  const wheels = n;
  // (the body's ends, its bumpers' lips a little above the wheels' bottoms, nose or tail down far enough to meet the
  // ground before the wheels do: their lower corner stops there too, on the ground under that corner's wheel)
  const lc = sr < 0 ? -car.halfWid : car.halfWid;
  for (let e = 0; e < 2; e++) {
    const le = e === 0 ? car.halfLen : -car.halfLen, g = e === 0 ? (lc < 0 ? hFL : hFR) : (lc < 0 ? hRL : hRR);
    const over = g - (car.hy + LIP * cp + le * sp - lc * sr) - FLOOR;
    if (over <= 0) continue;
    const a = le * cp, b = -lc * cr, k = 1 / (1 + a * a / kp + b * b / kr);
    const v = -(car.vyUp + a * car.pitchRate + b * car.rollRate);
    if (v > 0) { const j = v * k; car.vyUp += j; car.pitchRate += j * a / kp; car.rollRate += j * b / kr; }
    const o = Math.min(over, LAND_PUT * dt) * k;
    car.hy += o; car.pitch += o * a / kp; car.roll += o * b / kr;
    n++;
  }
  if (n === 0) {
    // (off the ground again before it was down on all four: it flies on, turning no faster than it would have
    // leaving the ground on its wheels)
    if (car.landOn) { car.pitchRate = Math.max(-0.7, Math.min(0.7, car.pitchRate)); car.rollRate = Math.max(-0.5, Math.min(0.5, car.rollRate)); }
    landOff(car);
    return 0;
  }
  car.pitchRate += tp / kp * dt;
  car.rollRate += tr / kr * dt;
  car.landN = wheels;
  return fy;
}
// in the air, any of the car down to the ground under it: a wheel hanging on its springs, or a corner of the body's box
// (its floor at the bumpers' lips, its roof), as it lies turned; the ground under each corner is that wheel's
function bodyTouch(car, L, hw, hFL, hFR, hRL, hRR) {
  const sp = Math.sin(car.pitch), sr = Math.sin(car.roll), up = Math.cos(car.pitch) * Math.cos(car.roll);
  const lo = Math.min(LIP * up, (car.spec.height || 1.4) * up);
  for (let i = 0; i < 4; i++) {
    const h = i === 0 ? hFL : i === 1 ? hFR : i === 2 ? hRL : hRR;
    const f = i < 2 ? 1 : -1, r = i & 1 ? 1 : -1;
    if (car.hy + f * (L / 2) * sp - r * hw * sr - STATIC * up <= h) return true;                       // the wheel
    if (car.hy + f * car.halfLen * sp - r * car.halfWid * sr + lo <= h) return true;                  // the body's corner
  }
  return false;
}
function landOff(car) { if (car.landOn) { car.landOn = false; car.landW.fill(NaN); } car.landN = 0; }
// (landWheels not asked this step: the ground it last saw under the wheels is no measure of how fast it rises)
function landStale(car) { const G = car.landG; if (G && G[0] === G[0]) G.fill(NaN); }

// down on all four wheels' springs: the springs at its middle and the body following the ground take over from
// here, as from a level landing (what lean is left is small by then; turned on by the wheels' floors as a rigid
// block, the car would rock nose and tail after a hard landing)
function landDone(car) {
  const W = car.landW;
  return W[0] > 0 && W[1] > 0 && W[2] > 0 && W[3] > 0;
}

// input: { up, down, left, right, handbrake } booleans or 0..1 values, steer optional (-1..1);
// steerDirect: steer is a steering wheel's angle (full lock at +-1) instead of a share of the grip
export function stepCar(car, input, world, dtFrame) {
  // (no time gone by, or less: nothing to do. A step of 0 s divides by it and turns every figure of the car into NaN
  // for good, the speedo reading NaN and the car gone from the picture: a frame the browser ran while the page was
  // hidden, where three's Timer gives 0, 2 Dec 2026)
  if (!(dtFrame > 0)) return;
  // (a world whose opposite lock is another from place to place sets it for where the car is: src/race/ahvlock.js)
  if (world.lockZone) world.lockZone(car.x, car.z);
  stepInner(car, input, world, dtFrame);
  // (whatever else breaks it: the car back where it last was whole, at a stop; carSaved tells the game)
  if (Number.isFinite(car.x + car.z + car.hy + car.vx + car.vy + car.yaw + car.pitch + car.roll + car.vyUp + car.yawRate)) {
    car.goodX = car.x; car.goodZ = car.z; car.goodYaw = car.yaw; car.goodY = car.hy;
  } else saveCar(car);
}

// Every figure of the car that went NaN back to 0, the car stood back at its last whole pose (the spawn's while it has none).
// car.saved counts it, for the game to set the camera and the rest round it (src/main.js) and for the stats.
export function saveCar(car) {
  for (const k in car) { const v = car[k]; if (typeof v === 'number' && !Number.isFinite(v)) car[k] = 0; }
  car.landOn = false; car.landN = 0; car.landW?.fill(NaN); car.landG?.fill(NaN);
  const ok = Number.isFinite(car.goodX);
  resetCar(car, ok ? { x: car.goodX, z: car.goodZ, yaw: car.goodYaw, y: car.goodY + 0.3 } : { x: car.x, z: car.z, yaw: car.yaw, y: car.y });
  car.pull = 0; car.vWas = 0;
  car.saved = (car.saved || 0) + 1;
}

function stepInner(car, input, world, dtFrame) {
  if (car.bonnet) bonnetStep(car);          // (the Focus WRC's bonnet: up after a hard hit, off at speed, src/cars/bonnet.js)
  // (a car that met a wall too fast and too squarely is being thrown over, or lies where it came down: crash.js)
  if (car.crash) {
    crashStep(car, world, dtFrame);
    car.touch = true;                       // (its body lies on the ground, though no tyre is at work)
    if (car.crash.done) standUp(car);
    car.time += dtFrame;
    car.hit *= Math.exp(-dtFrame * 4); car.landed *= Math.exp(-dtFrame * 6);
    if (car.kerbHit) car.kerbHit = 0;
    if (car.jolt) car.jolt *= Math.exp(-dtFrame * 10);
    return;
  }
  // (a car with thrusters, thrust.js: its tank, its BOOST, and a kickflip in flight, which moves the car
  // along its plan instead of on its tyres)
  if (car.rocket && rocketStep(car, input, world, dtFrame, STATIC)) {
    car.touch = !car.airborne;
    car.time += dtFrame;
    car.hit *= Math.exp(-dtFrame * 4); car.landed *= Math.exp(-dtFrame * 6);
    return;
  }
  const n = Math.max(1, Math.ceil(dtFrame / (1 / 240)));
  const dt = dtFrame / n;
  car.touch = false;
  for (let i = 0; i < n && !car.crash; i++) substep(car, input, world, dt);
  car.time += dtFrame;
  car.hit *= Math.exp(-dtFrame * 4);
  car.landed *= Math.exp(-dtFrame * 6);
  if (car.kerbHit) car.kerbHit *= Math.exp(-dtFrame * 8);
  if (car.jolt) car.jolt *= Math.exp(-dtFrame * 10);
  if (car.bite) car.bite = car.bite > 0.01 ? car.bite * Math.exp(-dtFrame * 7) : 0;
}

function substep(car, input, world, dt) {
  const swirl = (car.spec.drive === 'rwd' ? donutSpin && car.spec.id !== 'rocket' : donutAwd && car.spec.drive === 'awd') ? donutLoose(car) : 0;
  car.skidF = car.skidR = car.rubF = car.rubR = 0;
  const s = car.spec;
  // (the Rocket's tank: the gas that has gone is weight the car no longer carries, thrust.js)
  const m = s.mass - (car.gasOut || 0), L = s.wheelbase;
  // (BOOST holds the motors at full power too: a phone's thumb goes from GAS to BOOST)
  const up = car.thrustN > 0 ? 1 : +input.up || 0, down = +input.down || 0;
  // (on its way up from a jump, or just put on a roof's edge on the way: see BRUSH_T)
  if (car.airborne) car.airAt = car.time;
  const rising = car.vyUp > 0 && car.time - (car.airAt ?? -1) < BRUSH_AIR;
  const sinY = Math.sin(car.yaw), cosY = Math.cos(car.yaw);
  const fx = sinY, fz = -cosY;      // forward
  const rx = cosY, rz = sinY;       // right
  const speed = Math.hypot(car.vx, car.vy);

  // ---- arrow-key semantics: up drives forward, down brakes then reverses
  let throttle = 0, brake = 0;
  // Both pedals at once in a rear-driven car under about 30 km/h: a burnout. The brake holds (at a standstill
  // too, where on its own the pedal would select reverse), so a car strong enough to overcome its rear
  // brakes spins its rear tyres while the fronts keep it in place; easing the brake lets it go, pressing
  // again reins it back in. Above 30 km/h both pedals are just braking with the throttle open.
  // (a bus has a sixth of a car's power per tonne: it just strains against its brakes)
  const kmh = Math.abs(car.vx) * 3.6;
  // (a car swung round in a slide can be moving backwards for a moment, and that is still the same burnout:
  // only a car already in reverse, backing up, treats both pedals as reverse and brake; Martin 2026-11-21)
  const burn = s.drive === 'rwd' && up > 0 && down > 0 && (car.vx > -0.6 || !car.reversing) && kmh < 30;
  if (burn && car.reversing) car.reversing = false;
  // (after a burnout the brake held on its own keeps holding until it is let go: reverse goes in only on a
  // fresh press, so lifting off the throttle, or a key that drops out for a moment, never selects R)
  if (burn) car.burnHold = true; else if (!(down > 0)) car.burnHold = false;
  car.burn = burn && (s.ref?.powerKw ?? 100) / s.mass >= 0.03 ? Math.min(1, (30 - kmh) / 10) : 0;
  car.burnT = burn ? (car.burnT || 0) + dt : 0;
  // (from a standstill the brake pedal alone holds the car for REV_WAIT before reverse goes in, as an
  // automatic takes a moment to select R; so brake first, then throttle, is a burnout too, not a reverse)
  // (held on the race grid or the stage's start, car.gridHold: the pedal only brakes, no reverse; Martin 30 Nov, a car
  // on the grid seen going into reverse and back, its nose dipping and rising, read as creeping back and forth)
  car.revWait = !car.reversing && !car.gridHold && down > 0 && up === 0 && car.vx <= 0.6 ? (car.revWait || 0) + dt : 0;
  const lever = car.stick || car.hand;
  if (car.gridHold && car.reversing && !lever) car.reversing = false;
  // (the drag strip's gearbox, car.stick, and the options' MANUAL gearbox, car.hand: the pedal drives whichever way the
  // lever is, the brake only brakes)
  if (lever) {
    car.reversing = !!car.stickRev;
    throttle = up;
    if (down > 0) brake = down;
    // (Martin 2026-12-03: put into first off the throttle, the clutch out at idle, the car moves off at once as a real
    // one does, the idle holding its revs: up to DRAG_CREEP of the throttle while the wheels turn under idle)
    if (car.stick && !car.neutral && !car.reversing && car.gear === 1 && s.engine.type === 'ice' && throttle < DRAG_CREEP && !(down > 0)) {
      const idle = s.engine.idle ?? 750, wr = (Math.abs(car.vx) + (car.slipV || 0)) / s.wheelRadius * s.gears[0] * s.finalDrive * (60 / (2 * Math.PI));
      throttle = Math.max(throttle, DRAG_CREEP * Math.min(1, Math.max(0, (idle * 1.1 - wr) / (0.3 * idle))));
    }
    car.creep = car.stick && !car.neutral && up < DRAG_CREEP;
  } else if (!car.reversing) {
    throttle = up;
    if (down > 0) {
      // (both pedals in a car swung round and sliding backwards faster than a burnout, as a bare donut can, is
      // braking too: it used to be throttle alone for a moment, the F40 at 33 km/h backwards, 2026-11-22)
      if (car.vx > 0.6 || burn || (up > 0 && car.vx < -0.6)) brake = down;
      else if (up === 0) { if (!car.burnHold && !car.gridHold && (car.revWait > REV_WAIT || s.drive !== 'rwd')) car.reversing = true; else brake = down; }
    }
  }
  if (car.reversing && !lever) {
    throttle = down;
    if (up > 0) {
      if (car.vx < -0.6) brake = up;
      else if (down === 0) { car.reversing = false; throttle = 0; }
    }
  }
  if (car.reversing && !lever && down === 0 && up === 0 && Math.abs(car.vx) < 0.2) car.reversing = false;
  // (a burnout's brake is squeezed on rather than stamped: pressed together with the throttle the car jumps
  // forward a little before the fronts take hold, and on the move it comes to a halt gradually, rears
  // smoking; a brake already held when the throttle goes down holds at once)
  // Sliding sideways (out of a donut, say) the squeeze is gentler and slower still, so the car first slides
  // on with the momentum it has, then straightens and comes to a stop (Martin 2026-11-21; at his ask the slide
  // now lasts twice as long, about 4 to 5 s from donut to standstill, a little more or less on a leaning road).
  // (the slow squeeze lasts only while the car still slides: once it has straightened, the rest of the
  // brake comes on at the ordinary pace, so it rolls on a little and stops rather than driving off with
  // the fronts dragging; Martin 2026-11-21)
  const side = Math.min(1, Math.abs(car.vy) * 3.6 / BURN_SLIDE_KMH);
  if (!(down > 0)) car.pedalT = 0;
  else if (!car.pedalT) { car.pedalT = dt; car.pedalV = side; car.pedalB0 = BURN_BITE * (1 - 0.6 * side); car.pedalB = car.pedalB0; }
  else {
    car.pedalT += dt;
    car.pedalV = Math.max(Math.min(1, Math.max(0, Math.abs(car.vy) * 3.6 - 1) / BURN_STRAIGHT_KMH), car.pedalV - dt / BURN_STRAIGHT_T);
    car.pedalB = Math.min(1, car.pedalB + (1 - car.pedalB0) * dt / (BURN_BITE_T + BURN_SLIDE_T * car.pedalV));
  }
  if (car.burn > 0 && down > 0) brake *= car.pedalB;
  // (the last of a slide dies away gradually: while a burnout that began sliding still slides, and for
  // BURN_SETTLE_T after, the tyres hold the car sideways ever more softly the slower it slides sideways, so
  // the sideways drift and the turning fade out over a second or two instead of stopping dead, and on a
  // leaning road the tail can carry on drifting downhill for a long while; the walking-pace damping of
  // sideways motion, which made the end snap straight in a quarter second, is mostly off then too;
  // Martin 2026-11-21)
  if (!(down > 0) || !(car.burn > 0)) car.slideMem = 0;
  else if (car.pedalT === dt) car.slideMem = side;
  else if (!(car.pedalV > 0) || car.pedalB >= 1) car.slideMem = Math.max(0, car.slideMem - dt / BURN_SETTLE_T);
  car.throttle = throttle; car.brake = brake;

  // ---- ground under the wheels
  const hw = s.track / 2;
  const pFLx = car.x + fx * car.a - rx * hw, pFLz = car.z + fz * car.a - rz * hw;
  const pFRx = car.x + fx * car.a + rx * hw, pFRz = car.z + fz * car.a + rz * hw;
  const pRLx = car.x - fx * car.b - rx * hw, pRLz = car.z - fz * car.b - rz * hw;
  const pRRx = car.x - fx * car.b + rx * hw, pRRz = car.z - fz * car.b + rz * hw;
  // (groundAt knows about bridge decks; a plain test world only needs heightAt)
  // (a car tipping over an edge, tip.js, hangs below the top its other wheels stand on: asked from up there)
  const gy = (car.tip ? Math.max(car.hy, car.tip.hS) : car.hy) + 0.4;
  // (a house's roof, where the map has them: each wheel is on the roof it is over, or on what it stood on a step
  // ago as that carries on, sloping as roofs do; not on a higher one whose wall it has come to stand at or under,
  // which would throw the car up as it took its weight. The car's middle likewise, for its floor on a ridge.)
  const roofs = world.roofTop !== undefined;
  const RG = roofs ? car.roofG || (car.roofG = new Float64Array(15).fill(NaN)) : null;
  const gAt = (k, x, z, lx, ly) => {
    if (!roofs) return world.groundAt ? world.groundAt(x, z, gy) : world.heightAt(x, z);
    const o = k * 3, g0 = RG[o];
    const over = gy - 0.4 + lx * Math.sin(car.pitch) - ly * Math.sin(car.roll) + ROOF_STEP;       // the wheel's own height, as the body lies
    const g = world.groundAt(x, z, gy, g0 !== g0 ? gy + 1.1 : Math.max(over, g0 + ROOF_STEP + ROOF_RISE * Math.hypot(x - RG[o + 1], z - RG[o + 2])));
    RG[o] = g; RG[o + 1] = x; RG[o + 2] = z;
    return g;
  };
  if (roofs) { world.onRoof = false; world.topHit = null; }
  let hFL = gAt(0, pFLx, pFLz, car.a, -hw);
  let hFR = gAt(1, pFRx, pFRz, car.a, hw);
  let hRL = gAt(2, pRLx, pRLz, -car.b, -hw);
  let hRR = gAt(3, pRRx, pRRz, -car.b, hw);
  // (behind a circuit's kerbs each wheel finds its own dip: VG above)
  const verge = world.verge && !car.tip && !car.onHigh ? world.verge : null;
  const eachWheel = verge !== null || (world.wheelGround === true && !car.tip && !car.onHigh);
  if (verge) {
    const go = Math.sqrt(car.vx * car.vx + car.vy * car.vy);
    verge.at(pFLx, pFLz, VG, 0, go); verge.at(pFRx, pFRz, VG, 3, go); verge.at(pRLx, pRLz, VG, 6, go); verge.at(pRRx, pRRz, VG, 9, go);
    hFL -= VG[1]; hFR -= VG[4]; hRL -= VG[7]; hRR -= VG[10];
  }
  const onRoof = roofs && world.onRoof;        // (a wheel is on a house's roof, however low)
  car.onTop = roofs ? world.topHit : null;     // (or on another vehicle's top: src/cars/tops.js, it carries the car)
  // stones under the wheels (src/cars/stones.js): each wheel stands as high as a tyre rolls up them
  let stn = null;
  if (world.stonesNear && (car.stone || world.stoneCount)) {
    tmpW[0] = pFLx; tmpW[1] = pFLz; tmpW[2] = pFRx; tmpW[3] = pFRz; tmpW[4] = pRLx; tmpW[5] = pRLz; tmpW[6] = pRRx; tmpW[7] = pRRz;
    stn = stoneWheels(car, world, s, fx, fz, rx, rz, tmpW, dt);
    if (stn) { hFL += stn.lift[0]; hFR += stn.lift[1]; hRL += stn.lift[2]; hRR += stn.lift[3]; }
  }
  // an edge under a car (tip.js; fast, only a little): the wheels still on top carry it and the end that hangs tips down, where
  // the mean of the four would have the whole car fall at once. Looked at only when the ground under the wheels
  // differs by more than any road's does.
  let tip = null;
  if (car.tip || Math.max(hFL, hFR, hRL, hRR) - Math.min(hFL, hFR, hRL, hRR) > HANG) {
    tmpE[0] = hFL; tmpE[1] = hFR; tmpE[2] = hRL; tmpE[3] = hRR;
    if (!car.tip && !car.tipped) {
      // (coming down onto an edge, an end or a side of the car over the drop: the wheels over the top have landed
      // when the body is down to them, though the mean of the four is still far below)
      const landing = car.airborne && car.vyUp <= 0 && car.hy <= Math.max(hFL, hFR, hRL, hRR) + STATIC;
      edgeStart(car, world, tmpE, fx, fz, rx, rz, gy, landing);
      if (car.tip && landing) {
        if (car.airTime > 0.12) car.landed = Math.max(car.landed, -car.vyUp);
        car.airborne = false; car.airTime = 0; car.tipped = 0;
      }
    }
    if (car.tip) tip = edgeStep(car, world, tmpE, fx, fz, rx, rz, dt);
    else { hFL = tmpE[0]; hFR = tmpE[1]; hRL = tmpE[2]; hRR = tmpE[3]; }      // (one wheel alone over an edge)
  }
  // (the car's middle: asked only up on a roof, or with a wheel over a drop)
  const deep = roofs && (onRoof || car.onHigh) && !tip && !car.inWater && Math.max(hFL, hFR, hRL, hRR) - Math.min(hFL, hFR, hRL, hRR) > DEEP;
  if (!car.onHigh && !deep && RG) RG[12] = NaN;
  const hMid = (car.onHigh || deep) && !car.inWater ? gAt(4, car.x + fx * (car.a - L / 2), car.z + fz * (car.a - L / 2), car.a - L / 2, 0) : 0;
  if (deep) {
    // wheels over a drop no car stands across, or over a roof far above the rest of the car, and no tipping begun
    // (too fast for it, or the body lying otherwise): the car is on what its middle is on, as if that carried on
    // under those wheels, where the mean of the four would stand it on its end over the edge, or in the air
    // half way up a wall
    // (with two wheels at least where the middle is: a car come down across a step between two roofs, its middle
    // under the higher one and three wheels on them, is on its wheels)
    tmpH[0] = hFL; tmpH[1] = hFR; tmpH[2] = hRL; tmpH[3] = hRR;
    let n = 0;
    for (let i = 0; i < 4; i++) {
      const o = tmpH[3 - i];                    // (the wheel across the middle: this one is its mirror)
      if (Math.abs(tmpH[i] - hMid) <= DEEP) { tmpE[i] = tmpH[i]; n++; } else tmpE[i] = Math.abs(o - hMid) <= DEEP ? 2 * hMid - o : hMid;
    }
    if (n >= 2) { hFL = tmpE[0]; hFR = tmpE[1]; hRL = tmpE[2]; hRR = tmpE[3]; }
  }
  let groundY = tip ? tip.y : (hFL + hFR + hRL + hRR) / 4;
  // (up on a roof: the car's floor lies on a ridge that is between its wheels, it does not sink through it, tipping
  // over an edge on its far side or not)
  if (car.onHigh && !car.inWater && hMid - CLEAR > groundY) groundY = hMid - CLEAR;
  car.groundPitch = tip ? tip.gp : Math.atan2((hFL + hFR - hRL - hRR) / 2, L);       // nose-up positive
  car.groundRoll = tip ? tip.gr : Math.atan2((hFL + hRL - hFR - hRR) / 2, s.track);   // left side high -> rolls right
  const surfF = world.surfaceAt(car.x + fx * car.a, car.z + fz * car.a, gy);
  const surfR = world.surfaceAt(car.x - fx * car.b, car.z - fz * car.b, gy);
  const table = car.tyres === 'gravel' ? SURF_G : SURF;
  let sf = table[surfF] || table[0], sr = table[surfR] || table[0];
  // (each wheel on its own ground, world.wheelGround or behind a circuit's kerbs: the outer one of a bend carries more of
  // the axle, as the body leans its weight onto it)
  let cFL = surfF, cFR = surfF, cRL = surfR, cRR = surfR, wLeft = 0.5;
  car.scrape = 0;
  if (eachWheel) {
    const vg = verge ? VG : VG_NONE;
    wLeft = 0.5 + Math.max(-0.4, Math.min(0.4, VERGE_LT * (car.ay / G) * (s.cgHeight ?? 0.5) / s.track));
    cFL = world.surfaceAt(pFLx, pFLz, gy); cFR = world.surfaceAt(pFRx, pFRz, gy); cRL = world.surfaceAt(pRLx, pRLz, gy); cRR = world.surfaceAt(pRRx, pRRz, gy);
    // (all four on one kind of ground, as nearly always: nothing to share out)
    if (verge || cFL !== cFR || cFL !== surfF) sf = wheelPair(table[cFL] || table[0], table[cFR] || table[0], wLeft, vg[0], vg[3], vg[2], vg[5], WHEEL_F);
    if (verge || cRL !== cRR || cRL !== surfR) sr = wheelPair(table[cRL] || table[0], table[cRR] || table[0], wLeft, vg[6], vg[9], vg[8], vg[11], WHEEL_R);
    if (verge && !verge.soft) {
      // (a low car's floor on the kerb's top while a wheel is down in a dip beside it: from 4 cm, all of it by 7; not in loose sand, src/world/riga/biksand.js)
      const low = Math.min(1, Math.max(0, (0.56 - (s.cgHeight ?? 0.5)) / 0.1));
      car.scrape = low * Math.min(1, Math.max(0, (Math.max(VG[1], VG[4], VG[7], VG[10]) - 0.04) / 0.03));
    }
  }
  car.surface = world.surfaceAt(car.x, car.z, gy);
  // a softer edge between gravel and what is beside it, where the world gives one (the Raadi stage)
  if (world.gravelAt) {
    sf = gravelEdge(world, car.x + fx * car.a, car.z + fz * car.a, surfF, sf, EDGE_F, table);
    sr = gravelEdge(world, car.x - fx * car.b, car.z - fz * car.b, surfR, sr, EDGE_R, table);
    if ((car.surface !== 1 || world.gravelOverPaved) && car.surface !== WATER && world.gravelAt(car.x, car.z) > 0.5) car.surface = 2;
  }

  // ---- water
  const wl = world.waterLevelAt ? world.waterLevelAt(car.x, car.z) : world.meta.riverLevel;
  const depth = car.surface === WATER ? wl - groundY : 0;
  if (!car.inWater && depth > 0.55 && car.hy < wl + 0.4) { car.inWater = true; car.waterTime = 0; car.waterLevel = wl; car.swimIdle = 0; car.waterIn = Math.max(0, -(car.vyUp || 0)); }
  // (a Rocket pushing its way out, swim.js, keeps to the bed until its driven rear wheels are past the water's edge:
  // the shallows' mud would hold it on the bank)
  // (and on land lower than the water beside it, a meadow by the river, it is out once all of it is on land)
  const ashore = car.inWater && car.rocket && car.swimIdle === 0 && swims(car, input) ? (car.surface !== WATER && surfR !== WATER ? 1 : -1) : 0;
  if (car.inWater && ((car.surface === WATER ? wl - groundY : wl - groundY + 0.25) < 0.35 ? ashore >= 0 : ashore > 0)) {
    // washed or jumped out onto land: drive on from here
    car.inWater = false; car.sunk = false; car.waterTime = 0; car.tipped = 0;
    car.hy = car.y = Math.max(car.y, groundY); car.vyUp = 0; car.lastGround = null;
  }
  if (car.inWater) {
    car.waterTime += dt;
    const k = Math.exp(-dt * 1.6);
    car.vx *= k; car.vy *= k; car.yawRate *= Math.exp(-dt * 2.5);
    // weak push from the last of the wheelspin, river current
    const still = Math.max(0, 1 - car.waterTime / 2.5);
    car.vx += (up - down) * 1.2 * still * dt;
    // (the Rocket: its nozzles and fans still work, swim.js, and it keeps to the bed up the bank)
    const sw = car.rocket && swims(car, input), floorY = sw ? Math.max(world.heightAt(car.x, car.z) + 0.05, groundY) : 0;
    const pushed = sw && swim(car, input, world, dt, m, floorY, fx, fz, rx, rz);
    const wxv = car.vx * fx + car.vy * rx + 0.08 * dt * 60 * 0.02, wzv = car.vx * fz + car.vy * rz + 0.3 * dt * 60 * 0.02;
    car.x += wxv * dt; car.z += wzv * dt;
    car.yaw += car.yawRate * dt;
    // float for a moment, then go down nose first
    const floatY = car.waterLevel - 0.45;
    const bedY = world.heightAt(car.x, car.z) + 0.05;
    const sinkStart = 1.8;
    let targetY = floatY;
    if (car.waterTime > sinkStart) targetY = Math.max(bedY, floatY - (car.waterTime - sinkStart) * 0.55);
    car.y += (targetY - car.y) * Math.min(1, dt * 4);
    const going = car.waterTime > sinkStart && car.y > bedY + 0.15;
    const tp = going ? -0.32 : (car.y <= bedY + 0.2 ? car.groundPitch : -0.05);
    car.pitch += (tp - car.pitch) * Math.min(1, dt * 1.5);
    car.roll += (Math.sin(car.waterTime * 1.7) * 0.05 * (going ? 1 : 0.4) - car.roll) * Math.min(1, dt * 2);
    car.rpm *= Math.exp(-dt * 3);
    car.wheelSpin += (car.vx / s.wheelRadius) * dt;
    car.wheelSpinF = car.wheelSpinR = car.wheelSpin; car.slipV = car.slipVF = car.slipVR = 0; car.spin = 0;
    car.steer *= Math.exp(-dt * 3);
    if (sw) {
      swimFloor(car, Math.max(bedY, groundY), dt);
      if (pushed) car.sunk = false;
      else if (!car.sunk && swimSunk(car) && car.waterTime > sinkStart + 0.8) car.sunk = true;
    } else {
      if (!car.sunk && car.y <= Math.max(bedY + 0.2, car.waterLevel - 1.3) + 0.01 && car.waterTime > sinkStart + 0.8) car.sunk = true;
      if (!car.sunk && car.waterTime > 9) car.sunk = true;
    }
    car.ax = 0; car.ay = 0; car.ayLean = 0;
    car.hy = car.y; car.vyUp = 0; car.lastGround = null; car.load = 1; car.airborne = false; car.airTime = 0;
    return;
  }

  // ---- heave: the body rides the ground on its springs and flies when the ground drops away
  // faster than it can fall
  // (a car that went over an edge nose first, tip.js, comes down on its nose, not through the ground up to its
  // wheels: the ground is that much higher for it while it leans)
  // (only on ground that is a slope a car stands on: with its wheels on two levels, on a roof's edge, there is no such ground to lean against)
  // (not a fast car's small dip, TIP_SMALL: that comes down on its wheels as from any jump)
  const dipOnly = car.tipped === TIPPED && Math.abs(car.pitch) < TIP_SMALL && Math.abs(car.roll) < TIP_SMALL;
  let restY = car.tipped && !dipOnly && Math.abs(car.groundPitch) < 0.7 && Math.abs(car.groundRoll) < 0.7 ? groundY + Math.max(0, car.halfLen * Math.abs(Math.sin(car.pitch - car.groundPitch)) + car.halfWid * Math.abs(Math.sin(car.roll - car.groundRoll)) - LEAN_FREE) : groundY;
  // (up among roofs the ground under a car can be another all at once: a wheel past a dormer, the end of a tip
  // over an edge, levels a step apart. The body is let up to it at ROOF_LIFT, not put there; at pace a roof
  // rising under the car is not that)
  if ((onRoof || car.onHigh) && !tip && !car.inWater) {
    const put = restY - FLOOR - car.hy - ROOF_POP - ROOF_RISE * Math.hypot(car.vx, car.vy) * dt;
    car.rise = Math.max(put, (car.rise || 0) - ROOF_LIFT * dt, 0);
    restY -= car.rise;
  } else car.rise = 0;
  const vGround = car.lastGround === null ? 0 : (restY - car.lastGround) / dt;
  car.lastGround = restY;
  const comp = restY + STATIC - car.hy;     // spring travel in use; below zero the wheels hang clear
  let lift = 0;                               // upward acceleration from the suspension
  if (tip) {
    // (tipping over an edge: the body lies as the wheels on top and the edge hold it, the springs at rest)
    // (the wheels on top hold the body up, they do not pull it down: where the line they give falls away under a
    // body going faster than gravity would take it, over a sharp crest at speed where the car was still climbing, the
    // body flies on as it left, FLY_GAP. Held to the line, a car thrown up the last of a steep hill at 100 km/h went
    // over the top 4 m/s up and was carried down the far side on its rear wheels, nose up: Pärnu, 6 Dec 2026)
    const y0 = car.hy, v0 = car.vyUp;
    const vFree = v0 - G * dt, yFree = y0 + vFree * dt;
    // (rising, or its carrying wheels gone over the top as well; a car tipping slowly off a roof's edge is neither and
    // goes on as before)
    const rising = v0 > FLY_V || car.tip.over;
    if (rising && yFree > groundY + FLY_GAP) {
      edgeFly(car); tip = null;              // (and gravity alone moves it, below)
      car.airborne = true; car.airTime = dt;
    } else {
      landOff(car); landStale(car);
      if (rising && yFree >= groundY) { car.hy = yFree; car.vyUp = vFree; }
      else {
        car.hy = y0 + (groundY - y0) * Math.min(1, dt * 40);
        if (rising) car.hy = Math.max(car.hy, yFree);
        // (the line lifts the body no faster than it was already rising, or 4 m/s: a step in it is no throw)
        car.vyUp = Math.max(-12, Math.min(Math.max(4, v0), (car.hy - y0) / dt));
      }
      lift = G;
      car.airborne = false; car.airTime = 0;
    }
  } else if (car.landOn || (comp <= 0 && car.airborne && car.airTime > LAND_AIR && (!car.tipped || dipOnly))) {
    // (coming down leaning, nose, tail or a side first: the wheels nearest the ground meet it first, their springs
    // hold that end up and turn the body down onto the others, landWheels; once it is down on all four the middle's
    // springs take over, as on a level landing. Not tipping over an edge, tip.js, which lands as it does, nor upside
    // down.)
    lift = landWheels(car, L, hw, hFL, hFR, hRL, hRR, dt);
    // (on the ground once its middle is down, or three wheels are: on ground twisted under it, the side of a car
    // below, its middle can stay over the mean of the four)
    if (car.landOn) car.landT = (car.landT || 0) + dt;
    if (comp > 0 || car.landN >= 3) {
      if (car.airborne) {
        if (car.airTime > 0.12) car.landed = Math.max(car.landed, Math.min(vGround, 0) - car.vyUp);
        car.airborne = false; car.airTime = 0;
        if (Math.abs(car.roll) > Math.PI) car.roll = Math.atan2(Math.sin(car.roll), Math.cos(car.roll));
      }
      if (landDone(car)) landOff(car);
    } else { car.airborne = true; car.airTime += dt; }
    if (car.landOn && car.landT > LAND_MAX) landOff(car);
  } else if (comp > 0) {
    landStale(car);
    // (a kerb or the lip of a deck is a step in the ground: the damper only sees so much of it)
    lift = SPRING * comp + DAMP * Math.max(-4, Math.min(4, vGround - car.vyUp));
    if (comp > BUMP) lift += 6 * SPRING * (comp - BUMP);
    if (lift < 0) lift = 0;
    if (car.airborne) {
      if (car.airTime > 0.12) car.landed = Math.max(car.landed, Math.min(vGround, 0) - car.vyUp);
      car.airborne = false; car.airTime = 0;
      // (a body that turned over in the air, a Rocket let go of in its roll: it rights itself the short way round)
      if (Math.abs(car.roll) > Math.PI) car.roll = Math.atan2(Math.sin(car.roll), Math.cos(car.roll));
    }
  } else {
    car.airborne = true; car.airTime += dt;
    landStale(car);
  }
  if (!tip) {
    car.vyUp += (lift - G) * dt;
    car.hy += car.vyUp * dt;
    // (coming down leaning, landWheels has each wheel's floor instead: the middle's would stop the body without
    // turning it)
    if (car.hy < restY - FLOOR && !car.landOn) { car.hy = restY - FLOOR; if (car.vyUp < 0) car.vyUp = 0; }
  }
  // (anything of the car on the ground, in the air too: a wheel, or the body's nose, tail, side or roof come down first;
  // the ERM jump's landing is taken there, src/world/ermjump.js, Martin 2 Dec 2026)
  if (!car.touch) car.touch = !car.airborne || car.landOn || bodyTouch(car, L, hw, hFL, hFR, hRL, hRR);
  // (stepCar clears it before its substeps: a touch in any of them counts for the frame)
  // weight on the tyres: light over a crest, heavy in a dip, none in the air
  if (car.airborne) car.load = 0;
  else car.load += (Math.min(2.5, lift / G) - car.load) * Math.min(1, dt * 40);
  const load = car.load;

  // ---- steering: fast at parking speeds, limited near the grip limit when quick
  const steerIn = input.steer !== undefined ? input.steer : (+input.right || 0) - (+input.left || 0);
  const maxLock = 0.6;
  const vS = Math.max(Math.abs(car.vx), 1);
  // (suction fans, spec.fanDown: that much more weight on the tyres, so that much more lock at speed; none of it
  // with the fans switched off, car.fanOff: Martin 25 Nov, the fan icon is a switch)
  let fanN = s.fanDown && !car.fanOff ? s.fanDown : 0;
  // (s.fanLaunch: floored with the wheel straight and the car rolling straight, the fans suck this many times harder
  // up to LAUNCH_FAN_KMH, back to their own by 20 km/h more; the wheel turned the least bit or the tail out and they
  // are back at once, so the car steps out as ever. The Rocket, Martin 27 Nov: "if you add for straight line launch a
  // lot more suction from the fans up to lets say 40kmh": its rear tyres then hold enough for 1.7 s to 100 with a
  // foot of rollout, as Tesla times it, 1.9 s from a standstill, and still spin up a little)
  if (s.fanLaunch && fanN) {
    const v = Math.hypot(car.vx, car.vy) * 3.6, slip = Math.abs(Math.atan2(car.vy, Math.max(Math.abs(car.vx), 1)));
    const want = (car.throttle || 0) >= 0.5 && !car.burn && !(car.brake > 0) && !(+input.handbrake) ? Math.min(1, Math.max(0, 1 - (v - LAUNCH_FAN_KMH) / 20)) * Math.min(1, Math.max(0, 1 - (Math.abs(steerIn) - LAUNCH_FAN_STEER[0]) / (LAUNCH_FAN_STEER[1] - LAUNCH_FAN_STEER[0]))) * Math.min(1, Math.max(0, 1 - (slip - LAUNCH_FAN_SLIP[0]) / (LAUNCH_FAN_SLIP[1] - LAUNCH_FAN_SLIP[0]))) : 0;
    car.fanLaunchK = (car.fanLaunchK ?? 0) + (want - (car.fanLaunchK ?? 0)) * Math.min(1, dt * 8);
    fanN *= 1 + (s.fanLaunch - 1) * car.fanLaunchK;
  }
  // (each axle's share of the suction by the ground under it: FAN_LOOSE)
  if (fanN) {
    const k = Math.min(1, dt * FAN_SEAL_RATE);
    car.sealF = (car.sealF ?? 1) + ((surfF === 1 ? 1 : FAN_LOOSE) - (car.sealF ?? 1)) * k;
    car.sealR = (car.sealR ?? 1) + ((surfR === 1 ? 1 : FAN_LOOSE) - (car.sealR ?? 1)) * k;
  }
  let fanF = fanN * (car.sealF ?? 1) * (car.b / L), fanR = fanN * (car.sealR ?? 1) * (car.a / L);
  // (wings and floor, spec.aeroDown [N per (m/s)^2]: downforce growing with the square of the speed, split as the weight; the
  // GT3 RS's 860 kg at 285 km/h, 6 Dec 2026)
  if (s.aeroDown) { const d = s.aeroDown * car.vx * car.vx; fanF += d * (car.b / L); fanR += d * (car.a / L); }
  const fanK = 1 + (fanF + fanR) / (m * G);
  // (spec.lockG: the lateral g the steering's limit allows, 1.25 unless a car's tyres hold more: the GT3 RS's x 1.1 with
  // its grip, Martin 6 Dec 2026)
  const gripLock = Math.atan(((s.lockG ?? 1.25) * fanK * G * L) / (vS * vS));
  const lock = Math.min(maxLock, gripLock);
  // In a slide the front wheels need the slide angle on top of the usual lock
  // to point where the car is going, so the limit is centred on that angle;
  // and like a real steering wheel let go of, a released wheel casters most
  // of the way towards it.
  const sliding = Math.max(0, Math.min(1, (Math.abs(car.slipR || 0) - 0.1) / 0.1));
  const align = sliding > 0 && car.vx > 2 ? sliding * Math.atan2(car.vy + car.a * car.yawRate, car.vx) : 0;
  // Steering against the slide gets the full angle, so opposite lock reaches
  // far enough to catch it. Holding the wheel into the turn is the driver
  // asking for the slide, so the wheels mostly stay where they are put.
  // (a controller's stick or wheel moves off centre gradually, so the caster fades out over the first
  // quarter of its travel instead of switching off; keys are 0 or 1 and see no change)
  const held = Math.min(1, Math.abs(steerIn) / 0.25);
  let holdFollow = HOLD_FOLLOW;
  if (turnInHigh) {
    // (how long the wheel has been held into the slide, and how quickly it is to give way: slowly if the slide
    // began under a wheel already held in, quicker if the driver has just switched into it)
    const into = steerIn * align < 0;
    if (!into) { car.giveT = 0; car.giveDur = sliding > 0 ? TURNIN_SWAP_T : TURNIN_HOLD_T; }
    else car.giveT = (car.giveT || 0) + dt;
    holdFollow = CASTER + (TURNIN_END - CASTER) * Math.min(1, (car.giveT || 0) / (car.giveDur || TURNIN_HOLD_T));
  }
  const follow = CASTER + ((steerIn * align < 0 ? holdFollow : 1) - CASTER) * held;
  let lockIn = lock;
  if (inwardOn && !input.steerDirect) {
    // (held the same way and not countersteering: after INWARD_WAIT the lock grows from the grip limit to full)
    const dirIn = Math.sign(steerIn);
    // (a moment of the tail stepping the other way only eases it back, rather than starting the wait again)
    if (Math.abs(steerIn) < 0.9 || dirIn !== car.inDir) car.inT = 0;
    // (steering against the way the car rotates is catching a slide: that eases it back. Judged by the rotation, not
    // the slide angle: in a tight floored turn at full lock the front axle's path points into the turn as well,
    // which read as countersteering and halved the lock at 40 km/h, Martin's bZ4X plot 2026-11-22)
    else car.inT = Math.max(0, (car.inT || 0) + (steerIn * car.yawRate < -0.1 ? -2 * dt : dt));
    car.inDir = dirIn;
    lockIn = lock + Math.max(0, Math.min(maxLock, inwardCap(Math.abs(car.vx) * 3.6)) - lock) * Math.min(1, Math.max(0, (car.inT - INWARD_WAIT) / INWARD_T));
  }
  // Catching a slide: held opposite lock points the wheels past the direction
  // of travel, and once the tail swings back that extra lock keeps rotating
  // the car, flinging it into a slide the other way (a tank-slapper). A driver
  // unwinds the wheel as the tail comes back. Here the opposite lock eases off
  // when the rear slip angle is on course to pass zero within CATCH_T, and
  // stays eased for a moment afterwards while the same key is still held.
  const sR = car.slipR || 0, dsR = (sR - (car.slipRPrev ?? sR)) / dt;
  car.slipRPrev = sR;
  let over = 0;
  if (steerIn !== 0 && steerIn * align > 0 && Math.abs(sR) > 0.03) {
    const pred = sR + dsR * CATCH_T;
    if (pred * sR < 0) over = Math.min(1, -pred / sR);
    car.csDir = Math.sign(steerIn);
  }
  if (steerIn === 0 || Math.sign(steerIn) !== car.csDir) car.csHold = 0;
  else car.csHold = Math.max(over, car.csHold - dt * 1.5);
  // (but not while the driver is flicking the car from one side to the other on spinning rear wheels at
  // low speed: in a figure eight the swing through the middle is wanted, and unwinding the wheel there cut
  // the slide for a moment before it carried on, Martin 2026-11-21. Above about 45 km/h, or off the
  // throttle, the help is as before.)
  const flick = (throttle > 0.5 ? Math.min(1, Math.max(0, (car.slipVR - 2) / 3)) : 0) * Math.min(1, Math.max(0, (CATCH_FLICK_KMH + 5 - speed * 3.6) / 10));
  const catchK = car.csHold * (1 - flick);
  const ease = 1 - CATCH * catchK;
  // As soon as the slide shows signs of coming back (the rear slip angle shrinking), the steering's
  // own share of the opposite lock backs off, so a recovering car is not flung the other way: the
  // driver catches the exit by winding the wheel back and adding throttle.
  const back = sR * dsR < 0 && Math.abs(sR) > 0.04 ? Math.min(1, (-dsR * Math.sign(sR) - 0.1) / 0.5) : 0;
  car.recov = back > (car.recov || 0) ? car.recov + (back - car.recov) * Math.min(1, dt * 25) : Math.max(0, (car.recov || 0) - dt * 2.5);
  const auto = 1 - RECOVER * car.recov;
  // (world.oppLock, rad: where the world says so the wheels turn that far against a slide, past maxLock; into a turn
  // and with no slide they stop at maxLock as everywhere. Rapla's kart track, src/main.js: Martin 14 Dec 2026, "a
  // rapla-only change for allowing just a otuch more steering angle aswell for opposite lock". Only the lock against
  // the slide grows, so nothing changes for a car that grips: it is there when the tail is further out than maxLock
  // can point the wheels along the car's way, which until then was a spin.)
  // (a rear-drive car's own, world.oppLockRwd, where the world gives one: Martin 19 Dec 2026, "more steering lock for
  // rwd cars for drift")
  // (and a powerful one's, world.oppLockHot from world.hotKw kW a tonne: Martin 20 Dec 2026, of Rapla's kart track,
  // "perhaps 15 more degrees of oppostie lock for higher power rwd cars")
  const rwd = s.drive === 'rwd';
  const hot = rwd && world.oppLockHot > 0 && (s.engine.maxPowerKw ?? s.ref?.powerKw ?? 0) / s.mass * 1000 >= world.hotKw;
  const opp = hot ? world.oppLockHot : rwd && world.oppLockRwd > 0 ? world.oppLockRwd : world.oppLock;
  const oppMax = opp > maxLock ? maxLock + (opp - maxLock) * sliding : maxLock;
  const capLock = (t) => { const m = t * align > 0 ? oppMax : maxLock; return Math.max(-m, Math.min(m, t)); };
  let target = capLock((steerIn * lockIn + align * follow * auto) * ease);
  // (?inward=1, key held into the turn: the slide-following part never takes the wheels past the drawn ceiling either;
  // in a tight floored turn it had topped them out at full lock, 0.6 deg over the line at 31-40 km/h)
  if (inwardOn && !input.steerDirect && Math.abs(steerIn) >= 0.9 && Math.sign(target) === Math.sign(steerIn) && steerIn * car.yawRate >= -0.1)
    target = Math.sign(target) * Math.min(Math.abs(target), Math.max(lock, inwardCap(Math.abs(car.vx) * 3.6)));
  // (unwinding is quick: in a slide the wheel spins back through your hands)
  let rate = ((2.6 - 0.9 * held) * Math.max(lock, 0.08) + 0.25) * (1 + 2 * catchK);
  // (?inward=1: the wheels wound in past the grip lock come back as quickly as from a normal full lock: the
  // unwinding speed is that of full lock at a crawl, not the slower one of the speed's grip lock, Martin 2026-11-22)
  if (inwardOn && Math.abs(target) < Math.abs(car.steer)) rate = Math.max(rate, INWARD_BACK * ((2.6 - 0.9 * held) * maxLock + 0.25) * (1 + 2 * catchK));
  if (input.steerDirect) {
    // A steering wheel: the front wheels follow its angle (about 13:1 over a wheel calibrated stop to
    // stop), with a little of the slide's caster since the wheel cannot push back, and kept within a
    // little past the grip limit around the slide so a quick turn at speed cannot tip the car over.
    const want = steerIn * maxLock + align * CASTER * 0.5 * (1 - held);
    // (a wheel's own stops stay where they are: only the slide's share of the lock may pass them, world.oppLock)
    target = capLock(Math.max(align - lock * 1.15, Math.min(align + lock * 1.15, Math.max(-maxLock, Math.min(maxLock, steerIn * maxLock)) + (want - steerIn * maxLock))));
    rate = 7;
  }
  // (world.oppRate, rad/s, where the world gives one: how fast the wheels may turn against a slide on keys, buttons and a
  // pad. On keys they come round at some 22 degrees a second at 90 km/h and over, while a powerful car's tail goes out at 65:
  // that and not the lock is where a fast slide is lost. In Ahvenisto's stadium area, src/race/ahvlock.js,
  // 23 Dec 2026. world.oppFrom, rad: only once the rears slide that far, whole at twice that, so a key tapped against a
  // small slide on a quick lap turns the wheels as it always did)
  else if (world.oppRate > 0 && sliding > 0 && target * align > 0 && Math.abs(target) > (car.steer * align > 0 ? Math.abs(car.steer) : 0)) rate = Math.max(rate, world.oppRate * (world.oppFrom > 0 ? Math.max(0, Math.min(1, Math.abs(car.slipR) / world.oppFrom - 1)) : sliding));
  const ds = target - car.steer;
  car.steer += Math.sign(ds) * Math.min(Math.abs(ds), rate * dt);
  const sd = Math.sin(car.steer), cd = Math.cos(car.steer);

  // ---- vertical loads with longitudinal transfer
  // (a thruster's push goes through the body, not the tyres, and shifts no weight)
  const transfer = ((m * car.ax - (car.thrustN || 0)) * s.cgHeight) / L;
  // (in the air a trace of load is kept so nothing below divides by zero)
  const tl = Math.max(load, 1e-4);
  // (suction fans press the car down while it is near the road; they add no mass)
  const near = Math.min(1, load * 4);
  const fzF = Math.max(0.1 * m * G, (m * G * car.b) / L - transfer) * tl + fanF * near;
  const fzR = Math.max(0.1 * m * G, (m * G * car.a) / L + transfer) * tl + fanR * near;

  // ---- slip angles
  const v0 = 2.0;
  const vLatF = -car.vx * sd + (car.vy + car.a * car.yawRate) * cd;
  const vLonF = car.vx * cd + (car.vy + car.a * car.yawRate) * sd;
  const vLatR = car.vy - car.b * car.yawRate;
  const slipF = Math.atan2(vLatF, Math.max(Math.abs(vLonF), v0));
  const slipR = Math.atan2(vLatR, Math.max(Math.abs(car.vx), v0));
  car.slipR = slipR;

  // ---- longitudinal forces
  const dir = car.reversing ? -1 : 1;
  const hb = +input.handbrake || 0;
  const drivenF = s.drive !== 'rwd', drivenR = s.drive !== 'fwd';
  // (wide performance tyres: spec.grip scales every surface; on gravel tyres only a lower figure stays,
  // the bus's hard rubber, since every car gets the same kind of gravel tyre)
  // Wide performance rubber only helps on paving: on loose ground and grass it floats on top instead of
  // digging in, so it slips more than a narrow road tyre (WIDE_LOOSE of the extra grip is lost, not gained;
  // Martin 2026-11-23). Hard tyres (grip under 1, the bus) are as poor everywhere.
  const wide = car.tyres === 'gravel' ? Math.min(1, s.grip ?? 1) : s.grip ?? 1;
  const looseWide = wide > 1 ? 1 - (wide - 1) * WIDE_LOOSE : wide;
  // (a car built for loose ground, spec.looseGrip: a rally car's long-travel suspension keeps its tyres in the gravel
  // over every rut and crest, and its active differentials put the drive where the grip is, so on gravel, dirt and
  // grass it holds and pulls harder than a road car on the same tyres: the Focus WRC, Martin 2026-11-27)
  const lg = s.looseGrip ?? 1;
  const tyreF = eachWheel ? tyreOn(cFL, wide, looseWide, lg) * wLeft + tyreOn(cFR, wide, looseWide, lg) * (1 - wLeft) : tyreOn(surfF, wide, looseWide, lg);
  const tyreR = eachWheel ? tyreOn(cRL, wide, looseWide, lg) * wLeft + tyreOn(cRR, wide, looseWide, lg) * (1 - wLeft) : tyreOn(surfR, wide, looseWide, lg);
  // No surface grips the same everywhere: dust, damp, ruts and worn patches a few metres across
  // (more on loose ground than on paving), so a slide or a donut never repeats itself exactly.
  const patch = (x, z, k) => 1 + k * (0.55 * Math.sin(x * 0.83 + Math.sin(z * 0.31) * 2.1) * Math.sin(z * 0.71 + 1.3) + 0.45 * Math.sin((x + z) * 0.37 + Math.sin(x * 0.19) * 1.7));
  const pF = patch(car.x + fx * car.a, car.z + fz * car.a, surfF === 1 ? 0.05 : 0.13);
  const pR = patch(car.x - fx * car.b, car.z - fz * car.b, surfR === 1 ? 0.05 : 0.13);
  const capF = sf.mu * tyreF * fzF * pF, capR = sr.mu * tyreR * fzR * pR;
  // traction left on each driven axle once cornering has taken its share
  const lonF = drivenF ? capF * Math.sqrt(1 - LON_SHARE * car.useF * car.useF) : 0;
  const lonR = drivenR ? capR * Math.sqrt(1 - LON_SHARE * car.useR * car.useR) : 0;
  // The hairpin pivot (Martin 2026-11-27): on a four-wheel-drive car at a crawl or standing still, the handbrake held,
  // the wheel at full lock and the throttle floored, the locked rear wheels stay about where they are and the spinning
  // fronts drag the nose round them, as a rally driver turns the car about in a hairpin or a narrow road. The rear axle
  // barely moving is what tells it from a handbrake turn on the move, which is left as it was.
  // (or its middle, whichever is slower: from a donut, where the middle all but stands while the tail swings round it,
  // Martin 2026-12-08)
  const vRear = Math.min(Math.hypot(car.vx, car.vy - car.b * car.yawRate), speed) * 3.6;
  const pivot = s.drive === 'awd' && hb > 0 && !car.reversing ? Math.min(1, Math.max(0, (throttle - 0.5) / 0.4)) * Math.min(1, Math.max(0, (Math.abs(steerIn) - 0.6) / 0.3)) * Math.min(1, Math.max(0, (PIVOT_KMH[1] - vRear) / (PIVOT_KMH[1] - PIVOT_KMH[0]))) : 0;
  car.pivot = pivot;
  const drive = engineForce(car, throttle, dt);
  const vSign = Math.abs(car.vx) > 0.05 ? Math.sign(car.vx) : 0;
  // (held on the brakes at a standstill, as in a burnout, the pads grip like static friction: whatever
  // pushes the car is met up to the brakes' and tyres' limit, so it creeps at most a few cm a second)
  const bSign = Math.max(-1, Math.min(1, car.vx / 0.05));
  const brakeTotal = brake * (s.brakeG ?? 1.05) * (m * G + (fanF + fanR) * near) * Math.min(1, load * 4);
  // (in a burnout the brake is held just hard enough to pin the front wheels rather than stamped on, so the
  // rear brakes fight the engine a little less: the 190E only just manages it, revs struggling; the front
  // brakes grip like static friction at a standstill, see bSign)
  const brakeF = brakeTotal * 0.66, brakeR = brakeTotal * 0.34 * (1 - BURN_REAR * car.burn * Math.min(1, car.burnT / BURN_FEEL));
  // Shifted down past the redline (Z on the automatic, or the MANUAL lever): the engine, held on its limiter, drags the
  // driven wheels (engineForce). With the brakes on it adds no braking of its own over the pedal's (Martin 2026-12-10, after
  // KrisL's Audru LFA record, Z'd to 121 % of the redline in every braking zone: "lets not cap the revving itself but indeed
  // lets cap the addition of engine drag". It added up to 0.5 g on top of the brakes, and on cars whose brakes leave grip
  // unused on the rear axle, the Focus, CGT and F40, a full stop from 200 came 0.1 to 0.36 s sooner). Only the part of the
  // drag past what the pedal does on its own slows the car: off the brakes, or on a light pedal, it is all there as before.
  // What the drag still does is ask the driven tyres to carry it with the brakes: past their grip they lock and slide, and a
  // rear-driven car's tail lets go as on the handbrake ("shouldnt it act as a handbrake essentially for rwd cars? ... makes
  // for the tail to step out easier"; a front driver's nose washes wide); see overLock below.
  // (off the throttle only: in a burnout, both pedals down, the limiter holding the spinning tread back is not this)
  const engDrag = car.overRev > 0 && !(throttle > 0) ? Math.abs(drive) : 0;
  const driveUse = engDrag > 0 && brakeTotal > 0 ? Math.sign(drive) * Math.max(0, engDrag - brakeTotal) : drive;
  // Share of the drive sent to the rear axle. Two-motor EVs have a fixed
  // split set by their motors (the bZ4X's own turning control moves it, spec.split); an on-demand coupling sends more to the rear
  // only once the front wheels start to spin. Nothing moves torque towards
  // the axle with grip to spare, so a rear-biased car that floors it on a
  // loaded rear axle can break the tail loose while the front still grips.
  const base = s.drive === 'rwd' ? 1 : s.drive === 'fwd' ? 0 : s.rearShare ?? 0.5;
  let shareR = s.rearShareMax && s.rearShareMax > base ? base + (s.rearShareMax - base) * Math.min(1, car.slipVF / 2) : base;
  // A rear-biased viscous coupling (rearShareMax under rearShare, the Murciélago) works on the difference between the
  // axles: as the rear wheels run ahead of the fronts it sends drive forward, towards rearShareMax, and when the fronts
  // run ahead it sends theirs back, because the coupling stiffens and ties the two axles together either way. Before
  // (Martin 2026-12-07 on the velodrome: lifting into a bend let the tail out, flooring it "wants to very much pull it
  // straight violently and understeer") its fronts had a fixed 30 % whatever they did: in 1st and 2nd that was 4 kN of
  // drive on tyres that had just lost a third of their weight to the squat, they spun up on their own, faster than the
  // rears, and with their grip gone the yaw fell from 40 deg/s to nothing within a second.
  if (s.rearShareMax && s.rearShareMax < base) {
    const d = car.slipVR - car.slipVF;
    shareR = d > 0 ? base + (s.rearShareMax - base) * Math.min(1, d / VC_V) : base + (1 - base) * Math.min(1, -d / VC_V);
  }
  // A two-motor EV sets its split in software. Floored in a slide at modest
  // speed it lets the rear motor do more of the work, so the front wheels stop
  // dragging the car straight and the slide can be held on the throttle
  // (as the drift modes of powerful twin-motor cars do).
  if (s.split && s.drive === 'awd' && !car.reversing) shareR = splitShare(car, s.split, base, throttle, L, dt);
  const bodySlip = Math.abs(Math.atan2(car.vy, Math.max(car.vx, 1)));
  if (donutHelp && s.drive === 'awd' && s.engine.type === 'ev' && throttle > 0.5 && !car.reversing) {
    const kSlide = Math.min(1, Math.max(0, (bodySlip - 0.08) / 0.15)) * Math.min(1, Math.max(0, (110 - speed * 3.6) / 30));
    car.evSlide = (car.evSlide || 0) + (kSlide * throttle - (car.evSlide || 0)) * Math.min(1, dt * 4);
  } else car.evSlide = (car.evSlide || 0) * Math.exp(-dt * 4);
  if (car.evSlide > 0) shareR += (Math.max(shareR, EV_SLIDE_REAR) - shareR) * car.evSlide;
  // The handbrake on a four-wheel-drive car works as on a WRC car (Martin 2026-11-26): pulling it opens the
  // centre coupling, so the rear wheels lock on their own while the engine keeps driving the fronts with all of
  // its torque. The throttle sets how fast the front wheels turn through a handbrake turn, pulling the nose
  // round and keeping the revs and the speed up, and lifting lets the engine brake the fronts. A two-motor EV
  // stops its rear motor and drives on its front motor alone, at that motor's own share.
  const e = s.engine;
  const open = s.drive === 'awd' && hb > 0;
  if (open) shareR = 0;
  const shareF = open && e.type === 'ev' ? 1 - base : 1 - shareR;
  // inertia of motor/engine, driveline and wheels as felt at each axle's tread
  const ratio = e.type === 'ev' ? s.gears[0] : (car.reversing ? s.reverse : s.gears[car.gear - 1]) * s.finalDrive;
  const motorI = (e.type === 'ev' ? 0.05 : 0.13) * ratio * ratio;
  // Letting the handbrake go closes the coupling again: the rear wheels, held still till then, are joined to the
  // driveline the throttle kept spinning with the fronts, and that spin is shared out between the two axles by
  // their inertias (WHEEL_I a pair of wheels; the engine's flywheel, through the gear it is in, weighs several
  // times as much in the low gears, so most of it carries over). Kept on the throttle out of the turn, the rear
  // tyres light up at once (the kick the handbrake clutch gave, 22 Nov).
  // (an EV's rear motor has no link to the front one: its wheels just roll again)
  if (car.hbOpen && !open && e.type !== 'ev' && car.slipVF > car.slipVR) {
    const iF = motorI + WHEEL_I;
    car.slipVF = car.slipVR = (car.slipVF * iF + car.slipVR * WHEEL_I) / (iF + WHEEL_I);
  }
  car.hbOpen = open;
  let fxF, fxR, askF, askR;       // ask = demand over grip, for the skid marks only
  let fySpinF = null, fySpinR = null;
  // Wheelspin. When the engine asks for more than an axle's tyres can pass
  // on, the surplus spins those wheels (and the engine with them) up instead
  // of being trimmed away. slipVF/slipVR are how much faster the tread runs
  // than the road. A spinning tyre pushes against the direction its contact
  // patch slides in, with `tail` of its peak grip: the faster it spins, the
  // more of that goes into driving the car on and the less is left to hold
  // the car sideways. That is what lets the throttle hold or tighten a slide,
  // and lifting end it.
  const ts = drivenR ? (drivenF ? (sf.tail < sr.tail ? sf : sr) : sr) : sf;
  let spinMax = 0, drive_cut = false;
  const absOn = [0, 0];
  // (the electronics stay out of a burnout: brake and throttle together is the driver asking for one)
  // (and floored at low speed it stays out of the way, as in a manual: the tyres light up from a standstill,
  // and a flick where the wheel passes the centre or the car swings round backwards keeps its wheelspin
  // instead of the tyres being pulled back to grip mid swing; Martin 2026-11-21)
  // (in reverse, a car with a gentle reverse, spec.reverseG, keeps all of it)
  const tcLow = throttle >= 0.9 && !(car.reversing && s.reverseG) ? Math.min(1, Math.max(0, (Math.hypot(car.vx, car.vy) * 3.6 - TC_FLOOR_KMH) / 10)) : 1;
  // (s.tcBend: a light setting that stays on in a bend at this share of its strength, letting that much less of the
  // drive past what the rear tyres can take: the tail steps out, but not round; s.tcEven: on a straight too. Fast it is
  // more of it again from TC_BEND_KMH; all of it with the fans off: a thousand kW on two tyres would spin the car at 300 km/h)
  const vKmh = Math.hypot(car.vx, car.vy) * 3.6;
  const bendTop = car.fanOff ? 1 : s.tcHigh ?? 1;
  const bendK = s.tcBend ? s.tcBend + (bendTop - s.tcBend) * Math.min(1, Math.max(0, car.fanOff ? (vKmh - TC_BEND_NOFANS_KMH) / TC_NOFANS_SPAN : (vKmh - TC_BEND_KMH) / TC_BEND_SPAN)) : 0;
  // (BOOST alone, with no gas pedal: the thrusters push and the motors, held at full power with them, are trimmed to what
  // the tyres take, all of it from a standstill and in a bend: the wheels roll, they do not light up. Martin 27 Nov:
  // "when I click only on boost, it sometimes shows some wheelspin". With the gas pedal too, the drive is the driver's)
  const thrustOnly = car.thrustN > 0 && !(+input.up);
  // (none at all on the drag strip's gearbox, car.stick, at any speed or revs: the launch and the run are the driver's,
  // Martin 2026-12-03)
  const tcWant = car.stick ? 0 : s.tc && thrustOnly && !hb && !car.burn ? s.tc
    : s.tc && (Math.abs(steerIn) < 0.1 || bendK) && !hb && !car.burn ? s.tc * tcLow * (bendK && (s.tcEven || Math.abs(steerIn) >= 0.1) ? bendK : 1) : 0;
  const tcNow = car.tcK ?? tcWant;
  car.tcK = Math.max(0, Math.min(1, tcNow + Math.max(-dt * 8, Math.min(dt * 4, tcWant - tcNow))));
  const evFront = e.type === 'ev' && s.drive !== 'rwd';
  // (BOOST alone, with no gas pedal, spins no wheels in the air either)
  const flying = car.airborne && car.airTime > AIR_FREE && throttle > 0 && !thrustOnly;
  const axle = (front, share, surf, cap, lon, alpha, brakeK) => {
    let slipV = front ? car.slipVF : car.slipVR;
    const kappa = slipV / Math.max(Math.abs(car.vx), 3);
    let demand = driveUse * dir * share - brakeK;
    const hung = share > 0 && throttle > 0 && !thrustOnly && !(hb && !front) && axleHangs(car, front);
    const loose = flying || hung;
    // (each motor of an electric car turns its own axle: up in the air it pulls as that axle's own speed lets it)
    if (loose && evFront && share > 0 && !car.gridHold) demand = evPush(s, Math.abs(car.vx + dir * slipV), Math.abs(car.vx), car.reversing, topKmh(car)) * throttle * share;
    // (what an axle ran up that the electronics would have held, or hanging over an edge: back on the ground the road
    // brakes its tread down to grip while it pushes as it did before, so a jump with the pedal down gains no speed)
    if (loose && (hung || car.tcK > 0 || (front && evFront))) { if (front) car.airF = true; else car.airR = true; }
    const ranUp = !loose && (front ? car.airF : car.airR) && share > 0 && throttle > 0 && kappa > surf.kp && !(hb && !front);
    if (!loose && !ranUp) { if (front) car.airF = false; else car.airR = false; }
    // A front e-motor's own torque control keeps its wheels near peak grip,
    // as on the real cars (otherwise no AWD EV reaches its factory 0-100).
    // The rear motor gets no such help, so power oversteer stays possible.
    // (except in a hairpin pivot, where the driver wants the fronts spinning: the cap gives way as the pivot comes in)
    if (front && evFront && !loose && demand > lon) { demand = lon + (demand - lon) * pivot; if (share > 0 && pivot < 1) drive_cut = true; }
    // Traction control (spec.tc): with the wheel held straight the electronics trim the drive to what the
    // tyres can pass on. It lets go as soon as the driver steers or pulls the handbrake.
    let trimmed = false;
    if (car.tcK > 0 && share > 0 && throttle > 0 && !loose && !ranUp) {
      // (once the tyres are past their peak it backs off further, to pull them down again)
      // (tcSlip > 1: when the pedal is stabbed on the move, a sport setting lets the tyres spin up past
      // their peak a little before it steps in; a standing start stays clean)
      const k = (car.stabV ?? 0) > 2 ? s.tcSlip ?? 1 : 1;
      const allow = lon * k * Math.max(0, 1 - 2 * Math.max(0, kappa / (surf.kp * k) - 1));
      if (demand > allow) { demand = allow + (demand - allow) * (1 - car.tcK); trimmed = true; }
    }
    // A tyre already sliding sideways has no grip to spare for drive, so any
    // drive torque spins it up (and the revs with it) rather than the wheel
    // rolling with the road while the car slides.
    const sideSlide = Math.abs(Math.tan(alpha)) * surf.b / 2.3 > 1;
    const spinning = share > 0 && throttle > 0 && !(hb && !front) && (demand > lon || kappa > surf.kp || (sideSlide && demand > 0));
    let fx, fy = null, ask;
    if (hung) {
      const mEq = (motorI * share + WHEEL_I) / (s.wheelRadius * s.wheelRadius) * (e.type === 'ev' || car.reversing ? 1 : 1 + GEAR_SPIN_LAG * (car.gear - 1));
      slipV = Math.max(0, slipV + (demand / mEq - car.ax * dir) * dt);
      fx = dir * Math.min(lon, Math.max(demand, HUNG_PUSH * cap * throttle));
      ask = 0;
    } else if (ranUp) {
      const mEq = (motorI * share + WHEEL_I) / (s.wheelRadius * s.wheelRadius);
      slipV = Math.max(0.9 * surf.kp * Math.max(Math.abs(car.vx), 3), slipV - cap * surf.tail / mEq * dt);
      fx = dir * (demand > lon ? lon + (demand - lon) * (front && evFront ? 0 : 1 - car.tcK) : demand);
      fx = Math.max(-cap, Math.min(cap, fx));
      ask = 1.5;
    } else if (spinning) {
      const sx = kappa / surf.kp, sy = Math.abs(Math.tan(alpha)) * surf.b / 2.3;
      const sig = Math.hypot(sx, sy) + 1e-6;
      // (a burnout's tread scrubbing on one spot heats and melts the rubber, which then grips far less)
      const melt = 1 - BURN_MELT * (front ? car.heatF || 0 : car.heatR || 0);
      // (a drag launch, car.dropRpm: rubber sliding fast over the road heats and smears and grips less the faster it
      // slides, so lighting the tyres off the limiter loses to a launch that keeps them just past their peak)
      const smoke = car.dragCapV !== undefined ? 1 - DRAG_SMOKE * Math.min(1, Math.max(0, (slipV - DRAG_SMOKE_V[0]) / (DRAG_SMOKE_V[1] - DRAG_SMOKE_V[0]))) : 1;
      const g = (sig < 1 ? sig * (2 - sig) : surf.tail + (1 - surf.tail) * Math.exp(-(sig - 1) / 3)) * melt;
      const f = cap * g;
      // (the smoke takes from the drive only: the car still holds its line)
      const sent = (f * sx) / sig * smoke;
      fx = dir * sent;
      // (a little sideways bite always remains, so slides stay catchable)
      // (but not on the fronts of a hairpin pivot: spinning flat out on the spot, their tread is dragged sideways round
      // the locked rears and keeps only what the slide's direction gives it)
      fy = -Math.sign(alpha) * Math.max((f * sy) / sig, LAT_KEEP * (front ? 1 - pivot : 1 - swirl) * melt * cap * Math.min(1, sy));
      // (Above first gear the spin builds more slowly, GEAR_SPIN_LAG per gear up: a tyre spinning faster
      // and faster heats, smears and scrubs more rubber, so a shift up mid donut or burnout drops the
      // revs and lets them climb back gradually instead of flaring straight to the limiter.)
      const mEq = (motorI * share + WHEEL_I) / (s.wheelRadius * s.wheelRadius) * (e.type === 'ev' || car.reversing ? 1 : 1 + GEAR_SPIN_LAG * (car.gear - 1));
      slipV = Math.max(0, slipV + ((demand - sent) / mEq - car.ax * dir) * dt);
      const spin = Math.max(0, Math.min(1, (kappa - surf.kp) / 0.6));
      spinMax = Math.max(spinMax, spin);
      ask = 1.3 + 0.4 * spin;
    } else {
      // gripping: the tread creeps just enough to carry the force
      const d = throttle > 0 && share > 0 && lon > 0 ? Math.max(0, Math.min(1, demand / lon)) : 0;
      const slipEq = (1 - Math.sqrt(1 - d)) * surf.kp * Math.max(Math.abs(car.vx), 3);
      slipV += (slipEq - slipV) * Math.min(1, dt * 25);
      fx = ((drive_cut && front) || trimmed ? demand * dir : driveUse * share - bSign * brakeK);
      if (hb && !front) fx = -vSign * surf.mu * fzR * 0.95;
      ask = hb && !front ? 2 : Math.abs(fx) / cap;
      // Anti-lock brakes (spec.abs): instead of locking, each axle is held just short of its peak, and short
      // of what the tyres need for cornering, so the car keeps steering under a full stop. The pressure
      // cycles a few times a second, as an early three-channel system does.
      if (s.abs && brakeK > 0 && vSign !== 0 && !(hb && !front) && Math.abs(car.vx) > 1.5) {
        const use = front ? car.useF : car.useR;
        const pulse = 0.5 + 0.5 * Math.sin(car.time * ABS_HZ * 2 * Math.PI + (front ? 0 : 1.7));
        const room = cap * Math.max(0.3, Math.sqrt(Math.max(0, 1 - use * use))) * (0.97 - 0.05 * pulse);
        if (Math.abs(fx) > room) {
          const k = s.abs;
          fx = Math.sign(fx) * (room * k + Math.min(Math.abs(fx), cap) * (1 - k));
          ask = Math.min(ask, 1 + (ask - 1) * (1 - k));
          absOn[front ? 0 : 1] = k;
        }
      }
      fx = Math.max(-cap, Math.min(cap, fx));
    }

    // (the drag launch's slipping clutch: the driven tread no faster than the engine's held revs, see car.dragCapV)
    // (never below the tyre's peak slip: once the road catches the held revs up the clutch is in and the wheels pull the engine on)
    if (share > 0 && car.dragCapV !== undefined && !car.dropIn) slipV = Math.min(slipV, Math.max(car.dragCapV - Math.abs(car.vx), surf.kp * Math.max(Math.abs(car.vx), 3)));
    else if (share > 0 && car.dragSlack !== undefined) slipV = Math.min(slipV, Math.max(car.dragSlack, surf.kp * Math.max(Math.abs(car.vx), 3)));
    // (how hard the fronts pull, for the hairpin pivot: all of it once they spin)
    if (front) car.pullF = spinning ? 1 : share > 0 && lon > 0 ? Math.max(0, Math.min(1, demand / lon)) : 0;
    if (front) { car.slipVF = slipV; fxF = fx; fySpinF = fy; askF = ask; }
    else { car.slipVR = slipV; fxR = fx; fySpinR = fy; askR = ask; }
    // Tyre heat in a burnout: builds over BURN_HEAT_T while the tread spins well ahead of the road with both
    // pedals down, and cools quickly once the brake is off. The first moment of a burnout, on cool tyres,
    // the rears push the car forward a little before the heat lets the front brakes hold it.
    // (the harder the car is held, the longer the tread scrubs the same spot: easing the brake cools it)
    const hot = spinning ? car.burn * Math.min(1, brake / BURN_PRESS) * Math.min(1, Math.max(0, (slipV - 0.5) / 3)) : 0;
    const h0 = (front ? car.heatF : car.heatR) || 0;
    const h1 = h0 + (hot - h0) * Math.min(1, dt / (hot > h0 ? BURN_HEAT_T : BURN_COOL_T));
    if (front) car.heatF = h1; else car.heatR = h1;
  };
  // (the clutch dropped after a handbrake turn, see engineForce: more of the sudden spin goes to the axle
  // with more of the drive)
  if (car.dump > 0) { car.slipVF += car.dump * 2 * shareF; car.slipVR += car.dump * 2 * shareR; }
  car.dump = 0;
  axle(true, shareF, sf, capF, lonF, slipF, brakeF);
  axle(false, shareR, sr, capR, lonR, slipR, brakeR);
  // (the over-rev drag and the brakes asked of each driven axle together, over its grip: 0 within it, 1 sliding as if locked
  // from OVER_LOCK_SPAN over it on)
  // (a downshift by hand: Z on the automatic, or the MANUAL or drag strip lever. The automatic's own braking downshifts can land
  // a touch past the redline on a slow-revving engine, the bus's, and its stops stay as they were)
  const byHand = car.manual < 0 || car.hand || car.stick;
  const overLock = (share, brakeK, cap) => (engDrag > 0 && share > 0 && byHand ? Math.min(1, Math.max(0, ((engDrag * share + brakeK) / Math.max(cap, 1) - 1) / OVER_LOCK_SPAN)) : 0);
  const lockOF = overLock(shareF, brakeF, capF), lockOR = overLock(shareR, brakeR, capR);
  car.overLock = Math.max(lockOF, lockOR);
  if (lockOF > 0) askF = Math.max(askF, 1.3 + 0.4 * lockOF);
  if (lockOR > 0) askR = Math.max(askR, 1.3 + 0.4 * lockOR);
  car.spin = spinMax;
  // the engine (or the motor on the faster axle) turns with its spinning wheels
  car.slipV = shareF === 0 ? car.slipVR : shareR === 0 ? car.slipVF : Math.max(car.slipVF, car.slipVR);
  let latCapF = Math.sqrt(Math.max(capF * capF - fxF * fxF, (0.55 * capF) ** 2));
  let latCapR = Math.sqrt(Math.max(capR * capR - fxR * fxR, (0.55 * capR) ** 2));
  // (a rolling tyre held off its lock keeps most of its sideways bite)
  if (absOn[0]) latCapF = Math.max(latCapF, (0.55 + 0.3 * absOn[0]) * capF);
  if (absOn[1]) latCapR = Math.max(latCapR, (0.55 + 0.3 * absOn[1]) * capR);
  car.abs = Math.max(absOn[0], absOn[1]);
  // Hard braking unloads the rear axle, so the front tyres would out-grip the
  // rears and any small disturbance would swing the tail round. While the
  // wheel is held straight the front lateral grip is trimmed to what the rear
  // axle can balance; steering into a corner hands it back, so braking into a
  // turn still rotates the car as before.
  if (brake > 0 && !hb) {
    // (anti-lock brakes keep the rear tyres rolling, so the tail stays put even with the wheel turned)
    // (s.brakeKeep [km/h, km/h]: a car with stability control keeps that balance at speed whatever the wheel does,
    // from the first speed on and wholly by the second. The steering's lock shrinks with speed, to about half a
    // degree at 200 km/h, so there the slightest turn of the wheel counted as steering into a corner: the fronts
    // got all their grip back, and on the brakes the tail came round within a second, Martin 2026-12-05 in the LFA)
    const fastKeep = s.brakeKeep ? Math.min(1, Math.max(0, (speed * 3.6 - s.brakeKeep[0]) / (s.brakeKeep[1] - s.brakeKeep[0]))) : 0;
    const straight = Math.max(0, 1 - Math.abs(car.steer) / (0.5 * lock), 0.85 * car.abs, fastKeep);
    const balanced = (latCapR * car.b) / car.a;
    if (balanced < latCapF) latCapF += (balanced - latCapF) * straight * (fastKeep > 0 ? Math.max(brake, fastKeep * Math.min(1, brake * 4)) : brake);
  }
  // The same at speed under power for a car with a light traction control in bends (s.tcBend, the Roadster Rocket: a
  // thousand kW on the rear tyres alone leaves them little sideways bite, and from about 270 km/h with the fans off the
  // tail wandered out on a straight road with nothing to catch it, the steering's lock being a few thousandths there).
  // Its stability control trims the fronts to what the rears balance while the wheel is about straight, fading in
  // from FAST_KEEP_KMH.
  if (s.tcBend && throttle > 0 && !hb && brake === 0) {
    const fast = Math.min(1, Math.max(0, (speed * 3.6 - FAST_KEEP_KMH) / 50));
    const straight = Math.max(0, 1 - Math.abs(car.steer) / (0.5 * lock));
    const balanced = (latCapR * car.b) / car.a;
    if (fast > 0 && balanced < latCapF) latCapF += (balanced - latCapF) * straight * fast;
  }
  if (hb) latCapR *= 0.45;
  // (the driven wheels dragged past their grip by an over-revved engine slide sideways as locked wheels do, the handbrake's
  // OVER_LOCK_LAT at most. After the trim above, which would otherwise take the fronts' grip down to match and keep the
  // car straight: the slightest turn of the wheel, or none, and the tail comes round)
  if (lockOF > 0) latCapF *= 1 - (1 - OVER_LOCK_LAT) * lockOF;
  if (lockOR > 0) latCapR *= 1 - (1 - OVER_LOCK_LAT) * lockOR;

  // ---- lateral tyre forces
  // How hard each axle is sliding, 0..1. Read by the skid marks and the tyre
  // sound; nothing in the dynamics depends on it.
  if ((speed > 2.5 || car.slipV > 2) && load > 0.15) {
    const lon = (x) => Math.max(0, Math.min(1, (x - 1.3) / 0.4));
    car.skidF = Math.max(lon(askF), Math.min(1, Math.max(0, (Math.abs(slipF) - 0.12) / 0.1)));
    car.skidR = Math.max(lon(askR), Math.min(1, Math.max(0, (Math.abs(slipR) - 0.12) / 0.1)));
    // Speed of the tread sliding over the road at each axle (m/s), for the tyre smoke and the marks:
    // wheelspin beyond the creep of a gripping tyre, sideways sliding, or the whole road speed when locked.
    const rub = (skid, slipV, vLat, locked) => skid * Math.hypot(locked ? car.vx : Math.max(0, slipV - 0.2 * Math.max(Math.abs(car.vx), 3)), vLat);
    car.rubF = rub(car.skidF, car.slipVF, vLatF, lockOF > 0.5); car.rubR = rub(car.skidR, car.slipVR, vLatR, hb || lockOR > 0.5);
  } else car.skidF = car.skidR = car.rubF = car.rubR = 0;
  let fyF = fySpinF !== null ? fySpinF : -latCapF * Math.sin(1.35 * Math.atan(sf.b * slipF));
  const settle = car.slideMem > 0 ? (v) => 1 - car.slideMem * (1 - Math.min(1, Math.abs(v) / BURN_SETTLE_V)) : null;
  const fyR = fySpinR !== null ? fySpinR * (settle ? settle(vLatR) : 1) : -latCapR * Math.sin(1.35 * Math.atan(sr.b * slipR));
  // A burnout's front wheels, braked past their grip, are locked: they no longer steer, they just slide,
  // pushing back against whichever way the nose is moving. So the brake going on mid donut stops the nose
  // while the car carries on sliding and swinging round it, and the spin dies away over a second or two
  // instead of the locked wheels, still pointing into the turn, snapping it straight (Martin 2026-11-21).
  // (locked once the brake and the cornering together ask more than the tyres have, and only as far as the
  // brake itself has squeezed on: braked at a donut's quickest moment, the wheels' cornering load alone locked
  // them at the first touch, the nose stopped dead and the slide died in a second instead of fading)
  const lockF = !drivenF && car.burn > 0 && fySpinF === null ? car.burn * Math.min(1, Math.max(0, (Math.hypot(brakeF, fyF) / capF - 0.9) / 0.2)) * Math.min(1, Math.abs(brakeF) / capF) : 0;
  if (lockF > 0) {
    const ux = car.vx, uy = car.vy + car.a * car.yawRate, un = Math.max(Math.hypot(ux, uy), BURN_SLIDE_V);
    const bx = -capF * ux / un, by = -capF * uy / un;
    fxF += (bx * cd + by * sd - fxF) * lockF;
    fyF += ((by * cd - bx * sd) * (settle ? settle(uy * cd - ux * sd) : 1) - fyF) * lockF;
  }

  // ---- resistances and slope
  const drag = 0.5 * RHO * (s.cdA + (car.bonnet?.drag || 0)) * car.vx * Math.abs(car.vx);   // (a bonnet up against the screen is an air brake)
  const crr = (sf.crr * fzF + sr.crr * fzR) + (car.scrape ? VERGE_SCRAPE * car.scrape * (fzF + fzR) : 0);
  const roll = Math.abs(car.vx) > 0.1 ? Math.sign(car.vx) * crr : 0;
  const slopeX = -m * G * Math.sin(car.groundPitch) * load;     // the slope pushes through the tyres
  const slopeY = m * G * Math.sin(car.groundRoll) * load;
  // (ruts and ridges narrower than the car push each tyre down their sides: src/world/riga/speedruts.js, that oval alone)
  let tugF = 0, tugR = 0;
  if (world.rutTug !== undefined && load > 0) {
    world.rutTug(TUG, pFLx, pFLz, pFRx, pFRz, pRLx, pRLz, pRRx, pRRz, rx, rz);
    const k = m * G * load * Math.min(1, Math.abs(car.vx) / 4) / L;
    tugF = TUG[0] * k * car.b; tugR = TUG[1] * k * car.a;
  }

  // (rear thrusters, thrust.js: a push on the body itself, whatever the tyres are doing)
  const FX = fxF * cd - fyF * sd + fxR - drag - roll + slopeX + (car.thrustN || 0);
  car.fxOwn = FX - (car.thrustN || 0);     // (the push along the car without its thrusters: thrust.js gives what is missing near the top)
  const FY = fyF * cd + fxF * sd + fyR + slopeY + tugF + tugR - 0.5 * RHO * s.cdA * 1.6 * car.vy * Math.abs(car.vy);
  let MZ = car.a * (fyF * cd + fxF * sd + tugF) - car.b * (fyR + tugR);
  // Limited-slip differentials (spec.lsd = [front, rear], each the share of an axle's drive its differential can send
  // to one side; Martin 2026-12-05 on the Murciélago, 25 % front and 45 % rear: "the understeery nature on throttle can
  // perhaps be alleviated with limited slip differential modelling"). The single-track model has no left and right
  // wheels, so this is what an LSD adds on the power through a bend: as the weight leaves the inside wheels, an open
  // differential would let the inner one spin away; the LSD sends the drive to the loaded outer wheels instead, and
  // their push, half a track out from the middle, turns the car into the bend. Nothing at low cornering load (there a
  // locked differential would push straight on, which is left out) and nothing off the throttle or on the handbrake.
  if (s.lsd && throttle > 0 && car.vx > 3 && !open) {
    const load = Math.min(1, Math.max(0, (Math.abs(car.ay) / (G * (s.grip ?? 1)) - LSD_FROM) / (1 - LSD_FROM)));
    // (and less of it as the car slides: then both rear wheels spin together whatever the differential does)
    const grip = Math.max(0, 1 - bodySlip / LSD_SLIDE);
    MZ += Math.sign(car.yawRate) * load * grip * LSD_K * hw * (s.lsd[0] * Math.max(0, fxF) * cd + s.lsd[1] * Math.max(0, fxR));
  }
  // Spinning wheels never bite evenly left and right, so a hard launch tugs
  // the car a touch off line, more so on rough ground.
  if (car.spin > 0) {
    const wob = Math.sin(car.time * 1.7 + 1.3) + 0.5 * Math.sin(car.time * 4.3 + car.x * 0.3);
    MZ += hw * (fxF + fxR) * SPIN_YAW * car.spin * wob * (1 + ts.bump);
  }
  // Donuts. Held at full lock and full throttle on spinning wheels, the model
  // car would rotate past 90 degrees, scrub off its speed, then snap straight
  // as the wheels found grip and drive it forward, a few seconds per cycle.
  // A driver feathers the throttle and wheel to stop that; here a gentle yaw
  // moment does it, keeping the slide angle inside DONUT_LO..DONUT_HI while
  // the wheel is held into the rotation, the pedal down and the wheels spin.
  // (a quick lift and re-press mid-donut picks up where it left off; only a
  // longer break makes the next one wait for the revs again)
  // (the hold does not push the tail round while the car has hardly any speed and is not yet turning: from
  // a near standstill or out of a burnout on full lock the tail comes out as the car gathers pace, not in a
  // flick; Martin 2026-11-21: the tail still stepped out fast with no speed or momentum to swing it. A donut
  // that has slowed but still turns is kept going, and a bus is left alone: it can only just swing its tail
  // on loose ground as it is.)
  const weakCar = (s.ref?.powerKw ?? 100) / s.mass < 0.03;
  const pushGate = weakCar || (car.slideMem > 0 && brake > 0) ? 1 : Math.min(1, Math.max(0, (speed * 3.6 - DONUT_PUSH_KMH) / DONUT_PUSH_RAMP));
  let want = 0, rise = DONUT_EASE;
  // (a donut let go of on the throttle alone, the wheel still held, comes back gently once the pedal goes down again)
  if (!(throttle > 0.5) && car.inDonut) car.liftSoft = 1;
  if (!(Math.abs(steerIn) > 0.5)) { car.liftSoft = 0; car.donutYaw = undefined; }
  if (!(throttle > 0.5 && !car.reversing && Math.abs(steerIn) > 0.5 && load > 0.3)) { car.donutAng = undefined; car.inDonut = false; car.bandT = 0; car.donutVmax = 0; car.donutT = Math.max(0, Math.min(DONUT_WAIT + 1.2, car.donutT || 0) - dt * 1.5); }
  else {
    car.donutT = (car.donutT || 0) + dt;
    const turn = Math.sign(steerIn);
    const ang = -turn * Math.atan2(car.vy, car.vx);          // slide angle, tail out positive
    // (looking a moment ahead, so a fast swing is met before it overshoots)
    const dAng = car.donutAng === undefined ? 0 : Math.max(-6, Math.min(6, (ang - car.donutAng) / dt));
    car.donutAng = ang;
    // (nearly stopped, the direction of travel and so the slide angle swing wildly from one moment to the
    // next: the hold is faded out under a walking pace rather than flung from one side to the other)
    const sure = Math.min(1, Math.max(0, (speed - 0.3) / 1.2));
    const angP = ang + DONUT_LEAD * dAng * sure * sure;
    const spinW = Math.min(1, car.slipVR / 4);      // (the rear wheels: a front driver washes wide)
    const slow = Math.min(1, Math.max(0, (70 - speed * 3.6) / 30));
    const w = throttle * Math.min(1, (Math.abs(steerIn) - 0.5) / 0.4) * spinW * slow;
    // No two laps of a real donut are alike. On the very powerful cars the
    // hold drifts now and then (more so on a tilted patch of road), so the
    // car swings round too far, bogs down for a moment and then gets going again.
    const kw = (s.engine.maxPowerKw ?? s.ref?.powerKw ?? 0) / m;      // kW per kg
    const pw = 0.6 + 0.4 * Math.min(1, Math.max(0, (kw - 0.08) / 0.17));
    let lo = DONUT_LO, hi = DONUT_HI, tuck = 0, sway = 0;
    {
      // two slow, unrelated swells (and the lie of the ground) decide when the car swings too far
      // round and bogs, and when the tail tucks in so it runs on a few metres before coming round again
      const tm = car.time;
      const n = 0.6 * Math.sin(tm * 0.83 + 1.7) + 0.4 * Math.sin(tm * 0.31 + car.x * 0.05);
      const q = 0.55 * Math.sin(tm * 0.57 + 0.4 + car.z * 0.04) + 0.45 * Math.sin(tm * 0.23 + 2.9);
      const tilt = Math.min(0.15, Math.hypot(car.groundPitch, car.groundRoll));
      const slack = Math.min(1, pw * (Math.max(0, n - 0.4) * 3 + tilt * 6));
      tuck = Math.min(1, pw * Math.max(0, q - 0.45) * 3.5);
      lo += 0.75 * slack - 0.5 * tuck; hi += 0.55 * slack - 0.3 * tuck;
      // ...and in between the hold itself breathes, as a driver's hands and feet never stay still
      sway = Math.max(-1, Math.min(1, 0.6 * n * pw - 1.2 * tuck + 0.4 * slack));
    }
    // (a donut is under way once the tail has been out in its band; it ends when the wheel or the throttle is
    // let go, or when a burnout has brought the car to a stop. Until then the push that starts the tail out is
    // gentler, DONUT_START, and builds up more slowly, DONUT_RISE, so the step-out begins softly (Martin
    // 2026-11-21: the beginning of the flick was abrupt); once under way a donut that bogs down is pushed on
    // as before, whatever its speed)
    // (a figure eight turns the wheel the other way: the donut that way starts afresh, gently, rather than
    // being pushed at full strength from the first moment; and after a lift the tail must be out in its band
    // for DONUT_SETTLE again, so a slide that collapses as the car crawls is not flung back out at full
    // strength either. Martin 2026-11-21: both flicked out abruptly and unnaturally.)
    if (car.donutTurn !== turn) { car.donutTurn = turn; car.inDonut = false; car.bandT = 0; car.liftSoft = 0; car.donutYaw = undefined; }
    if (ang > lo && (car.bandT = (car.bandT || 0) + dt) > DONUT_SETTLE) car.inDonut = true;
    if (car.burn > 0 && brake > 0 && speed < 1) car.inDonut = false;
    if (!car.inDonut && !weakCar) rise = DONUT_RISE;
    // (a donut begun from a run that has bogged down to a crawl or all but stopped turning, as the first flick's sideways
    // run has just died away, gets going again softly: its push is gentler and builds up slowly, and stays
    // so for a moment after the car picks up, so it is not flicked round again. Martin 2026-11-21: a brief
    // stop after the first flick, then a quicker flick)
    car.donutVmax = Math.max(car.donutVmax || 0, speed * 3.6);
    const bog = car.bog = car.inDonut && !weakCar && car.donutVmax > DONUT_BOG_FROM ? Math.max(Math.min(1, Math.max(0, (DONUT_BOG_KMH - speed * 3.6) / 3, (DONUT_BOG_YAW - car.yawRate * turn) / 0.3)), (car.bog || 0) - dt / DONUT_BOG_T) : 0;
    // (after a quick lift mid donut the same: the push comes back at half strength and builds up slowly over
    // DONUT_LIFT_T, rather than flinging the tail round as soon as the tail is back in its band. Martin
    // 2026-11-21: the 200 Avant flicked round heavily after a quick lift; on four driven wheels the slide
    // angle does not build, so the push all went into spinning the car faster)
    const liftK = car.liftSoft = !weakCar ? Math.max(0, (car.liftSoft || 0) - dt / DONUT_LIFT_T) : 0;
    const soft = Math.max(bog, liftK);
    // (the rate the donut was turning at, so that after a lift it is brought back to that, not past it)
    if (car.inDonut && !(liftK > 0)) car.donutYaw = (car.donutYaw ?? car.yawRate * turn) + (car.yawRate * turn - (car.donutYaw ?? car.yawRate * turn)) * Math.min(1, dt / 0.8);
    const liftCap = liftK > 0 && car.donutYaw !== undefined ? 1 - Math.min(1, 2 * liftK) * (1 - Math.min(1, Math.max(0, (car.donutYaw + LIFT_OVER - car.yawRate * turn) / 0.4))) : 1;
    car.kickSoft = liftK;
    if (soft > 0 && car.inDonut) rise = DONUT_EASE + (DONUT_BOG_RISE - DONUT_EASE) * soft;
    if (w > 0) {
      let err = 0;
      // (only a true donut, near full lock at low speed, is pushed round; a
      // floored corner is just kept from over-rotating)
      // From a standstill the push waits for the revs and the wheelspin to
      // build first, so the tail comes round with the engine, not ahead of it.
      if (angP < lo && ang > -0.3 && Math.abs(steerIn) > 0.85 && speed < 10) {
        // (loose ground lets go more easily, so there it waits a touch longer)
        const wait = DONUT_WAIT + (surfR === 1 ? 0 : 0.2);
        const build = Math.min(1, Math.max(0, (car.donutT - wait) / 1.0));
        err = Math.min(1, (lo - angP) / 0.5) * build * (1 - 0.7 * tuck) * (car.inDonut || weakCar ? 1 - (1 - DONUT_BOG_PUSH) * soft : DONUT_START);
      }
      else if (angP > hi) err = -Math.min(1, (angP - hi) / 0.35);
      // The wander belongs to a donut, so it fades out above donut pace (27..36 km/h). And the hold never
      // pushes against the rotation until the tail is well out (17..34 deg): floored at full lock on
      // spinning rear wheels, picking up speed out of a donut or a slide, the car must come round into the
      // lock, not run wide (Martin 2026-11-20: a few seconds of strong understeer at about 30 km/h, when
      // the tucking wander or a fast-swinging tail had the hold straightening the car).
      let k = err + DONUT_SWAY * sway * (angP > lo - 0.5 ? 1 : 0) * Math.min(1, Math.max(0, (10 - speed) / 2.5));
      // (and holding it back only ever slows the rotation: it never swings the car back against the lock,
      // which had it skating sideways in a straight line for a second)
      if (k < 0) k *= Math.min(1, Math.max(0, (ang - 0.3) / 0.3)) * Math.min(1, Math.max(0, car.yawRate * turn / 0.3));
      // (and pushing, whether to start the rotation or as the hold's wander, stops once the car turns as fast
      // as a held donut does, leaving the tyres to carry on. At walking pace there is no momentum to swing the
      // tail hard: pushing on had the car whipping round at nearly twice a donut's rate and then hanging past
      // 80 deg, Martin 2026-11-21.)
      else k *= liftCap * Math.min(1, Math.max(0, (DONUT_SPIN - car.yawRate * turn) / 0.6)) * (car.inDonut ? 1 : Math.max(pushGate, Math.min(1, Math.max(0, (car.yawRate * turn - DONUT_TURNING) / 0.5))));
      // (rotating against the wheel already: leave the driver to sort it out)
      // (with the brake on as well the donut is over: no holding it in its band, the car slides on as it will)
      if (car.yawRate * turn > -0.2) want = turn * k * w * (1 - Math.min(1, car.burn * brake / BURN_SLIDE_HOLD));
    }
  }
  if (!donutHelp) want = 0;      // (helper off, the default: the tyres alone)
  // (and whatever it is doing, the hold eases off while the car already swings its way quickly, so it never adds
  // its own whip on top of the tyres': in figure eights and after a lift it had the tail out at 300-400 deg/s2)
  { const ya = car.yawPrev === undefined ? 0 : (car.yawRate - car.yawPrev) / dt; car.yawPrev = car.yawRate;
    car.yawAcc = (car.yawAcc || 0) + (ya - (car.yawAcc || 0)) * Math.min(1, dt / KICK_TAU); }
  if (want) { const kA = KICK_A * (1 - LIFT_KICK * (car.kickSoft || 0)); want *= Math.min(1, Math.max(0, (kA + KICK_BAND - car.yawAcc * Math.sign(want)) / KICK_BAND)); }
  // (the hold's moment moves at most DONUT_EASE per second, so it never jumps from a full push to a hold)
  { const m0 = car.donutM || 0, dm = want - m0, r = dm * m0 >= 0 && Math.abs(want) > Math.abs(m0) ? rise : DONUT_EASE;
    car.donutM = m0 + Math.max(-r * dt, Math.min(r * dt, dm)); }
  if (car.donutM) MZ += car.donutM * DONUT * m * G * L * load;
  // The hairpin pivot's pull (see `pivot`): the tyre model has the spinning fronts' sideways bite and the locked rears'
  // scrub fight the swing more than a real car does, so on the spot it turned only 30 degrees in two seconds. While the
  // fronts spin, a push helps them round, as much as their ground's grip allows, easing off as the car turns towards
  // PIVOT_YAW: a twentieth of a turn in the first second from standing still, a quarter in two.
  // (it eases in, Martin 2026-11-27: the push starts at PIVOT_FROM and builds up over about half a second, slower the
  // lower the revs: floored from idle it starts gently and quickens as the engine comes up towards PIVOT_REVS of its
  // shift point. An electric motor counts as revs up. Let go, it is gone in a quarter second.)
  {
    const revK = e.type === 'ev' ? 1 : Math.min(1, Math.max(0, (car.rpm - (e.idle ?? 750)) / (PIVOT_REVS * e.shiftRpm - (e.idle ?? 750))));
    const k0 = car.pivotK || 0;
    car.pivotK = pivot > k0 ? Math.min(pivot, Math.max(k0, PIVOT_FROM * pivot) + PIVOT_RISE * (0.5 + revK) * dt) : Math.max(pivot, k0 - 4 * dt);
  }
  if (car.pivotK > 0 && pivot > 0 && car.pullF > 0) {
    const turn = Math.sign(steerIn), have = car.yawRate * turn;
    const room = Math.min(1, Math.max(0, (PIVOT_YAW - have) / PIVOT_EASE));
    MZ += turn * car.pivotK * car.pullF * room * PIVOT_PUSH * Math.min(1, sf.mu * tyreF) * m * G * L * load;
  }
  // (Martin 2026-12-26, with a recording of the Murciélago: "make the handrbake on and flooring it with full lock turning
  // effect slower. geenrsal thing". Once under way the spinning fronts dragged the car on past the push's own rate, up to
  // 190 deg/s, a whole turn in 1.9 s and quicker than a donut. The locked outer rear tyre scrubbing round the planted one
  // holds it back now. Only while the inside rear is planted (car.pivotHold), so a handbrake turn on the move is as it was
  // until the car has all but stopped)
  // (the same evening: "you can actuall increase the turning speed up bit up, but slow down the initial part of the turn,
  // when it is starting. make this start phase slower". What the car may turn at grows with the square of the time since the
  // wheel was planted, whichever key came first: the Murciélago 19 degrees round after a second and 90 after two, where it
  // had been 50 and 145, then 114 deg/s held on for 94. An engine too weak to keep the fronts spinning on dry tarmac
  // (CR-V, RAV4) is held back less at the start, or it bogs down and the car hardly turns)
  if (pivot > 0 && car.pivotHold) {
    const turn = Math.sign(steerIn), have = car.yawRate * turn, slip = car.slipVF || 0;
    if (!(car.pivotUp >= 0)) { car.pivotUp = 0; car.pivotHad = Math.max(0, have); }
    const up = car.pivotUp = Math.min(1, car.pivotUp + dt / PIVOT_BUILD[car.pivotHad > PIVOT_FREE ? 1 : 0]);
    const over = have - car.pivotHad - (PIVOT_FREE - car.pivotHad) * up * up;
    if (over > 0) {
      const more = (PIVOT_DRAG[1] - PIVOT_DRAG[0]) * (1 - up) * Math.min(1, Math.max(0, (slip - PIVOT_DRAG_SLIP[1]) / (PIVOT_DRAG_SLIP[2] - PIVOT_DRAG_SLIP[1])));
      MZ -= turn * pivot * (PIVOT_DRAG[0] + more) * Math.min(1, slip / PIVOT_DRAG_SLIP[0]) * over * car.iz * load;
    }
  } else car.pivotUp = -1;
  // At walking pace a real car cannot whip its tail round: the tyres scrub, the body has to roll and
  // the driveline winds up first. The slip-angle model overstates the bite there (and the donut hold
  // adds its own push), so below about 30 km/h the swing is damped, more so for the cars not driven
  // only at the rear, whose driven front wheels pull the nose straight.
  {
    const lowV = Math.min(1, Math.max(0, (30 - speed * 3.6) / 20));
    if (lowV > 0) {
      // (rear-driven cars get less of it; none for the twin-motor EVs, built to hold a donut, or for a
      // bus, which can only just swing its tail on loose ground as it is)
      const weak = (s.ref?.powerKw ?? 100) / s.mass < 0.03;
      // (nor for a hairpin pivot: the driven fronts are what swing the nose round)
      const k = LOW_YAW_DAMP * (weak || s.engine.type === 'ev' ? 0 : s.drive === 'rwd' ? 0.25 : 1) * lowV * (1 - (car.pivot || 0));
      MZ -= k * car.iz * car.yawRate;
    }
  }
  const uF = Math.min(1, Math.abs(fyF) / capF), uR = Math.min(1, Math.abs(fyR) / capR);
  car.useF += (uF - car.useF) * Math.min(1, dt * 15);
  car.useR += (uR - car.useR) * Math.min(1, dt * 15);

  const ax = FX / m, ay = FY / m;
  car.ax += (ax - car.ax) * Math.min(1, dt * 20);
  car.ay += (ay - car.ay) * Math.min(1, dt * 20);
  // (what the body leans by, tRoll: the tyres' side push, not the slope's. With the slope's in it, a car standing or
  // driving along a banked straight leaned 15 % less than the track under it, Martin 3 Dec 2026 on the velodrome's
  // grid: "the tilt of the car is not so great as the tilt of the track")
  car.ayLean = (car.ayLean ?? 0) + ((FY - slopeY) / m - (car.ayLean ?? 0)) * Math.min(1, dt * 20);
  car.vx += (ax + car.vy * car.yawRate) * dt;
  car.vy += (ay - car.vx * car.yawRate) * dt;
  car.yawRate += (MZ / car.iz) * dt;
  // The hairpin pivot turns about the inside rear wheel (Martin 2026-12-07: "the pivot point when doing this to the
  // left should be the left rear tire. the right rear will then be dragged around"): the inside one, with the car's
  // weight leaning on it and nothing driving it, stays planted where it is and the outer one is dragged round it, where
  // the tyre model alone swung the car about the middle of its rear axle and walked the inside wheel about. Its tread is
  // held still (both ways) from when it moves slower than PIVOT_HOLD_KMH (from a standstill, rolling in at up to
  // 10 km/h, or once a faster car has slowed to that) until the pivot ends; rolling in faster it is the handbrake turn on
  // the move as before. (Martin 8 Dec: "if i start donuts before, then pull the handbrake ... the back kicks out again, as
  // the handbrake is engaged and there is no momentum it should not be the case. also increase from 5 kmh to 10 kmh":
  // in a donut the inside rear moves at about 10 km/h as the tail swings, so it is taken from there too. It is brought
  // to a stop no harder than PIVOT_HOLD_ACC, about what locked tyres do, so a car rolling in at 10 does not halt dead.)
  {
    const side = Math.sign(steerIn) * s.track / 2;
    const pvx = car.vx - side * car.yawRate, pvy = car.vy - car.b * car.yawRate, vIn = Math.hypot(pvx, pvy) * 3.6;
    // (car.pivotHold: 1 while it is being brought to a stop, 2 once it has stopped and stays planted, held as firmly as
    // the fronts pull)
    // (how fast the car goes is the slower of its middle and that wheel: in a donut the middle all but stands while the
    // tail swings round it, the inside rear wheel at 12 km/h and more)
    const vLow = Math.min(vIn, Math.hypot(car.vx, car.vy) * 3.6);
    if (!(pivot > 0) || load <= 0.2 || (car.pivotHold === 2 ? vIn : vLow) > PIVOT_HOLD_KMH[1]) car.pivotHold = 0;
    else if (vIn < 4) car.pivotHold = 2;
    else if (vLow < PIVOT_HOLD_KMH[0] && !car.pivotHold) car.pivotHold = 1;
    if (car.pivotHold) {
      const k = 1 - Math.exp(-dt * PIVOT_HOLD * Math.min(1, 2 * pivot)), most = car.pivotHold === 1 ? PIVOT_HOLD_ACC * dt : Infinity;
      let dx = k * pvx, dy = k * pvy; const d = Math.hypot(dx, dy);
      if (d > most) { dx *= most / d; dy *= most / d; }
      car.vx -= dx; car.vy -= dy;
    }
  }

  // ---- come to a clean stop instead of creeping on rounding noise
  if (load > 0.2 && throttle === 0 && Math.abs(car.vx) < 0.25 && Math.abs(car.vy) < 0.25 && Math.abs(slopeX) < crr + brakeTotal + 0.02 * m * G) {
    car.vx *= Math.exp(-dt * 8); car.vy *= Math.exp(-dt * 12); car.yawRate *= Math.exp(-dt * 12);
    if (Math.abs(car.vx) < 0.02) { car.vx = 0; car.vy = 0; car.yawRate = 0; }
  }
  if (speed < 1.5 && load > 0.2) {
    // (not while the rear wheels spin under throttle: a slide that has swung the car round carries on
    // sideways at a crawl with a little momentum and runs into the drive, rather than stopping dead for a
    // moment first, Martin 2026-11-21)
    const carry = throttle > 0.5 && !(brake > 0) ? Math.max(Math.min(1, Math.max(0, (car.slipVR - 2) / 3)) * SPIN_CARRY, car.pivot || 0) : 0;
    car.vy *= Math.exp(-dt * 6 * (1 - Math.max((car.slideMem || 0) * BURN_SETTLE_DRAG, carry)));
  }

  if (car.wallOwe > 0) payWall(car, dt);

  // (the step goes on in a function of its own, `moved`: see there. What it needs of the figures worked out above goes
  // over in STEP, a list of numbers that stays, so nothing is made for the call)
  STEP[0] = m; STEP[1] = L; STEP[2] = fx; STEP[3] = fz; STEP[4] = rx; STEP[5] = rz; STEP[6] = speed; STEP[7] = hw;
  STEP[8] = hFL; STEP[9] = hFR; STEP[10] = hRL; STEP[11] = hRR; STEP[12] = restY; STEP[13] = hb;
  moved(car, world, dt, rising, onRoof, stn, tip, sf, sr, dipOnly);
}

// The step's second half: the car put where its speed takes it, then what it met there (walls, kerbs, railings, low
// walls) and how its body lies. A function of its own for the browser's sake, not the reader's: V8 gives a function of
// over 60 KB of its bytecode to none but its simplest compilers (TurboFan's limit; `substep` was one function of
// 64.5 KB, over since about 5 Dec 2026, and a frame's physics took 46 millionths of a second where 7 would do, making
// 9 KB of numbers a frame for the collector on the way; found 15 Dec 2026 in the Rapla pass). The same lines in the
// same order, so not one figure of a drive changes (448,000 steps of every car in Rapla, Pärnu and Tartu, old against
// new, alike to the last bit). `node tools/fast-code.cjs` holds every function that runs often under the limit: when
// `substep` grows towards it, the next part to move out is a whole section, its figures over in STEP.
const STEP = new Float64Array(14);
function moved(car, world, dt, rising, onRoof, stn, tip, sf, sr, dipOnly) {
  const s = car.spec;
  const m = STEP[0], L = STEP[1], fx = STEP[2], fz = STEP[3], rx = STEP[4], rz = STEP[5], speed = STEP[6], hw = STEP[7];
  const hFL = STEP[8], hFR = STEP[9], hRL = STEP[10], hRR = STEP[11], restY = STEP[12], hb = STEP[13];
  // ---- integrate pose
  let wvx = car.vx * fx + car.vy * rx, wvz = car.vx * fz + car.vy * rz;
  car.x += wvx * dt; car.z += wvz * dt;
  car.yaw += car.yawRate * dt;

  // ---- collisions
  const hl = car.halfLen, hwid = car.halfWid;
  // push the body out along n (world, pointing away from the obstacle) by pen and bounce the
  // contact point at (ox, oz) from the car centre off it
  // (up over the ground, on a roof or in the air: what is lower than the car is not in its way. Over the ground
  // or the bridge's deck under it, that is: a car on a bridge is on the street. And on a roof however low, a shed's
  // or the foot of a lean-to, where the house under the wheels is no wall to the car on it. And with its middle
  // inside a house's outline, where no car on the street gets: come down into a yard between houses that the map
  // has as house with its roof at the ground, it drives there, and the houses round the yard are its walls)
  const yRef = car.tip ? Math.max(car.hy, car.tip.hS) : car.hy;
  const inside = world.wallTop !== undefined && world.sdfAt(car.x, car.z) < -0.3;
  // (and on a bridge well over the ground: the field's walls, fences and houses under it are not on it, Smuuli tee's
  // viaduct over Laagna tee's walls, Tallinn, 1 Dec 2026; world.wallTop has them stand on the ground there)
  const overDeck = world.wallTop !== undefined && world.deckUnder !== undefined && yRef - world.heightAt(car.x, car.z) > DECK_HIGH
    && world.deckUnder(car.x, car.z, yRef + 0.4) !== null;
  const high = world.wallTop !== undefined && (onRoof || inside || overDeck || yRef - world.floorAt(car.x, car.z, yRef + 0.4) > ROOF_HIGH);
  if (high) car.highAt = car.time;
  car.onHigh = high;
  const eased = car.highAt !== undefined && car.time - car.highAt < 1.5;
  let softly = world.softWalls === true;      // (the walls give: a drift run's, or one that gives to a sliding tail, softwall.js tailSlides)
  const contact = (nx, nz, ox, oz, pen, scrub) => {
    // velocity of the contact point (yaw is clockwise: v + w x r in the x/z plane)
    const pvx = wvx - car.yawRate * oz, pvz = wvz + car.yawRate * ox;
    const vn = pvx * nx + pvz * nz;
    // (up at roof height, just come down from there into something it was over, or standing inside a house: let
    // out of it at ROOF_OUT m/s over its own pace into it, for as long as that takes, where a car on the street
    // is put clear at once)
    if (eased) { const most = (ROOF_OUT + Math.max(0, -vn)) * dt; if (pen > most) { pen = most; car.highAt = car.time; } }
    car.x += nx * pen; car.z += nz * pen;
    if (vn >= 0) return;
    crashHit(car, nx, nz, wvx, wvz);          // (fast and square enough, it ends on its roof: crash.js)
    const give = softly ? giveOf(-vn) : 0;      // (a wall that gives: softwall.js; 0 is every other wall, as it was)
    const sw = scrub > 0 && world.wallSwing === true && !softly ? swingOf(-vn) : 0;
    const rn = (ox * nz - oz * nx) * (1 - ARM * give);
    const j = (-(1 + 0.15 * (1 - give) + SWING_BACK * sw) * vn) / (1 / m + (rn * rn) / car.iz);
    // friction along the obstacle
    const tx = -nz, tz = nx;
    const vt = pvx * tx + pvz * tz;
    const rt = ox * tz - oz * tx;
    let jt = -vt / (1 / m + (rt * rt) / car.iz);
    const jtMax = (0.35 - RUB * give) * j;
    jt = Math.max(-jtMax, Math.min(jtMax, jt));
    wvx += (j * nx + jt * tx) / m; wvz += (j * nz + jt * tz) / m;
    car.yawRate += (rn * j + rt * jt) / car.iz;
    // (a wall that scrubs, a box's `scrub`: the Helsinki Thunder circuit's, src/world/hel/thunder.js, and Ahvenisto's rails, hml/ahvenisto.js, on a lap: not
    // while its walls give, on a drift run)
    if (scrub > 0 && !softly) { const vs = wvx * tx + wvz * tz, k = sw > 0 ? wallSwing(car, vs, scrub, vn, dt, ox * fx + oz * fz, ox * rx + oz * rz, hl, hwid) : wallScrub(vs, scrub, vn, dt); wvx -= k * tx; wvz -= k * tz; }
    car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz;
    car.hit = Math.max(car.hit, -vn);
  };

  // ---- kerbs: each wheel remembers the kerb height where it last ran level and where that was; when it
  // has risen KERB_STEP above it, the wheel has met a kerb face between there and here
  if (world.kerbAt) {
    const KS = car.kerbS || (car.kerbS = Array.from({ length: 4 }, () => ({ h: null, base: 0, bx: 0, bz: 0, armed: false })));
    const sY = Math.sin(car.yaw), cY = Math.cos(car.yaw);
    for (let k = 0; k < 4; k++) {
      const W = KS[k];
      const lx = k < 2 ? car.a : -car.b, ly = k % 2 ? hw : -hw;
      const ox = sY * lx + cY * ly, oz = -cY * lx + sY * ly;
      const wx = car.x + ox, wz = car.z + oz;
      const kb = world.kerbAt(wx, wz);
      // (level: the kerb field flat under the wheel, checked across it only where it is changing)
      // (in the air, up on a roof or a deck, hanging over an edge or falling from one: no kerb under the wheel is met)
      let level = W.h === null || car.airborne || high || car.tip || car.tipped || Math.abs(kb - W.h) < 1e-4;
      if (!level) level = Math.hypot(world.kerbAt(wx + 0.03, wz) - kb, world.kerbAt(wx, wz + 0.03) - kb) < 0.0045;
      if (level) { W.base = kb; W.bx = wx; W.bz = wz; W.armed = true; }
      W.h = kb;
      if (!W.armed || kb - W.base < KERB_STEP) continue;
      W.armed = false;
      // where on the way it rose, which way the kerb faces there, and how high it is (its top a little behind the face)
      const dx = wx - W.bx, dz = wz - W.bz;
      let t0 = 0, t1 = 1;
      for (let q = 0; q < 7; q++) {
        const tm = (t0 + t1) / 2;
        if (world.kerbAt(W.bx + dx * tm, W.bz + dz * tm) - W.base > (kb - W.base) / 2) t1 = tm; else t0 = tm;
      }
      const ex = W.bx + dx * t1, ez = W.bz + dz * t1, e = 0.03;
      let nx = world.kerbAt(ex - e, ez) - world.kerbAt(ex + e, ez), nz = world.kerbAt(ex, ez - e) - world.kerbAt(ex, ez + e);
      const nl = Math.hypot(nx, nz);
      if (nl < 1e-6) continue;
      nx /= nl; nz /= nl;
      const rise = Math.max(kb, world.kerbAt(ex - nx * 0.15, ez - nz * 0.15)) - W.base;
      const pvx = wvx - car.yawRate * oz, pvz = wvz + car.yawRate * ox;
      const into = -(pvx * nx + pvz * nz), along = Math.abs(pvz * nx - pvx * nz);
      if (into <= 0) continue;
      const sev = Math.min(1.5, Math.max(0.1, (rise - 0.05) / 0.15));
      // a rounded edge (gentle slope across the face) takes less of a knock than a sharp one (Martin, 19 Nov):
      // slope at the face against the 2.5 of a 15 cm kerb with a 9 cm edge, down to about half
      const soft = Math.min(1, Math.max(0.5, nl / (2 * e) / 2.5));
      const rn = ox * nz - oz * nx;
      let dv, turn = 1;
      if (Math.atan2(into, along) < KERB_GLANCE * sev * soft && into < 2.5) {
        // glancing: back off the kerb with the wheel's speed into it gone (and a little bounce)
        const pen = Math.max(0, (wx - ex) * -nx + (wz - ez) * -nz) + 0.02;
        car.x += nx * pen; car.z += nz * pen;
        W.h = W.base; W.armed = true;
        dv = into * 1.15;
        turn = 0.35;           // (a tyre wall sliding along the kerb face hardly twists the car)
        car.kerbHit = Math.max(car.kerbHit || 0, 0.3 * sev * Math.min(1, into / 1.5));
      } else {
        dv = Math.min(into, KERB_KNOCK * sev * soft);
        car.kerbHit = Math.max(car.kerbHit || 0, sev * (0.5 + 0.5 * soft) * Math.min(1, (into + 0.15 * along) / 4));
        car.jolt = Math.max(car.jolt || 0, 0.5 + 0.5 * soft);
      }
      const j = dv / (1 / m + (turn * rn * rn) / car.iz);
      wvx += (j * nx) / m; wvz += (j * nz) / m;
      car.yawRate += (turn * rn * j) / car.iz;
      car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz;
    }
  }

  // stones: the wheels on them and the floor over them push the car about, and each is a circle for the body's
  // outline as wide as it is at the height of the bumper or sill that would meet it
  if (stn) {
    tmpH[0] = hFL; tmpH[1] = hFR; tmpH[2] = hRL; tmpH[3] = hRR;
    stoneForces(car, stn, s, dt, fx, fz, rx, rz, hl, hwid, tmpH, SUSP, wvx, wvz);
    if (stn.dvx !== 0 || stn.dvz !== 0) { wvx += stn.dvx; wvz += stn.dvz; car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz; }
  }
  // tree trunks: exact circles against the body rectangle
  const trunks = world.trunksNear ? world.trunksNear(car.x, car.z, Math.hypot(hl, hwid) + 1.2, tmpT, high ? tmpTT : undefined) : stn ? (tmpT.length = 0, tmpT) : null;
  if (stn) stoneEdges(car, stn, s, fx, fz, rx, rz, hl, hwid, trunks);
  if (trunks && trunks.length) {
    for (let pass = 0; pass < 2; pass++) {
      for (let t = 0; t < trunks.length; t += 3) {
        if (high && yRef > tmpTT[t / 3]) continue;              // over the tree's solid part: through its top
        const dx = trunks[t] - car.x, dz = trunks[t + 1] - car.z, R = trunks[t + 2] + 0.06;
        const lx = dx * fx + dz * fz, ly = dx * rx + dz * rz;      // trunk in car coordinates
        if (Math.abs(lx) >= hl + R || Math.abs(ly) >= hwid + R) continue;
        const cx = Math.max(-hl, Math.min(hl, lx)), cy = Math.max(-hwid, Math.min(hwid, ly));
        let nlx, nly, pen, px = cx, py = cy;
        if (cx !== lx || cy !== ly) {
          // trunk outside the outline, touching it
          const ex = cx - lx, ey = cy - ly, d = Math.hypot(ex, ey);
          if (d >= R) continue;
          nlx = ex / d; nly = ey / d; pen = R - d;
        } else {
          // trunk got inside the outline (a fast hit): send it back out through the side it came
          // in by, found by tracing back along the car's motion, or the nearest side when slow
          const vl = Math.hypot(car.vx, car.vy);
          let face;
          if (vl > 0.5) {
            const tX = car.vx > 0 ? (hl - lx) / car.vx : car.vx < 0 ? (-hl - lx) / car.vx : Infinity;
            const tY = car.vy > 0 ? (hwid - ly) / car.vy : car.vy < 0 ? (-hwid - ly) / car.vy : Infinity;
            face = tX < tY ? (car.vx > 0 ? 0 : 1) : (car.vy > 0 ? 2 : 3);
          } else {
            const ds = [hl - lx, lx + hl, hwid - ly, ly + hwid];
            face = ds.indexOf(Math.min(...ds));
          }
          if (face === 0) { nlx = -1; nly = 0; pen = hl - lx + R; px = hl; }
          else if (face === 1) { nlx = 1; nly = 0; pen = lx + hl + R; px = -hl; }
          else if (face === 2) { nlx = 0; nly = -1; pen = hwid - ly + R; py = hwid; }
          else { nlx = 0; nly = 1; pen = ly + hwid + R; py = -hwid; }
        }
        contact(fx * nlx + rx * nly, fz * nlx + rz * nly, fx * px + rx * py, fz * px + rz * py, pen);
      }
    }
  }
  // tyre walls that give (src/cars/tyrewall.js, the Pirita lap's): the stacks shoved about, squeezed against the wall's
  // back, their top tyres flying, the car thrown up and turned by them
  if (world.tyreWalls && !high) {
    tmpWV[0] = wvx; tmpWV[1] = wvz;
    tyreWallContacts(world, car, fx, fz, rx, rz, hl, hwid, m, dt, tmpWV);
    if (tmpWV[0] !== wvx || tmpWV[1] !== wvz) { wvx = tmpWV[0]; wvz = tmpWV[1]; car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz; }
  }
  // the tyre stacks a car may clip (src/cars/tyrestacks.js): their edges are in the ground for the wheels, and 20 cm in
  // their rows are a barrier that throws the car over into a lean (not up at roof height, where nothing so low is met)
  if (world.tyreStacks && !high) tyreContacts(world, car, fx, fz, rx, rz, hl, hwid, contact);
  // bushes that throw the car up as it meets them, not walls (src/cars/bushhop.js: the inside of Kose kurv)
  if (world.hopBushes && !high) {
    const keep = hopBushHits(world, car, fx, fz, rx, rz, hl, hwid);
    if (keep !== 1) { wvx *= keep; wvz *= keep; car.vx *= keep; car.vy *= keep; }
  }

  // thin solid boxes (guard rails, lane dividers, the walls between carriageways, the map's walls): exact
  // boxes against the body rectangle, by separating axes. The way out is along the axis it overlaps least
  // on, towards the side the car's middle is on, so a car part way into a thin barrier always goes back
  // out the way it came in; the end of a box that another box carries on from (a wall in pieces) is no way
  // out, so a car scraping along one does not catch on the joins.
  let boxes = world.solidsNear ? world.solidsNear(car.x, car.z, Math.hypot(hl, hwid) + 0.5, tmpB) : null;
  if (high && boxes && boxes.length) {
    tmpBB.length = 0;
    for (let k = 0; k < boxes.length; k++) if (world.solidTop(boxes[k], yRef + 0.4) > yRef + ROOF_STEP) tmpBB.push(boxes[k]);
    boxes = tmpBB;
  }
  // (a box up on something a street passes under, b.low its underside: a car whose top is below that drives under it;
  // Rumbi under Linnahall's promenade, whose planters and hatches stand on the deck over it)
  if (boxes && boxes.length) {
    let any = false;
    for (let k = 0; k < boxes.length; k++) if (boxes[k].low !== undefined) { any = true; break; }
    if (any) {
      tmpBL.length = 0;
      for (let k = 0; k < boxes.length; k++) if (boxes[k].low === undefined || yRef + CAR_TOP > boxes[k].low) tmpBL.push(boxes[k]);
      boxes = tmpBL;
    }
  }
  if (boxes && boxes.length) {
    const tail = !high && tailSlides(car, boxes);
    if ((softly || tail) && !high) {
      deep.d = 0;
      for (let k = 0; k < boxes.length; k++) boxContact(car, boxes[k], boxes, fx, fz, rx, rz, hl + PAD, hwid + PAD, find);
      tmpWV[0] = wvx; tmpWV[1] = wvz;
      const rear = tail && deep.ox * fx + deep.oz * fz < 0;
      if ((softly || rear) && cushion(car, m, dt, tmpWV, rear)) { wvx = tmpWV[0]; wvz = tmpWV[1]; car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz; softly = true; }
    }
    for (let pass = 0; pass < 2; pass++) {
      for (let k = 0; k < boxes.length; k++) boxContact(car, boxes[k], boxes, fx, fz, rx, rz, hl, hwid, contact);
    }
    softly = world.softWalls === true;
  }

  // everything else: the obstacle distance field (buildings, walls, the map edge). Samples next
  // to a trunk or a thin box are left out, those were handled above.
  let worst = 0.12, wpx = 0, wpz = 0, found = false;
  // (up at roof height the field's walls are only as tall as the house: the car's wheels at a point of its outline,
  // as it lies on the roof under it, against the top of what stands there)
  let slF = 0, slR = 0, stepPen = 0, stepNx = 0, stepNz = 0, stepOx = 0, stepOz = 0;
  if (high && !car.tip && Math.max(hFL, hFR, hRL, hRR) - Math.min(hFL, hFR, hRL, hRR) < L) {
    slF = (hFL + hFR - hRL - hRR) / 2 / L; slR = (hFR + hRR - hFL - hRL) / 2 / s.track;      // the roof's rise forward and to the right
  }
  // (a car on its way up brushes past a roof's edge: the wall counts as lower by how far the car rises in the next
  // BRUSH_T, and the end it has raised, the nose of a car that took off up a bank, by how far it is raised)
  const brush = high && rising && !car.tip ? Math.min(BRUSH_MAX, car.vyUp * BRUSH_T) : 0;
  const nose = brush ? Math.sin(car.pitch) : 0, lean = brush ? Math.sin(car.roll) : 0;
  const clearAt = (lx, ly) => {
    const x = car.x + fx * lx + rx * ly, z = car.z + fz * lx + rz * ly;
    return world.sdfAt(x, z) >= 0.12 || world.wallTop(x, z, yRef + 0.4) <= yRef + lx * slF + ly * slR + ROOF_STEP + brush + Math.max(0, lx * nose - ly * lean);
  };
  // how far in from a point of the outline, along the car (dx) or across it (dy), the car is clear of the wall;
  // looked for as far as the car reaches that way (a car that came down with its nose over a step between two
  // roofs is in it by a metre and more)
  const reachIn = (lx, ly, dx, dy) => {
    const far = (dx !== 0 ? 2 * hl : 2 * hwid) + 0.01;
    let a = 0.25;
    while (a < far && !clearAt(lx + dx * a, ly + dy * a)) a += 0.25;
    if (a >= far) return Infinity;
    let lo = a - 0.25, hi = a;
    for (let i = 0; i < 4; i++) { const mid = (lo + hi) / 2; if (clearAt(lx + dx * mid, ly + dy * mid)) hi = mid; else lo = mid; }
    return hi;
  };
  for (let k = 0; k < 10; k++) {
    // corners, side midpoints, bumper centres, quarter points
    const lx = k < 4 ? (k < 2 ? hl : -hl) : k < 6 ? 0 : k < 8 ? (k === 6 ? hl : -hl) : (k === 8 ? hl * 0.5 : -hl * 0.5);
    const ly = k < 4 ? (k % 2 ? hwid : -hwid) : k < 6 ? (k === 4 ? hwid : -hwid) : k < 8 ? 0 : (k === 8 ? hwid : -hwid);
    const ox = fx * lx + rx * ly, oz = fz * lx + rz * ly;
    if (trunks && nearTrunk(trunks, car.x + ox, car.z + oz)) continue;
    if (boxes && boxes.length && nearBox(boxes, car.x + ox, car.z + oz)) continue;
    const d = world.sdfAt(car.x + ox, car.z + oz);
    if (high) {
      if (d >= 0.12 || clearAt(lx, ly)) continue;
      // a wall higher than the car: out of it the way the car's outline went in, along the car, across it, or
      // both where the wall cuts a corner off
      const a = k < 4 || k === 6 || k === 7 ? reachIn(lx, ly, lx > 0 ? -1 : 1, 0) : Infinity;
      const b = ly !== 0 ? reachIn(lx, ly, 0, ly > 0 ? -1 : 1) : Infinity;
      let nlx, nly, pen;
      if (a === Infinity && b === Infinity) { const l = Math.hypot(lx, ly); nlx = -lx / l; nly = -ly / l; pen = 0.25; }
      else if (b === Infinity) { nlx = lx > 0 ? -1 : 1; nly = 0; pen = a; }
      else if (a === Infinity) { nlx = 0; nly = ly > 0 ? -1 : 1; pen = b; }
      else { const l = Math.hypot(1 / a, 1 / b); nlx = (lx > 0 ? -1 : 1) / a / l; nly = (ly > 0 ? -1 : 1) / b / l; pen = 1 / l; }
      if (pen > stepPen) { stepPen = pen; stepNx = fx * nlx + rx * nly; stepNz = fz * nlx + rz * nly; stepOx = ox; stepOz = oz; }
      continue;
    }
    if (d < worst) { worst = d; wpx = ox; wpz = oz; found = true; }
  }
  if (found) {
    world.sdfGrad(car.x + wpx, car.z + wpz, tmpG);
    const nx = tmpG[0], nz = tmpG[1];
    if (nx !== 0 || nz !== 0) contact(nx, nz, wpx, wpz, 0.12 - worst);
  }
  // (a car falling past the wall it went over, tip.js, is eased clear of it as it is off a terrace's wall)
  if (stepPen > 0) contact(stepNx, stepNz, stepOx, stepOz, car.tipped ? Math.min(stepPen, TIP_WALL * dt) : stepPen);

  // ---- bridge railings
  // (a car tipping over an edge, tip.js, hangs below the top it is leaving: its railings and walls are met from
  // up there, where its carrying wheels are)
  const topY = (car.tip ? Math.max(car.y, car.tip.hS) : car.y) + 0.4;
  // (felt at the nose, the middle and the tail, as the terrace walls below are: with the middle alone a car nosed
  // square against a railing had its front wheels past the deck's edge, and fell through the bridge, 26 Nov)
  let railD = 0, railX = 0, railZ = 0, railMu = 0, pierMu = 0;
  if (world.railPush) {
    const mid = world.railPush(car.x, car.z, topY, hwid, tmpR);
    if (mid) { railD = tmpR[2]; railX = tmpR[0]; railZ = tmpR[1]; railMu = tmpR[3]; }
    // (the nose and the tail against the railings of the deck the middle is on, and only an end that has been
    // inside them: a car reaching a deck from beside it, over the gap between the two decks of Sõpruse sild, is
    // not drawn in end by end; its middle, which has always been put inside at once, a metre in one step, is
    // eased in instead)
    const deck = world.deckUnder ? world.deckUnder(car.x, car.z, topY) : null;
    if (deck) {
      const ends = car.railIn || (car.railIn = [null, null, null]);
      if (!mid) ends[2] = deck;
      else if (ends[2] !== deck && railD > RAIL_IN * dt) railD = RAIL_IN * dt;
      for (let i = 0; i < 2; i++) {
        const k = i === 0 ? 0.6 : -0.6, ex = car.x + fx * hl * k, ez = car.z + fz * hl * k;
        if (world.deckUnder(ex, ez, topY) !== deck) ends[i] = null;
        else if (!world.railPush(ex, ez, topY, hwid, tmpR, deck)) ends[i] = deck;
        else if (ends[i] === deck && tmpR[2] > railD) { railD = tmpR[2]; railX = tmpR[0]; railZ = tmpR[1]; railMu = tmpR[3]; }
      }
    } else {
      if (car.railIn) car.railIn[0] = car.railIn[1] = car.railIn[2] = null;
      // (on the ground the nose and the tail meet a bridge's piers too: with the middle alone a car went at a pier head on
      // with its bonnet through it to the windscreen; Martin, 20 Dec 2026, of Rapla's pylons: "actually be the size they
      // looklike")
      if (world.pierAt !== undefined && pierEnds(car, world, topY, hwid, hl, fx, fz) > railD) { railD = PIER_OUT[2]; railX = PIER_OUT[0]; railZ = PIER_OUT[1]; railMu = 0; pierMu = PIER_OUT[3]; }
    }
  }
  if (railD > 0) {
    const nx = railX, nz = railZ;
    car.x += nx * railD; car.z += nz * railD;
    const vn = wvx * nx + wvz * nz;
    if (vn < 0) {
      crashHit(car, nx, nz, wvx, wvz);
      const sw = pierMu > 0 && world.wallSwing === true ? swingOf(-vn) : 0;
      wvx -= (1.1 + SWING_BACK * sw) * vn * nx; wvz -= (1.1 + SWING_BACK * sw) * vn * nz;
      // (a railing that scrubs, Rapla's supermoto bridge: rubbing along it takes speed off, as much as it is leant on)
      // (and, Martin 19 Dec 2026: "penalize a bit more the riding the railing", the body scraping along it slows the car
      // whatever it leans with: RAIL_RUB m/s/s for each unit of scrub)
      if (railMu > 0) {
        const vt = wvz * nx - wvx * nz, dv = Math.min(Math.abs(vt), -railMu * vn + railMu * RAIL_RUB * dt) * (vt < 0 ? -1 : 1);
        wvx += dv * nz; wvz -= dv * nx;
        if (-vn > car.railV) car.railV = -vn;
      }
      if (pierMu > 0) { const vs = wvz * nx - wvx * nz, k = sw > 0 ? wallSwing(car, vs, pierMu, vn, dt, nx * fx + nz * fz < 0 ? hl : -hl, nx * rx + nz * rz < 0 ? hwid : -hwid, hl, hwid) : wallScrub(vs, pierMu, vn, dt); wvx += k * nz; wvz -= k * nx; }
      car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz;
      car.hit = Math.max(car.hit, -vn);
    }
  }

  // ---- walls that only stop a car below their top (the Vanemuine terrace's retaining wall): felt at the nose,
  // the middle and the tail
  if (world.ledgePush) {
    let depth = 0, lnx = 0, lnz = 0, lk = -1, lo = 0;
    for (const k of [0.6, 0, -0.6]) {
      if (world.ledgePush(car.x + fx * hl * k, car.z + fz * hl * k, topY, hwid + 0.25, tmpR) && tmpR[2] > depth) { depth = tmpR[2]; lnx = tmpR[0]; lnz = tmpR[1]; lk = tmpR[3]; lo = hl * k; }
    }
    // (a barrier that gives, lukati.js: it bends back under the car and takes the car's speed into it away bit by bit,
    // as a spring and then as steel giving way, instead of stopping it at once. soft: { depth, dv }, what is left of
    // the overlap to put the car back by and how much of its speed into the barrier this step takes off)
    let soft = null;
    if (depth > 0 && world.ledgeGive) {
      const vn = wvx * lnx + wvz * lnz;
      soft = world.ledgeGive(lk, -vn, depth, dt);
      if (soft) depth = soft.depth;
    }
    // (falling past the wall it went over, its tail still against it: eased clear, not put clear at once)
    if (car.tipped && depth > TIP_WALL * dt) depth = TIP_WALL * dt;
    if (soft) {
      if (depth > 0) { car.x += lnx * depth; car.z += lnz * depth; }
      const vn = wvx * lnx + wvz * lnz;
      if (vn < 0) {
        crashHit(car, lnx, lnz, wvx, wvz);
        const d = Math.min(-vn, soft.dv);
        wvx += d * lnx; wvz += d * lnz;
        car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz;
        // (met at its nose or tail, the push turns the car along the barrier, as a wall's corner contact does)
        const rn = fx * lo * lnz - fz * lo * lnx;
        car.yawRate += (rn * d) / (1 / m + (rn * rn) / car.iz) / car.iz;
        car.hit = Math.max(car.hit, soft.hit);
      }
    } else if (depth > 0) {
      car.x += lnx * depth; car.z += lnz * depth;
      const vn = wvx * lnx + wvz * lnz;
      if (vn < 0) {
        crashHit(car, lnx, lnz, wvx, wvz);
        wvx -= 1.1 * vn * lnx; wvz -= 1.1 * vn * lnz;
        car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz;
        car.hit = Math.max(car.hit, -vn);
      }
    }
  }

  // (the blocks that stand out of a wall where riding it could pay: snag.js; not on a drift run, whose walls give)
  if (world.snags !== undefined && world.softWalls !== true) snagStep(car, world, fx, fz, rx, rz, hl, hwid);

  // ---- body attitude
  car.y = Math.max(car.hy, restY - 0.06);     // the drawn wheels may sink a little, not through the road
  const bump = ((sf.bump + sr.bump) / 2) * Math.min(1, speed / 12);
  // (an upshift biting snaps the body back on its springs a little harder than the pull alone, and it
  // shudders as the driveline winds up and springs back: bite)
  const shud = car.bite ? 0.6 + 0.4 * Math.cos((car.time - (car.biteAt ?? car.time)) * 53) : 0;
  // (and after a knock from a stone the body rocks on its springs: stoneKick)
  if (car.stone) stoneKick(car, dt);
  // (thrusters push through the body's middle and do not lift its nose; s.squat: how much of the usual squat
  // and dive a car's springs let through)
  // (a car held on the grid, car.gridHold, goes nowhere however its wheels spin: main.js puts it back on its spot
  // after each step, so the pull of its tyres, car.ax and car.ay, is not a squat or a lean of its body. It sat 2.6
  // degrees nose up on the gas and 1.3 down once the brake put it in reverse: seen by the others as creeping to and fro)
  const pull = car.gridHold ? 0 : 1;
  const axBody = pull * (car.ax - (car.thrustN || 0) / (car.spec.mass - (car.gasOut || 0))) * (car.spec.squat ?? 1);
  const tPitch = car.groundPitch + axBody * 0.0075 + bump * 0.012 * Math.sin(car.time * 31 + car.x) + (car.bite || 0) * 0.026 * shud + (car.stone ? car.stone.kP : 0);
  // (s.lean: how much of the usual body roll in a bend a car's springs let through)
  const tRoll = car.groundRoll - pull * (car.ayLean ?? car.ay) * 0.011 * (s.lean ?? 1) + bump * 0.014 * Math.sin(car.time * 27 + car.z * 1.3) + (car.stone ? car.stone.kR : 0);
  if (car.airborne || car.landOn) {
    // nothing to turn the body in flight: it keeps the rotation it left the ground with
    // (and coming down leaning, its wheels' springs turn it, landWheels)
    car.pitch += car.pitchRate * dt;
    car.roll += car.rollRate * dt;
    if (car.tipped) {
      // (let go over an edge, tip.js: the turning it left with dies away in the air, and it does not go right over)
      const k = Math.exp(-dt / TIP_AIR_T);
      car.pitchRate *= k; car.rollRate *= k;
      car.pitch = Math.max(-TIP_AIR_MAX, Math.min(TIP_AIR_MAX, car.pitch));
      car.roll = Math.max(-TIP_AIR_MAX, Math.min(TIP_AIR_MAX, car.roll));
    }
  } else {
    const p0 = car.pitch, r0 = car.roll;
    // (just after a wheel has rolled up a kerb the body follows the ground at once: the knock)
    const follow = Math.min(1, dt * (9 + 16 * Math.max(car.jolt || 0, car.bite || 0)));
    let dp = (tPitch - car.pitch) * follow, dr = (tRoll - car.roll) * follow;
    // (a fast car's small dip over an edge, tip.js: on the ground it is a car down from a jump, its body follows
    // the ground as ever; a slow fall back from it would lag behind a slope it lands on and throw it up off that)
    if (dipOnly) car.tipped = 0;
    if (car.tipped) {
      // (down on its nose or its side after an edge: it drops back onto its wheels, no faster than a car falls over)
      // (it starts to fall from rest and gathers pace)
      car.tipped = Math.min(TIP_BACK, car.tipped + TIP_BACK_A * dt);
      const lim = car.tipped * dt;
      if (Math.abs(tPitch - car.pitch) < 0.08 && Math.abs(tRoll - car.roll) < 0.08) car.tipped = 0;
      dp = Math.max(-lim, Math.min(lim, dp)); dr = Math.max(-lim, Math.min(lim, dr));
    }
    car.pitch += dp;
    car.roll += dr;
    const k = Math.min(1, dt * 12);
    car.pitchRate += (Math.max(-0.7, Math.min(0.7, (car.pitch - p0) / dt)) - car.pitchRate) * k;
    car.rollRate += (Math.max(-0.5, Math.min(0.5, (car.roll - r0) / dt)) - car.rollRate) * k;
    // (an end over an edge: the body lies as tip.js has it, about that axis)
    if (tip) {
      if (tip.ax === 0) { car.pitch = tip.ang; car.pitchRate = tip.rate; } else { car.roll = tip.ang; car.rollRate = tip.rate; }
    }
  }
  const roll1 = (car.vx / s.wheelRadius) * dt, k1 = ((car.reversing ? -1 : 1) / s.wheelRadius) * dt;
  car.wheelSpin += roll1;
  car.wheelSpinF += roll1 + car.slipVF * k1;
  // (with the handbrake on the rear wheels are locked, as the tyre model has them: they stand still on the screen too,
  // where they turned with the car's speed, Martin 2026-12-08)
  if (!(hb > 0)) car.wheelSpinR += roll1 + car.slipVR * k1;
}

// A crashed car that has come back down onto its wheels (crash.js) is the driver's again: where it stands, as it
// rolls, its engine started, nothing left of the crash. (Also for a car left lying when the garage opens.)
export function standUp(car) {
  const vx = car.vx, vy = car.vy, soot = car.sootKm;
  const wheels = car.crash && car.crash.ph === 'settle';
  resetCar(car, { x: car.x, z: car.z, yaw: car.yaw, y: car.y });
  car.sootKm = soot;
  if (wheels) { car.vx = vx; car.vy = vy; }
}

export function resetCar(car, pose) {
  car.x = pose.x; car.z = pose.z; car.yaw = pose.yaw; car.y = pose.y ?? car.y;
  car.hy = car.y; car.vyUp = 0; car.lastGround = null; car.load = 1;
  car.airborne = false; car.airTime = 0; car.landed = 0; car.pitchRate = car.rollRate = 0;
  car.tip = null; car.tipped = 0; car.roofG?.fill(NaN); car.highAt = undefined; car.onHigh = false; car.rise = 0; car.onTop = car.carriedBy = null;
  car.vx = car.vy = car.yawRate = 0;
  car.steer = 0; car.slipV = car.slipVF = car.slipVR = 0; car.spin = 0; car.useF = car.useR = 0; car.gear = 1; car.shiftTimer = 0; car.manual = 0; car.locked = false; car.reversing = false; car.burnHold = false; car.yawPrev = undefined; car.yawAcc = 0; car.bandT = 0; car.inDonut = false; car.bog = 0; car.donutVmax = 0; car.liftSoft = 0; car.donutYaw = undefined; car.kickSoft = 0; car.boost = 0; car.shaft = 0; car.carry = 0; car.revCut = 0; car.csHold = 0; car.slipRPrev = 0; car.evSlide = 0; car.tcK = undefined; car.stabV = 0; car.sootKm = 0; car.free = undefined; car.dump = 0; car.hbOpen = false; car.giveT = 0; car.giveDur = undefined; car.inT = 0; car.inDir = 0; car.airF = car.airR = false; car.splitR = car.splitSt = car.splitRate = car.splitOut = undefined;
  car.inWater = false; car.sunk = false; car.waterTime = 0;
  // (the options' MANUAL gearbox, car.hand: put somewhere, the lever is in first; the drag strip keeps its own, car.stick)
  if (!car.stick) { car.neutral = false; car.stickRev = false; }
  car.pitch = car.roll = 0; car.ax = car.ay = car.ayLean = 0; car.hit = 0; car.crash = null; car.kerbHit = 0; car.jolt = 0; car.bite = 0; car.kerbS = null; car.stone = null; car.bushIn = null; car.wallOwe = 0;
  car.rpm = car.spec.engine.idle ?? 0; car.kw = 0; car.regenIn = car.pedalIn = 0;
  if (car.rocket) { car.rocket.flight = null; car.thrustN = 0; }
}
