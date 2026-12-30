// The frame's pictures kept by size (src/sized.js): a size that comes back makes nothing on the card, shows what is drawn into it, and no more sizes than asked are held.
//   node tools/sized-test.mjs [port=5198]        (dev server; some seconds.)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const port = arg('port', '5198');
let bad = 0;
const ok = (what, yes, more) => { if (!yes) bad++; console.log(`${yes ? 'ok  ' : 'FAIL'} ${what}${yes || more === undefined ? '' : ': ' + JSON.stringify(more)}`); };
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage();
p.on('pageerror', (e) => ok('no error on the page', false, e.message));
await p.route('**/blank-sized', (r) => r.fulfill({ contentType: 'text/html', body: '<canvas></canvas>' }));
await p.goto(`http://127.0.0.1:${port}/blank-sized`);
const lib = (await (await fetch(`http://127.0.0.1:${port}/src/look.js`)).text()).match(/from "([^"]*three[^"]*)"/)?.[1];
if (!lib) throw new Error('three.js not found in the dev server\'s look.js');
for (const samples of [0, 4]) {
  const r = await p.evaluate(async ([lib, samples]) => {
    const THREE = await import(lib), { sizedBy, sizeTo, unsize } = await import('/src/sized.js');
    const live = { t: 0, f: 0, r: 0, made: 0 }, G = WebGL2RenderingContext.prototype;
    for (const [k, w] of [['Texture', 't'], ['Framebuffer', 'f'], ['Renderbuffer', 'r']]) {
      const c = G['create' + k], d = G['delete' + k];
      G['create' + k] = function () { live[w]++; live.made++; return c.call(this); };
      G['delete' + k] = function (o) { if (o) live[w]--; return d.call(this, o); };
    }
    const R = new THREE.WebGLRenderer({ canvas: document.createElement('canvas') }), gl = R.getContext();
    sizedBy(R, 3);
    const T = new THREE.WebGLRenderTarget(64, 32, { samples });
    T.depthTexture = new THREE.DepthTexture(64, 32);
    const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 2), m = new THREE.MeshBasicMaterial({ toneMapped: false });
    cam.position.z = 1; scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m));
    // draws one colour and reads the far corner: a picture of another size than it says gives nothing there
    const draw = (w, h, hex) => {
      sizeTo(T, w, h); m.color.setHex(hex); R.setRenderTarget(T); R.clear(); R.render(scene, cam); R.setRenderTarget(null);
      const px = new Uint8Array(4); R.readRenderTargetPixels(T, w - 1, h - 1, 1, 1, px);
      const has = R.properties.get(T.texture).__webglTexture;
      return { red: px[0], alpha: px[3], w: T.width, iw: T.texture.image.width, dw: T.depthTexture.image.width, tex: !!has, err: gl.getError() };
    };
    const out = { first: [], again: [], more: [] };
    for (const w of [64, 60, 56]) { out.first.push(draw(w, w / 2, 0xff0000)); if (w === 64) out.one = { ...live }; }
    const made = live.made, held = { ...live };
    for (const w of [64, 56, 60, 64, 60]) out.again.push(draw(w, w / 2, 0xff0000));
    out.madeAgain = live.made - made; out.held = held;
    for (const w of [52, 48, 44, 40, 36]) out.more.push(draw(w, w / 2, 0xff0000));
    out.four = { ...live };
    out.back = draw(40, 20, 0xff0000);
    unsize(T); out.gone = { ...live };
    out.after = draw(64, 32, 0xff0000);
    T.dispose(); out.end = { ...live };
    return out;
  }, [lib, samples]);
  const good = (d) => d.red === 255 && d.w === d.iw && d.w === d.dw && d.tex && d.err === 0, s = `${samples} samples: `;
  ok(s + 'each size draws', [...r.first, ...r.again, ...r.more, r.back, r.after].every(good), r);
  ok(s + 'a size that comes back makes nothing', r.madeAgain === 0, r.madeAgain);
  ok(s + 'four sizes at most are held', ['t', 'f', 'r'].every((k) => (r.four[k] - r.held[k]) * 2 === r.held[k] - r.one[k]), [r.one, r.held, r.four]);
  ok(s + 'none is left when all is let go', ['t', 'f', 'r'].every((k) => r.end[k] === r.gone[k] && r.gone[k] === r.one[k] - (r.held[k] - r.one[k]) / 2), [r.one, r.gone, r.end]);
}
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
