// A browser test whose pages draw nothing: the game itself, its server and its timing as they are, WebGL's draw calls empty from a page's
// first line. For tests of rules and messages with several players on a machine without a graphics card, where all pages' pictures are drawn by
// one processor core and a page stands still for minutes: tools/drag-challenge-test.mjs did not finish in ten minutes so, and takes two with this.
//   node --import ./tools/draw-nothing.mjs tools/<the test>.mjs [its own arguments]
// Not for a test that looks at the picture.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const launch = chromium.launch.bind(chromium);
chromium.launch = async (...a) => {
  const browser = await launch(...a), newContext = browser.newContext.bind(browser);
  browser.newContext = async (...b) => {
    const ctx = await newContext(...b);
    await ctx.addInitScript(() => {
      for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) WebGL2RenderingContext.prototype[k] = () => {};
    });
    return ctx;
  };
  return browser;
};
