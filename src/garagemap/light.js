// The light that goes round the picked track where the garage lies still (HOOK.calm; row.css, its end): a string of dots over the page, each a small thing
// of its own that the browser moves by itself. As a dash drawn along the outline it had the card, and all that lies under it, painted anew in every frame.
import { CALM } from './kit.js';

const STEPS = 96, DOTS = 3, APART = .012;      // (places of one round, how many dots, how far apart in rounds)

// root: what the cards lie in. The answer takes the outline to go round (its SVG, data.js), or null for none
export function lapLight(root) {
  const box = document.createElement('div'); box.className = 'lapl'; root.append(box);
  let svg = null;
  const lay = () => {
    box.replaceChildren(); if (!svg?.isConnected || CALM.matches) return;
    const r = svg.getBoundingClientRect(), o = box.getBoundingClientRect(), V = svg.viewBox.baseVal, k = Math.min(r.width / V.width, r.height / V.height); if (!(k > 0)) return;
    const x = r.left - o.left + (r.width - V.width * k) / 2, y = r.top - o.top + (r.height - V.height * k) / 2, d = Math.max(2.4, 30 * k);
    for (const run of svg.querySelectorAll('.d')) {
      const long = run.getTotalLength(), loop = run.getAttribute('d').endsWith('Z'), duration = parseFloat(getComputedStyle(run).getPropertyValue('--s')) * 1000;
      const at = (w) => { const p = run.getPointAtLength(long * (loop ? (w + 1) % 1 : Math.max(0, w))); return { transform: `translate(${(x + p.x * k - d / 2).toFixed(1)}px,${(y + p.y * k - d / 2).toFixed(1)}px)` }; };
      for (let i = 0; i < DOTS; i++) {
        const dot = document.createElement('i'); dot.style.width = dot.style.height = `${d.toFixed(1)}px`; box.append(dot);
        dot.animate(Array.from({ length: STEPS + 1 }, (_, n) => at(n / STEPS - i * APART)), { duration, iterations: Infinity });
      }
    }
  };
  // (laid as soon as it is watched, and again whenever the cards or the page take another size)
  const sizes = new ResizeObserver(lay);
  return (to) => { if (to === svg) return; svg = to; sizes.disconnect(); box.replaceChildren(); if (svg) { sizes.observe(svg); sizes.observe(box); } };
}
