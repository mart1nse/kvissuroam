// The game's own file named in the built page's head, so the browser fetches it together with the page's first script
// (src/start.js), which asks for it only after the city's own: nothing waits in line on a slow connection.
export function preloadGame() {
  return {
    name: 'preload-game',
    transformIndexHtml: {
      order: 'post',
      handler(html, ctx) {
        if (!ctx.bundle) return undefined;
        const main = Object.values(ctx.bundle).find((c) => c.type === 'chunk' && c.facadeModuleId?.endsWith('/src/main.js'));
        if (!main) throw new Error('preload-game: src/main.js is not a file of its own in the built page');
        return [main.fileName, ...main.imports].map((f) => ({ tag: 'link', attrs: { rel: 'modulepreload', crossorigin: true, href: `/${f}` }, injectTo: 'head' }));
      },
    },
  };
}
