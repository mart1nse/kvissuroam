// The garage picker's car pictures (public/cars/<id>.webp, s/<id>.webp), rendered from the game's own car models.
// Martin, 17 Dec 2026: "the garage pics of cars. coudl they also get the beuatiful glossy mirror look?" The cars mirror
// a place as in the game: the game's evening sky, a ragged line of woods over the horizon, lit ground under it, and
// two soft studio panels for long highlights; the sharp levels at the game's `mirror` gain. `?env=room` the old studio.
// Run: tools/car-shots/run.cjs (dev server), then tools/car-shots/make.py. Nothing of this ships with the game.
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
const GAIN = +(q.get('gain') || 1.4), AMBER = +(q.get('amber') || 1), GROUND = +(q.get('ground') || 0x5c5150);

function place() {
  const s = new THREE.Scene();
  const sky = createSky({ clouds: true, cloud: 1.2, amber: AMBER });
  sky.material.uniforms.uEnv.value = 1;
  sky.scale.setScalar(50);
  sky.material.vertexShader = sky.material.vertexShader.replace('gl_Position.z = gl_Position.w;', '');
  s.add(sky);
  // a ragged line of woods round the horizon (as offGloss in src/reflect.js draws it for the game's low rungs)
  const N = 256, pos = [], idx = [];
  for (let i = 0; i <= N; i++) {
    const a = (i / N) * Math.PI * 2;
    const h = 0.105 + 0.045 * Math.sin(3 * a + 1.3) + 0.03 * Math.sin(7 * a + 0.4) + 0.018 * Math.sin(17 * a + 2.1) + 0.01 * Math.sin(41 * a + 0.7) + 0.012 * Math.sin(93 * a);
    const x = Math.cos(a) * 40, z = Math.sin(a) * 40;
    pos.push(x, -2, z, x, -2 + h * 40, z);
    if (i < N) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
  }
  const wg = new THREE.BufferGeometry();
  wg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); wg.setIndex(idx);
  s.add(new THREE.Mesh(wg, new THREE.MeshBasicMaterial({ color: 0x241c30, side: THREE.DoubleSide })));
  // lit ground: lilac grey near, darker under the car
  const floor = new THREE.Mesh(new THREE.RingGeometry(6, 45, 48), new THREE.MeshBasicMaterial({ color: GROUND }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.5; s.add(floor);
  const under = new THREE.Mesh(new THREE.CircleGeometry(6, 32), new THREE.MeshBasicMaterial({ color: 0x1a1024 }));
  under.rotation.x = -Math.PI / 2; under.position.y = -1.49; s.add(under);
  // two soft studio panels: long highlights along the roof and the flanks
  const panel = (w, h, col, x, y, z) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  };
  panel(14, 2.2, new THREE.Color(3, 2.9, 3.1), -6, 14, 6);
  panel(10, 1.6, new THREE.Color(2.2, 1.6, 2.4), 16, 5, -4);
  return s;
}
scene.environment = pm.fromScene(ROOM ? new RoomEnvironment() : place(), 0.04, 0.1, 100, { size: 512 }).texture;
scene.environmentIntensity = ROOM ? 0.9 : GAIN;
scene.add(new THREE.HemisphereLight(ROOM ? 0xd9c8ff : +(q.get('hemi') || 0xffffff), 0x3a1460, ROOM ? 1.6 : 1.0));
const key = new THREE.DirectionalLight(0xffffff, ROOM ? 2.6 : 1.8); key.position.set(-6, 9, 7); scene.add(key);
const rim = new THREE.DirectionalLight(0xff7ad9, 1.4); rim.position.set(7, 4, -6); scene.add(rim);
const fill = new THREE.DirectionalLight(0x7af6ff, ROOM ? 1.0 : 0.6); fill.position.set(6, 2, 8); scene.add(fill);
const cam = new THREE.PerspectiveCamera(24, 1200 / 640, 0.1, 200);
window.shot = async (id) => {
  const T = id.startsWith('bus-') ? buildCarModel('bus', { city: id === 'bus-tln' ? 'tallinn' : 'parnu' }) : buildCarModel(id);
  T.setLights?.({ brake: false, reverse: false, headlights: false });
  if (T.ready) await T.ready;
  const g = T.group; scene.add(g);
  const box = new THREE.Box3().setFromObject(g); const size = box.getSize(new THREE.Vector3()); const c = box.getCenter(new THREE.Vector3());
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
