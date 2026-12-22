// The sky and the far, coarse ground are drawn last among the solid things, only where nothing stands before them.
// (22 Dec 2026, Martin: "a thorough performance ... optimization in each city".) They were drawn first and painted over:
// the sky's program (its clouds, the rays) and the ground's, the two heaviest of a frame, worked out for every pixel a
// house, a wood or the sharp ground then hid. The coarse ground never hides anything (it lies under the sharp ground and
// may stand over it), so it is given one depth just before the far end of the picture's: all that is solid stands before
// it, and the sky, at the very end, is left out behind it. The same picture to the pixel; on the software card some 5 %
// of a frame less at Ahvenisto and in Hämeenlinna's streets (0 to 14 by the view). `?backdrop=0` draws them first, as before.
export const BACKDROP = typeof location === 'undefined' || !/[?&]backdrop=0\b/.test(location.search);

const FAR = 1 - 2 ** -22;          // (a step a 24-bit depth buffer can hold, nearer than its end)
const before = (renderer) => renderer.getContext().depthRange(FAR, FAR);
const after = (renderer) => renderer.getContext().depthRange(0, 1);

// one of the far ground's meshes: its material writes its depth (the caller's: depthWrite), after all that is solid and
// the hidden things' boxes (src/occlude.js, 1e6)
export function farGround(mesh, order) {
  mesh.renderOrder = BACKDROP ? 2e6 + order : order;
  if (BACKDROP) { mesh.onBeforeRender = before; mesh.onAfterRender = after; }
  return mesh;
}

// the sharp ground's tiles and what lies in their material on them: after the houses, the trees and the cars, whose
// pixels its program (the longest of a frame) then leaves out (weighed by the Pärnu thread the same night: the old town
// 429 to 390 ms on the software card, the same picture). Three.js draws solid things in the order their materials were
// made, and the ground's is among the first
export function groundLate(mesh) { if (BACKDROP) mesh.renderOrder = 1.5; return mesh; }

export function skyLast(mesh) { if (BACKDROP) mesh.renderOrder = 3e6; return mesh; }
