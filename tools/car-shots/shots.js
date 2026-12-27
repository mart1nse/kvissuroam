// The garage picker's car pictures (public/cars/<id>.webp, s/<id>.webp), rendered from the game's own car models.
// Martin, 17 Dec 2026: "the garage pics of cars. coudl they also get the beuatiful glossy mirror look?" The cars mirror
// a place as in the game: the game's evening sky, a ragged line of woods over the horizon, lit ground under it, and
// two soft studio panels for long highlights. Then (he, an hour on: "more dramatic and severe like in the game with full
// graphics"): a sharp, unblurred environment, tall woods the bonnet and roof show, a full clear coat given ten times its
// mirror and the paint's own blurred one less, and less direct light. Every figure has a name in the address to try.
// `?env=room` the old studio.
// Run: tools/car-shots/run.cjs (dev server), then tools/car-shots/make.py. Nothing of this ships with the game.
// THE PICTURES IN THE GAME since 17 Dec 2026 (he: "Actually prefer grey studio"): --q='env=white&lit=0.5&sat=1&coat=3&base=0.7'
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { buildCarModel } from '../../src/cars/models/index.js';
import { createSky } from '../../src/world/sky.js';

const q = new URLSearchParams(location.search);
const canvas = document.getElementById('c');
const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
r.setClearColor(0x000000, 0);
r.outputColorSpace = THREE.SRGBColorSpace;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(r);
const ROOM = q.get('env') === 'room';
const GAIN = +(q.get('gain') || 1.6), AMBER = +(q.get('amber') || 1), GROUND = +(q.get('ground') || 0x202020);

