// Which iPhone a page is on, as near as a page can tell (Martin, 19 Dec 2026, after his son's iPhone 13 reloaded on an ERM
// jump: "perhaps based on iphone screen size indeed sth can be done?"). Safari gives no model and no memory size (the
// graphics card is "Apple GPU" on every one), but the screen's size in points tells the families apart: the iPhone 13 and
// 14 and the 16e (844 x 390), the minis and X/XS (812 x 375), the 11/XR and Plus/Pro Max of before (896 x 414, 926 x 428)
// and the SE (667 x 375) have 4 to 6 GB; the 14 Pro and every iPhone from the 15 on (852 x 393, 932 x 430, 874 x 402,
// 956 x 440, the Air's 912 x 420) 6 to 12 GB. A size not in that list counts as an older one. `screen` is the phone's
// own size in points whichever way it is held. Chrome on an iPhone is the same engine as Safari (says CriOS).
const ua = typeof navigator === 'undefined' ? '' : navigator.userAgent;
export const IPHONE = /iPhone|iPod/.test(ua);
const long = typeof screen === 'undefined' ? 0 : Math.max(screen.width, screen.height);
const short = typeof screen === 'undefined' ? 0 : Math.min(screen.width, screen.height);
// the screen's size in points, long side first ('852x393')
export const SCREEN = `${Math.round(long)}x${Math.round(short)}`;
const NEWER = new Set(['852x393', '932x430', '874x402', '956x440', '912x420']);
// an iPhone of 2022's Pro or later: more room before iOS reloads the page
export const NEW_IPHONE = IPHONE && NEWER.has(SCREEN);
// an iPhone or an iPad (one that shows desktop pages calls itself a Macintosh): Safari's engine, whichever browser it is
export const IOS = /iPhone|iPod|iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
// the browser on an iPhone or iPad: Safari, Chrome or another (each another app round the same engine)
export const IOS_BROWSER = /CriOS/.test(ua) ? 'chrome' : /FxiOS|EdgiOS|OPiOS|GSA\//.test(ua) ? 'other' : 'safari';
// To another page of the game: another city, or this one with the whole look again. Safari's engine keeps a page that is left, whole, for a way back to it (the swipe from the screen's
// edge), the game's open connection or not. So after a change of city two cities lay in one process: 1,480 MB at rest and 1,970 at most while the new one loaded, against 1,130 and 1,440
// where the new page takes the old one's place in the tab's history, for then the old one goes at once (28 Dec 2026, what was left of an iPhone 13's crashes; measured in that engine
// here, Tartu to Tallinn). There the way back leaves the game; every other browser keeps its own.
export const goPage = (url) => { if (IOS) location.replace(url); else location.href = url; };
