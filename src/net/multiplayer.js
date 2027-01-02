// Simple multiplayer: everyone who has the game open drives in the same world.
//
// No accounts. A browser gets a default name from the server (one nobody has finished a lap
// with) and keeps it in localStorage; it can be changed in the garage. Positions go through
// one WebSocket to the lobby on the server (worker/index.js), about ten times a second and only
// while somebody else is online. Other cars are drawn a little in the past and interpolated, with
// their name floating above them, and bump into ours: each browser pushes its own car out of
// the other one, so both sides see the same knock. Except on a hotlap: a car whose lap timer is
// running tells the others so (flag 8), wears a glow and a HOTLAP tag on their screens, and no car
// bumps into it or is bumped by it, on either side, so nobody can spoil a lap in progress. The same for a car
// just put on the start, while it stays in the start lane (flag 64, src/race/startlane.js), without glow or tag.
import { api, TARTU, TALLINN, RAPLA, VANAMOISA, CITY, countryOf } from '../city.js';
import { VANAMOISA_PRACTICE } from '../race/vanamoisapractice.js';
import { DRIFT_TOP, DRIFT_LEAST } from '../race/driftscore.js';
import { DRIFT_ON, RUNS_ON, SWITCHED, LAPS_STAY, driftLap } from '../race/driftboards.js';
import { RUN_TOP, RUN_LEAST } from '../race/driftruns.js';
import { CIRCUIT_NAME } from '../race/circuit.js';
import { MOVING } from '../shadowcache.js';
import { evenDepth } from '../evendepth.js';
import * as THREE from 'three';
import { CARS } from '../cars/specs.js';
import { escapeHtml, fmtTime } from '../race/race.js';
import { STEALTH } from './stealth.js';
import { KUDOS_GAP_S, KUDOS_PAIR, KUDOS_KEEP, KUDOS_UNDO_S, kudosFrom, kudosFair, kudosLast } from './kudosrules.js';
import { jobs } from '../jobs.js';
import { onLeave } from '../iphone.js';
import { oneGo } from '../still.js';
import { asSeen } from '../longlens.js';
import { outside } from '../hitches.js';
import { POSE_DEC, pack, unpack, replayAt, turnedAbout } from '../race/replay.js';
import { LINE_TRACK, lineAll, lineStealth, lineWorth, PART_KINDS, LINE_VELO, LINE_RX, LINE_SPEED } from '../race/laplines.js';
import { flightPose, flightPath, flightNozzles, touchTime, packPlan, unpackPlan, NOZ, NOZ_DOWN } from '../cars/thrust.js';
import { CRASH_FLAG } from '../cars/crash.js';
import { settleWheels, settleShare } from '../cars/suspension.js';
import { STANDINS } from './standins.js';
import { ADJ, NOUN } from './names.js';
import { badName } from '../../worker/badnames.js';
import { cleanPlate, plateIn, plateLetters, PLATE_OF } from './plates.js';
import { setCarPlate, dropPlate } from '../cars/plate.js';
import { fadeKind } from '../cars/carkinds.js';
import { onTopOf } from '../cars/tops.js';
import { STILL, STILL_S } from '../race/gatezone.js';

const NAME_KEY = 'kvissuroam.name';
// Our own number plate, '' for each car's own (src/net/plates.js): one a country, as each writes them its own way. Until one is typed in a country it is
// another's in that country's order (213 TAO is TAO-213 in Finland)
const PLATE_KEY = { EST: 'kvissuroam.plate', FIN: 'kvissuroam.plate.fi', LV: 'kvissuroam.plate.lv' };
const PLATE_HERE = PLATE_OF[countryOf(CITY)];
function keptPlate() {
  const own = lsGet(PLATE_KEY[PLATE_HERE]);
  if (own != null) return cleanPlate(own, PLATE_HERE);
  for (const c of ['EST', 'FIN', 'LV']) { const p = cleanPlate(plateIn(PLATE_HERE, cleanPlate(lsGet(PLATE_KEY[c]) || '', c)), PLATE_HERE); if (p) return p; }
  return '';
}
// (each city's own: a lap still waiting when the page changed city was sent to the other city's room, which keeps no
// lap with another room's ticket and answers as if it had, so the lap was struck off here and never reached its own
// board, 29 Nov 2026. Tartu's keep their names, so nothing waiting there is lost.)
const PENDING_KEY = TARTU ? 'kvissuroam.pendingLaps' : `kvissuroam.pendingLaps.${CITY}`;      // (each city's room its own: 'tallinn', 'parnu')
const SENT_KEY = TARTU ? 'kvissuroam.sentLaps' : `kvissuroam.sentLaps.${CITY}`;      // laps the server has confirmed, as car|ms
const SEND_HZ = 10;
// With nobody within LONELY metres of our car, our position goes out SEND_HZ_FAR times a second: to the
// others we are then at most a block on the horizon or an arrow on the map. Each message a player sends
// counts against the server's free daily allowance (Cloudflare counts 20 incoming messages as one request,
// 100 000 a day), and the server passes every one on to everybody else.
const SEND_HZ_FAR = 3, LONELY = 600;
// and SEND_HZ only with another car within CLOSE metres (near enough to bump, or to be seen whole), else
// SEND_HZ_MID: half the messages for players spread round the map (the server's limit is about 1,000 a
// second in all, 100 players at ten each; Martin 2026-11-24)
const SEND_HZ_MID = 5, CLOSE = 150;
const DELAY = 0.15;              // seconds other cars are drawn behind real time
// (in bundles, a position waits up to one bundle, 0.1 s, at the server before it is passed on, so the
// cars are drawn a little further back: then there is nearly always a newer position to glide towards)
const DELAY_BUNDLED = 0.21;
const RESTITUTION = 0.35;
const MAX_OTHERS = 150;
const AWAY_S = 30;              // a driver who steps into the garage, the menu or another tab still counts this long (Martin, 2026-11-22)
const HOT = 8;                   // flag: this car's lap timer is running
const HEARD_S = 2.5;             // a car whose last position is younger than this is still there (a far one comes once a second)
const FRESH = 64;                // flag: just put on the start and still in the start lane (src/race/startlane.js)
// flag: on the way from Pirita-Kose's start to its line for a flying lap (always with FRESH): the glow under the car as
// on a hotlap, without the HOTLAP tag (Martin 1 Dec 2026: "if i spawn back to kloostrimetsa start then make me halo if
// im on the way to the start finish to start a flying lap"). Bit 13: 1024-4096 are what drives the car (INP_SHIFT)
const OUTLAP = 8192;
const THRU = HOT | FRESH;        // either: nobody bumps this car
// A car that just appeared where it is (its first position, R, the map, or a place a script made up) does not push
// ours for this long (26 Nov 2026: a car that does not exist could be thrown at anyone driving freely). The server
// flags such a car as FRESH for the same time (worker/index.js V_MAX), so pages from before this pass through it too.
const NEW_S = 2;
const FANS_OFF = 256;            // flag: a fan car's suction fans are switched off (no dust from it)
const BOOSTING = 128;            // flag: a Rocket's rear nozzles are blowing (src/cars/thrust.js; 64 is the start lane's)
// what is driving the car (Martin 27 Nov: the mark beside a watched player's name, src/spectate.js): bits 1024-4096 of
// the flags, 0 from a page from before this, then kb, pad, wheel, touch (src/race/inpicons.js)
const INP_SHIFT = 10, INP_KINDS = ['', 'kb', 'pad', 'wheel', 'touch'];
export const inpOfPose = (p) => INP_KINDS[((p?.[20] | 0) >> INP_SHIFT) & 7] || null;
// the gear it is in (Martin 9 Dec 2026: "replays and watching are missing the gear change sounds"): bits 16384-245760 of
// the flags, 0 from a page from before this, 15 in neutral (the drag strip's lever, the MANUAL gearbox), else the gear.
// The others hear its changes from it (src/audio-shift.js remoteShift), and a lap's or a drag race's replay keeps it.
// (worker/index.js cleanPose lets the flags go to 2^20 for it)
const GEAR_SHIFT = 14, GEAR_N = 15;
export const gearOfPose = (p) => { const g = ((p?.[20] | 0) >> GEAR_SHIFT) & 15; return g === GEAR_N ? -1 : g; };
// A see-through car's solid pieces where the picture has edge smoothing (see setFade): not blended, but each pixel's
// samples given to the piece in the share of its strength (alpha to coverage), so many pixels a sample more and so
// many a sample less by a fine pattern on the screen (the 4 by 4 ordered one; COVER_FADE is one sample's share).
// Part of three's own shader text, behind a define that only those pieces set.
THREE.ShaderChunk.alphatest_fragment = `
#ifdef COVER_FADE
  {
    // (a cut-out picture, a badge: cut where it is cut at full strength, not wherever the fade takes it under the limit)
    #ifdef USE_ALPHATEST
      if (diffuseColor.a < alphaTest * opacity) discard;
    #endif
    ivec2 fadeP = ivec2(gl_FragCoord.xy) & 3;
    int fadeX = fadeP.x ^ fadeP.y;
    float fadeN = (float(((fadeX & 1) << 3) | ((fadeP.y & 1) << 2) | (fadeX & 2) | ((fadeP.y & 2) >> 1)) + 0.5) / 16.0;
    diffuseColor.a = clamp(diffuseColor.a + (fadeN - 0.5) * COVER_FADE, 0.0, 1.0);
  }
#else
${THREE.ShaderChunk.alphatest_fragment}
#endif
`;
const STAMP = 21;                // position's slot for when it was taken (see addPose)
const POSE_SC = POSE_DEC.map((d) => 10 ** d);
// Many players online (Martin 2026-11-23: 22 online felt laggy, and the names crowded the road). A car
// past DETAIL metres is a small block in its paint colour, all such blocks one draw call (a whole car is
// 11-12 pieces of 50-75 thousand triangles, a few pixels tall that far away); past FAR it is not drawn at
// all (the map arrows and the list still show it). Names float over the TAGS nearest within TAG_DIST.
const DETAIL = 110, DETAIL_LOW = 75;
const FAR = 900;
const TAG_DIST = 150, TAGS = 6, TAGS_LOW = 4;   // (was every car within 600 m); a name that would cover a nearer one is left out
const SHADOW_DIST = 60;          // only cars this near cast a shadow
// A pack (Martin 2026-11-24, lag in a race of 19 with 60 online): every car within DETAIL was drawn whole, 50 to 75
// thousand triangles and a dozen pieces each, and again for the sun's shadow within SHADOW_DIST: at a race start
// twenty such cars about doubled what the graphics card draws. Now only the WHOLE nearest are whole (the rest that
// far are blocks). Their shadows are their stand-ins' since 17 Dec 2026 (see farCars' near twins).
const WHOLE = 10, WHOLE_LOW = 6;
// past this a whole car is drawn with its pieces' lighter forms (src/cars/models/index.js carLod; 17 Dec 2026)
const LOD_D = 25;
// Phones (Martin 2026-11-24, getting ready for 50 and more online): each kind of car another player drives
// is built once on this page (its template, about 16 MB on the graphics card and 19 MB of memory), and 22
// players in 12 kinds of car added some 400 MB on an emulated phone, more than an iPhone has to spare. On
// a phone a car is built only once it comes within LEAN_NEAR metres, and at most LEAN_KINDS kinds; any
// other is a block in the player's map colour.
const LEAN_NEAR = 120, LEAN_KINDS = 3;
// `wholeKinds()` (an older iPhone, src/main.js wholeCars) asks for fewer kinds, or none, and nearer: [kinds, metres], or null for the figures above.
// Each kind's build is some 100 MB for a second on such a phone, and all else comes in its first seconds of driving too (24 Dec 2026).
// Which 3 (Martin 2026-11-24: "could it be the 3 cars that are the most in the race"): the first kinds to come near
// take the places, but every LEAN_PICK seconds the kinds are counted (in a race we are in: the racers; else the cars
// within LEAN_POOL metres) and a kind with LEAN_MARGIN more cars than the least driven one held takes its place:
// that kind's cars become stand-ins and its template is freed from the page and the graphics card (dropModel).
const LEAN_POOL = 240, LEAN_PICK = 2, LEAN_MARGIN = 2;
// what the server does to a name (worker/index.js cleanName), so the name box shows what the others see
const cleanName = (s) => String(s || '').normalize('NFC')
  .replace(/[\u0000-\u001f\u007f-\u009f<>\u00ad\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\ufff9-\ufffb]/g, '')
  .replace(/(\p{M}{2})\p{M}+/gu, '$1')
  .replace(/\s+/g, ' ').trim().slice(0, 20).trim();
// a position from another browser: numbers only (the server checks too; a word in here used to stop the picture)
const poseOk = (p) => Array.isArray(p) && p.length >= 9 && p.length <= 24 && p.every((v) => typeof v === 'number' && Number.isFinite(v));


const KUDOS_KEY = 'kvissuroam.kudos';
const LIKED_KEY = 'kvissuroam.liked';     // the names we gave a thumbs up today (the player's own, no city)
function lsGet(k) { try { return localStorage.getItem(k); } catch { return null; } }
function lsSet(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } }

// The glow under a car on a hotlap: one soft rounded outline, drawn once and shared by every such car.
let haloParts = null;
function haloMesh() {
  if (!haloParts) {
    const W = 128, H = 256, c = document.createElement('canvas');
    c.width = W; c.height = H;
    const g = c.getContext('2d');
    const box = (inset, r) => { g.beginPath(); g.roundRect(inset, inset, W - inset * 2, H - inset * 2, r); };
    g.shadowColor = '#ff2bd6'; g.shadowBlur = 22;
    g.strokeStyle = 'rgba(255, 43, 214, .9)'; g.lineWidth = 10; box(26, 34); g.stroke();
    g.shadowBlur = 6; g.shadowColor = '#ffffff';
    g.strokeStyle = 'rgba(255, 214, 248, .95)'; g.lineWidth = 3; box(26, 34); g.stroke();
    g.shadowBlur = 0;
    const fill = g.createRadialGradient(W / 2, H / 2, 10, W / 2, H / 2, H / 2);
    fill.addColorStop(0, 'rgba(138, 63, 252, .30)'); fill.addColorStop(1, 'rgba(255, 43, 214, .12)');
    g.fillStyle = fill; box(30, 30); g.fill();
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    const geo = new THREE.PlaneGeometry(1, 1);
    geo.rotateX(-Math.PI / 2);
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      fog: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    haloParts = { geo, mat };
  }
  const m = new THREE.Mesh(haloParts.geo, haloParts.mat);
  m.name = 'hotlap glow';
  m.renderOrder = 2;
  m.frustumCulled = false;
  return m;
}

// The far stand-in: a low car shape, unit sized (scaled per car to its width, height and length), coloured per
// car. One InstancedMesh for every far car; made with the game, so its shader is compiled at loading and not
// while driving. (Martin 2026-11-24: cars that caught up looked like bricks. On a phone a fourth kind of car
// stays a stand-in however near, see LEAN_KINDS, so it has a bonnet, a boot, dark windows and wheels: 68
// triangles, still one draw call. The windows and wheels are dark by their vertex colour, which the
// car's colour multiplies.)
const noCast = (c) => { if (c.isMesh) c.castShadow = false; };
function nearShown() { this.count = this.userData.shade; }
function nearHidden() { this.count = 0; }
// (drawn once, with none in it: its program and shape are on the card, and from then on it is in the scene only while a
// whole car stands near. Twenty empty kinds went through the shadow pass and the frame every frame, 22 Dec 2026)
function nearDrawn() { this.userData.drawn = true; }
const NEAR_DEPTH = evenDepth(new THREE.MeshDepthMaterial());      // (their own depth material, the same program as three's: that one went from copies to plain shapes and back in every shadow pass, its program looked up anew each time)
function farCars(scene, max) {
  const pos = [], col = [];
  const PAINT = [1, 1, 1], GLASS = [0.1, 0.11, 0.14], TYRE = [0.05, 0.05, 0.05];
  const tri = (a, b, c, k) => { pos.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) col.push(...k); };
  const quad = (a, b, c, d, k) => { tri(a, b, c, k); tri(a, c, d, k); };
  // a side profile (z forward -0.5 to the back 0.5, y up), made solid across x from -w to w; the profile goes
  // round clockwise seen from +x. kind(i) colours the strip from point i to i+1.
  const prism = (pr, w, kind, sideK) => {
    const n = pr.length;
    for (let i = 0; i < n; i++) {
      const [z0, y0] = pr[i], [z1, y1] = pr[(i + 1) % n];
      quad([w, y0, z0], [w, y1, z1], [-w, y1, z1], [-w, y0, z0], kind(i));
    }
    for (let i = 1; i < n - 1; i++) {
      tri([w, pr[0][1], pr[0][0]], [w, pr[i + 1][1], pr[i + 1][0]], [w, pr[i][1], pr[i][0]], sideK);
      tri([-w, pr[0][1], pr[0][0]], [-w, pr[i][1], pr[i][0]], [-w, pr[i + 1][1], pr[i + 1][0]], sideK);
    }
  };
  // body: bumper, bonnet, the deck under the windows, boot lid, tail, underside
  prism([[-0.5, 0.13], [0.5, 0.13], [0.5, 0.47], [0.43, 0.56], [-0.12, 0.58], [-0.46, 0.5], [-0.5, 0.4]], 0.5, () => PAINT, PAINT);
  // cabin: windscreen, roof (painted), rear window; its sides are the side windows
  prism([[-0.15, 0.57], [0.4, 0.57], [0.25, 0.94], [0.0, 0.95]], 0.42, (i) => (i === 2 ? PAINT : GLASS), GLASS);
  // wheels: an octagon on each side, a little outside the body (round on a car of 4.5 by 1.45 m)
  const R = 0.21, RZ = R * 1.45 / 4.4;
  for (const sx of [1, -1]) for (const zc of [-0.32, 0.32]) {
    const x = 0.505 * sx, c = [x, R, zc];
    for (let k = 0; k < 8; k++) {
      const a0 = (k / 8) * Math.PI * 2, a1 = ((k + 1) / 8) * Math.PI * 2;
      const p0 = [x, R + Math.sin(a0) * R, zc + Math.cos(a0) * RZ], p1 = [x, R + Math.sin(a1) * R, zc + Math.cos(a1) * RZ];
      if (sx > 0) tri(c, p1, p0, TYRE); else tri(c, p0, p1, TYRE);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  const mesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true }), max);
  mesh.name = 'remote far cars';
  mesh.setColorAt(0, new THREE.Color(0xffffff));
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.count = 0;
  mesh.frustumCulled = false;            // (spread over the whole map; one draw call either way)
  mesh.visible = false;
  scene.add(mesh);
  // and one for each car in STANDINS: its own shape and colour (one draw call for each kind that has a car
  // drawn so; the same material, so no new shader is ever compiled for them)
  const kinds = new Map(), all = [mesh];
  for (const [id, sd] of Object.entries(STANDINS)) {
    const m = new THREE.InstancedMesh(standinGeo(sd), mesh.material, max);
    m.name = `remote far cars ${id}`;
    m.setColorAt(0, new THREE.Color(0xffffff));
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    m.count = 0;
    m.frustumCulled = false;
    m.visible = false;
    m.userData.paint = new THREE.Color(sd.paints?.[CITY] || sd.paint);   // (the bus in its city's colour)
    scene.add(m);
    kinds.set(id, m);
    all.push(m);
  }
  // (Martin 26 Nov: in the start crowd the whole cars around ours were see-through and the stand-ins solid.) Each of
  // these has a twin for the cars passing through ours and near it (see setFade): the same shape, the same buffers,
  // the car's strength read per car (instanceAlpha). One material for all the twins, so one more shader for all the
  // stand-ins, made with the game (compiled with the rest at DRIVE, never while driving), and a twin is drawn, one
  // draw call, only while it holds a car. How it is see-through (blended, or alpha to coverage) is see() in
  // createMultiplayer, as for the whole cars.
  const ghost = mesh.material.clone();
  ghost.onBeforeCompile = (s) => {
    s.vertexShader = `attribute float instanceAlpha;\nvarying float vGhostA;\n${s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n\tvGhostA = instanceAlpha;')}`;
    s.fragmentShader = `varying float vGhostA;\n${s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n\tdiffuseColor.a *= vGhostA;')}`;
  };
  ghost.customProgramCacheKey = () => 'standin-ghost';
  for (const m of [...all]) {
    const g = new THREE.BufferGeometry();
    for (const k in m.geometry.attributes) g.setAttribute(k, m.geometry.attributes[k]);    // (the same buffers on the card)
    const alpha = new THREE.InstancedBufferAttribute(new Float32Array(max).fill(1), 1);
    alpha.setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('instanceAlpha', alpha);
    const t = new THREE.InstancedMesh(g, ghost, max);
    t.name = `${m.name} see-through`;
    t.setColorAt(0, new THREE.Color(0xffffff));
    t.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    t.count = 0;
    t.frustumCulled = false;
    t.visible = false;
    t.userData.alpha = alpha;
    scene.add(t);
    m.userData.ghost = t;
    all.push(t);
  }
  // And each (the plain one and each kind's) has a twin for the WHOLE cars near us (Martin 17 Dec 2026, of ten cars at
  // Tartu's start: "do all"): the stand-in of every car drawn whole is written into it too, never drawn in the frame
  // (count 0 there), only in the sun's shadow pass (so a whole car's shadow is its stand-in's: ten cars' shadows were
  // 200 thousand triangles at the start line, four of them, now a few thousand for all ten) and in the car's mirror and
  // the water's (`simple`, where the whole cars are hidden). The same material and buffers as the stand-ins: no
  // program more, nothing sent.
  const nears = [];
  for (const m of [mesh, ...kinds.values()]) {
    const t = new THREE.InstancedMesh(m.geometry, m.material, max);
    t.name = `${m.name} near`;
    t.setColorAt(0, new THREE.Color(0xffffff));
    t.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    t.count = 0;
    t.frustumCulled = false;
    t.castShadow = true;
    t.userData.shade = 0;
    t.onBeforeShadow = nearShown; t.onAfterShadow = nearHidden; t.onAfterRender = nearDrawn;
    t.customDepthMaterial = NEAR_DEPTH;
    scene.add(t);
    MOVING.add(t);                       // (drawn over the kept shadow every frame: src/shadowcache.js)
    m.userData.near = t;
    nears.push(t);
  }
  for (const m of [...all, ...nears]) { m.userData.n = 0; m.userData.cols = []; }
  return { mesh, all, ghost, nears, of: (id) => kinds.get(id) || null };
}