function place() {
  const s = new THREE.Scene();
  const sky = createSky({ clouds: true, cloud: 1.2, amber: AMBER });
  sky.material.uniforms.uEnv.value = 1;
  sky.scale.setScalar(50);
  sky.material.vertexShader = sky.material.vertexShader.replace('gl_Position.z = gl_Position.w;', '');
  s.add(sky);
  // a ragged line of woods round the horizon (as offGloss in src/reflect.js draws it for the game's low rungs)
  const N = 256, pos = [], idx = [], WH = +(q.get('wh') || 26);   // (the woods' height: high enough that the bonnet and roof show their line)
  for (let i = 0; i <= N; i++) {
    const a = (i / N) * Math.PI * 2;
    const h = 0.105 + 0.045 * Math.sin(3 * a + 1.3) + 0.03 * Math.sin(7 * a + 0.4) + 0.018 * Math.sin(17 * a + 2.1) + 0.01 * Math.sin(41 * a + 0.7) + 0.012 * Math.sin(93 * a);
    const x = Math.cos(a) * 40, z = Math.sin(a) * 40;
    pos.push(x, -1.5, z, x, -1.5 + WH * (4 + h * 60) / 10, z);
    if (i < N) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const wg = new THREE.BufferGeometry();
  wg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); wg.setIndex(idx);
  s.add(new THREE.Mesh(wg, new THREE.MeshBasicMaterial({ color: +(q.get('woods') || 0x080808), side: THREE.DoubleSide })));
  // lit ground: lilac grey near, darker under the car
  // the ground darker near the car, lit far off, so a flank shows a bright far field under the woods' dark line
  const ring = new THREE.RingGeometry(6, 45, 48, 8), FAR = new THREE.Color(+(q.get('far') || 0xd8d8d8)), NEAR = new THREE.Color(GROUND), rc = [];
  for (let i = 0, P = ring.attributes.position; i < P.count; i++) { const t = (Math.hypot(P.getX(i), P.getY(i)) - 6) / 39; const c = NEAR.clone().lerp(FAR, t * t); rc.push(c.r, c.g, c.b); }
  ring.setAttribute('color', new THREE.Float32BufferAttribute(rc, 3));
  const floor = new THREE.Mesh(ring, new THREE.MeshBasicMaterial({ vertexColors: true }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.5; s.add(floor);
  const under = new THREE.Mesh(new THREE.CircleGeometry(6, 32), new THREE.MeshBasicMaterial({ color: 0x1a1024 }));
  under.rotation.x = -Math.PI / 2; under.position.y = -1.49; s.add(under);
  // two soft studio panels: long highlights along the roof and the flanks
  const panel = (w, h, col, x, y, z) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  };
  const P = +(q.get('panel') || 2);
  panel(14, 2.2, new THREE.Color(3, 2.9, 3.1).multiplyScalar(P), -6, 14, 6);
  panel(10, 1.6, new THREE.Color(2.2, 1.6, 2.4).multiplyScalar(P), 16, 5, -4);
  return s;
}
// Other places to mirror (he, 17 Dec 2026, after the contrast: "try to take the pics from scratch with some different
// settings? nice glossy mirrory look and then lets decide"): `?env=studio` a dark showroom with a big softbox overhead and
// tall strip lights each side (the long white lines of a car photographer's studio), `?env=white` a pale studio dome
// with dark flags each side, `?env=neon` that studio with pink and cyan strips, `?env=dusk` the game's sky with low woods and a bright low sun glow.
const dome = (s, top, hor, bot) => {
  const g = new THREE.SphereGeometry(60, 64, 32), P = g.attributes.position, cs = [], T = new THREE.Color(top), H = new THREE.Color(hor), B = new THREE.Color(bot);
  for (let i = 0; i < P.count; i++) { const y = P.getY(i) / 60; const c = y > 0 ? H.clone().lerp(T, Math.pow(y, 0.6)) : H.clone().lerp(B, Math.min(1, -y * 6)); cs.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(cs, 3));
  s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
};
const lightPanel = (s, w, h, col, x, y, z, look = [0, 0, 0]) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }));
  m.position.set(x, y, z); m.lookAt(...look); s.add(m); return m;
};
function studio(neon = false) {
  const s = new THREE.Scene(); dome(s, 0x0a0a0c, neon ? 0x1a1024 : 0x16161a, 0x050505);
  const S = +(q.get('panel') || 2) * 2.5, W = new THREE.Color(1, 1, 1), PK = new THREE.Color(1, 0.45, 0.85), CY = new THREE.Color(0.45, 0.95, 1);
  lightPanel(s, 16, 6, W.clone().multiplyScalar(S), 0, 12, 0).rotation.set(Math.PI / 2, 0, 0);
  for (const sx of [-1, 1]) for (const z of [-5, 5]) lightPanel(s, 1.2, 10, (neon ? (sx < 0 ? PK : CY) : W).clone().multiplyScalar(S * 0.8), sx * 11, 3, z);
  lightPanel(s, 20, 1.2, (neon ? PK : W).clone().multiplyScalar(S * 0.6), 0, 2.5, -16);
  if (neon) lightPanel(s, 20, 1.2, CY.clone().multiplyScalar(S * 0.6), 0, 2.5, 16);
  return s;
}
function white() {
  const s = new THREE.Scene(); dome(s, 0xe8e8ec, 0x9a9aa0, 0x404046);
  for (const sx of [-1, 1]) lightPanel(s, 10, 6, 0x101012, sx * 12, 2, 4);
  lightPanel(s, 14, 3, 0x0c0c0e, 0, 1, 14);
  return s;
}
function dusk() {
  const s = place();
  // (low behind the car from the camera's side, where the bonnet and roof mirror it)
  lightPanel(s, 9, 3.5, new THREE.Color(7, 4.2, 2.4), 26, 3, 24);
  lightPanel(s, 40, 5, new THREE.Color(2.4, 1.6, 1.2), 22, 1.5, 30);
  return s;
}
const ENV = q.get('env') || '';
const PLACE = { studio, neon: () => studio(true), white, dusk }[ENV] || place;
scene.environment = pm.fromScene(ROOM ? new RoomEnvironment() : PLACE(), +(q.get('sigma') || 0), 0.1, 100, { size: 1024 }).texture;
scene.environmentIntensity = ROOM ? 0.9 : GAIN;
const LIT = +(q.get('lit') || 0.6);   // the direct light's share: less of it lets the mirror lead
scene.add(new THREE.HemisphereLight(ROOM ? 0xd9c8ff : +(q.get('hemi') || 0xffffff), 0x3a1460, ROOM ? 1.6 : 1.0 * LIT));
const key = new THREE.DirectionalLight(0xffffff, ROOM ? 2.6 : 1.8 * LIT); key.position.set(-6, 9, 7); scene.add(key);
const rim = new THREE.DirectionalLight(0xff7ad9, 1.4); rim.position.set(7, 4, -6); scene.add(rim);
const fill = new THREE.DirectionalLight(0x7af6ff, ROOM ? 1.0 : 0.6 * LIT); fill.position.set(6, 2, 8); scene.add(fill);
const SHOT_BOX = { value: new THREE.Vector2(0, 1) };
const cam = new THREE.PerspectiveCamera(24, 1200 / 640, 0.1, 200);
// the bus in each city's livery (Tartu's is `bus`): the ids of the garage's pictures, src/garage.js
const BUS = { 'bus-tln': 'tallinn', 'bus-prn': 'parnu', 'bus-rpl': 'rapla', 'bus-hml': 'hameenlinna', 'bus-hel': 'helsinki', 'bus-rig': 'riga' };
window.shot = async (id) => {
  const T = BUS[id] ? buildCarModel('bus', { city: BUS[id] }) : buildCarModel(id);
  T.setLights?.({ brake: false, reverse: false, headlights: false });
  if (T.ready) await T.ready;
  const g = T.group; scene.add(g);
  // a show car's coat: every coated surface takes a full, sharp clear coat (the game's look at full graphics)
  const CC = +(q.get('cc') ?? 1);
  if (CC) g.traverse((o) => { const m = o.material; if (m?.isMeshPhysicalMaterial && m.clearcoat > 0.05 && !m.transmission) { m.clearcoat = Math.max(m.clearcoat, CC); m.clearcoatRoughness = Math.min(m.clearcoatRoughness, 0.02); } });
  // the clear coat's mirror given more, the paint's own blurred one less: the sharp look the game's `mirror` gives
  // (he, after it: "reduce just a very slight touch w the lower front end and side a bit darker. Roof and glasses can be
  // full on": below the waist, on what does not face up, the mirror is `side`, and under the bumper line `low` more;
  // the glass of a scanned body is in its body picture, so the waist line keeps the side windows whole)
  const SIDE = +(q.get('side') || 0.78), LOW = +(q.get('low') || 0.85);
  const COAT = +(q.get('coat') || 10), BASE = +(q.get('base') || 0.45), SAT = +(q.get('sat') || 0.6);   // (sat: the mirror's colour, 1 the sky's lilac as it is)
  if (COAT !== 1 || BASE !== 1 || SAT !== 1) g.traverse((o) => { const m = o.material; if (!m?.isMeshPhysicalMaterial || m.userData.shotCoat) return; m.userData.shotCoat = true;
    const coated = m.clearcoat > 0.05;      // (a scan's matt parts have a coat of next to nothing: src/cars/carkinds.js)
    m.onBeforeCompile = (sh) => {
      sh.uniforms.shotBox = SHOT_BOX;
      sh.vertexShader = 'varying float vShotY;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvShotY = (modelMatrix * vec4(transformed, 1.0)).y;');
      sh.fragmentShader = 'varying float vShotY;\nuniform vec2 shotBox;\n' + sh.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
      float shotT = (vShotY - shotBox.x) / shotBox.y, shotUp = inverseTransformDirection(normal, viewMatrix).y;
      float shotK = ${coated ? `mix(1.0, ${SIDE.toFixed(3)}, smoothstep(0.6, 0.48, shotT) * smoothstep(0.75, 0.45, shotUp)) * mix(1.0, ${LOW.toFixed(3)}, smoothstep(0.38, 0.22, shotT))` : '1.0'};
      radiance *= ${BASE.toFixed(3)} * shotK;
      radiance = mix(vec3(dot(radiance, vec3(0.3, 0.59, 0.11))), radiance, ${SAT.toFixed(3)});
      #ifdef USE_CLEARCOAT
      clearcoatRadiance *= ${COAT.toFixed(3)} * shotK;
      clearcoatRadiance = mix(vec3(dot(clearcoatRadiance, vec3(0.3, 0.59, 0.11))), clearcoatRadiance, ${SAT.toFixed(3)});
      #endif`); };
    m.customProgramCacheKey = () => 'shot' + COAT + '_' + BASE + '_' + SAT + '_' + SIDE + '_' + LOW + coated; m.needsUpdate = true; });
  const box = new THREE.Box3().setFromObject(g); const size = box.getSize(new THREE.Vector3()); const c = box.getCenter(new THREE.Vector3());
  SHOT_BOX.value.set(box.min.y, size.y);
  // front is -z: a 3/4 front view from the left-front
  const len = Math.max(size.x, size.z), d = len * 1.75;
  const ang = THREE.MathUtils.degToRad(-38);
  cam.position.set(c.x + Math.sin(ang) * d, c.y + d * 0.26, c.z - Math.cos(ang) * d);
  cam.lookAt(c.x, c.y - size.y * 0.05, c.z);
  r.render(scene, cam);
  const url = canvas.toDataURL('image/png');
  scene.remove(g);
  return url;
};
window.ready = true;
