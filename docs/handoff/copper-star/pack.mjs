// node docs/handoff/copper-star/pack.mjs <path to a standalone HTML file>
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const dest = process.argv[2] && resolve(process.argv[2]);
if (!dest || !dest.toLowerCase().endsWith('.html') || dest === join(here, 'index.html')) {
  throw Error('Choose a separate output HTML file for the offline tour.');
}
const read = file => readFileSync(join(here, file), 'utf8');
const photos = {};
for (const part of ['views','tour']) {
  for (const name of readdirSync(join(here,part)).sort()) {
    if (!name.endsWith('.webp')) continue;
    const key = part + '/' + name;
    photos[key] = readFileSync(join(here,key)).toString('base64');
  }
}
const html = read('index.html')
  .replace('<link rel="stylesheet" href="album.css">', () => '<style>\n' + read('album.css') + '</style>')
  .replace('<script src="catalog.js"></script>', () => '<script>\n' + read('catalog.js') + '</script>')
  .replace('<script src="album.js"></script>', () =>
    '<script>\nconst archive = ' + JSON.stringify(photos) + ';\n' + read('album.js') + '</script>');
writeFileSync(dest, html);
console.log(Object.keys(photos).length + ' WebP files in ' + dest);
