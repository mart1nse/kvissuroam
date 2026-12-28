// The built scripts in plain ASCII. Safari's engine goes on reading such a script out of the file it came in; with one letter past that in it (a č, a dash, a ▶) it holds the whole text a second
// time, at two bytes a letter where that letter is past Latin-1: some 7 MB of an iPhone 13's page in Tartu (28 Dec 2026). Written as \uXXXX the letter is the same to every browser, in a string,
// a template, a pattern or a comment; only `String.raw` would show it so, and a script with that in it stays as it is.
const ascii = (code) => (code.includes('String.raw') ? code : code.replace(/(\\*)([^\x00-\x7f])/g, (_, slashes, letter) =>
  `${slashes.length % 2 ? slashes.slice(1) : slashes}\\u${letter.charCodeAt(0).toString(16).padStart(4, '0')}`));

export function plainScripts() {
  return {
    name: 'plain-scripts',
    apply: 'build',
    enforce: 'post',
    generateBundle(_, bundle) {
      for (const f of Object.values(bundle)) {
        if (f.type === 'chunk') f.code = ascii(f.code);
        else if (f.fileName.endsWith('.js')) f.source = ascii(typeof f.source === 'string' ? f.source : new TextDecoder().decode(f.source));      // (the workers)
      }
    },
  };
}
