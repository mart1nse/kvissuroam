// A packed (gzip) file opened: `await unzipped(buf)` gives its bytes, and `buf` itself where a server had opened it on the way.
//
// The short way to write it, `new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()`, has each file in
// Safari's engine (every browser on an iPhone) four times over: as it came, in the one piece it is opened in, gathered, and the answer; and what is
// not wanted any more stays until that engine clears up by itself, at some hundreds of megabytes. The way into Riga's Old Town asked for 63 files at once: 130 of
// the 325 MB it put on the page for some seconds (2 Jan 2027, Martin: "iphone 13 chroem refresh when going to old town in riga"). So here a file
// goes through in slices, each piece that comes out is copied into one list of the file's own size (a gzip's last four bytes say it) and thrown away at
// once, the packed file after it, and one file is opened after another. Of 42 MB in 26 files nothing stayed beside the files themselves, where the short way
// left 73 MB and had 136 at most, and the page was never held for over 9 ms, 150 before.
const SLICE = 65536;                              // bytes of the packed file at a time
const STEP = 4, MOST = 20;                        // ms of the page's time before it may do something else; on a page whose frames take long a third of such a frame, at most

// A list of numbers nobody wants any more: its memory is free at once, not when the browser next clears up. Only where nothing else holds it or a part of it: every
// view of it is empty after this. (Browsers from before 2024 do not know it; there it goes as ever)
export function drop(buf) { if (buf?.transfer && buf.byteLength) { try { buf.transfer(0); } catch { /* held by the browser itself: it goes as ever */ } } }

const packed = (buf) => { if (!(buf?.byteLength > 18)) return false; const h = new Uint8Array(buf, 0, 2); return h[0] === 0x1f && h[1] === 0x8b; };
// how many bytes it has once it is open
export const openSize = (buf) => (packed(buf) ? new DataView(buf).getUint32(buf.byteLength - 4, true) : buf.byteLength);

let last = Promise.resolve();
// (the packed file is this function's from then on)
export function unzipped(buf) {
  if (!packed(buf)) return Promise.resolve(buf);
  const it = last.then(() => slices(buf)).catch((e) => { console.warn(`a packed file by the short way: ${e.message}`); return short(buf); }).then((out) => { drop(buf); return out; });
  last = it.then(() => {}, () => {});
  return it;
}
const short = (buf) => new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();

async function slices(buf) {
  const n = openSize(buf), z = new DecompressionStream('gzip'), to = z.writable.getWriter(), from = z.readable.getReader();
  if (n > buf.byteLength * 1040) throw new Error('damaged');       // (no gzip packs closer than that)
  const out = new Uint8Array(n);
  const all = (async () => {
    let at = 0;
    for (;;) {
      const { done, value } = await from.read();
      if (done) break;
      out.set(value, at); at += value.byteLength;
      drop(value.buffer);
    }
    if (at !== n) throw new Error('cut short');
  })();
  all.catch(() => from.cancel().catch(() => {}));      // (said by the last line; and whoever waits to write into it waits no longer, or every file after this one would)
  let t = performance.now(), step = STEP;
  for (let o = 0; o < buf.byteLength; o += SLICE) {
    await to.write(new Uint8Array(buf, o, Math.min(SLICE, buf.byteLength - o)));
    const now = performance.now();
    if (now - t < step || globalThis.document?.hidden) continue;       // (a page nobody looks at gets its turn back once a second: no break there)
    await new Promise((go) => setTimeout(go));
    t = performance.now(); step = Math.min(MOST, Math.max(STEP, (t - now) / 3));
  }
  await to.close();
  await all;
  return out.buffer;
}
