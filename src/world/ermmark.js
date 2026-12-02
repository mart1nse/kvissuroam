// Where the longest jump off the ERM's roof came down, marked on the ground (Martin, 2 Dec 2026: "also note in the
// groun the longest jump landing spot"): pastel rings round the spot (cyan, pink inside) and the jump's metres and name
// lying flat beside it, on the hall's side. The spot is the board's (worker/index.js jumpTop: lx, lz of its first line),
// so every player sees the same one and it moves when the record does. Light: two rings and a dot and one small
// label (a 256 x 64 canvas, painted anew only when the record changes, the old one let go), made the first time the
// car comes near the hall and only shown near it; the board is asked for there once if no panel has asked yet.
import * as THREE from 'three';
import { ERM_O } from './ermroof.js';

const NEAR = 950;          // m (along x plus along z) from the hall: shown, as the jump meter writes the car down
const LIFT = 0.06;         // m over the ground
const RING_IN = 3.0, RING_OUT = 3.6, INNER = [1.5, 1.85];   // m: the outer ring (cyan), the inner one (pink)
const PINK = '#f4bcd9', CYAN = '#a6ecf5', PINK_HEX = 0xf4bcd9, CYAN_HEX = 0xa6ecf5;   // pastel, as all the game's own paint (Martin 30 Nov)

export function createErmMark({ scene, world, mp, warm = null }) {
  let group = null, ring = null, label = null, tex = null, key = '', asked = false, yT = 0;
  function make() {
    group = new THREE.Group();
    group.name = 'erm-jump-mark';
    const rg = new THREE.RingGeometry(RING_IN, RING_OUT, 48, 1);
    rg.rotateX(-Math.PI / 2);
    const mat = (o) => new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, ...o });
    ring = new THREE.Mesh(rg, mat({ color: CYAN_HEX, opacity: 0.9 }));
    const pink = mat({ color: PINK_HEX, opacity: 0.9 });
    const inner = new THREE.Mesh(new THREE.RingGeometry(INNER[0], INNER[1], 32, 1).rotateX(-Math.PI / 2), pink);
    const dot = new THREE.Mesh(new THREE.CircleGeometry(0.45, 16).rotateX(-Math.PI / 2), pink);
    const lg = new THREE.PlaneGeometry(9, 2.25);
    lg.rotateX(-Math.PI / 2);
    label = new THREE.Mesh(lg, mat({ opacity: 0.95 }));
    for (const m of [ring, inner, dot, label]) { m.renderOrder = 2; m.frustumCulled = true; group.add(m); }
    group.visible = false;
    const add = () => scene.add(group);
    if (warm?.scope) warm.scope(add); else add();
  }
  // the label: "83.9 M" and whose, lying flat, read from the hall's side
  function paint(top) {
    const c = document.createElement('canvas');
    c.width = 256; c.height = 64;
    const g = c.getContext('2d');
    g.textBaseline = 'middle';
    g.textAlign = 'center';
    g.font = '800 30px system-ui, sans-serif';
    g.fillStyle = CYAN;
    g.fillText(`${top.m.toFixed(1)} M`, 128, 22);
    g.font = '600 18px system-ui, sans-serif';
    g.fillStyle = PINK;
    const name = String(top.name || '').slice(0, 20).toUpperCase();
    g.fillText(`LONGEST · ${name}`, 128, 50);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    label.material.map = t;
    label.material.needsUpdate = true;
    if (tex) tex.dispose();
    tex = t;
  }
  function place(top) {
    const x = top.lx, z = top.lz;
    const h = world.heightAt(x, z), y = world.groundAt ? world.groundAt(x, z, h + 2) : h;
    group.position.set(x, y + LIFT, z);
    // (the label on the hall's side of the ring, its text's top towards the ring: read as one comes from the hall)
    const dx = x - ERM_O[0], dz = z - ERM_O[1], d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d;
    const a = Math.atan2(ux, uz);
    label.position.set(-ux * (RING_OUT + 1.8), 0, -uz * (RING_OUT + 1.8));
    label.rotation.set(0, a + Math.PI, 0);
  }
  return {
    // every frame: the car's place; the board's first line is read from mp.jumps
    update(car, dt) {
      const near = Math.abs(car.x - ERM_O[0]) + Math.abs(car.z - ERM_O[1]) < NEAR;
      if (!near) { if (group) group.visible = false; return; }
      if (!asked && !mp.jumps) { asked = true; mp.loadJumps?.(); }
      const top = mp.jumps?.[0];
      if (!top || !Number.isFinite(top.lx) || !Number.isFinite(top.lz)) { if (group) group.visible = false; return; }
      if (!group) make();
      const k = `${top.id}|${top.m}|${top.name}|${top.lx}|${top.lz}`;
      if (k !== key) { key = k; paint(top); place(top); yT = 0; }
      // (the ground under it once a second: the map square under the spot may come in after the mark)
      if ((yT += dt) > 1) { yT = 0; place(top); }
      group.visible = true;
    },
    dispose() {
      if (!group) return;
      scene.remove(group);
      group.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); } });
      for (const o of group.children) o.material.dispose();
      tex?.dispose();
      group = null; key = '';
    },
  };
}
