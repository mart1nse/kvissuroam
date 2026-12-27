// The depths of a picture just drawn are not wanted again: say so (27 Dec 2026). A phone's card and an Apple computer's draw a picture in tiles and write each tile's colours and depths
// back to memory when the next picture is begun; told this, they leave the depths out, half of what such a picture has them write. To be called right after the drawing, its target still set.
const WHAT = [0x8d00];               // (DEPTH_ATTACHMENT)
export function noDepths(renderer) {
  const gl = renderer.getContext();
  if (gl.invalidateFramebuffer) gl.invalidateFramebuffer(gl.FRAMEBUFFER, WHAT);
}
