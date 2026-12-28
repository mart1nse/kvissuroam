// A graphics program's two texts go once it is made (28 Dec 2026; Martin, of an iPhone 13's crashes: "optimize as much as possible and simplify"). three.js deletes the two shaders but
// leaves them hanging on their program, so a browser keeps both for as long as the program is there: the page one copy of the text, its graphics process another with all it worked out of
// them. The 159 programs of a drive in Tartu are 10 MB of text and 15 MB of Chrome's graphics process, and an iPhone ends that process at some 300 MB. Nothing reads them again but whoever
// looks for errors (renderer.debug.checkShaderErrors), so there they stay.
export function letTextsGo(gl) {
  const { attachShader, deleteShader } = gl, on = new WeakMap();
  gl.attachShader = (program, shader) => { on.set(shader, program); attachShader.call(gl, program, shader); };
  gl.deleteShader = (shader) => {
    const program = on.get(shader);
    if (program) { on.delete(shader); gl.detachShader(program, shader); gl.shaderSource(shader, ''); }
    deleteShader.call(gl, shader);
  };
}