// A car's stand-in shape from its STANDINS entry, in metres: the body up to the windows (or its whole outline
// where it has none), the cabin over the windows (dark sides, dark windscreen and rear window where the roof
// line is steep, painted roof), a roof band over the windows where glassTop is given (the bus), and wheels.
// Some 160 triangles.
function standinGeo(sd) {
  const pos = [], col = [];
  const PAINT = [1, 1, 1], GLASS = [0.1, 0.11, 0.14], TYRE = [0.05, 0.05, 0.05];
  // a triangle facing out along (ox, oy, oz)
  const tri = (a, b, c, k, ox, oy, oz) => {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    if (nx * ox + ny * oy + nz * oz < 0) pos.push(...a, ...c, ...b); else pos.push(...a, ...b, ...c);
    for (let i = 0; i < 3; i++) col.push(...k);
  };
  const quad = (a, b, c, d, k, ox, oy, oz) => { tri(a, b, c, k, ox, oy, oz); tri(a, c, d, k, ox, oy, oz); };
  const N = sd.top.length, z0 = sd.z[0], z1 = sd.z[1], dz = (z1 - z0) / N;
  // a solid between two lines over the steps i0..i1 (a step's line is at its middle; the ends run to the
  // car's front and back), w wide either side; topK(i) colours the top from step i to i+1
  const column = (i0, i1, lo, hi, w, sideK, topK, endK) => {
    const zs = [], los = [], his = [];
    for (let i = i0; i <= i1; i++) { zs.push(z0 + (i + 0.5) * dz); los.push(lo(i)); his.push(hi(i)); }
    zs[0] = i0 === 0 ? z0 : z0 + i0 * dz;
    zs[zs.length - 1] = i1 === N - 1 ? z1 : z0 + (i1 + 1) * dz;
    for (let j = 0; j < zs.length - 1; j++) {
      const za = zs[j], zb = zs[j + 1];
      for (const sx of [1, -1]) quad([sx * w, los[j], za], [sx * w, los[j + 1], zb], [sx * w, his[j + 1], zb], [sx * w, his[j], za], sideK, sx, 0, 0);
      quad([w, his[j], za], [w, his[j + 1], zb], [-w, his[j + 1], zb], [-w, his[j], za], topK(j + i0, (his[j + 1] - his[j]) / (zb - za)), 0, 1, 0);
      quad([w, los[j], za], [w, los[j + 1], zb], [-w, los[j + 1], zb], [-w, los[j], za], sideK, 0, -1, 0);
    }
    const e = zs.length - 1;
    quad([w, los[0], zs[0]], [w, his[0], zs[0]], [-w, his[0], zs[0]], [-w, los[0], zs[0]], endK, 0, 0, -1);
    quad([w, los[e], zs[e]], [w, his[e], zs[e]], [-w, his[e], zs[e]], [-w, los[e], zs[e]], endK, 0, 0, 1);
  };
  const [g0, g1] = sd.glass, clear = sd.wr * 0.55, cw = sd.w * (sd.cabin ?? 0.86);
  const glassy = (i) => i >= g0 && i <= g1;
  // body: under the windows where there are windows, else the whole outline
  column(0, N - 1, () => clear, (i) => (glassy(i) ? Math.min(sd.belt, sd.top[i]) : sd.top[i]), sd.w, PAINT, () => PAINT, PAINT);
  // cabin: windscreen and rear window (steep) dark, roof painted
  const roof = (i) => (sd.glassTop ? Math.min(sd.glassTop, sd.top[i]) : sd.top[i]);
  column(g0, g1, () => sd.belt, roof, cw, GLASS, (i, slope) => (!sd.glassTop && Math.abs(slope) > 0.45 ? GLASS : PAINT), GLASS);
  if (sd.glassTop) column(g0, g1, () => sd.glassTop, (i) => sd.top[i], cw, PAINT, () => PAINT, PAINT);
  // a rear wing: a plate on two posts
  if (sd.wing) {
    const [wa, wbk, wy] = sd.wing, ww = sd.w * 0.92, t = 0.05;
    const box = (x0, x1, y0, y1, za, zb) => {
      quad([x1, y0, za], [x1, y0, zb], [x1, y1, zb], [x1, y1, za], PAINT, 1, 0, 0);
      quad([x0, y0, za], [x0, y0, zb], [x0, y1, zb], [x0, y1, za], PAINT, -1, 0, 0);
      quad([x0, y1, za], [x1, y1, za], [x1, y1, zb], [x0, y1, zb], PAINT, 0, 1, 0);
      quad([x0, y0, za], [x1, y0, za], [x1, y0, zb], [x0, y0, zb], PAINT, 0, -1, 0);
      quad([x0, y0, za], [x1, y0, za], [x1, y1, za], [x0, y1, za], PAINT, 0, 0, -1);
      quad([x0, y0, zb], [x1, y0, zb], [x1, y1, zb], [x0, y1, zb], PAINT, 0, 0, 1);
    };
    box(-ww, ww, wy - t, wy, wa, wbk);
    const zm = (wa + wbk) / 2, base = sd.top[N - 3] - 0.05;
    for (const sx of [1, -1]) box(sx * ww * 0.7 - 0.03, sx * ww * 0.7 + 0.03, base, wy - t, zm - 0.04, zm + 0.04);
  }
  // wheels: an octagon on each side at each axle
  const R = sd.wr, x = sd.w + 0.01;
  for (const sx of [1, -1]) for (const zc of [-sd.wb / 2, sd.wb / 2]) {
    const c = [sx * x, R, zc];
    for (let k = 0; k < 8; k++) {
      const a0 = (k / 8) * Math.PI * 2, a1 = ((k + 1) / 8) * Math.PI * 2;
      tri(c, [sx * x, R + Math.sin(a0) * R, zc + Math.cos(a0) * R], [sx * x, R + Math.sin(a1) * R, zc + Math.cos(a1) * R], TYRE, sx, 0, 0);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  return geo;
}
// a car's paint colour, for its far stand-in (the body's paint piece, else a quiet grey)
function paintOf(model) {
  let c = null;
  model.group.traverse((m) => { if (!c && m.isMesh && /_paint$|paint/i.test(m.name) && m.material?.color) c = m.material.color; });
  return c ? c.clone() : new THREE.Color(0x9a94a8);
}

// stage: true where the Raadi rally stage is on (everywhere unless ?raadi=0): only then are its records announced
export function createMultiplayer({ scene, camera, buildModel, modelReady = () => true, toast, onBoard, onPeople, onRace, onRecord, onKudos, onUnkudos = null, onHorn = null, onRefused = null, hotlap = () => false, lapOn = () => false, fresh = () => false, gate = null, outlap = () => false, racing = () => false, place = () => 0, winner = () => false, stage = false, low = () => false, lean = () => false, wholeKinds = () => null, lodOf = () => null, warm = null, dropModel = () => {}, onPlate = null, onDrag = null, dragPose = null, inp = () => null, onSilent = null, lost = () => 0, onJumps = null, onTowerLaps = null, onDrifts = null, onDriftKept = null, hotTrack = null, drags = false, dragging = () => false, faded = null, foe = null }) {
  const others = new Map();      // id -> remote player
  // every id this page has had: after a reconnect the server may still hold our old connection for a
  // while, and must not show up as another driver (or later as "left", with the chime)
  const mine = new Set();
  let bundled = false;           // this connection's server sends positions in bundles
  let myWn = 0;                  // spectators watching our car (the server's count)
  let holdId = null;             // the car we spectate: drawn parked where it was last heard of when it goes quiet
  let ws = null, myId = null, ticket = null, retry = 1, sendTimer = 0, placeTimer = 0, shiftHold = 0, cutHold = 0, board = null, online = false;
  // (a racist slur kept from before the server refused them: the browser gets a fresh random name)
  let name = lsGet(NAME_KEY) || '';
  if (badName(name)) name = '';
  // (Martin 3 Dec 2026, two "Kompott" online at once: the server gives a name somebody else online already has a
  // number after it, Kompott2, for this connection. Ours stays saved and is asked for again on the next one.)
  let asName = '', namePrev = '';
  const myName = () => asName || name;
  let onNameTaken = null;            // (the garage's name box: src/race/board.js)
  let plate = keptPlate();
  if (plate && (badName(plate) || badName(plateLetters(plate)))) plate = '';
  // the server's clock (the online race: src/race/racemode.js): offset from Date.now(), from the
  // quickest of the recent round trips
  let clockOff = 0, clockRtt = Infinity, clockTimer = 0, driving = false, drvOff = 0;
  let where = '';                // map | garage | away (another tab) | watch: shown to the others (Martin, 2026-11-23)
  let whereOn = '';              // with 'watch': the id of the player we follow as a spectator
  // until the race state has come on this connection, each clock question also asks for it (r: 1):
  // a browser that missed it on joining otherwise had no race button until somebody voted
  let raceSeen = false;
  const kudosAt = new Map();     // id -> when we last sent them a thumbs up (seconds)
  const pointPool = [];          // (pointCars' entries, kept)
  // thumbs up we got today (each other player's: o.kn, o.kf, from the server). Kept in this browser until
  // midnight (Martin, 2026-11-24: a reload or a lost connection kept nothing) and told to the server in every
  // hello, so after a reconnect the others see the same count we do.
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
  // (each received one: [sender id, their name then, when in ms]; a bare id from before 24 Nov)
  const kudoList = (a) => (Array.isArray(a) ? a.map((x) => (typeof x === 'string' ? [x, '', 0] : Array.isArray(x) && typeof x[0] === 'string' ? [x[0], typeof x[1] === 'string' ? x[1] : '', Number(x[2]) || 0] : null)).filter(Boolean).slice(-KUDOS_KEEP) : []);
  // (at most KUDOS_PAIR from any one player, src/net/kudosrules.js: a day saved before that rule loses the rest)
  const myKudos = (() => { try { const v = JSON.parse(lsGet(KUDOS_KEY)); if (v?.day === today() && Number.isInteger(v.kn)) return kudosFair(v.kn, kudoList(v.kf)); } catch { /* none */ } return { kn: 0, kf: [] }; })();
  const saveKudos = () => lsSet(KUDOS_KEY, JSON.stringify({ day: today(), kn: myKudos.kn, kf: myKudos.kf }));
  // the players we gave a thumbs up today, by name (Martin, 29 Nov: kept together in the online list next to our
  // line, their arrows pulsing on the minimap). Their own collection says so too (kf, by our id or name), but it
  // holds only its newest KUDOS_KEEP, so this browser keeps the names until midnight as well.
  const likedNames = (() => { try { const v = JSON.parse(lsGet(LIKED_KEY)); if (v?.day === today() && Array.isArray(v.names)) return new Set(v.names.filter((x) => typeof x === 'string').slice(-200)); } catch { /* none */ } return new Set(); })();
  const saveLiked = () => lsSet(LIKED_KEY, JSON.stringify({ day: today(), names: [...likedNames].slice(-200) }));
  const clockAsk = () => send(raceSeen ? { t: 'clock', c: Date.now() } : { t: 'clock', c: Date.now(), r: 1 });
  let carId = 'w201';
  const far = farCars(scene, MAX_OTHERS);
  const fm = new THREE.Matrix4(), fq = new THREE.Quaternion(), fe = new THREE.Euler(0, 0, 0, 'YXZ'), fp = new THREE.Vector3(), fs = new THREE.Vector3();
  const tagList = [], boxes = [], hudBoxes = [];
  let hudAt = -9, tagTick = 0;
  // the hold's step (src/main.js HOLD): six whole cars, not ten, while the card is at its limit in a crowd
  let fewerWhole = false;
  const HUD_KEEP = '#people, #people > *, #minimap, #topbar, #lap, #racebox, #rlist';
  const labels = document.createElement('div');
  labels.id = 'names';
  document.body.appendChild(labels);
  const nameReady = name ? Promise.resolve(name) : fetch(api('/api/name'), { cache: 'no-store' })
    .then((r) => (r.ok ? r.json() : Promise.reject()))
    .then((j) => j.name)
    .catch(() => `${ADJ[Math.floor(Math.random() * ADJ.length)]}${NOUN[Math.floor(Math.random() * NOUN.length)]}${Math.floor(Math.random() * 90 + 10)}`)
    .then((n) => { if (!name) { name = n; lsSet(NAME_KEY, n); } return name; });

  fetch(api('/api/board'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).then((b) => { if (b && !board) setBoard(b); }).catch(() => {});

  // the lap ticket the page asked for as it opened (index.html); without one the first hello gets one
  const ticketReady = Promise.resolve(window.__lapTicket).then((k) => { if (typeof k === 'string' && !ticket) ticket = k; }).catch(() => {});

  // lap records set while we are online (Martin 2026-11-21): name -> { car, t }; the name carries an
  // "M3 LAP RECORD" tag in the online list and over the car for REC_MS, while the record stands
  const REC_MS = 15 * 60000;
  const recs = new Map();
  const lastLaps = new Map();       // name -> { ms, car, t }: each player's newest lap on the board, for a spectator's view
  function setBoard(b) {
    board = b;
    for (const [n, r] of recs) { const best = (r.track && r.track !== 'lap' ? b[r.track] : b)?.allTime?.find((x) => x.car === r.car); if (!best || best.name !== n) recs.delete(n); }
    onBoard?.(b);
  }
  // (not while racing: across the race and the online lists on a phone, 3 Dec 2026; the list and the car's tag carry it)
  // somebody else's car record here, with the track it is on (Martin 1 Dec 2026: "when somebody sets a lap record
  // then it does not show on which track"): "ALPHAWAVE · F40 RECORD ON THE VELODROME 0:16.187"
  const TRACK_ON = { lap: CIRCUIT_NAME, velo: 'THE VELODROME', raadi: 'MAJORAADI', speed: 'THE SPEEDWAY', ...(VANAMOISA && !VANAMOISA_PRACTICE ? { rx: 'VANAMÕISA RINGRADA' } : {}) };
  const recToast = (who, short, track, ms) => `${who.toUpperCase()} · ${short ? `${short} ` : ''}RECORD ON ${TRACK_ON[track] || TRACK_ON.lap}${Number.isFinite(ms) ? ` ${fmtTime(ms / 1000, track === 'velo' ? 3 : 2)}` : ''}`;
  // (and in the online list and over the car: the car, the track and the time, Martin 1 Dec 2026 "show if its
  // velodrome or pirita": "22B STI · PIRITA-KOSE RECORD 2:41.16"; people.js shows the part after the dot on phones)
  const TRACK_NAME = { lap: CIRCUIT_NAME, velo: 'VELODROME', raadi: 'MAJORAADI', speed: 'SPEEDWAY', ...(VANAMOISA && !VANAMOISA_PRACTICE ? { rx: 'VANAMÕISA' } : {}) };
  const recFmt = (r) => fmtTime(r.ms / 1000, r.track === 'velo' ? 3 : 2);
  // with the lap's time after it (Martin 2026-11-23): "22B STI LAP RECORD 1:23.45"
  function recOf(n) {
    const r = recs.get(n);
    if (!r) return null;
    if (Date.now() - r.t > REC_MS) { recs.delete(n); return null; }
    return r;
  }
  function recordOf(n) {
    const r = recOf(n);
    if (!r) return '';
    const car = Object.hasOwn(CARS, r.car) ? CARS[r.car].short.toUpperCase() : '';
    return `${car ? `${car} · ` : ''}${TRACK_NAME[r.track] || TRACK_NAME.lap} RECORD${Number.isFinite(r.ms) ? ` ${recFmt(r)}` : ''}`;
  }
  // the record's time alone ('' for none), for the phone's narrow list
  function recordTime(n) {
    const r = recOf(n);
    return r && Number.isFinite(r.ms) ? recFmt(r) : '';
  }

  // (kept through a reload of this tab: the page id is left in the tab's sessionStorage as the page goes and
  // taken back as it opens, so the server knows the new page is the old one and neither counts it twice at
  // SERVER FULL nor shows it twice. Taken, not just read: a duplicated tab copies sessionStorage, and two tabs
  // with one id would close each other's connection.)
  const PAGE_W = (() => {
    let w = '';
    try { w = sessionStorage.getItem('kvissuroam.pw') || ''; sessionStorage.removeItem('kvissuroam.pw'); } catch { /* none */ }
    return /^[a-z0-9]{8,12}$/.test(w) ? w : Math.random().toString(36).slice(2, 12).padEnd(8, '0');
  })();
  const goes = () => { try { sessionStorage.setItem('kvissuroam.pw', PAGE_W); } catch { /* none */ } };
  addEventListener('pagehide', goes);
  onLeave(goes);
  // (and taken again when the page comes back from the browser's back-forward cache)
  addEventListener('pageshow', () => { try { sessionStorage.removeItem('kvissuroam.pw'); } catch { /* none */ } });
  function send(m) { if (ws && ws.readyState === 1) ws.send(typeof m === 'string' ? m : JSON.stringify(m)); }

  async function connect() {
    await nameReady;
    await ticketReady;
    // w: this page's own random id, so the server counts a page refused with SERVER FULL once however often it asks again
    // i: this page sends its own idle car to the garage (src/idlepark.js), so the server does not judge it
    // r: and goes offline by itself with nobody there (rest), so the server does not release it from the garage
    if (resting) return;
    const url = api(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/api/ws?w=${PAGE_W}&i=1&r=1`);
    let sock;
    try { sock = new WebSocket(url); } catch { return schedule(); }
    ws = sock;
    let ping = 0, dog = 0;
    sock.onopen = () => {
      retry = 1; online = true; raceSeen = false; bundled = false;
      // b: 1, everyone's positions in one message ten times a second (see TICK in worker/index.js)
      // (our day's thumbs up as the server keeps them: at most KUDOS_PAIR from one player, see src/net/kudosrules.js)
      Object.assign(myKudos, kudosFair(myKudos.kn, myKudos.kf));
      send({ t: 'hello', b: 1, name, pl: plate, car: carId, k: ticket || undefined, ghost: STEALTH ? 1 : undefined, w: where || undefined, on: whereOn || undefined, kn: myKudos.kn || undefined, kf: myKudos.kn ? myKudos.kf : undefined, dg: drags && !STEALTH ? 1 : undefined });
      ping = setInterval(() => send('ping'), 25000);
      heardAt = dogAt = performance.now(); probeAt = 0;
      dog = setInterval(() => watch(sock), 1000);
      clockRtt = Infinity;
      clockAsk(); setTimeout(clockAsk, 1500); setTimeout(clockAsk, 4000);
      clearInterval(clockTimer); clockTimer = setInterval(() => { clockRtt *= 1.5; clockAsk(); }, 20000);
      if (driving && !STEALTH) send({ t: 'drv', on: 1 });
      flushLaps();
    };
    sock.onmessage = (e) => {
      if (e.data === 'pong') return;
      const t0 = performance.now();
      heardAt = t0;
      let m;
      try { m = JSON.parse(e.data); } catch { return; }
      onMessage(m);
      outside.note('net', t0);          // (time on the page outside the game's frame: src/hitches.js)
    };
    sock.onclose = (e) => {
      clearInterval(ping); clearInterval(dog);
      if (ws !== sock && ws) return;            // (an old one closing after a new one opened: changes nothing)
      clearInterval(clockTimer);
      const was = online;
      online = false;
      if (ws === sock) ws = null;
      // the server was full and we sat in the garage, the menu or another tab for over 30 s: our place
      // went to someone waiting, and we join again the moment we are back on the map (see setWhere)
      released = e?.code === 4002 && where !== 'map' && where !== 'watch';
      // (Martin 25 Nov: said so once back on the map and still kept out; the garage hides messages)
      if (e?.code === 4002) { full = true; kickNote = true; }
      // a lost connection that will be taken up again by itself (a deploy, a blip): the others are kept (see LOST_MS)
      if (!released && !resting && !full && (was || lostAt)) lose(); else forget();
      onPeople?.('count');
      if (released || resting) clearTimeout(wsRetry); else schedule();
    };
    sock.onerror = () => {};
  }
  // A connection that has gone silent (Sven 28 Nov 2026: on Toomemägi the other cars went, and 20 s later the count
  // fell from 22 to 1 ONLINE; the socket stayed open and the page kept sending, but nothing came from the server, and
  // F5 helped only for a while). A network that drops only the way to us (a router, a mobile link, the path from
  // Cloudflare's edge) leaves the browser with an open socket for minutes: it never hears of a close. The server
  // answers every 'clock' question at once, and with anyone else online sends their cars ten times a second, so:
  // with nothing from it for PROBE_S (PROBE_ALONE_S with no other car driving, when only the clock answers come), the
  // page asks the clock; nothing at all back within DEAD_S, and the socket is given up and a new one opened.
  // The server takes the new one over quietly as the same player (the hello's lap ticket gives the same id), so a
  // race or a vote goes on. A check that runs late (a hidden tab's timers are slowed down) only starts over.
  let heardAt = 0, probeAt = 0, dogAt = 0, silentAt = -1e9, poseAt = -1e9;
  const PROBE_S = 4, PROBE_ALONE_S = 24, DEAD_S = 8;
  function watch(sock) {
    const now = performance.now(), late = now - dogAt > 3000;
    dogAt = now;
    if (ws !== sock || sock.readyState !== 1) return;
    if (late) { probeAt = 0; heardAt = Math.max(heardAt, now - 1000); return; }
    if (probeAt) {
      if (heardAt >= probeAt) probeAt = 0;
      else if (now - probeAt > DEAD_S * 1000) { silent(sock); return; }
    }
    // (other cars heard lately: they come ten times a second, so a few seconds of nothing is already odd)
    if (!probeAt && now - heardAt > (now - poseAt < 15000 ? PROBE_S : PROBE_ALONE_S) * 1000) { probeAt = now; clockAsk(); }
  }
  function silent(sock) {
    console.warn('multiplayer: nothing from the server for', Math.round((performance.now() - heardAt) / 1000), 's: a new connection');
    onSilent?.();
    // (again within two minutes: the way to the server is poor, so the wait is longer; else a new one in a second)
    const again = performance.now() - silentAt < 120000;
    silentAt = performance.now();
    retry = again ? Math.max(retry, 4) : 0.5;
    ws = null;
    const closed = sock.onclose;
    sock.onclose = sock.onmessage = null;
    try { sock.close(4000, 'silent'); } catch { /* closed */ }
    // (as the close does: the others are dropped and come back with the new welcome)
    closed({ code: 4000 });
  }
  // A connection lost by chance (Martin 3 Dec 2026: "quite often the online list goes blank and it shows offline", 3 or
  // 4 times that day; it was the day's 30 merges, each deploy restarting the lobby and closing every socket, and a
  // network blip does the same). The pages are back within a few seconds, so the others are not dropped meanwhile:
  // the online list keeps them (`shown`), their cars stay built (they go out of sight after 5 s with no news, see
  // sample), and none is told as joined again when they come back. Only after LOST_MS without the server is it
  // OFFLINE. Back online, those of them the server does not know yet are given REJOIN_MS to come back too (after a
  // deploy every page reconnects on its own), then dropped as left.
  const LOST_MS = 20000, REJOIN_MS = 15000;
  let lostAt = 0, lostTimer = 0, rejoinTimer = 0;
  const kept = new Set();            // ids of the others kept from the lost connection, not heard of again yet
  // the others whose connection the server said went, kept BLIP_MS in case it was a blip (id -> their timer)
  const BLIP_MS = 4000;
  const blips = new Map();
  function lose() {
    if (!lostAt) {
      lostAt = performance.now();
      clearTimeout(lostTimer);
      lostTimer = setTimeout(() => { lostTimer = 0; if (!online) { forget(); onPeople?.('count'); } }, LOST_MS);
    }
    clearTimeout(rejoinTimer); rejoinTimer = 0;
    for (const id of others.keys()) kept.add(id);
  }
  // given up: the others go (offline for real, or on purpose)
  function forget() {
    lostAt = 0; clearTimeout(lostTimer); lostTimer = 0; clearTimeout(rejoinTimer); rejoinTimer = 0;
    kept.clear();
    for (const id of [...others.keys()]) drop(id);
  }
  // back online: who the welcome named is here; the rest have REJOIN_MS to come back
  function found(players) {
    lostAt = 0; clearTimeout(lostTimer); lostTimer = 0;
    for (const p of players) kept.delete(p?.id);
    clearTimeout(rejoinTimer); rejoinTimer = 0;
    if (!kept.size) return;
    rejoinTimer = setTimeout(() => {
      rejoinTimer = 0;
      if (!online) return;
      for (const id of kept) { const o = others.get(id); if (o) onPeople?.('leave', o.name); drop(id); }
      kept.clear();
      onPeople?.('count');
    }, REJOIN_MS);
  }
  // a kept one back: what may have changed while we were away
  function renew(o, p) {
    if (typeof p.name === 'string' && p.name !== o.name) { o.name = p.name; o.el.textContent = p.name; }
    o.w = typeof p.w === 'string' ? p.w : '';
    o.wn = Number.isInteger(p.wn) ? p.wn : 0;
    o.dg = p.dg === 1;
    const pl = cleanPlate(p.pl);
    if (pl !== o.plate) { o.plate = pl; if (o.model) setCarPlate(o.model, pl); }
    setRemoteCar(o, p.car);
  }
  // back again soon after a lost connection (a deploy cuts everyone off for a few seconds): waits of 2,
  // 4, 8 and then 15 s, and at once when the network or the tab comes back (Martin, 2026-11-23: offline
  // for up to a minute after a deploy, while the game looked as if nothing was wrong)
  let wsRetry = 0;
  // The server full (100 online, Martin 2026-11-24): drive offline and ask again every 20 to 40 s (spread,
  // so a freed place is not fought over by everyone waiting at the same moment).
  let full = false;
  let released = false;
  // the server is over 90 % full (it says so with the welcome and whenever that changes, see room() in
  // worker/index.js): only then is a car left standing sent to the garage (src/idlepark.js)
  let tight = false;
  // offline on purpose: nobody at this page for 20 minutes (src/idlepark.js REST_S; Martin 26 Nov, tabs left open
  // for days hold a place and an old version of the game). Back online the moment somebody is there.
  let resting = false;
  let kickNote = false;
  let qPos = 0;                  // our place in the queue while the server is full (1: next in)
  const ordinal = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'TH' : ['TH', 'ST', 'ND', 'RD'][n % 10] || 'TH'}`;
  const kicked = () => { kickNote = false; toast('KICKED FOR INACTIVITY · ROAM OFFLINE, BACK ONLINE SOON', 6000); };
  function schedule() {
    // (2, 4, 8, 16, 32 s, then about a minute, spread: a server swamped by a surge is not asked by everyone at once
    // every 15 s, 25 Nov; a deploy is over within the first few)
    // (the first try after a connection lost by chance: within a second or so, spread over the pages that all lost
    // theirs in one deploy)
    const first = retry === 1 && lostAt && !full;
    retry = Math.min(retry * 2, 64);
    clearTimeout(wsRetry);
    // (near the front of the queue it asks sooner: a place is kept for the front, Martin 25 Nov)
    // (far back, once a minute or so: 10,000 waiting after a surge must not swamp the one server, 25 Nov)
    const r = Math.random(), q = qPos || 999;
    const wait = first ? 400 + r * 1000 : !full ? retry * (retry > 8 ? 750 + r * 500 : 1000) : q <= 3 ? 4000 + r * 2000 : q <= 10 ? 8000 + r * 4000 : q <= 30 ? 20000 + r * 10000 : 60000 + r * 30000;
    wsRetry = setTimeout(() => { wsRetry = 0; connect(); }, wait);
  }
  const soon = () => { if (wsRetry && !document.hidden) { clearTimeout(wsRetry); wsRetry = 0; connect(); } };
  addEventListener('online', soon);
  document.addEventListener('visibilitychange', soon);

  // each player's own map arrow colour: the first one nobody online has, kept while they stay
  // (no yellow: our own car; no pink: the race track; no blue: water; no white: the north needle)
  const COLOURS = ['#2ff3ff', '#7dff5a', '#ff9a3c', '#c08bff', '#ff5a6e', '#3cffb4'];
  const freeColour = () => {
    const used = new Set([...others.values()].map((o) => o.colour));
    return COLOURS.find((c) => !used.has(c)) || COLOURS[others.size % COLOURS.length];
  };
  function add(p) {
    if (others.has(p.id) || p.id === myId || mine.has(p.id)) return others.get(p.id);
    if (typeof p.id !== 'string' || typeof p.name !== 'string' || others.size >= MAX_OTHERS) return null;
    const el = document.createElement('div');
    el.className = 'pname';
    el.textContent = p.name;
    el.style.display = 'none';
    labels.appendChild(el);
    const o = { id: p.id, name: p.name, colour: freeColour(), car: null, model: null, modelCar: null, el, tagOn: false, buf: [], pose: null, wheel: 0, w: typeof p.w === 'string' ? p.w : '', wn: Number.isInteger(p.wn) ? p.wn : 0, dg: p.dg === 1,
      ...kudosFair(Number.isInteger(p.kn) ? p.kn : 0, kudoList(p.kf)), plate: cleanPlate(p.pl) };
    others.set(p.id, o);
    setRemoteCar(o, p.car);
    return o;
  }
  // Which car they drive. The first car of a kind is slow to build, so it is built away from the page
  // as soon as they pick it (see requestCarModel in cars/models/index.js), and their copy of it is made
  // only once they drive it (see update): someone who has just come online sits in the menu for a while
  // and may look through several cars in the garage.
  function setRemoteCar(o, id) {
    if (typeof id !== 'string' || !Object.hasOwn(CARS, id)) id = 'w201';
    if (o.car === id) return;
    o.car = id;
    const s = CARS[id];
    o.spec = s;
    o.off = s.wheelbase * s.cgFront - s.wheelbase / 2;
    o.halfLen = s.halfLen ?? s.wheelbase / 2 + 0.85; o.halfWid = s.halfWid ?? s.track / 2 + 0.13;
    o.plain = null;
    if (!lean()) modelReady(id, false);               // (a phone waits until the car comes near: see LEAN_NEAR)
  }
  // may this page build (or has it built) this kind of car? Always, except on a phone over LEAN_KINDS
  const kinds = new Set(), kindCount = new Map();
  let kindAt = 0;
  // a car's whole model taken away (it is drawn as the stand-in until it gets one again)
  function unModel(o) {
    if (!o.model) return;
    setNear(o, false);
    dropFade(o);
    o.model = null; o.modelCar = null; o.halo = null;
  }
  // the most driven kinds take the places (see LEAN_PICK); kindCount was filled by this frame's update
  function pickKinds(now) {
    if (now - kindAt < LEAN_PICK || replay?.rp.drag) return;      // (a drag replay's cars are not given up while it plays)
    kindAt = now;
    const most = wholeKinds()?.[0] ?? LEAN_KINDS;
    if (!most || kinds.size < most) return;
    let best = null, bn = 0, worst = null, wn = Infinity;
    for (const [id, n] of kindCount) if (!kinds.has(id) && n > bn) { best = id; bn = n; }
    // (not the kind we drive: its scanned body's pictures are our car's too, and would be sent to the card again)
    // (nor our drag opponent's: it is always drawn whole, see foeId)
    const foeCar = foeId ? others.get(foeId)?.car : '';
    // (nor a replay's car while it plays: it would be built again the next frame)
    const rpA = replay?.car || '', rpB = replay2?.car || '';
    for (const id of kinds) { const n = kindCount.get(id) || 0; if (id !== carId && id !== foeCar && id !== rpA && id !== rpB && n < wn) { worst = id; wn = n; } }
    if (!best || !worst || bn < wn + LEAN_MARGIN) return;
    for (const o of others.values()) if (o.modelCar === worst) unModel(o);
    if (replay?.modelCar === worst) unModel(replay);
    if (replay2?.modelCar === worst) unModel(replay2);
    unFade(worst);
    kinds.delete(worst);
    dropModel(worst);
    kinds.add(best);
  }
  // our opponent on the drag strip (src/race/drag.js foe): its own car, whole, from the moment the pair is made, however
  // far and on a phone too, never the block (Martin 3 Dec 2026: "do not show bricks as opponents, always try to show
  // actual car"); a phone holds its kind beside the LEAN_KINDS, as a drag replay's
  let foeId = '';
  function kindOk(id) {
    if (!lean() || kinds.has(id)) return true;
    if (kinds.size >= (wholeKinds()?.[0] ?? LEAN_KINDS)) return false;
    kinds.add(id);
    return true;
  }
  // a car's see-through copies, when it is taken away
  function dropFade(o) {
    dropPlate(o.model);
    for (const e of o.model?.fade?.list || []) if (!e.mine) e.copy?.dispose();
    o.halo?.material.dispose();
  }
  function showModel(o) {
    if (o.model) { scene.remove(o.model.group); dropFade(o); }
    o.modelCar = o.car;
    o.halo = null;
    o.model = buildModel(o.car);
    if (o.plate) setCarPlate(o.model, o.plate);
    o.model.group.rotation.order = 'YXZ';
    o.model.group.userData.remoteCar = true;
    o.model.group.traverse(noCast);      // (its shadow is its stand-in's, see farCars' near twins)
    o.model.group.visible = false;
    o.paint = paintOf(o.model);
    o.lod = false; o.lodAt = 0;
    o.near = false;                       // in the scene, drawn whole (else the far stand-in, or nothing)
  }
  // a whole car in or out of the scene (out, its pieces cost nothing a frame, not even their places)
  function setNear(o, on) {
    if (o.near === on) return;
    o.near = on;
    // (its shadow is its stand-in's, see farCars' near twins: a scanned body put on after the model was made casts by itself)
    if (on) { scene.add(o.model.group); o.model.group.traverse(noCast); } else scene.remove(o.model.group);
  }
  // a label's place and size, written only when it changes
  function showTag(o, on, tf) {
    if (o.tagOn !== on) { o.tagOn = on; o.el.style.display = on ? '' : 'none'; }
    if (on && tf !== o.tf) { o.tf = tf; o.el.style.transform = tf; }
  }
  // somebody is watching our car as a spectator (src/spectate.js)
  // (the server tells everyone each player's spectator count, never who watches whom)
  function watchedNow() { return myWn > 0; }
  function drop(id) {
    if (blips.has(id)) { clearTimeout(blips.get(id)); blips.delete(id); }
    const o = others.get(id);
    if (!o) return;
    if (o.model) { scene.remove(o.model.group); dropFade(o); }
    o.el.remove();
    o.dropped = true;
    others.delete(id);
    kept.delete(id);
  }

  // A position into a car's list, never before the last one. Where it belongs in time (Martin 2026-11-24: cars very
  // near wobbled now and then): timed by when it reached the server, a position that left a phone or Wi-Fi 30 ms
  // late looked like the car braking and catching up, about a metre at racing speed, plain to see 20 m away. A page
  // that sends p[STAMP] (the moment it took the position by its own clock, ms within the minute) is placed by that:
  // how much later than its quickest one this position came is how late it is, and it goes that much back in time.
  // The quickest way is remembered per car (base: our clock minus theirs plus the quickest trip), creeping up 2 ms a
  // second so a clock that drifts is followed. No synced clock is needed: two clocks apart only make base bigger.
  // Without a stamp (an older page): by the server's arrival (age ms before now), as before.
  function addPose(o, p, age) {
    const b = o.buf, last = b[b.length - 1], now = performance.now() / 1000;
    let t = now - age / 1000;
    if (p.length > STAMP) {
      const raw = (((Date.now() - p[STAMP]) % 60000) + 60000) % 60000;
      let late = o.base === undefined ? 0 : ((raw - o.base + 90000) % 60000) - 30000;
      if (o.base === undefined || late < 0 || late > 1500) { o.base = raw; late = 0; }   // quicker than ever (or a restart)
      else o.base = (o.base + Math.min(late, 2 * (now - (o.baseAt || now)))) % 60000;
      o.baseAt = now;
      t = now - late / 1000;
    }
    if (last && t <= last.t) t = last.t + 0.001;
    // (it just appeared there: its first position, or further from its last than a car goes in that time)
    if (!last || Math.hypot(p[0] - last.p[0], p[1] - last.p[1]) > Math.max(40, 110 * (t - last.t) + 15)) o.newAt = now;
    b.push({ t, p });
    if (b.length > 30) b.shift();
  }
  function onMessage(m) {
    switch (m.t) {
      case 's': {
        const o = others.get(m.id);
        if (o && poseOk(m.p)) addPose(o, m.p, 0);
        poseAt = performance.now();
        break;
      }
      case 'S': {          // a bundle: [id, position, how many ms ago the server got it] for each car with news
        if (!Array.isArray(m.b)) break;
        bundled = true;
        poseAt = performance.now();
        for (const e of m.b) {
          if (!Array.isArray(e)) continue;
          const o = others.get(e[0]);
          if (o && poseOk(e[1])) addPose(o, e[1], Number.isFinite(e[2]) ? Math.max(0, Math.min(1000, e[2])) : 0);
        }
        break;
      }
      case 'full':
        // (q: our place in the queue for the next free place, 0 from an older server)
        qPos = Number.isInteger(m.q) && m.q > 0 ? m.q : 0;
        if (kickNote) kicked();
        else if (!full) toast(`SERVER FULL (${Number(m.max) || 100}) · ${qPos ? `${ordinal(qPos)} IN QUEUE` : 'DRIVING OFFLINE TILL A PLACE FREES'}`, 5000);
        full = true; online = false; tight = true;
        onPeople?.('count');
        break;
      case 'welcome':
        if (full) toast('A PLACE FREED UP · ONLINE AGAIN', 3000);
        qPos = 0;
        kickNote = false;
        full = false;
        myId = m.id;
        tight = m.tight === 1;
        {
          const was = asName;
          asName = typeof m.name === 'string' && m.name && m.name !== name ? m.name : '';
          if (asName && asName !== was) { toast(`${name.toUpperCase()} IS ALREADY ONLINE · YOU DRIVE AS ${asName.toUpperCase()} FOR NOW`, 6000); onNameTaken?.(name); }
          else if (was && !asName) onNameTaken?.('');     // (ours again: the box shows it)
        }
        myWn = Number.isInteger(m.wn) ? m.wn : 0;
        if (myWn > 0) setTimeout(lapNow, 0);         // (after this welcome is through: myId is set)
        if (typeof m.id === 'string') mine.add(m.id);
        // the lap ticket: proof of when this browser came online, sent along with every lap (see
        // "Lap tickets" in worker/index.js); kept across reconnects
        if (typeof m.key === 'string') ticket = m.key;
        {
          const ps = Array.isArray(m.players) ? m.players : [];
          for (const p of ps) { if (kept.has(p?.id) && others.has(p.id)) renew(others.get(p.id), p); else add(p); }
          found(ps);
        }
        onPeople?.('count');
        if (m.board) setBoard(m.board);
        onDrag?.({ t: 'drag', op: 'welcome' });       // (on the drag strip's line: say so again, src/race/drag.js)
        if (lapAt != null && lapOn()) lapMark('s', 0, true);   // (the lap still on: its start again, see lapMark)
        break;
      case 'room':
        tight = m.tight === 1;
        break;
      case 'join':
        // (one kept from a lost connection, back on the server too: quietly, they never left for us)
        if (kept.has(m.id) && others.has(m.id)) { kept.delete(m.id); renew(others.get(m.id), m); onPeople?.('count'); break; }
        // (one whose own connection blipped, back within BLIP_MS: quietly too, see 'leave')
        if (blips.has(m.id) && others.has(m.id)) { clearTimeout(blips.get(m.id)); blips.delete(m.id); renew(others.get(m.id), m); onPeople?.('count'); break; }
        if (!add(m)) break;
        if (onPeople) onPeople('join', m.name); else toast(`${m.name.toUpperCase()} JOINED`, 2600);
        break;
      case 'leave': {
        if (mine.has(m.id)) break;                 // our own old connection, closed by the server
        // (told as left only once they have not come back within BLIP_MS: a phone changing networks or a blip of their
        // connection is back in a second or two, and "left" and "joined" every half second flickered the list, Martin
        // 19 Dec 2026; their car goes out of sight meanwhile as any car with no news does)
        if (!others.has(m.id) || blips.has(m.id)) break;
        blips.set(m.id, setTimeout(() => {
          blips.delete(m.id);
          const o = others.get(m.id);
          if (o) { if (onPeople) onPeople('leave', o.name); else toast(`${o.name.toUpperCase()} LEFT`, 1800); }
          drop(m.id);
          onPeople?.('count');
        }, BLIP_MS));
        break;
      }
      case 'nametaken': {     // the name we asked for: somebody else online drives under it, ours stays as it was
        if (typeof m.name !== 'string') break;
        if (m.name === name && namePrev) { name = namePrev; lsSet(NAME_KEY, name); }
        namePrev = '';
        asName = typeof m.keep === 'string' && m.keep && m.keep !== name ? m.keep : '';
        if (onNameTaken) onNameTaken(m.name); else toast(`${m.name.toUpperCase()} IS ALREADY ONLINE · PICK ANOTHER NAME`, 4000);
        break;
      }
      case 'name': {
        const o = others.get(m.id);
        if (o && typeof m.name === 'string') { onPeople?.('rename', m.name, o.name); o.name = m.name; o.el.textContent = m.name; }
        break;
      }
      case 'plate': {      // their own number plate, or '' for their car's own
        const o = others.get(m.id);
        if (o && typeof m.pl === 'string') { o.plate = cleanPlate(m.pl); if (o.model) setCarPlate(o.model, o.plate); }
        break;
      }
      case 'car': {
        const o = others.get(m.id);
        if (o) setRemoteCar(o, m.car);
        break;
      }
      case 'ku': {          // a thumbs up, from id to `to` (either may be us): see src/kudos.js
        if (typeof m.id !== 'string' || typeof m.to !== 'string') break;
        const o = m.to === myId ? myKudos : others.get(m.to);
        if (o) { o.kn = (o.kn || 0) + 1; o.kf = [...(o.kf || []), [m.id, m.id === myId ? myName() : others.get(m.id)?.name || '', Date.now()]].slice(-KUDOS_KEEP); if (o === myKudos) saveKudos(); }
        onKudos?.(m.id, m.to);
        break;
      }
      case 'kx': {          // a thumbs up taken back (src/carlike.js): the sender's newest one to `to`
        if (typeof m.id !== 'string' || typeof m.to !== 'string') break;
        const o = m.to === myId ? myKudos : others.get(m.to);
        const from = m.id === myId ? myName() : others.get(m.id)?.name || '';
        if (o) {
          const i = kudosLast(o.kf, m.id, from, Date.now(), 1e12);
          if (i >= 0) { o.kf = o.kf.filter((_, j) => j !== i); o.kn = Math.max(0, (o.kn || 0) - 1); }
          if (o === myKudos) saveKudos();
          // (ours taken back: no longer liked today unless another of ours is still in their collection)
          if (m.id === myId && o !== myKudos && o.name && likedNames.has(o.name) && kudosFrom(o.kf, myId, name) === 0) { likedNames.delete(o.name); saveLiked(); }
        }
        onUnkudos?.(m.id, m.to, from);
        break;
      }
      case 'jmp': {         // a Rocket's kickflip (src/cars/thrust.js): its flight plan, and their clock at the press
        const o = others.get(m.id);
        // (x: the flight ended early, against a house, a tree or a bank: from here it is where its positions say)
        if (o && m.x) { o.flip = null; break; }
        const plan = unpackPlan(m.p);
        if (!o || !plan || !o.spec.thrusters || !Number.isInteger(m.c)) break;
        // (when it began, on the same clock as their positions: see addPose)
        const raw = (((Date.now() - m.c) % 60000) + 60000) % 60000, now = performance.now() / 1000;
        const late = o.base === undefined ? 0 : Math.max(0, Math.min(1500, ((raw - o.base + 90000) % 60000) - 30000));
        o.flip = { plan, t0: now - late / 1000 };
        break;
      }
      case 'hn': {          // a horn (src/audio-horn.js): from where their car is drawn now
        const o = others.get(m.id);
        if (o?.pose) onHorn?.(o.id, o.car);
        break;
      }
      case 'hx': onHorn?.(m.id, null); break;   // and they let go of it
      case 'at': {          // where they are: map, garage or away
        const o = others.get(m.id);
        if (o) o.w = typeof m.w === 'string' ? m.w : '';
        break;
      }
      case 'wn': {          // how many spectators watch a player (us too)
        const n = Number.isInteger(m.n) && m.n >= 0 ? Math.min(m.n, 999) : 0;
        if (m.id === myId) { if (n > myWn) lapNow(); myWn = n; }
        else { const o = others.get(m.id); if (o) o.wn = n; }
        break;
      }
      case 'lt': {          // the lap clock of a player we watch (lapTell)
        const o = others.get(m.id);
        if (o) lapHeard(o, m);
        break;
      }
      case 'clock': {
        const t = Date.now(), rtt = t - Number(m.c);
        if (rtt >= 0 && rtt < 5000 && Number.isFinite(m.s) && rtt <= clockRtt) { clockRtt = rtt; clockOff = m.s + rtt / 2 - t; }
        break;
      }
      case 'race':
        if (m.r && typeof m.r === 'object') { raceSeen = true; onRace?.(m.r); }
        break;
      case 'drag':           // the drag strip's lanes, a tree's green, a run's figures (src/race/drag.js)
      case 'dp':             // ...and the other driver's place on the strip, 30 times a second in a race of two
        onDrag?.(m);
        break;
      case 'jb':             // the ERM jump board changed (worker/index.js takeJump): its top, longest first
        if (Array.isArray(m.top)) { jumps = m.top; onJumps?.(jumps); }
        break;
      case 'db':             // Rapla's drift board changed (worker/index.js takeDrift): its top, the most points first
        if (Array.isArray(m.top)) { drifts = m.top; onDrifts?.(drifts); }
        break;
      case 'dr':             // Ahvenisto's drift runs' board changed (worker/driftruns.js): as the drift board
        if (RUNS_ON && Array.isArray(m.top)) { drifts = m.top; onDrifts?.(drifts); }
        break;
      case 'tb':             // the TV tower terrace's lap board changed (worker/index.js takeTowerLap): its top, quickest first
        if (Array.isArray(m.top)) { towerLaps = m.top; onTowerLaps?.(towerLaps); }
        break;
      case 'board':
        if (!m.board) break;
        setBoard(m.board);
        if (m.lap && typeof m.lap.name === 'string') {
          const best = m.board.allTime?.find((b) => b.car === m.lap.car);
          const short = Object.hasOwn(CARS, m.lap.car) ? CARS[m.lap.car].short.toUpperCase() : '';
          if (Number.isFinite(m.lap.ms)) lastLaps.set(m.lap.name, { ms: m.lap.ms, car: m.lap.car, t: Date.now() });
          if (best && best.ms === m.lap.ms && best.name === m.lap.name) {
            recs.set(m.lap.name, { car: m.lap.car, ms: m.lap.ms, t: Date.now(), track: 'lap' });
            if (m.lap.name !== name) { if (!racing()) toast(recToast(m.lap.name, short, 'lap', m.lap.ms), 4000); onRecord?.(m.lap.name, m.lap.car); }
          }
        }
        // a time of the Raadi stage that is now the car's best there
        // (or of the Pirita velodrome's lap, track 'velo': src/race/velolap.js)
        if ((stage || m.run?.track === 'velo' || m.run?.track === 'speed') && m.run && typeof m.run.name === 'string' && m.run.name !== name) {
          const best = m.board[m.run.track]?.allTime?.find((b) => b.car === m.run.car);
          const short = Object.hasOwn(CARS, m.run.car) ? CARS[m.run.car].short.toUpperCase() : '';
          if (best && best.ms === m.run.ms && best.name === m.run.name) { recs.set(m.run.name, { car: m.run.car, ms: m.run.ms, t: Date.now(), track: m.run.track }); if (!racing()) toast(recToast(m.run.name, short, m.run.track, m.run.ms), 4000); onRecord?.(m.run.name, m.run.car); }
        }
        break;
      default:
    }
  }

  // ---- lap times
  // Laps wait in a queue (kept in memory, and in localStorage when it works) until the server
  // confirms them, so a lap lost to a dropped connection or a closed tab still reaches the board
  // the next time the game is opened: the server ignores ones it already has. Each lap carries
  // the lap ticket this browser held when it was driven; the server stores no lap without one.
  const lapKey = (l) => `${l.track ? `${l.track}|` : ''}${l.car}|${l.ms}`;
  function readJson(k) { try { const v = JSON.parse(lsGet(k)); return Array.isArray(v) ? v : []; } catch { return []; } }
  const sent = new Set(readJson(SENT_KEY));
  const queue = [];
  function enqueue(l) {
    if (!l?.car || !(l.ms > 0) || sent.has(lapKey(l)) || queue.some((q) => lapKey(q) === lapKey(l))) return;
    // (track: 'raadi' on a time of the Raadi stage, none on a lap of Toomemägi; pen: its penalty seconds)
    queue.push({ name: l.name || myName(), car: l.car, ms: l.ms, at: l.at, splits: l.splits, cp: l.cp, k: l.k, inp: l.inp, ty: l.ty, track: l.track, pen: l.pen });
  }
  function saveQueue() { lsSet(PENDING_KEY, JSON.stringify(queue.slice(-200))); }
  function markSent(list) {
    for (const l of list) sent.add(lapKey(l));
    lsSet(SENT_KEY, JSON.stringify([...sent].slice(-400)));
  }
  readJson(PENDING_KEY).forEach(enqueue);
  let flushing = false, retryTimer = 0;
  async function flushLaps() {
    // (in stealth not even laps from earlier sessions: a record would show the others a toast now)
    if (flushing || STEALTH) return;
    await nameReady;
    if (!queue.length) return;
    flushing = true;
    let failed = false;
    while (queue.length && !failed) {
      // (ago: how long since the lap ended by this browser's clock, which is what the server goes by)
      const batch = queue.slice(0, 50).map((l) => ({ ...l, name: l.name || myName(), ago: Math.max(0, Date.now() - Date.parse(l.at)) || 0 }));
      try {
        // (keepalive: a lap sent as the page is left, for the other city or a reload, still gets there; the browser
        // carries only small bodies that way, and what it did not confirm waits here for the next visit as before)
        const body = JSON.stringify({ laps: batch });
        const r = await fetch(api('/api/lap'), { method: 'POST', keepalive: body.length < 20000, headers: { 'content-type': 'application/json' }, body });
        if (r.ok || (r.status >= 400 && r.status < 500 && r.status !== 408 && r.status !== 429)) {
          // stored, already there, or refused as invalid: either way not worth sending again
          markSent(batch);
          queue.splice(0, batch.length);
          if (r.ok) {
            const j = await r.json().catch(() => null);
            if (j?.board) setBoard(j.board);
            if (Array.isArray(j?.hold)) for (const h of j.hold) held.add(lapKey(h));
          }
        } else failed = true;
      } catch { failed = true; }
    }
    saveQueue();
    flushing = false;
    if (traces.length) sendReplays();
    if (queue.length) { clearTimeout(retryTimer); retryTimer = setTimeout(flushLaps, 30000); }
  }
  nameReady.then(() => flushLaps());
  addEventListener('online', () => flushLaps());

  // remote pose at render time, interpolated between the two updates around it
  function sample(o, now) {
    const b = o.buf;
    if (!b.length) return null;
    const t = now - (bundled ? DELAY_BUNDLED : DELAY);
    let i = b.length - 1;
    while (i > 0 && b[i - 1].t > t) i--;
    const B = b[i], A = b[i - 1];
    let p;
    if (A && t <= B.t) {
      const span = B.t - A.t || 1, f = Math.max(0, Math.min(1, (t - A.t) / span));
      // (a crashed car landing end over end on its roof is from there on kept as turned about and rolled over,
      // crash.js: the same lie of the body, with all three angles half a turn apart, and no way between them)
      const flip = turnedAbout(A.p, B.p);
      p = A.p.map((v, k) => {
        if (k === 3 || k === 4 || k === 5 || k === 8) {            // angles
          if (flip && k !== 8) return f < 0.5 ? v : B.p[k];
          let d = B.p[k] - v; d = Math.atan2(Math.sin(d), Math.cos(d));
          return v + d * f;
        }
        if (B.p[k] === undefined) return v;                         // (a browser still on an older version)
        if (k >= 20) return B.p[k];                                 // flags, the time stamp
        return v + (B.p[k] - v) * f;
      });
      // the way between two positions follows the car's speed at both ends (a cubic Hermite curve), not a
      // straight line: round a bend an arc, and no change of pace at each position (Martin 2026-11-24)
      if (span < 0.5) {
        const f2 = f * f, f3 = f2 * f, h10 = f3 - 2 * f2 + f, h11 = f3 - f2, h01 = 3 * f2 - 2 * f3, h00 = 1 - h01;
        for (const [k, vk] of [[0, 6], [1, 7]]) p[k] = h00 * A.p[k] + h10 * span * A.p[vk] + h01 * B.p[k] + h11 * span * B.p[vk];
      }
    } else {
      // past the newest update: carry on along its velocity for a moment
      const ahead = Math.min(0.35, t - B.t);
      p = B.p.slice();
      p[0] += p[6] * ahead; p[1] += p[7] * ahead;
    }
    if (now - B.t > 5) { o.live = false; return null; }          // gone quiet
    o.live = now - B.t < 0.6;                                    // still sending: its sound and smoke are current
    return p;
  }

  // A Rocket (src/cars/thrust.js): during a kickflip its place and angles come from the flight plan it sent at the
  // press (the 'jmp' message), not from its positions: ten a second make corners of an arc and of a whole turn
  // about its long axis. And how hard each of its nozzles blows (o.noz), for the jets (src/cars/plumes.js) and
  // the hiss: from the plan in a flight, the four at the tail while it sends the BOOST flag.
  const flown = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, vy: 0 }, flownV = [0, 0, 0, 0];
  function jets(o, now, dt) {
    const n = o.noz || (o.noz = new Float32Array(NOZ)), p = o.pose;
    if (!o.lean) o.lean = new Float32Array(4);                  // (how far its corner jets are swung out)
    const f = o.flip, t = f ? now - (bundled ? DELAY_BUNDLED : DELAY) - f.t0 : -1;
    // (to its wheels' first touch, where its driver has the car again: thrust.js, touchTime)
    const end = f ? touchTime(f.plan, o.spec) : 0;
    if (f && (t > end || !p || !o.live)) o.flip = null;
    if (f && p && o.live && t >= 0 && t <= end) {
      flightPose(f.plan, t, flown);
      p[0] = flown.x; p[1] = flown.z; p[2] = flown.y; p[3] = flown.yaw; p[4] = flown.pitch; p[5] = flown.roll;
      flightPath(f.plan, t, flownV); p[6] = flownV[2]; p[7] = flownV[3];
      for (let k = 15; k < 20; k++) p[k] = 0;                    // (in the air: no tyre slides or marks)
      flightNozzles(f.plan, t, n, o.spec, o.lean);
      return;
    }
    const rear = p && o.live && (p[20] & BOOSTING) ? 1 : 0, k = Math.min(1, dt / 0.05);
    for (let i = 0; i < NOZ; i++) n[i] += ((i < NOZ_DOWN ? rear : 0) - n[i]) * k;
  }

  function parkedPose(o) {
    const last = o.buf[o.buf.length - 1];
    if (o.parked?.from !== last) {
      const p = last.p.slice();
      p[6] = p[7] = 0;                                            // standing
      for (let k = 9; k < p.length; k++) p[k] = 0;                // no lamps, pedals, revs, slides or flags
      o.parked = { from: last, p };
    }
    return o.parked.p;
  }

  // push our car out of anyone it overlaps; boxes as oriented rectangles (separating axis test)
  // A pair that passed through each other (o.thru) does not start bumping while the two still overlap: a car
  // leaving the start lane, or ending its lap, inside another one would be thrown out of it sideways. They bump
  // again once they have come apart.
  // Their tops, for our car to come down on (src/cars/tops.js): the ones near it that it would bump, with how far
  // each moved since the last frame, so that our car standing on one is carried along with it.
  const tops = [];
  const ourTop = { x: 0, z: 0, y: 0, yaw: 0, hl: 0, hw: 0, h: 1.45, bus: false };
  function topOf(o, p) {
    const v = o.top || (o.top = { x: p[0], z: p[1], y: p[2], yaw: p[3], hl: 0, hw: 0, h: 1.45, bus: false, dx: 0, dz: 0, dyaw: 0 });
    v.dx = p[0] - v.x; v.dz = p[1] - v.z; v.dyaw = p[3] - v.yaw;
    // (a step of more than a car's length, a pose put somewhere new: not a move to carry anyone along)
    if (v.dx * v.dx + v.dz * v.dz > 4 || Math.abs(v.dyaw) > 0.5) v.dx = v.dz = v.dyaw = 0;
    v.x = p[0]; v.z = p[1]; v.y = p[2]; v.yaw = p[3]; v.hl = o.halfLen; v.hw = o.halfWid; v.vx = p[6] || 0; v.vz = p[7] || 0;
    v.bus = o.spec?.id === 'bus'; v.h = o.model?.size?.height || (v.bus ? 3.3 : 1.45);
    return v;
  }
  // Standing before a lap's start line: no obstacle there (gate: src/race/gatezone.js). it: another player's car or ours,
  // with when it came to a stand (stillAt).
  const ours = { stillAt: 0, gated: false };
  function standsAtGate(it, x, z, vx, vz, hl, nowS) {
    if (!gate || vx * vx + vz * vz > STILL * STILL) { it.stillAt = 0; return (it.gated = false); }
    if (!it.stillAt) it.stillAt = nowS;
    return (it.gated = nowS - it.stillAt > STILL_S && gate(x, z, hl));
  }
  function collide(car) {
    tops.length = 0;
    if (STEALTH) return;                                         // they cannot see us, so nobody bumps
    // on a lap of our own, or just put on the start and in its lane: nobody can touch us
    const nowS = performance.now() / 1000, mine = hotlap() || fresh() || standsAtGate(ours, car.x, car.z, car.vx, car.vy, car.halfLen, nowS);
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    ourTop.x = car.x; ourTop.z = car.z; ourTop.y = car.y; ourTop.yaw = car.yaw; ourTop.hl = car.halfLen; ourTop.hw = car.halfWid;
    ourTop.bus = car.spec?.id === 'bus'; ourTop.h = car.topH || (ourTop.bus ? 3.3 : 1.45);
    for (const o of others.values()) {
      const p = o.pose;
      if (!p) { o.top = null; continue; }
      if (o.flip) { o.top = null; continue; }                    // a Rocket in the air on a kickflip: over us
      const dx = car.x - p[0], dz = car.z - p[1];
      const parked = standsAtGate(o, p[0], p[1], p[6] || 0, p[7] || 0, o.halfLen, nowS);
      if (dx * dx + dz * dz > 225) { o.thru = false; o.top = null; continue; }
      // they are on a lap or in the start lane: we pass through them (and in the race from the grid on, even
      // before their flag arrives), or one of us stands in the way of a lap's start
      if (mine || parked || (p[20] & THRU) || racing(o.id) || nowS - (o.newAt || 0) < NEW_S) { o.thru = true; o.top = null; continue; }
      const v = topOf(o, p);
      tops.push(v);
      if (dx * dx + dz * dz > 64 || Math.abs(car.y - p[2]) > 2.5) { o.thru = false; continue; }
      // (one of us up on the other, or coming down on it: no bump sideways, the one stands on the other's top)
      if (onTopOf(car.y, v, car.x, car.z) || onTopOf(p[2], ourTop, p[0], p[1])) continue;
      const gx = Math.sin(p[3]), gz = -Math.cos(p[3]), sx = Math.cos(p[3]), sz = Math.sin(p[3]);
      const axes = [[fx, fz], [rx, rz], [gx, gz], [sx, sz]];
      let best = Infinity, nx = 0, nz = 0;
      for (const [ax, az] of axes) {
        const ra = car.halfLen * Math.abs(fx * ax + fz * az) + car.halfWid * Math.abs(rx * ax + rz * az);
        const rb = o.halfLen * Math.abs(gx * ax + gz * az) + o.halfWid * Math.abs(sx * ax + sz * az);
        const dist = dx * ax + dz * az;
        const pen = ra + rb - Math.abs(dist);
        if (pen <= 0) { best = -1; break; }
        if (pen < best) { best = pen; const sg = dist >= 0 ? 1 : -1; nx = ax * sg; nz = az * sg; }
      }
      if (best <= 0) { o.thru = false; continue; }
      if (o.thru) continue;
      // half the overlap each (the other browser moves the other car)
      const push = Math.min(best, 1.5) * 0.5 + 0.01;
      car.x += nx * push; car.z += nz * push;
      const wvx = car.vx * fx + car.vy * rx, wvz = car.vx * fz + car.vy * rz;
      const vrel = (wvx - p[6]) * nx + (wvz - p[7]) * nz;
      if (vrel < 0) {
        const j = Math.min(30, -(1 + RESTITUTION) * vrel * 0.5);   // equal masses, our half of the exchange (capped: a made-up speed must not throw us off the map)
        const nvx = wvx + j * nx, nvz = wvz + j * nz;
        car.vx = nvx * fx + nvz * fz; car.vy = nvx * rx + nvz * rz;
        // a glancing knock off the car's centre line turns it a little
        const lever = (nx * rx + nz * rz) * (dx * fx + dz * fz);
        car.yawRate += Math.max(-1.5, Math.min(1.5, -lever * j * 0.08));
        car.hit = Math.max(car.hit, j);
      }
    }
  }

  // the other cars within r metres of (x, z) that ours would bump (not those on a lap or in the race), as [x, z]:
  // for a free spot at the start (src/race/startslots.js)
  function carsNear(x, z, r) {
    const out = [];
    for (const o of others.values()) {
      const p = o.pose;
      if (!p || (p[20] & HOT) || racing(o.id)) continue;
      if ((p[0] - x) ** 2 + (p[1] - z) ** 2 < r * r) out.push([p[0], p[1]]);
    }
    return out;
  }

  // Another player's car leaning over its wheels (src/cars/suspension.js): [the ground's pitch less the body's, the
  // body's roll less the ground's], from how hard the car is turning and speeding up or braking, as physics.js leans
  // its body (tRoll, tPitch: 0.011 rad a m/s² of pull and 0.0075 of squat, times the car's lean and squat). None in
  // water, thrown over, or going up or down fast (a jump, a Rocket's flight).
  const swayOut = [0, 0];
  function suspSway(o, p, v, now, dt) {
    const s = o.sus || (o.sus = { t: -1, yaw: 0, v: 0, y: 0, ax: 0, ay: 0, k: 0 });
    if (now - s.t > 0.25 || !(dt > 0)) { s.yaw = p[3]; s.v = v; s.y = p[2]; s.ax = s.ay = 0; s.k = 0; }
    s.t = now;
    const yr = dt > 0 ? Math.atan2(Math.sin(p[3] - s.yaw), Math.cos(p[3] - s.yaw)) / dt : 0;
    const ax = dt > 0 ? (v - s.v) / dt : 0, vy = dt > 0 ? (p[2] - s.y) / dt : 0;
    s.yaw = p[3]; s.v = v; s.y = p[2];
    const e = Math.min(1, dt * 6), lim = (a) => (a > 15 ? 15 : a < -15 ? -15 : a);
    s.ax += (lim(ax) - s.ax) * e;
    s.ay += (lim(v * yr) - s.ay) * e;
    s.k = settleShare(s.k, !(p[20] & (2 | CRASH_FLAG)) && Math.abs(vy) < 2.5, dt);
    swayOut[0] = -s.ax * 0.0075 * (o.spec.squat ?? 1) * s.k;
    swayOut[1] = -s.ay * 0.011 * (o.spec.lean ?? 1) * s.k;
    return swayOut;
  }

  // Another player's car as the sound, smoke and tyre mark code wants it: the same fields as our own car
  // after its physics step, rebuilt from what that browser sends.
  const fxList = [];
  const bodyList = [];             // (and those that have nothing new to say too: a replay held still or at its end, a player gone quiet for a moment)
  function effects(o, p, fx, fz) {
    const s = o.spec, r = o.fx || (o.fx = {});
    const sx = -fz, sz = fx, flags = p[20] || 0, has = p[14] !== undefined;
    r.id = o.id; r.spec = s;
    r.x = p[0]; r.z = p[1]; r.y = p[2]; r.yaw = p[3]; r.steer = p[8];
    r.hl = o.halfLen; r.hw = o.halfWid; r.fa = o.fa; r.wheels = o.near ? o.model?.wheels : null;      // (its shade on the road: src/cars/carshade.js)
    r.pitch = p[4]; r.roll = p[5]; r.noz = s.thrusters ? o.noz : null; r.lean = o.lean;   // (a Rocket's nozzles: see jets)
    r.a = s.wheelbase * s.cgFront; r.b = s.wheelbase * (1 - s.cgFront);
    r.vx = p[6] * fx + p[7] * fz; r.vy = p[6] * sx + p[7] * sz;
    r.reversing = !!p[10]; r.brake = !!p[9];      // (its lamps: src/cars/carlights.js)
    r.soot = !!s.dpfSmoke && p[12] !== undefined;
    r.throttle = p[12] || 0; r.boost = p[13] || 0;
    r.tyres = has;                                                // false for a browser still on an older version
    r.rpm = has ? p[14] : 0;
    r.slipV = r.slipVF = r.slipVR = has ? p[15] : 0;
    r.skidF = has ? p[16] : 0; r.skidR = has ? p[17] : 0; r.rubF = has ? p[18] : 0; r.rubR = has ? p[19] : 0;
    r.gear = gearOfPose(p);                                       // (0: not sent, -1: neutral)
    r.revCut = flags & 1; r.inWater = !!(flags & 2); r.paved = !!(flags & 4); r.fanOff = !!(flags & FANS_OFF);
    // (the ground under it, for the sound of its wheels spinning on loose ground: 1 paved, 2 gravel, 3 dirt, 0 grass)
    r.ground = r.paved ? 1 : flags & 16 ? 2 : flags & 32 ? 3 : r.inWater ? 4 : 0;
    return r;
  }

  const v3 = new THREE.Vector3();
  let nearest = 0;                 // metres from our car to the nearest other one, last frame
  // Ghost cars fade near ours (Martin 2026-11-24): when we pass through each other (a hotlap, the online race,
  // the Raadi stage, where everybody starts from one spot, the start lane of a car just put on the start), a car
  // on our spot is drawn at FADE_MIN and comes back gradually, solid once FADE_AHEAD metres ahead or behind or
  // FADE_SIDE to the side. Its name, HOTLAP tag and glow fade too, but only a touch (to TAG_MIN). Free driving,
  // where cars bump, is as it was.
  // A car's pieces share their materials with every other copy of that car (cars/models/index.js), so a fading
  // car gets see-through copies of its own, made the first time it comes close and kept; its lamp and soot
  // materials are its own already and are changed in place. See-through is another shader, compiled ahead
  // (`warm`, once per kind of car) and only then used: until it is ready the car stays solid.
  // (Martin 2026-11-25: "ghosts look a bit patchy now". A faded car was blended over the picture piece by piece, and
  // a scanned body is one piece that shows both its sides, its triangles in no order: where the far side or the
  // inside came first it showed through the near side, where it came later it did not. With edge smoothing, a
  // desktop with a graphics card, the solid pieces of a faded car are no longer blended: they are drawn with the
  // solid things, each filling its strength's share of every pixel's samples (COVER_FADE above), all pieces the
  // same samples, so the nearest surface is all that shows. No more work than blending: no sorting, nothing drawn
  // twice, the same number of shaders. Without edge smoothing, phones and the weakest computers, that would be a
  // screen door of whole pixels, plain to see as dots at their coarse picture, so there the pieces are blended as
  // before, patches and all (one side of each piece only was tried: the scans' triangles face either way, and it
  // looked worse). Glass and soot, see-through as they are, are blended as before everywhere.)
  // a solid piece's material see-through, or solid again (fadeKind in src/cars/carkinds.js, where the kinds are made ready)
  const see = fadeKind;
  see(far.ghost, true);              // (the stand-ins' see-through twins: see farCars)
  const FADE_MIN = 0.1, FADE_AHEAD = 10, FADE_SIDE = 5, TAG_MIN = 0.6;
  const FADE_CAR = 2.6;              // (half a long car: none of the game's cars is over it, only the bus)
  const fadeWarm = new Map();        // car id -> 'busy' | true
  const fadeKeep = new Map();        // car id -> the see-through clones that keep its programs (see warmFade)
  const unFade = (id) => { fadeWarm.delete(id); for (const t of fadeKeep.get(id) || []) t.dispose(); fadeKeep.delete(id); };
  function fadeParts(o) {
    const m = o.model;
    if (m.fade && m.fade.first === m.group.children[0]) return m.fade;
    const own = new Set([...Object.values(m.lit || {}), m.soot?.mesh?.material, m.soot?.shell?.material].filter(Boolean));
    const list = [];
    m.group.traverse((c) => {
      if (!c.isMesh || c === o.halo || Array.isArray(c.material) || c.userData.under) return;
      const base = c.material, mine = own.has(base);
      list.push({ c, base, mine, op: base.opacity, tr: base.transparent, copy: mine ? base : null });
    });
    return (m.fade = { first: m.group.children[0], list, a: 1 });
  }
  // (Martin 2026-11-24, a race of almost 30: making a kind of car's see-through shaders ready took 13 to 30 ms in one
  // go, once for each kind of car, and in a race many kinds come close at the start. Now one piece of the car a frame,
  // through the work queue, and begun when such a car is FADE_EARLY metres off, so it is mostly ready when it is close.)
  const FADE_EARLY = 80;
  function warmFade(o) {
    if (!warm) { fadeWarm.set(o.car, true); return; }
    fadeWarm.set(o.car, 'busy');
    // (what is see-through already is drawn faded by the shader it has)
    const id = o.car, list = fadeParts(o).list.filter((e) => !e.tr).map((e) => ({ geo: e.c.geometry, mat: e.base, rs: e.c.receiveShadow, cs: e.c.castShadow }));
    jobs.add(function* fadeShaders() {
      const waits = [], made = [];
      for (const e of list) {
        yield 'frame';
        const t = e.mat.clone(); see(t, true); t.opacity = 0.5;
        const q = new THREE.Mesh(e.geo, t); q.receiveShadow = e.rs; q.castShadow = e.cs;
        const g = new THREE.Group(); g.add(q);
        made.push(t);
        waits.push(Promise.resolve(warm(g)).catch(() => {}));
      }
      // (the clones are kept while this kind is about: a disposed material lets its program go when no other
      // uses it, and the real see-through copies then built theirs anew in the frame that drew them)
      Promise.all(waits).then(() => { if (fadeWarm.get(id) === 'busy') { fadeWarm.set(id, true); fadeKeep.set(id, made); } else for (const t of made) t.dispose(); });
    }, 'see-through car');
  }
  function setFade(o, a) {
    const f = fadeParts(o);
    if (Math.abs(a - f.a) < 0.01 && a !== 1) return;
    if (a === f.a) return;
    const solid = a >= 1;
    for (const e of f.list) {
      if (!e.mine && !e.copy) { e.copy = e.base.clone(); if (!e.tr) see(e.copy, true); }
      const m = e.copy;
      if (e.mine && !e.tr && solid === !!e.on) see(m, (e.on = !solid));
      m.opacity = e.op * a;
      if (!e.mine) e.c.material = solid ? e.base : m;
    }
    f.a = a;
  }
  let wholeCut = Infinity;
  const dsBuf = [];
  const ghostPool = [], ghosts = [];       // see-through stand-ins this frame (see farCars)
  // a car's stand-in into its instanced mesh this frame: its place in it
  function putFar(m, mx, paint) {
    const u = m.userData, n = u.n++;
    m.setMatrixAt(n, mx);
    if (u.cols[n] !== paint) { u.cols[n] = paint; m.setColorAt(n, paint); u.rc = true; }
    return n;
  }
  // a whole car's pieces to their lighter forms (on) or back
  let lodOn = false;
  const lodPiece = (m) => {
    if (!m.isMesh) return;
    const u = m.userData;
    if (lodOn) { const l = lodOf(u.fullGeo || m.geometry); if (l) { u.fullGeo ||= m.geometry; m.geometry = l; } } else if (u.fullGeo) m.geometry = u.fullGeo;
  };
  function lodSwap(g, on) { lodOn = on; g.traverse(lodPiece); }
  // a whole car's stand-in into its kind's near twin (see farCars): its shadow, and its form in the mirrors; only
  // within SHADOW_DIST (the sun's shadow box reaches 70 m, the car's looks are thinned past 120)
  function nearForm(o, g, d) {
    if (d > SHADOW_DIST) return;
    const fk = far.of(o.car);
    if (fk) fs.set(1, 1, 1); else { const sz = o.model.size; fs.set(sz?.width ?? o.halfWid * 2, sz?.height ?? 1.45, sz?.length ?? o.halfLen * 2); }
    fm.compose(g.position, g.quaternion, fs);
    putFar((fk || far.mesh).userData.near, fm, fk ? fk.userData.paint : o.paint);
  }
  // the car's mirror and the water's (src/main.js lookRound, waterHide): the whole cars hidden, their stand-ins shown
  const simpleHid = [];
  const hideWhole = (o) => { const g = o.model?.group; if (o.near && g?.visible) { g.visible = false; simpleHid.push(g); } };
  function simple(on) {
    if (on) {
      for (const o of others.values()) hideWhole(o);
      if (replay) hideWhole(replay);
      if (replay2) hideWhole(replay2);
      for (const m of far.nears) m.count = m.userData.shade;
    } else {
      for (const g of simpleHid) g.visible = true;
      simpleHid.length = 0;
      for (const m of far.nears) m.count = 0;
    }
  }
  // ---- Lap record replays (src/race/replay.js): one car at a time, drawn like another player's (not in the online
  // list, the map or the race; nobody bumps it), its pose read from the recorded lap instead of the network.
  const REPLAY_ID = '~replay';           // (not a server id: those are letters and digits, see cleanOn in worker/index.js)
  // (a drag race's action replay has two cars, src/race/dragreplay.js: the second one's clock follows the first's)
  const REPLAY2_ID = '~replay2';
  let replay = null, replay2 = null;
  const rpBuilt = (o) => !!(o && o.model && o.modelCar === o.car && o.model.warmed !== false);
  // seconds into the lap: they run once the camera is on it and the car is built (spectate.js sets rp.run)
  // (rp.hold: the replay's slider is held, spectate.js, and rp.t is where it points: a still frame, silent, with no
  // smoke or tyre marks, until it is let go and the lap plays on from there)
  function replayPose(o, dt) {
    const r = o.rp, dur = r.ms / 1000;
    if (r.follow) { r.t = Math.min(dur, r.follow.t); r.ended = r.follow.ended; r.hold = r.follow.hold; }
    else if (r.run && !r.hold && rpBuilt(o) && (!r.mate || rpBuilt(r.mate)) && !r.ended) {
      r.t += Math.min(dt, 0.25);
      if (r.t >= dur) { r.t = dur; r.ended = performance.now() / 1000; }
    }
    o.live = !r.ended && !r.hold;
    replayAt(r, r.t, r.out);
    if (r.ended) { r.out[6] = r.out[7] = 0; for (let k = 9; k < STAMP; k++) r.out[k] = 0; }    // (stopped past the line, engine off)
    return r.out;
  }
  function dropReplay(o) {
    if (!o) return;
    if (o.model) { scene.remove(o.model.group); dropFade(o); }
    o.el.remove();
    o.dropped = true;
  }
  function stopReplay() {
    const a = replay, b = replay2;
    replay = replay2 = null;
    dropReplay(a); dropReplay(b);
    // (a phone: a replay's kind of car it does not otherwise hold is freed again, see LEAN_KINDS)
    if (lean()) for (const o of [a, b]) {
      const id = o?.modelCar;
      if (id && id !== carId && !kinds.has(id) && ![...others.values()].some((x) => x.modelCar === id)) dropModel(id);
    }
  }
  // a replay to watch: { track, car, ms, name, frames } (loadReplay); its car is mp.remote(REPLAY_ID)
  function playReplay(rp) {
    stopReplay();
    replay = replayCar(REPLAY_ID, rp);
    return REPLAY_ID;
  }
  // a drag race's two cars (src/race/dragreplay.js): a and b on one clock, the camera's car a; b null: a alone.
  // While they play nobody else's car is drawn or heard (the two racers alone, as on the photo finish)
  function playPair(a, b) {
    stopReplay();
    replay = replayCar(REPLAY_ID, { ...a, solo: true });
    if (b) {
      replay2 = replayCar(REPLAY2_ID, { ...b, colour: b.colour || '#2ff3ff' });
      replay2.rp.follow = replay.rp;
      replay.rp.mate = replay2;
    }
    return REPLAY_ID;
  }
  function replayCar(id, rp) {
    const el = document.createElement('div');
    el.className = 'pname';
    el.textContent = rp.name;
    el.style.display = 'none';
    labels.appendChild(el);
    const o = { id, name: rp.name, colour: rp.colour || '#ff9a3c', car: null, model: null, modelCar: null, el, tagOn: false, buf: [], pose: null, wheel: 0, w: '', wn: 0, kn: 0, kf: [],
      rp: { ...rp, t: 0, run: false, hold: false, ended: 0, out: new Array(STAMP).fill(0), tag: rp.tag || `REPLAY · ${fmtTime((rp.lapMs || rp.ms) / 1000)}` } };
    setRemoteCar(o, rp.car);
    o.pose = replayAt(o.rp, 0, o.rp.out);
    return o;
  }
  // ---- The ERM jump board (src/world/ermjump.js): the top names' longest jumps, asked for when the panel by the roof
  // or the board's tab first shows (then kept up by 'jb' messages), and a jump sent with its replay
  let jumps = null, jumpsAsked = -Infinity;
  async function loadJumps(force = false) {
    if (!force && (jumps || performance.now() - jumpsAsked < 20000)) return jumps;
    jumpsAsked = performance.now();
    try {
      const r = await fetch(api('/api/jumps'), { cache: 'no-store' });
      const j = r.ok ? await r.json() : null;
      if (Array.isArray(j?.top)) { jumps = j.top; onJumps?.(jumps); }
    } catch { /* offline */ }
    return jumps;
  }
  // A POST that did not get there (no answer, a deploy starting the server again, too many requests) is sent again a
  // few times, 20 s more apart each time, as a held lap's drive is (2 Dec 2026); the answer of the one that got there
  const answered = (r) => !!r && r.status !== 408 && r.status !== 429 && r.status < 500;
  const postAgain = async (url, body) => {
    for (let k = 0; ; k++) {
      let r = null;
      try { r = await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body }); } catch { /* no answer */ }
      if (answered(r) || k >= REPLAY_TRIES) return r;
      await new Promise((go) => setTimeout(go, REPLAY_WAIT * (k + 1)));
    }
  };
  async function sendJump(j, trace, car, at) {
    if (STEALTH || !ticket) return null;
    try {
      const z = await pack(trace, jobs);
      const r = await postAgain(api('/api/jump'), JSON.stringify({ k: ticket, name: myName(), car, inp: inp() || undefined, ...j, z }));
      if (answered(r)) letJumpGo(at);
      return r?.ok ? await r.json() : null;
    } catch { return null; }
  }
  // A landed jump is kept in the browser until the server has answered it (26 Dec 2026, src/world/ermjump.js): one, by the time of its take-off (at). A later touch of
  // the same flight takes its place, another jump only a shorter one's. What a page did not live to send, or had no connection for, the next one sends, as it was
  // kept: under the name and in the car it was jumped with
  const JUMP_KEY = 'kvissuroam.pendingJump';
  const keptJump = () => { try { const o = JSON.parse(lsGet(JUMP_KEY)); return o?.m > 0 && typeof o.z === 'string' ? o : null; } catch { return null; } };
  const letJumpGo = (at) => { try { if (keptJump()?.at === at) localStorage.removeItem(JUMP_KEY); } catch { /* private mode */ } };
  let keeps = 0, keptLast = 0;
  async function keepJump(j, trace, car, at) {
    const old = keptJump(), n = ++keeps;
    if (STEALTH || (old && old.at !== at && old.m > j.m)) return;
    try {
      const z = await pack(trace);                  // (at once, a millisecond: the queue is long where a car has just landed, and the page may not live to see its turn)
      if (n < keptLast) return;                     // (the one after it was packed first)
      keptLast = n;
      lsSet(JUMP_KEY, JSON.stringify({ at, name: myName(), car, inp: inp() || undefined, ...j, z }));
    } catch { /* not kept */ }
  }
  async function sendKeptJump() {
    const o = STEALTH ? null : keptJump();
    if (!o) return null;
    await ticketReady;
    if (!ticket) return null;                       // (no connection: it stays for the next page)
    const { at, ...j } = o;
    try {
      const r = await postAgain(api('/api/jump'), JSON.stringify({ ...j, k: ticket }));
      if (answered(r)) letJumpGo(at);
      return r?.ok ? { ...(await r.json()), m: o.m } : null;
    } catch { return null; }
  }
  // a jump's replay by its id on the board, ready to play as a record lap's (playReplay)
  async function loadJumpReplay(id) {
    const r = await fetch(api(`/api/jump?id=${encodeURIComponent(id)}`), { cache: 'no-store' });
    if (!r.ok) return null;
    const rp = await unpack(new Uint8Array(await r.arrayBuffer()));
    const row = jumps?.find((x) => String(x.id) === String(id));
    return { ...rp, track: 'ermjump', car: r.headers.get('x-car'), name: decodeURIComponent(r.headers.get('x-name') || ''), lapMs: rp.ms, inp: row?.inp || null, tag: `REPLAY · ${(Number(r.headers.get('x-cm')) / 100).toFixed(1)} M` };
  }
  // ---- The TV tower terrace's lap board (src/world/tln/towerlap.js, towerboard.js): each name's best lap, asked for
  // when the panel on the terrace first shows (then kept up by 'tb' messages), and a lap sent with its replay
  let towerLaps = null, towerAsked = -Infinity;
  async function loadTowerLaps(force = false) {
    if (!force && (towerLaps || performance.now() - towerAsked < 20000)) return towerLaps;
    towerAsked = performance.now();
    try {
      const r = await fetch(api('/api/towerlaps'), { cache: 'no-store' });
      const j = r.ok ? await r.json() : null;
      if (Array.isArray(j?.top)) { towerLaps = j.top; onTowerLaps?.(towerLaps); }
    } catch { /* offline */ }
    return towerLaps;
  }
  async function sendTowerLap(l, trace, car) {
    if (STEALTH || !ticket) return null;
    try {
      const z = await pack(trace, jobs);
      const r = await postAgain(api('/api/towerlap'), JSON.stringify({ k: ticket, name: myName(), car, inp: inp() || undefined, ...l, z }));
      return r?.ok ? await r.json() : null;
    } catch { return null; }
  }
  // a terrace lap's replay by its id on the board, ready to play as a record lap's (playReplay)
  async function loadTowerReplay(id) {
    const r = await fetch(api(`/api/towerlap?id=${encodeURIComponent(id)}`), { cache: 'no-store' });
    if (!r.ok) return null;
    const rp = await unpack(new Uint8Array(await r.arrayBuffer()));
    const row = towerLaps?.find((x) => String(x.id) === String(id));
    const ms = Number(r.headers.get('x-ms'));
    return { ...rp, track: 'towerlap', car: r.headers.get('x-car'), name: decodeURIComponent(r.headers.get('x-name') || ''), lapMs: ms, inp: row?.inp || null, tag: `REPLAY · TERRACE LAP ${(ms / 1000).toFixed(2)} S` };
  }
  // ---- The drift board of Rapla and of Vantaa's kart track (driftboards.js; src/race/driftscore.js; worker/index.js takeDrift): each name's best lap by its drift score.
  // Asked for once in Rapla (then kept up by 'db' messages), so a lap knows whether its score is worth sending.
  let drifts = null, driftsAsked = -Infinity;
  async function loadDrifts(force = false) {
    if (!DRIFT_ON && !RUNS_ON) return null;
    if (!force && (drifts || performance.now() - driftsAsked < 20000)) return drifts;
    driftsAsked = performance.now();
    try {
      const r = await fetch(api(RUNS_ON ? '/api/runs' : '/api/drifts'), { cache: 'no-store' });
      const j = r.ok ? await r.json() : null;
      if (Array.isArray(j?.top)) { drifts = j.top; onDrifts?.(drifts); }
    } catch { /* offline */ }
    return drifts;
  }
  if ((DRIFT_ON || RUNS_ON) && !STEALTH) nameReady.then(() => loadDrifts());
  // a lap's score would be on the board: over this name's line there, or over the last line of a full board
  // (a driver's best in each car is kept, Martin 19 Dec 2026)
  function driftWorth(pts, car) {
    if (!DRIFT_ON || SWITCHED || !(pts >= DRIFT_LEAST)) return false;
    if (!drifts) return true;
    const me = myName().toLowerCase(), mine = drifts.find((r) => r.car === car && r.name.toLowerCase() === me);
    return mine ? pts > mine.pts : drifts.length < DRIFT_TOP || pts > drifts[drifts.length - 1].pts;
  }
  // ---- Ahvenisto's drift runs (src/race/ahvdriftlap.js, worker/driftruns.js): the server is told as a run's slide begins ('s', ms after
  // the car went by the gate), as it comes to the finish ('f', the run's own ms) and if it is given up ('x'), and times it itself;
  // a finished run that would be on the board goes there with its drive, and the server counts it from that
  function runMark(e, ms) {
    if (!STEALTH && ws && ws.readyState === 1 && myId) send({ t: 'dm', e, ms: Math.round(ms) });
  }
  async function sendRun(run, trace) {
    if (STEALTH || SWITCHED || !RUNS_ON || !ticket || !trace || run.pts < RUN_LEAST) return null;
    const me = myName().toLowerCase(), mine = drifts?.find((r) => r.car === run.car && r.name.toLowerCase() === me);
    if (drifts && !(mine ? run.pts > mine.pts : drifts.length < RUN_TOP || run.pts > drifts[drifts.length - 1].pts)) return null;
    try {
      const z = await pack(trace, jobs);
      const r = await postAgain(api('/api/run'), JSON.stringify({ k: ticket, name: myName(), car: run.car, inp: run.inp || undefined, ty: run.ty, z }));
      const j = r?.ok ? await r.json() : null;
      if (j?.kept && j.place) onDriftKept?.({ pts: j.pts, place: j.place });
      return j;
    } catch { return null; }
  }
  // the lap's drive to the drift board, once the server has the lap; the server counts the score itself
  async function sendDrift(lap, z, pts, ty) {
    const r = await postAgain(api('/api/drift'), JSON.stringify({ k: lap.k, car: lap.car, ms: lap.ms, ...(ty ? { ty } : {}), z }));
    const j = r?.ok ? await r.json().catch(() => null) : null;
    if (j?.kept && j.place) onDriftKept?.({ pts: j.pts ?? pts, place: j.place });
  }
  // a drift lap's replay by its id on the board, ready to play as a record lap's (playReplay)
  async function loadDriftReplay(id) {
    const r = await fetch(api(`/api/${RUNS_ON ? 'run' : 'drift'}?id=${encodeURIComponent(id)}`), { cache: 'no-store' });
    if (!r.ok) return null;
    const rp = await unpack(new Uint8Array(await r.arrayBuffer()));
    const row = drifts?.find((x) => String(x.id) === String(id));
    const ms = Number(r.headers.get('x-ms')), of = Number(r.headers.get('x-judges'));
    return { ...rp, track: RUNS_ON ? 'driftrun' : DRIFT_ON === 'rx' ? 'rx' : 'toomemagi', car: r.headers.get('x-car'), name: decodeURIComponent(r.headers.get('x-name') || ''), lapMs: ms, inp: row?.inp || null, drift: true, tag: `REPLAY · DRIFT ${r.headers.get('x-pts')} · ${RUNS_ON ? `JUDGES ${(of / 10).toFixed(1)}` : fmtTime(ms / 1000)}` };
  }
  // the record lap of a car on a circuit, from the server (null: none kept), or with lap (its id) another of the car's
  // three best drivers' (place: which), whose controller and split times come with it
  async function loadReplay(track, car, lap = 0, place = 0) {
    const r = await fetch(api(lap ? `/api/replay?lap=${lap}` : `/api/replay?track=${encodeURIComponent(track)}&car=${encodeURIComponent(car)}`), { cache: 'no-store' });
    if (!r.ok) return null;
    const name = decodeURIComponent(r.headers.get('x-name') || ''), ms = Number(r.headers.get('x-ms'));
    const rp = await unpack(new Uint8Array(await r.arrayBuffer()));
    if (lap) {
      let splits = null;
      try { splits = JSON.parse(r.headers.get('x-splits')); } catch { /* none */ }
      const what = track === 'raadi' ? 'STAGE' : 'LAP';
      return { ...rp, track, car, name, lapMs: ms, inp: r.headers.get('x-inp') || null, splits: Array.isArray(splits) ? splits : null, label: `${what} REPLAY${place === 2 ? ' · 2ND' : place === 3 ? ' · 3RD' : ''}` };
    }
    // what drove it (Martin 27 Nov: "show in small the controller icon too"): the record's line on the board, which
    // has the lap's `inp` (null on a lap from before 20 Nov: then no mark)
    // (each circuit's own part of the board: Toomemägi's / Pirita-Kose's is the board itself, the stage's and the
    // velodrome's hang under their names; 1 Dec 2026 a velodrome record's replay looked in the wrong part and had none)
    const part = track === 'toomemagi' ? board : board?.[track];
    const row = [...(part?.allTime || []), ...(part?.today || []), ...(part?.recent || [])].find((x) => x.car === car && x.ms === ms);
    return { ...rp, track, car, name, lapMs: ms, inp: row?.inp || null };
  }

  // Our record laps' replays: a lap's samples wait here (in memory only, they are big) until the server has the
  // lap, then go there only if the lap is the car's record on the board. One request a record; none otherwise.
  const traces = [];
  // laps the server holds off the board until their replay has come (worker/index.js: a car's best of all time or of
  // today needs its drive since 25 Nov 2026), by lapKey
  const held = new Set();
  const REPLAY_TRIES = 5, REPLAY_WAIT = 20000;    // a held lap's drive that did not get there: tries again, 20 s more apart each time
  // The lap timer started (e 's') or a lap of ms was finished (e 'f'), told to the server at that moment: it times
  // the lap by its own clock, and a lap that would be a record counts only if that agrees with the lap time
  // (worker/index.js lapMark). Over the connection, or by a request when there is none (the server full).
  let marksDone = Promise.resolve();
  // A start carries its moment by the server's clock as this page reckons it (at; none until a clock question was
  // answered), so a mark held up on its way is timed from then; and once a lost connection is back, the start of the
  // lap still on is told again (re), as a deploy drops every connection and a start sent just then is lost (2 Dec
  // 2026: "clock: no marks", and a velodrome record 1.8 s short by the server's clock).
  let lapAt = null;
  function lapMark(e, ms, re = false) {
    if (STEALTH) return;
    const at = e === 's' ? (re ? lapAt : clockRtt < Infinity ? Date.now() + clockOff : null) : null;
    if (e === 's' && !re) lapAt = at; else if (e === 'f') lapAt = null;
    const m = e === 'f' ? { e, ms } : { e, ...(at != null ? { at: Math.round(at) } : {}), ...(re ? { re: 1 } : {}) };
    if (ws && ws.readyState === 1 && myId) { send({ t: 'lm', ...m }); return; }
    if (!ticket) return;
    const p = fetch(api('/api/mark'), { method: 'POST', keepalive: true, headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: ticket, ...m }) }).catch(() => {});
    marksDone = marksDone.then(() => p);
  }
  async function sendReplays() {
    await marksDone;                                               // (the lap's marks are there before its drive is)
    for (let i = traces.length - 1; i >= 0; i--) {
      const { lap, trace, drift, dty } = traces[i];
      if (!sent.has(lapKey(lap))) continue;                       // (not answered yet)
      traces.splice(i, 1);
      const best = (lap.track ? board?.[lap.track] : board)?.allTime?.find((r) => r.car === lap.car);
      // (a fast Toomemägi lap's drive goes as well, for the painted racing line: src/race/laplines.js; in Tallinn every
      // Pirita-Kose lap's, Martin 28 Nov: only his test laps there for now)
      const line = lineOn && !lap.track && (board?.track || LINE_TRACK) === LINE_TRACK && (!TARTU ? lineAll(CITY) : lineWorth(lap.ms, Math.min(best?.ms ?? Infinity, lap.ms), lap.car));
      const record = held.delete(lapKey(lap)) || (best && best.ms === lap.ms && best.name === name);
      // (Rapla, Vantaa: a lap whose drift score would be on the drift board sends its drive there too)
      const dr = driftLap(lap) && driftWorth(drift, lap.car);
      if (!record && !line && !dr) continue;
      try {
        const z = await pack(trace, jobs);
        if (line) sendLine(lap, z);
        if (dr) sendDrift(lap, z, drift, dty).catch(() => {});
        if (!record) continue;
        await postReplay(lap, z, 0);
      } catch { /* the lap stands without a replay */ }
    }
  }
  // A held lap's drive to the server. The lap stays off the board until it comes, so one that did not get there (no
  // answer, a deploy restarting the server, too many requests from this address: 6 a minute, which a velodrome's
  // flying laps and a second player at the same address reach) is sent again a few times, as the laps themselves are.
  // (2 Dec 2026: StenJ's Mazda 6 velodrome record of 1 Dec, 15.447, was held for good with no refusal: its drive was
  // dropped after one try)
  const replayAgain = [];
  let replayTimer = 0;
  async function postReplay(lap, z, tries) {
    let r = null;
    try {
      r = await fetch(api('/api/replay'), { method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ k: lap.k, car: lap.car, ms: lap.ms, track: lap.track || undefined, z }) });
    } catch { /* no answer: below */ }
    if (!r || r.status === 408 || r.status === 429 || r.status >= 500) {
      if (tries < REPLAY_TRIES) {
        replayAgain.push({ lap, z, tries: tries + 1 });
        clearTimeout(replayTimer);
        replayTimer = setTimeout(retryReplays, REPLAY_WAIT * (tries + 1));
      }
      return;
    }
    // (the server did not believe the drive: the driver is told, Martin 26 Nov: "just a 'time not saved'".
    // Until then the page had shown its record and the board simply never got it.)
    if (r.status === 400) { const j = await r.json().catch(() => null); if (/^replay refused/.test(j?.error || '')) onRefused?.(lap); }
    refreshBoard();
  }
  async function retryReplays() {
    for (const { lap, z, tries } of replayAgain.splice(0)) await postReplay(lap, z, tries);
  }
  // Fast Toomemägi laps' drives (src/race/laplines.js): from the game's own address only (?linelog=1 anywhere,
  // ?linelog=0 nowhere); off for good on this page once the server has enough (410)
  const lineQ = new URLSearchParams(location.search).get('linelog');
  // (Pärnu's Audru circuit logs its drives in stealth mode too, ?off=100: Martin 6 Dec 2026, "I am driving the new cars in
  // audru, but they come with off=100 only, so this means that they do not log the tire data right?". Only the drive goes,
  // nameless, as every drive does: the lap stays in this browser and off the board, and nobody online sees the page).
  // Rapla's kart track the same while it is behind ?rapla=1 (13 Dec 2026, laplines.js lineStealth)
  const STEALTH_LINES = STEALTH && lineStealth(CITY);
  let lineOn = (!STEALTH || STEALTH_LINES) && lineQ !== '0' && (lineQ === '1' || (location.hostname === 'www.linnaring.com' && !navigator.webdriver));
  async function sendLine(lap, z) {
    try {
      const r = await fetch(api('/api/line'), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: lap.k, car: lap.car, ms: lap.ms, pen: lap.pen || undefined, z }) });
      if (r.status === 410) lineOn = false;
      linesSent += r.ok ? 1 : 0;
    } catch { /* that lap's drive is lost: the next one counts as much */ }
  }
  let linesSent = 0;
  // A Pirita-Kose lap given up (src/race/laplines.js PART_S): its drive so far, packed in the work queue's steps as a
  // finished lap's is, then one request; nameless, as the finished laps' drives are. Tallinn only, as long as the
  // server takes drives (410 stops them as it does the laps').
  // A drag run's drive (src/race/laplines.js DRAG_HOUR): packed in the work queue's steps, one request, nameless;
  // Tartu only (the strip is there), until the server says it has enough (410)
  let dragOn = true;
  async function sendDragLine(trace, car, lane, r) {
    if (!dragOn || TALLINN || STEALTH || !trace || !ticket) return;
    try {
      const z = await pack(trace, jobs);
      const res = await fetch(api('/api/dragline'), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: ticket, car, lane, ms: trace.ms, r, z }) });
      if (res.status === 410) dragOn = false;
    } catch { /* lost: the next run counts as much */ }
  }
  async function sendPart(trace, car, part) {
    if (!lineOn || !lineAll(CITY) || (STEALTH && !STEALTH_LINES) || !trace || !ticket || !PART_KINDS.includes(part)) return;
    try {
      const z = await pack(trace, jobs);
      const r = await fetch(api('/api/line'), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: ticket, car, ms: trace.ms, part, z }) });
      if (r.status === 410) lineOn = false;
      linesSent += r.ok ? 1 : 0;
    } catch { /* lost: the next one counts as much */ }
  }
  // A velodrome lap's drive (src/race/laplines.js LINE_VELO): every lap, finished (ms: its board time, pen: its penalty
  // seconds) or given up (part: why), packed in the work queue's steps, one request, nameless; Tallinn only, from the
  // game's own address as the others (lineQ), until the server says it has enough (410)
  let veloOn = LINE_VELO;
  async function sendVeloLine(trace, car, { ms, pen = 0, part } = {}) {
    if (!veloOn || !lineOn || !TALLINN || STEALTH || !trace || !ticket || (part && !PART_KINDS.includes(part))) return;
    try {
      const z = await pack(trace, jobs);
      const body = { k: ticket, track: 'velo', car, ms: part ? trace.ms : ms, ...(pen && !part ? { pen } : {}), ...(part ? { part } : {}), z };
      const r = await fetch(api('/api/line'), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
      if (r.status === 410) veloOn = false;
      linesSent += r.ok ? 1 : 0;
    } catch { /* lost: the next lap counts as much */ }
  }
  // An Audru rallycross lap's drive (src/race/laplines.js LINE_RX, Martin 7 Dec 2026): as a velodrome lap's, track 'rx',
  // to Pärnu's lobby; from a stealth page too (STEALTH_LINES: his own drives in the hidden cars)
  // (and Riga's two the same: its rallycross, and the speedway as track 'speed', LINE_SPEED: Martin 30 Dec 2026)
  const courseOn = { rx: LINE_RX, speed: LINE_SPEED };
  async function sendRxLine(trace, car, { ms, pen = 0, part, track = 'rx' } = {}) {
    if (!courseOn[track] || !lineOn || (CITY !== 'parnu' && CITY !== 'rapla' && CITY !== 'helsinki' && CITY !== 'hameenlinna' && CITY !== 'riga') || (STEALTH && !STEALTH_LINES) || !trace || !ticket || (part && !PART_KINDS.includes(part))) return;
    try {
      const z = await pack(trace, jobs);
      const body = { k: ticket, track, car, ms: part ? trace.ms : ms, ...(pen && !part ? { pen } : {}), ...(part ? { part } : {}), z };
      const r = await fetch(api('/api/line'), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
      if (r.status === 410) courseOn[track] = false;
      linesSent += r.ok ? 1 : 0;
    } catch { /* lost: the next lap counts as much */ }
  }
  function refreshBoard() {
    fetch(api('/api/board'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).then((b) => { if (b) setBoard(b); }).catch(() => {});
  }

  // Our car as a position for the others (and for a lap's replay, src/race/replay.js): the first STAMP values of
  // what goes out, unrounded (the sender rounds them to POSE_DEC decimals). hot: flag 8, the lap timer is running.
  const sendPose = new Float64Array(STAMP);
  function poseNow(car, out, hot = false, lane = false, out1 = false) {
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    out[0] = car.x; out[1] = car.z; out[2] = car.y; out[3] = car.yaw; out[4] = car.pitch; out[5] = car.roll;
    out[6] = car.vx * fx + car.vy * rx; out[7] = car.vx * fz + car.vy * rz; out[8] = car.steer; out[9] = car.brake > 0 ? 1 : 0; out[10] = car.reversing ? 1 : 0;
    // (for a sooty diesel: how black its tail is, and the pedal and boost that make its smoke; the pedal
    // is sent as lifted during a gear change and for long enough after it to be seen at this send rate,
    // which cuts the smoke on the other side too)
    out[11] = 0.95 * (1 - Math.exp(-(car.sootKm || 0) / 2.2)); out[12] = shiftHold > 0 ? 0 : car.throttle || 0; out[13] = car.boost || 0;
    // what the others need to hear this car and see its tyres smoke and mark the road: engine revs,
    // wheelspin, how hard each axle is sliding and rubbing, and flags (1 on the rev limiter, 2 in water,
    // 4 on paving, 8 on a hotlap: the lap timer is running, 16 on gravel, 32 on dirt; none of 4/16/32 out of
    // the water is grass; 64 just put on the start and in the start lane; 128 a Rocket's BOOST; 256 its fans switched off; 512 thrown over by a hard crash; 1024-4096 what drives it, INP_KINDS; 8192 on the way
    // to Pirita-Kose's line from its start, OUTLAP; 16384-245760 the gear, gearOfPose)
    out[14] = car.rpm || 0; out[15] = car.slipV || 0; out[16] = car.skidF || 0; out[17] = car.skidR || 0; out[18] = car.rubF || 0; out[19] = car.rubR || 0;
    out[20] = (cutHold > 0 ? 1 : 0) | (car.inWater ? 2 : 0) | (car.surface === 1 ? 4 : 0) | (hot ? HOT : 0) | (lane ? FRESH : 0) | (lane && out1 ? OUTLAP : 0) | (car.surface === 2 ? 16 : car.surface === 3 ? 32 : 0) | (car.thrustN > 0 ? BOOSTING : 0) | (car.fanOff ? FANS_OFF : 0) | (car.crash ? CRASH_FLAG : 0)
      | (Math.max(0, INP_KINDS.indexOf(inp() || '')) << INP_SHIFT)
      | ((car.neutral ? GEAR_N : Math.max(1, Math.min(14, car.gear | 0))) << GEAR_SHIFT);
    return out;
  }
  // ---- The lap clock for those watching us (Martin 11 Dec 2026: "when I am watching someone on a hot lap or watching a
  // replay of a record, show also that players lap timer and splits in some simple way"). Each start, split, finish and
  // cancel of a timed lap goes to the server as it happens, only while somebody watches us, and the server passes it on
  // to those watching (worker/index.js 'lt'), never to anyone else. Each says when it happened by the stamp our positions
  // carry (see addPose), so a watching page shows it as the car it draws crosses the line, not as the message arrives,
  // and what the lap clock read then. A spectator who comes mid-lap is told where the lap is (lapNow, on our count going up).
  // e: 's' a lap's start (g 1: a stage's), 'c' a split (i its number), 'f' a finish, 'x' a lap given up, 'n' the lap now;
  // ms the lap clock then, r the car's record there (the deltas the driver sees as BEST)
  let lapTold = null;            // the lap on now: { at: its start by our clock (ms), g, sp: its last split [i, ms, r] }
  const frameMs = () => { const ft = document.timeline?.currentTime; return Number.isFinite(ft) ? performance.timeOrigin + ft : Date.now(); };
  function lapTell(e, ms = 0, r = null, g = 0) {
    if (STEALTH) return;
    const now = frameMs();
    if (e === 's') lapTold = { at: now, g, sp: null, n: 0 };
    else if (!lapTold) return;
    const m = { t: 'lt', e, s: Math.round(now) % 60000, ms: Math.max(0, Math.round(ms)) };
    if (Number.isFinite(r) && r > 0) m.r = Math.round(r);
    if (e === 's' && g) m.g = 1;
    if (e === 'c') { m.i = lapTold.n++; lapTold.sp = [m.i, m.ms, m.r || 0]; }
    if (e === 'f' || e === 'x') lapTold = null;
    if (myWn > 0 && ws && ws.readyState === 1 && myId) send(m);
  }
  function lapNow() {
    if (!lapTold || STEALTH || !(ws && ws.readyState === 1 && myId)) return;
    const now = frameMs();
    send({ t: 'lt', e: 'n', s: Math.round(now) % 60000, ms: Math.round(now - lapTold.at), ...(lapTold.g ? { g: 1 } : {}), ...(lapTold.sp ? { sp: lapTold.sp } : {}) });
  }
  // (the moment another car's stamp s was, on the clock its positions are placed by: addPose)
  function stampT(o, s) {
    const now = performance.now() / 1000;
    if (!Number.isFinite(s) || o.base === undefined) return now;
    const raw = (((Date.now() - s) % 60000) + 60000) % 60000;
    const late = ((raw - o.base + 90000) % 60000) - 30000;
    return now - Math.max(0, Math.min(1500, late)) / 1000;
  }
  const num = (v) => (Number.isFinite(v) && v >= 0 && v < 3600000 ? v : null);
  function lapHeard(o, m) {
    const ms = num(m.ms);
    if (ms == null || !['s', 'c', 'f', 'x', 'n'].includes(m.e)) return;
    const t = stampT(o, m.s), r = num(m.r) || null;
    const q = (o.lapQ ||= []);
    if (m.e === 'n') {
      // (where the lap is: its last split shown if it was a moment ago)
      const sp = Array.isArray(m.sp) ? m.sp : null;
      q.push({ t, e: 'n', ms, g: m.g === 1 });
      if (sp && num(sp[1]) != null && sp[1] <= ms) q.push({ t: t - (ms - sp[1]) / 1000, e: 'c', ms: sp[1], r: num(sp[2]) || null, i: Number.isInteger(sp[0]) ? sp[0] : 0, late: true });
    } else q.push({ t, e: m.e, ms, r, i: Number.isInteger(m.i) ? m.i : 0, g: m.g === 1 });
    q.sort((a, b) => a.t - b.t);
    if (q.length > 12) q.splice(0, q.length - 12);
  }
  // A watched car's lap clock as its drawn car is now (spectate.js): { ms: the clock, run: still running, g: a stage,
  // sp: the last split or finish { ms, r, i, fin, x: given up, age: s since } }, or null
  function lapView(id) {
    const o = others.get(id);
    if (!o) return null;
    const T = performance.now() / 1000 - (bundled ? DELAY_BUNDLED : DELAY);
    const L = (o.lapL ||= { a: null, sp: null });
    const q = o.lapQ;
    while (q?.length && q[0].t <= T) {
      const v = q.shift();
      if (v.e === 's' || v.e === 'n') L.a = { t: v.t, ms: v.ms, run: true, g: v.g };
      else if (v.e === 'c') { if (L.a && !v.late) L.a = { ...L.a, t: v.t, ms: v.ms }; L.sp = { t: v.t, ms: v.ms, r: v.r, i: v.i }; }
      else if (v.e === 'f') { L.a = { t: v.t, ms: v.ms, run: false, g: L.a?.g }; L.sp = { t: v.t, ms: v.ms, r: v.r, fin: true }; }
      else if (v.e === 'x') { L.a = null; L.sp = { t: v.t, x: true }; }
    }
    const p = o.pose, hot = !!(p && (p[20] & HOT));
    // (no longer on a timed lap by its car's flag, and no word of it: given up some way that was not told)
    if (L.a?.run && !hot && o.live) { L.hotOff ||= T; if (T - L.hotOff > 1.5) { L.a = null; L.sp = null; } } else L.hotOff = 0;
    if (!L.a && !L.sp) return null;
    const a = L.a, sp = L.sp && { ...L.sp, age: T - L.sp.t };
    // (a finish stays a few seconds; a new lap started meanwhile runs under it)
    if (!a) return sp && sp.age < 3 ? { ms: null, run: false, sp } : null;
    if (!a.run && T - a.t > 6) { L.a = null; return null; }
    return { ms: a.run ? a.ms + Math.max(0, T - a.t) * 1000 : a.ms, run: a.run, g: !!a.g, sp };
  }
  function update(car, dt, active) {
    const now = performance.now() / 1000;
    // (a lap given up by no event its module told: told to those watching as it goes)
    if (lapTold && !hotlap()) lapTell('x');
    // send our position while anyone else is online
    sendTimer -= dt;
    shiftHold = car && car.shiftTimer > 0 ? 0.3 : shiftHold - dt;
    cutHold = car && car.revCut > 0 ? 0.15 : cutHold - dt;
    // (in a race also with nobody else online: the server follows each racer's lap from these, worker/follow.js)
    // (and on a lap: the server holds a record's drive against where it saw the car meanwhile, worker/livecheck.js)
    // (on the drag strip's line or a run there: sent alone online too, the server holds the run's figures against them)
    if (active && !STEALTH && (others.size || racing(myId) || hotlap() || dragging()) && sendTimer <= 0 && ws && ws.readyState === 1) {
      // (a spectator follows our car: full rate for them, wherever the others are)
      sendTimer = 1 / (nearest < CLOSE || racing(myId) || watchedNow() ? SEND_HZ : nearest < LONELY ? SEND_HZ_MID : SEND_HZ_FAR);
      const p = poseNow(car, sendPose, hotlap(), fresh(), outlap());
      const out = new Array(STAMP + 2);
      for (let k = 0; k < STAMP; k++) out[k] = Math.round(p[k] * POSE_SC[k]) / POSE_SC[k];
      // when this position was taken, by our own clock (ms within the minute; see addPose): the frame's own moment,
      // the one the physics step was worked out for, not now. Now is later in the frame by however long the work in
      // between took, 5 ms and more on a busy page (27 Nov 2026: read by the server's race check as the car speeding
      // up and slowing down, worker/follow.js evenStamps; and the others' screens placed the car by it too)
      const ft = document.timeline?.currentTime;
      out[STAMP] = Math.round(Number.isFinite(ft) ? performance.timeOrigin + ft : Date.now()) % 60000;
      // and how much of that the game has lost to frames over 50 ms, which move the car on by 50 ms only: for the
      // server's race check, which reads the car's speed by the stamps (29 Nov 2026, worker/follow.js lostOut). The
      // server keeps it to itself; the others get the position without it.
      out[STAMP + 1] = Math.round(lost()) % 60000;
      send({ t: 's', p: out });
    }
    // (on a lap with no connection, the server full or the line down for a moment: where the car is goes to the
    // server every 3 s by a request, as the lap's marks do)
    if (active && !STEALTH && ticket && hotlap() && !(ws && ws.readyState === 1 && myId)) {
      placeTimer -= dt;
      if (placeTimer <= 0) {
        placeTimer = 3;
        fetch(api('/api/mark'), { method: 'POST', keepalive: true, headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k: ticket, e: 'p', x: Math.round(car.x), z: Math.round(car.z) }) }).catch(() => {});
      }
    } else placeTimer = 0;
    const W = innerWidth, H = innerHeight;
    fxList.length = bodyList.length = 0;
    tagList.length = 0;
    const pulse = 0.7 + 0.3 * Math.sin(now * 4.5);
    const ghostMe = hotlap() || fresh() || ours.gated, me = active && car, racingMe = !!myId && racing(myId);
    const cam = camera.position, detail = low() ? DETAIL_LOW : DETAIL, farMax = Math.min(FAR, camera.far);
    foeId = foe ? foe() || '' : '';
    let near2 = Infinity, copied = false;
    const ds = dsBuf;
    const solo = !!replay?.rp.solo;
    for (const o of replay ? [...others.values(), replay, ...(replay2 ? [replay2] : [])] : others.values()) {
      o.pose = o.rp ? replayPose(o, dt) : sample(o, now);
      // (a drag race's replay: the two racers alone, nobody else drawn or heard meanwhile)
      if (solo && !o.rp) o.pose = null;
      // (the other driver in a drag race: where their own feed says the car is now, src/race/drag.js)
      if (o.pose && !o.rp && dragPose) dragPose(o.id, o.pose, o.spec);
      if (o.spec.thrusters && !o.rp) jets(o, now, dt);
      // (the car we spectate, gone quiet (another tab, lost signal): parked where it was last heard of, engine
      // off, so the camera is not left on an empty road; spectate.js moves on after a while)
      o.held = !o.pose && o.id === holdId && o.buf.length > 0;
      if (o.held) o.pose = parkedPose(o);
      if (o.pose && o.live) o.seen = now;                            // (its last news, not the coasting after it)
      const p = o.pose;
      const d = p ? Math.hypot(p[0] - cam.x, p[1] - cam.z, p[2] - cam.y) : Infinity;
      const dSeen = p ? asSeen(p[0], p[2] + 0.7, p[1], d) : d;      // (as near as the drone's long lens brings it: which form it is drawn in)
      // (on the drag strip, another pair's car while we stand on the line or have just left it: not drawn at all, nor
      // its smoke, src/race/drag.js faded 0; Martin 3 Dec 2026)
      const fd = p && faded && me ? faded(o.id) : null;
      // (one car copied a frame: when the first car of a kind is ready, everybody driving one is waiting for it)
      // (a replay's cars are built however far, on a phone too, beside the LEAN_KINDS: the replay waits for them, see
      // replayPose; a record's replay of a kind the phone held no place for stood LOADING for ever, Martin 19 Dec 2026)
      if (p && o.live && o.modelCar !== o.car && !copied && (!lean() || o.rp || o.id === foeId || (d < (wholeKinds()?.[1] ?? LEAN_NEAR) && kindOk(o.car))) && modelReady(o.car, true)) { showModel(o); copied = true; }
      if (p && car) near2 = Math.min(near2, (p[0] - car.x) ** 2 + (p[1] - car.z) ** 2);
      // (heard, and smoking, even while their car is still being built; past 400 m neither is heard or seen)
      // (a drag replay's two cars always: their sound is blended into the replay's, src/audio.js updateRemotes)
      if (p && fd !== 0 && (d < 400 || o.rp?.drag)) { const r = effects(o, p, Math.sin(p[3]), -Math.cos(p[3])); r.mix = !!o.rp?.drag; bodyList.push(r); if (o.live) fxList.push(r); }
      if (p && lean() && o.live && (racingMe ? racing(o.id) : d < LEAN_POOL)) kindCount.set(o.car, (kindCount.get(o.car) || 0) + 1);
      // (a phone: someone changed to a kind it does not build: the stand-in, not their old car)
      if (o.model && o.modelCar !== o.car && lean() && !kinds.has(o.car) && o.id !== foeId) unModel(o);
      const g = o.model?.group;
      if (!p) { if (g) setNear(o, false); showTag(o, false); continue; }
      if (fd === 0) {
        // (fades in from nothing when shown again; its see-through shaders made ready meanwhile, not in that frame)
        o.fa = 0;
        if (g) { setNear(o, false); if (o.model.warmed !== false && !fadeWarm.has(o.car)) warmFade(o); }
        showTag(o, false);
        continue;
      }
      const fx = Math.sin(p[3]), fz = -Math.cos(p[3]);
      // passing through each other and close: see-through, FADE_MIN on our spot, solid FADE_AHEAD ahead or behind or
      // FADE_SIDE to the side (k 1 and over: solid), the whole car and the stand-in alike
      let k = 1;
      if (me) {
        // (a bus is measured from its ends, as much of it as is longer than a car: from its middle it was solid until a car
        // behind it was 2 m from its back, 22 Dec 2026)
        const dx = p[0] - me.x, dz = p[1] - me.z, more = Math.max(0, o.halfLen - FADE_CAR);
        if (dx * dx + dz * dz < (FADE_AHEAD + more) ** 2 + (FADE_SIDE + more) ** 2 && (ghostMe || o.gated || (p[20] & THRU) || racing(o.id))) {
          const sy = Math.sin(me.yaw), cy = Math.cos(me.yaw);
          k = Math.max((Math.abs(dx * sy - dz * cy) - more * Math.abs(fx * sy - fz * cy)) / FADE_AHEAD, (Math.abs(dx * cy + dz * sy) - more * Math.abs(fx * cy + fz * sy)) / FADE_SIDE, 0);
        }
      }
      // (on the drag strip, the other pairs' cars in our lanes: see-through wherever they are, src/race/drag.js faded)
      if (fd != null && fd < k) k = fd;
      // whole car near, a block further out (a little either way before it changes: no flicker at the edge);
      // a block too while its car is not built (yet, or on a phone not at all: see LEAN_NEAR)
      const built = !!g && o.model.warmed !== false;
      // (a see-through stand-in turns into its whole car only once that car's see-through shaders are ready: never
      // solid in between)
      let whole = built;
      if (whole && !o.near && o.fa < 1 && fadeWarm.get(o.car) !== true) { if (!fadeWarm.has(o.car)) warmFade(o); whole = false; }
      if (whole && dSeen < detail * 1.15) ds.push(dSeen);
      // (Martin 2 Dec 2026: a drag replay's two cars turned into blocks on the long shots, the telephoto 380 m off: they
      // are the only cars drawn then, so they stay whole however far)
      const near = whole && (!!o.rp?.drag || o.id === foeId || dSeen < (o.near ? Math.min(detail * 1.15, wholeCut * 1.08) : Math.min(detail, wholeCut)));
      if (g) setNear(o, near);
      if (!near) {
        // see-through as its whole car would be (eased the same way; the stand-ins' shader is ready from the start)
        const a = k < 1 ? FADE_MIN + (1 - FADE_MIN) * k : 1, fa = o.fa ?? 1;
        o.fa = a >= 1 && fa > 0.995 ? 1 : fa + (a - fa) * Math.min(1, dt * 8);
        o.tagA = 1 - (1 - TAG_MIN) * (1 - o.fa) / (1 - FADE_MIN);
        if (d < farMax) {
          // its own shape and colour (STANDINS), else the general one scaled to its size
          const fk = far.of(o.car), fmesh = fk || far.mesh;
          fp.set(p[0] + fx * o.off, p[2], p[1] + fz * o.off);
          fq.setFromEuler(fe.set(p[4], -p[3], -p[5]));
          let paint;
          if (fk) { fs.set(1, 1, 1); paint = fk.userData.paint; } else {
            const sz = built ? o.model.size : null;
            paint = built ? o.paint : o.plain || (o.plain = new THREE.Color(o.colour));
            fs.set(sz?.width ?? o.halfWid * 2, sz?.height ?? 1.45, sz?.length ?? o.halfLen * 2);
          }
          fm.compose(fp, fq, fs);
          if (o.fa < 1) {
            // (into the see-through twin after the loop, the farthest first)
            const e = ghostPool[ghosts.length] || (ghostPool[ghosts.length] = { m: null, mx: new THREE.Matrix4(), paint: null, a: 1, d: 0 });
            e.m = fmesh.userData.ghost; e.mx.copy(fm); e.paint = paint; e.a = o.fa; e.d = d;
            ghosts.push(e);
          } else putFar(fmesh, fm, paint);
        }
      } else {
        // on a hotlap: the glow under their car and the tag over their name (on the way to Pirita-Kose's line: the glow)
        const hot = o.live && !!(p[20] & (HOT | OUTLAP));
        if (hot && !o.halo) {
          o.halo = haloMesh();
          o.halo.material = o.halo.material.clone();      // (its own, to fade with the car; same shader)
          const sz = o.model.size;
          o.halo.scale.set((sz?.width ?? o.halfWid * 2) + 1.5, 1, (sz?.length ?? o.halfLen * 2) + 1.7);
          o.halo.position.y = 0.06;
          g.add(o.halo);
        }
        if (o.halo) o.halo.visible = hot;
        // see-through when passing through each other and close (k, above)
        let a = 1;
        // (made ready ahead, while the car is still a little way off)
        if (me && d < FADE_EARLY && !fadeWarm.has(o.car) && (ghostMe || o.gated || (p[20] & THRU) || racing(o.id))) warmFade(o);
        if (k < 1) {
          const w = fadeWarm.get(o.car);
          if (w === true) a = FADE_MIN + (1 - FADE_MIN) * k;
          else if (!w) warmFade(o);
        }
        // (eased, so a lap starting or ending with a car beside us does not snap)
        // (a car just changed for one whose see-through shader is not ready: solid at once)
        const fa = fadeWarm.get(o.car) === true ? o.fa ?? 1 : 1;
        o.fa = a >= 1 && fa > 0.995 ? 1 : fa + (a - fa) * Math.min(1, dt * 8);
        if (o.fa !== 1 || o.model.fade) setFade(o, o.fa);
        o.tagA = 1 - (1 - TAG_MIN) * (1 - o.fa) / (1 - FADE_MIN);
        if (o.halo && hot) o.halo.material.opacity = pulse * o.tagA;
        g.visible = true;
        g.position.set(p[0] + fx * o.off, p[2], p[1] + fz * o.off);
        const w = o.model.wheels;
        const speed = p[6] * fx + p[7] * fz;
        // (the wheels stay on the ground while the body leans over them, src/cars/suspension.js: their browser does
        // not send the lean, so it is read off the car's own going as their physics makes it, the pull in a bend
        // and the squat and dive; drawing only. A car whose body is drawn leaning less, spec.bodyLean, has the rest
        // taken off the pose they sent.)
        const sw = suspSway(o, p, speed, now, dt), bl = o.spec.bodyLean ?? 1;
        g.rotation.set(p[4] + (1 - bl) * sw[0], -p[3], -(p[5] - (1 - bl) * sw[1]));
        if (!o.rp?.hold) o.wheel = (o.wheel + (speed / (o.spec.wheelRadius || 0.32)) * dt) % (Math.PI * 2);   // (a replay's still frame: the wheels stand)
        if (w) {
          w.fl.spin.rotation.x = w.fr.spin.rotation.x = w.rl.spin.rotation.x = w.rr.spin.rotation.x = -o.wheel;
          settleWheels(w, bl * sw[0], bl * sw[1], p[8]);
        }
        const brake = !!p[9], rev = !!p[10];
        if (brake !== o.brake || rev !== o.rev) { o.brake = brake; o.rev = rev; o.model.setLights?.({ brake, reverse: rev, headlights: true }); }
        if (o.model.setSoot && p[11] !== undefined && p[11] !== o.sootK) { o.sootK = p[11]; o.model.setSoot(p[11]); }
        nearForm(o, g, d);
        // (its lighter form past LOD_D: src/cars/models/index.js carLod; tried again now and then while far, as the
        // kind's lighter pieces come from the car worker some seconds after its first car)
        const lo = dSeen > (o.lod ? LOD_D * 0.9 : LOD_D);
        if (lo !== o.lod || (lo && now - o.lodAt > 2)) { o.lod = lo; o.lodAt = now; lodSwap(g, lo); }
      }
      if (d > TAG_DIST) { showTag(o, false); continue; }
      tagList.push(o);
      o.d = d;
    }
    nearest = Math.sqrt(near2);
    if (lean()) { pickKinds(now); kindCount.clear(); }
    // the nearest WHOLE cars only, by last frame's distances (see WHOLE)
    ds.sort((a, b) => a - b);
    const wholeMax = low() || fewerWhole ? WHOLE_LOW : WHOLE;
    wholeCut = ds.length > wholeMax ? ds[wholeMax - 1] + 0.01 : Infinity;
    ds.length = 0;
    // the see-through stand-ins, the farthest first (where they are blended, one drawn over the picture first would
    // hide those behind it)
    if (ghosts.length > 1) ghosts.sort((x, y) => y.d - x.d);
    for (const e of ghosts) e.m.userData.alpha.setX(putFar(e.m, e.mx, e.paint), e.a);
    ghosts.length = 0;
    for (const m of far.all) {
      const u = m.userData;
      if (m.count !== u.n) { m.count = u.n; m.visible = u.n > 0; }
      if (u.n) { m.instanceMatrix.needsUpdate = true; if (u.alpha) u.alpha.needsUpdate = true; }
      if (u.rc) { m.instanceColor.needsUpdate = true; u.rc = false; }
      u.n = 0;
    }
    for (const m of far.nears) {
      const u = m.userData;
      u.shade = u.n;
      m.visible = u.n > 0 || !u.drawn || m === far.nears[0];      // (the first always: the kind's program for when shadows come on later)
      if (u.n) m.instanceMatrix.needsUpdate = true;
      if (u.rc) { m.instanceColor.needsUpdate = true; u.rc = false; }
      u.n = 0;
    }
    // floating names over the nearest few only: held well above the roof (and lifted a little more on screen,
    // past the record line that hangs under it), so a player ahead does not hide the racing line (Martin 2026-11-23)
    const most = low() ? TAGS_LOW : TAGS;
    tagTick++;
    tagList.sort((a, b) => a.d - b.d);
    let shown = 0;
    // the HUD's own corners (online list, minimap, buttons, lap clock, race list) are kept free of names: on a
    // phone a near car's name and HOTLAP badge covered the online list (Martin 2026-11-24). Measured once a second.
    if (tagList.length && now - hudAt > 1) {
      hudAt = now;
      hudBoxes.length = 0;
      for (const el of document.querySelectorAll(HUD_KEEP)) {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.height > 0) hudBoxes.push({ x: (r.left + r.right) / 2, y: (r.top + r.bottom) / 2, hw: r.width / 2, hh: r.height / 2 });
      }
    }
    for (const o of tagList) {
      if (shown >= most) { showTag(o, false); continue; }
      const p = o.pose;
      const hot = o.live && !!(p[20] & HOT);
      if (hot !== !!o.hot) { o.hot = hot; o.el.classList.toggle('hot', hot); }
      // racing: their place instead of HOTLAP (Martin 2026-11-24), seen by everyone, in the race or not (26 Nov);
      // written only when it changes
      const pl = place(o.id);
      if (pl !== (o.pl || 0)) { o.pl = pl; if (pl) o.el.dataset.pos = `P${pl}`; else delete o.el.dataset.pos; }
      // won the last race (or is first over the line in this one): WINNER over their name instead of HOTLAP
      const won = !pl && winner(o.id);
      if (won !== !!o.won) { o.won = won; o.el.classList.toggle('won', won); }
      const ta = Math.round((o.tagA ?? 1) * 50) / 50;
      if (ta !== (o.ta ?? 1)) { o.ta = ta; o.el.style.opacity = ta === 1 ? '' : ta; }
      // (not while we race: a racer close ahead had the record line under its place across a phone's screen, 3 Dec 2026)
      const rec = o.rp ? o.rp.tag : recs.size && !racing() ? recordOf(o.name) : '';
      if (rec !== (o.rec || '')) { o.rec = rec; if (rec) o.el.dataset.rec = rec; else delete o.el.dataset.rec; }
      v3.set(p[0], p[2] + 3.0, p[1]);
      v3.project(camera);
      if (v3.z > 1 || Math.abs(v3.x) > 1.1 || Math.abs(v3.y) > 1.1) { showTag(o, false); continue; }
      const sc = Math.max(0.55, Math.min(1.2, 28 / o.d));
      // its box on screen (from the name's length: measuring the page each frame would cost more than it saves)
      // (a badge over the name, HOTLAP or WINNER or P3 or a record line, makes it about twice as tall)
      const tall = hot || pl || won || rec ? 13 * sc : 0;
      const x = ((v3.x + 1) / 2) * W, y = ((1 - v3.y) / 2) * H - 34 * sc - tall, hw = (o.name.length * 5.5 + 12) * sc, hh = 11 * sc + tall;
      let covered = false;
      for (const q of hudBoxes) if (Math.abs(q.x - x) < q.hw + hw && Math.abs(q.y - y) < q.hh + hh) { covered = true; break; }
      for (let i = 0; i < shown; i++) { const q = boxes[i]; if (Math.abs(q.x - x) < q.hw + hw && Math.abs(q.y - y) < q.hh + hh) { covered = true; break; } }
      if (covered) { showTag(o, false); continue; }
      const q = boxes[shown] || (boxes[shown] = {});
      q.x = x; q.y = y; q.hw = hw; q.hh = hh;
      shown++;
      // written only when it moved a whole pixel or its size a step, and in a crowd (Martin, 17 Dec 2026: 20 to 30 cars)
      // the farther names every other frame: a name's style written is the browser's work in that frame
      const tx = Math.round(x), ty = Math.round(((1 - v3.y) / 2) * H), ts = Math.round(sc * 50);
      if (shown > 3 && tagList.length > 10 && (tagTick & 1) && o.tagOn) continue;
      if (o.tagOn && tx === o.tx && ty === o.ty && ts === o.ts) continue;
      o.tx = tx; o.ty = ty; o.ts = ts;
      showTag(o, true, `translate(${tx}px, ${ty}px) translate(-50%, calc(-100% - ${(0.48 * ts).toFixed(1)}px)) scale(${ts / 50})`);
    }
  }

  connect();

  // fn() with only these cars of the others drawn (the drag strip's photo finish: the two racers, not the other pairs
  // crossing the line beside them), all as they were after
  // (put: Map of id to { x, z, yaw }, a car's own place as its pose has it, or null: that car drawn there for fn, or
  // not at all; the photo finish puts the other racer where the race's figures say, 2 Dec)
  function only(ids, fn, put = null) {
    const hid = [], moved = [];
    for (const o of others.values()) {
      const g = o.model?.group;
      if (put?.has(o.id) && g) {
        const q = put.get(o.id);
        moved.push([g, g.position.clone(), g.rotation.clone(), g.visible]);
        if (!q) { g.visible = false; continue; }
        const fx = Math.sin(q.yaw), fz = -Math.cos(q.yaw);
        g.position.set(q.x + fx * o.off, q.y ?? g.position.y, q.z + fz * o.off); g.rotation.set(0, -q.yaw, 0); g.visible = true;
        continue;
      }
      if (g?.visible && o.near && !ids.has(o.id)) { g.visible = false; hid.push(g); }
    }
    for (const m of far.all) if (m.visible) { m.visible = false; hid.push(m); }
    for (const m of far.nears) if (m.visible) { m.visible = false; hid.push(m); }
    try { return fn(); } finally {
      for (const g of hid) g.visible = true;
      for (const [g, p, r, v] of moved) { g.position.copy(p); g.rotation.copy(r); g.visible = v; }
    }
  }
  return {
    update,
    only,
    simple,
    fewer(on) { fewerWhole = on; },
    get crowd() { return others.size > WHOLE_LOW; },
    collide,
    get tops() { return tops; },
    carsNear,
    // (the name we drive under: the one the server gave while somebody else online has ours, see 'welcome')
    get name() { return myName(); },
    // (told when a name typed is one somebody else online drives under: the box goes back, src/race/board.js)
    set onNameTaken(f) { onNameTaken = f; },
    get online() { return online; },
    // the others listed as online: online, or the connection lost a moment ago and being taken up again (LOST_MS)
    get shown() { return online || !!lostAt; },
    // lost a moment ago and not back yet: since when, ms (0: not so)
    get lostFor() { return !online && lostAt ? performance.now() - lostAt : 0; },
    // the server was full: driving offline until a place frees (see schedule)
    get full() { return full; },
    // the server is over 90 % full: a car left standing is sent to the garage (src/idlepark.js)
    get tight() { return tight; },
    // nobody there for a long while: offline until wake() (see resting)
    rest() {
      if (resting) return;
      resting = true;
      clearTimeout(wsRetry); wsRetry = 0;
      if (ws) try { ws.close(1000, 'rest'); } catch { /* closed */ }
    },
    wake() {
      if (!resting) return;
      resting = false; retry = 1; full = false; released = false;
      connect();
    },
    get resting() { return resting; },
    // our place in the queue while full (0: not known)
    get queuePos() { return qPos; },
    stealth: STEALTH,
    get count() { return others.size; }, get kinds() { return kinds.size; },
    nameReady,
    // everyone else online, including those who have not sent a position yet
    roster() { return [...others.entries()].map(([id, o]) => ({ id, w: o.w, wn: o.wn, name: o.name, colour: o.colour, car: o.car, dg: o.dg, x: o.pose?.[0], z: o.pose?.[1] })); },
    // those counted as online (Martin 29 Nov): everyone connected, in the garage or watching too, but not one with the
    // game in a background tab or a minimised window ('away') once AWAY_S has passed (a quick switch away keeps them)
    present() { const now = performance.now() / 1000; return this.roster().filter((p) => { if (p.w !== 'away') return true; const o = others.get(p.id); return !!(o?.pose || (o?.seen && now - o.seen < AWAY_S - 1)); }); },
    // other players' cars that are sending right now, for sound, smoke and tyre marks (see effects())
    remotes() { return fxList; },
    // and every other car that stands on the map now, a replay's (paused too) with them: for its shade on the road and for the
    // picture built up over several frames, which has to know what moves by itself (main.js moversPut)
    bodies() { return bodyList; },
    // everyone counted as online, as the server counts them for a race vote: on the map, or off it
    // (garage, menu, another tab) for less than AWAY_S
    drivers() { return [...others.entries()].filter(([, o]) => o.pose || (o.seen && performance.now() / 1000 - o.seen < AWAY_S - 1)).map(([id, o]) => ({ id, w: o.w, wn: o.wn, name: o.name, colour: o.colour, car: o.car, dg: o.dg })); },
    // on a timed lap now (their car says so, flag 8), and where: hotTrack(x, z) names it ('PIRITA', 'VELODROME',
    // 'TOOMEMÄGI'; '' where the list shows it otherwise, the Majoraadi stage's runs); not in an online race (their place
    // shows there). For the online list's hotlap tag (Martin 1 Dec 2026)
    hotOf(id) {
      const o = others.get(id), p = o?.pose;
      if (!p || !(p[20] & HOT) || racing(id) || !hotTrack) return '';    // (not o.live: a 0.6 s gap would blink it)
      return hotTrack(p[0], p[1], p[3]) || '';
    },
    players() { return [...others.values()].filter((o) => o.pose).map((o) => ({ id: o.id, name: o.name, colour: o.colour, x: o.pose[0], z: o.pose[1], yaw: o.pose[3], hot: !!o.hot })); },
    // how many other cars are on a timed run within r of (x, z) now: their lap timer running (flag 8) in their
    // newest position, heard within HEARD_S (the Majoraadi pill's count, main.js trackPills); `ids`, a Set, is
    // filled with who they are. (Not `live`, which goes off 0.6 s after a position: a car far from ours comes once
    // a second (the server's POSE_VFAR_MS), and the list under the pill blinked with it, Martin 26 Nov.)
    hotNear(x, z, r, ids = null) {
      const now = performance.now() / 1000;
      let n = 0;
      ids?.clear();
      for (const o of others.values()) {
        const L = o.buf[o.buf.length - 1], p = L?.p;
        if (p && now - L.t < HEARD_S && (p[20] & HOT) && (p[0] - x) ** 2 + (p[1] - z) ** 2 < r * r) { n++; ids?.add(o.id); }
      }
      return n;
    },
    setName(n) {
      n = cleanName(n);
      if (badName(n)) return null;           // a racist slur: not taken, the box flashes (race/board.js)
      if (!n || n === myName()) return myName();
      if (n === name && asName) return myName();     // (ours, still taken by the other one: asked for again on the next connection)
      namePrev = name; name = n; asName = ''; lsSet(NAME_KEY, n);
      send({ t: 'name', name: n });
      return name;
    },
    // our own number plate ('' for each car's own): a bad one is not taken, and the box flashes (race/board.js)
    get plate() { return plate; },
    setPlate(p) {
      p = cleanPlate(p, PLATE_HERE);
      if (p && (badName(p) || badName(plateLetters(p)))) return null;
      if (p === plate) return plate;
      plate = p; lsSet(PLATE_KEY[PLATE_HERE], p);
      send({ t: 'plate', pl: p });
      onPlate?.(p);
      return plate;
    },
    get car() { return carId; },
    // where we are (map, garage, away), told to the others when it changes
    // (watch: following another player's car as a spectator, on: their id)
    setWhere(w, on = '') {
      if (w !== 'watch') on = '';
      if (w === where && on === whereOn) return;
      where = w; whereOn = on;
      if (released && (w === 'map' || w === 'watch')) { released = false; retry = 1; connect(); return; }
      if (!STEALTH) send({ t: 'at', w, ...(on ? { on } : {}) });
    },
    // another player as this page holds them (pose, car, colour, name tag), for the spectator camera
    remote(id) { return id === REPLAY_ID ? replay : id === REPLAY2_ID ? replay2 : others.get(id) || null; },
    // the car we spectate (null: none): kept drawn, parked, while it is quiet
    hold(id) { holdId = id || null; },
    // somebody is watching our car as a spectator
    get watched() { return watchedNow(); },
    watchers() { return myWn; },
    lapTell, lapView,
    // a record replay's split times (the car's fastest lap with split times on the board is the record's own when its time is
    // the replay's): ms each, or null
    replaySplits(rp) {
      if (rp?.splits) return rp.splits;             // (another of the three best: they came with it, loadReplay)
      const part = !rp?.track ? null : rp.track === 'toomemagi' || rp.track === board?.track ? board : board?.[rp.track];
      const r = part?.refs?.find((x) => x.car === rp.car && x.ms === rp.lapMs && Array.isArray(x.splits));
      return r ? r.splits : null;
    },
    lastLap(n) { const l = lastLaps.get(n); return l && Date.now() - l.t < 10 * 60000 ? l : null; },
    setCar(id) { if (id === carId) return; carId = id; send({ t: 'car', car: id }); },
    // the online race
    get id() { return myId; },
    serverNow: () => Date.now() + clockOff,
    // the frame's own moment, the one the cars in it stand at: by this page's clock (ms, performance.now()'s) and by the server's
    frameMs: () => { const ft = document.timeline?.currentTime; return Number.isFinite(ft) ? ft : performance.now(); },
    frameNow: () => { const ft = document.timeline?.currentTime; return Date.now() + clockOff - (Number.isFinite(ft) ? Math.max(0, Math.min(200, performance.now() - ft)) : 0); },
    raceSend(m) { if (!STEALTH) send(m); },
    // the drag strip (src/race/drag.js, worker/drag.js): its messages, and our place to the other driver
    dragSend(m) { if (!STEALTH) send(m); },
    dragFeed(a) { if (!STEALTH && ws && ws.readyState === 1) ws.send(`{"t":"dp","a":${JSON.stringify(a)}}`); },
    // our horn, for whoever is near (how often: src/net/hornrules.js, asked before this)
    horn() { if (!STEALTH && online && others.size) send({ t: 'hn' }); },
    hornEnd() { if (!STEALTH && online && others.size) send({ t: 'hx' }); },
    // our Rocket has left the ground on a kickflip: the plan of the whole flight, for the others to fly it by
    sendFlip(plan) {
      if (STEALTH || !others.size) return;
      if (!plan) { send({ t: 'jmp', x: 1 }); return; }
      send({ t: 'jmp', p: packPlan(plan), c: (((Date.now() - Math.round(plan.t * 1000)) % 60000) + 60000) % 60000 });
    },
    // driving on the map (counts for the race votes), or in the garage / another tab
    // (leaving the map is told only after AWAY_S: a quick car change in the garage keeps your vote and place)
    // (now: told at once, as on a Raadi stage run, where a player is not counted for the race votes)
    setDriving(on, now = false) {
      if (on) { clearTimeout(drvOff); drvOff = 0; if (!driving) { driving = true; if (!STEALTH) send({ t: 'drv', on: 1 }); } return; }
      if (!driving) return;
      if (now) { clearTimeout(drvOff); drvOff = 0; driving = false; if (!STEALTH) send({ t: 'drv', on: 0 }); return; }
      if (drvOff) return;
      drvOff = setTimeout(() => { drvOff = 0; driving = false; if (!STEALTH) send({ t: 'drv', on: 0 }); }, AWAY_S * 1000);
    },
    // counted for the race votes now (on the map, or away for less than AWAY_S)
    get counted() { return driving && !STEALTH; },
    poseOf(id) { const o = others.get(id); return o?.pose || null; },
    nameOf(id) { return others.get(id)?.name; },
    // the kind of car another player drives (its id in src/cars/specs.js), '' when not heard
    carIdOf(id) { return others.get(id)?.car || ''; },
    colourOf(id) { return others.get(id)?.colour; },
    // another player's car as drawn now (null when far: then nobody sees a sign on it), and its kind
    carOf(id) { const o = others.get(id); return o?.model && o.near ? { group: o.model.group, car: o.modelCar } : null; },
    // a thumbs up for another player (src/kudos.js): false while the last one to them is under KUDOS_GAP_S old,
    // once we gave them KUDOS_PAIR today (src/net/kudosrules.js; the server holds to the same), or in stealth
    kudos(id) {
      if (STEALTH || !online || !others.has(id)) return false;
      const t = performance.now() / 1000;
      if (t - (kudosAt.get(id) ?? -1e9) < KUDOS_GAP_S || kudosFrom(others.get(id).kf, myId, myName()) >= KUDOS_PAIR) return false;
      kudosAt.set(id, t);
      send({ t: 'ku', to: id });
      const nm = others.get(id).name;
      if (nm && !likedNames.has(nm)) { likedNames.add(nm); saveLiked(); }
      return true;
    },
    // a thumbs up of ours taken back (Martin 2026-11-29, src/carlike.js: a second tap on the car): only one we
    // gave this session under KUDOS_UNDO_S ago (the server holds to the same, and tells everyone). After it the
    // next one may go at once.
    canUndo(id) { return !STEALTH && online && others.has(id) && performance.now() / 1000 - (kudosAt.get(id) ?? -1e9) < KUDOS_UNDO_S; },
    unkudos(id) {
      if (!this.canUndo(id)) return false;
      kudosAt.delete(id);
      send({ t: 'kx', to: id });
      return true;
    },
    // the other cars near enough to point at (src/carlike.js): where each stands and its size, into `out`
    // ({ id, x, y, z, yaw, hl, hw, h }); those with a place now (drawn whole or as the stand-in), within `range` m
    // of the camera. Read from what this frame worked out: nothing is built or searched.
    pointCars(out, range = 150) {
      out.length = 0;
      const c = camera.position, r2 = range * range;
      for (const o of others.values()) {
        const p = o.pose;
        if (!p) continue;                                        // (gone quiet: not drawn)
        const fx = Math.sin(p[3]), fz = -Math.cos(p[3]), x = p[0] + fx * (o.off || 0), z = p[1] + fz * (o.off || 0);
        if ((x - c.x) ** 2 + (z - c.z) ** 2 + (p[2] - c.y) ** 2 > r2) continue;
        const sz = o.near ? o.model?.size : null;
        const e = pointPool[out.length] || (pointPool[out.length] = {});
        e.id = o.id; e.x = x; e.y = p[2]; e.z = z; e.yaw = p[3];
        e.hl = sz?.length ? sz.length / 2 : o.halfLen; e.hw = sz?.width ? sz.width / 2 : o.halfWid; e.h = sz?.height || 1.45;
        out.push(e);
      }
      return out;
    },
    // did we give this player a thumbs up today (this session, by their name in this browser, or in their collection)
    liked(id) {
      const o = others.get(id);
      return !!o && (kudosAt.has(id) || (!!o.name && likedNames.has(o.name)) || kudosFrom(o.kf, myId, name) > 0);
    },
    // thumbs up received this session: ours, and those of each other car drawn whole now
    get myKudos() { return myKudos; },
    kudosCars(out) {
      for (const o of others.values()) if (o.kn && o.model && o.near) out.push({ group: o.model.group, car: o.modelCar, n: o.kn, from: o.kf });
      return out;
    },
    // seconds until another thumbs up may go to this player (0: now; Infinity: we gave them KUDOS_PAIR today,
    // their collection's share for one player)
    kudosWait(id) { return kudosFrom(others.get(id)?.kf, myId, myName()) >= KUDOS_PAIR ? Infinity : Math.max(0, KUDOS_GAP_S - (performance.now() / 1000 - (kudosAt.get(id) ?? -1e9))); },
    // "M3 LAP RECORD 1:23.45" for a driver who set a record lately (and still holds it), else ''
    recordOf,
    recordTime,
    lapMark,
    sendPart, sendDragLine, sendVeloLine, sendRxLine,
    // trace: the lap's samples (src/race/replay.js), sent on if the lap is the car's record
    submitLap(lap, trace) {
      // kept in this browser only (race.js); in Pärnu and Rapla its drive still goes to the lines, nameless (STEALTH_LINES)
      if (STEALTH) { if (STEALTH_LINES && lineOn && lineAll(CITY) && !lap.track && trace && ticket) pack(trace, jobs).then((z) => sendLine({ k: ticket, car: lap.car, ms: lap.ms, pen: lap.pen }, z)).catch(() => {}); return; }
      if (LAPS_STAY) return;                       // (a page whose address changes the car or the walls: driftboards.js)
      const l = { name: myName(), car: lap.car, ms: lap.ms, at: lap.at, splits: lap.splits, cp: lap.cp, k: ticket || undefined, inp: lap.inp, ty: lap.ty, track: lap.track, pen: lap.pen };
      if (trace && l.k) {
        traces.push({ lap: l, trace, drift: lap.drift, dty: lap.dty });
        // (at most 3 kept: the oldest goes, one the server holds for its drive last; a velodrome's flying laps come every 12 s)
        if (traces.length > 3) { const i = traces.findIndex((t) => !held.has(lapKey(t.lap))); traces.splice(i >= 0 ? i : 0, 1); }
      }
      enqueue(l);
      saveQueue();
      flushLaps();
    },
    refreshBoard,
    // our car's position values now (a lap's replay is made of these: src/race/replay.js)
    pose: (car, out) => poseNow(car, out),
    loadReplay,
    loadJumps,
    sendJump,
    keepJump,
    sendKeptJump,
    loadJumpReplay,
    get jumps() { return jumps; },
    loadDrifts,
    loadDriftReplay,
    get drifts() { return drifts; },
    loadTowerLaps,
    runMark,
    sendRun,
    sendTowerLap,
    loadTowerReplay,
    get towerLaps() { return towerLaps; },
    playReplay,
    playPair,
    stopReplay,
    get replay() { return replay; },
    get linesSent() { return linesSent; },
    get board() { return board; },
    // the record in this car: of Toomemägi's lap, or of a stage (track 'raadi')
    bestFor(id, track) {
      const b = (track ? board?.[track] : board)?.allTime?.find((r) => r.car === id);
      return b ? { ms: b.ms, name: b.name } : null;
    },
    // the fastest lap anyone drove in this car with split times for these checkpoints (track: a stage's, 'raadi')
    refFor(id, cp, track) {
      const r = (track ? board?.[track] : board)?.refs?.find((x) => x.car === id && x.cp === cp && Array.isArray(x.splits));
      return r ? { ms: r.ms, name: r.name, splits: r.splits } : null;
    },
    labelHtml: escapeHtml,
  };
}
