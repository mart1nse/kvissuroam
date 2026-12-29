// A file of the game that does not come is asked for again (Martin, 29 Dec 2026, his Mac: "parts of the city it seems were never built, also car
// sound was from build 1"). The whole game asks for its files once each, in some hundred places, and what failed once stayed away for the
// visit: a line that drops for a few seconds (a laptop just woken, a change of network, a server's hiccup) left map squares without houses,
// the ground its pale far photo and the engine its first, plain sound. So the page's own `fetch` asks again here, for the game's own files
// alone, after longer and longer pauses and at once when the browser says the line is back. An answer that says no (404: many
// files are asked for that not every square has) stays an answer. Nothing to do for it in new code but `fetch`, or three.js's loaders. A worker that
// fetches imports this file first. `?surefetch=0` without. `node tools/lost-files-test.mjs` (dev server).
const PAUSES = [400, 1200, 3000, 6000, 10000, 15000, 15000, 20000, 30000, 30000], FEW = 3;      // (ms, two minutes in all; the first FEW for the map's own files, which have a limit of their own (a signal), while the page is still starting: the loading screen has its own words for a dead line)
const FILE = /\.[a-z0-9]+$/i, page = typeof window !== 'undefined', plain = globalThis.fetch;
export const again = { asked: 0, lost: 0 };                       // how many were asked for again, how many never came

const ours = (input, init) => {
  if ((init?.method || input?.method || 'GET') !== 'GET') return false;
  try {
    const u = new URL(typeof input === 'string' ? input : input.url || String(input), globalThis.location?.href);
    return /^https?:$/.test(u.protocol) && u.origin === location.origin && !u.pathname.startsWith('/api/') && FILE.test(u.pathname);
  } catch { return false; }
};
// (sooner where the line comes back; not at all where whoever asked has given up)
const pause = (ms, signal) => new Promise((ok) => {
  const go = () => { clearTimeout(t); removeEventListener('online', go); signal?.removeEventListener('abort', go); ok(); }, t = setTimeout(go, ms);
  addEventListener('online', go); signal?.addEventListener('abort', go);
});
async function sure(input, init) {
  const signal = init?.signal || (typeof input === 'object' && input.signal) || null;
  for (let i = 0; ; i++) {
    let r = null, err = null;
    try { r = await plain.call(globalThis, input, init); } catch (e) { err = e; }
    if (r && r.status < 500 && r.status !== 429) return r;
    const last = signal?.aborted || i >= (page && signal && !window.__gameUp ? FEW : PAUSES.length);
    if (!last) { if (!i) again.asked++; await pause(PAUSES[i], signal); }
    if (last || signal?.aborted) { again.lost++; if (r) return r; throw err; }
  }
}
if (plain && !(globalThis.location && /[?&]surefetch=0/.test(location.search))) globalThis.fetch = (input, init) => (ours(input, init) ? sure(input, init) : plain.call(globalThis, input, init));

// And pictures by an address (`new Image()`, three.js's TextureLoader): the error is kept from whoever asked until three more tries have failed. (An
// image does not say why it failed, so one that is not there is asked for again too.)
const src = page && globalThis.fetch !== plain && Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
if (src?.set) {
  Object.defineProperty(HTMLImageElement.prototype, 'src', {
    ...src,
    set(url) {
      src.set.call(this, url);
      if (!ours(String(url)) || this.dataset.sure) return;
      let i = 0;
      const err = (e) => {
        const at = this.getAttribute('src');
        if (i >= FEW) { this.removeEventListener('error', err, true); delete this.dataset.sure; again.lost++; return; }
        e.stopImmediatePropagation();
        if (!i) again.asked++;
        pause(PAUSES[1 + i++]).then(() => { if (at && this.getAttribute('src') === at) src.set.call(this, at); });      // (not where it has been given another meanwhile)
      };
      this.dataset.sure = 1;
      this.addEventListener('error', err, true);
      this.addEventListener('load', () => { this.removeEventListener('error', err, true); delete this.dataset.sure; }, { once: true });
    },
  });
}

// The sound's worklets come by a way of the browser's own, not by fetch: true once in, false where it never came. (Asked for under another name each
// time: a browser may keep the failed answer to the same one.)
export async function sureModule(ctx, url) {
  for (let i = 0; ; i++) {
    try { await ctx.audioWorklet.addModule(i ? `${url}?again=${i}` : url); return true; } catch (err) {
      if (i >= PAUSES.length || ctx.state === 'closed') { console.warn('sound:', err); return false; }
      if (!i) again.asked++;
      await pause(PAUSES[i]);
    }
  }
}
