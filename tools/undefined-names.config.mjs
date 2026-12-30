// A name that is defined nowhere, found before a player does: `npx -y eslint@10 -c tools/undefined-names.config.mjs src worker` (some 20 s; it runs by itself on every
// pull request, .github/workflows/light-lint.yml). The build says nothing of such a name, and the line stops the page only when somebody comes by it.
// Martin, 30 Dec 2026: DRIVE into another city stood at LOADING for good, one constant taken out and one use of it left. The same look found a second one, the SPEEDWAY's start.
// The browser's own names that the game uses are listed here, a new one gets added; `name`, `event`, `status` and the like stay out, as they are mostly a slip.
const names = `AbortController AudioWorkletNode AudioWorkletProcessor Blob BroadcastChannel CompressionStream DOMMatrix DOMPoint DecompressionStream Element FontFace HTMLCanvasElement HTMLImageElement
Headers Image ImageBitmap ImageData MessageChannel MouseEvent MutationObserver OffscreenCanvas Path2D PerformanceObserver Request ResizeObserver Response TextDecoder TextEncoder URL URLSearchParams
WebSocket WebSocketPair WebSocketRequestResponsePair Worker addEventListener atob btoa caches cancelAnimationFrame clearInterval clearTimeout console createImageBitmap crypto devicePixelRatio document
fetch getComputedStyle history innerHeight innerWidth localStorage location matchMedia navigator onmessage outerHeight outerWidth performance postMessage removeEventListener requestAnimationFrame
screen scrollTo scrollX scrollY self sessionStorage setInterval setTimeout visualViewport window`;
export default [{
  files: ['**/*.js'],
  linterOptions: { reportUnusedDisableDirectives: false },
  languageOptions: { globals: Object.fromEntries(names.split(/\s+/).map((n) => [n, 'writable'])) },
  rules: { 'no-undef': 'error' },
}];
