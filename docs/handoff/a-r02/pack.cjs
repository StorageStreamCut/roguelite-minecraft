// Как и у макета V3, в один автономный HTML входят шрифты с лицензиями и все снимки.
const fs = require('node:fs')
const path = require('node:path')
const read = (file, encoding = 'utf8') => fs.readFileSync(path.join(__dirname, file), encoding)
const url = (file, mime) => 'data:' + mime + ';base64,' + read(file, 'base64')
const style = read('album.css').replace(/url\('([^']+\.woff2)'\)/g,
  (_, file) => "url('" + url(file, 'font/woff2') + "')")
const licenses = ['cormorant-garamond', 'golos-text']
  .map(name => read('../../mockups/A-R01/fonts/' + name + '-OFL.txt')).join('\n')
const albums = new Map([
  ['--themes', ['themes.html', 'LastCitadel-A-R02-Themes.html']],
  ['--events', ['events.html', 'LastCitadel-A-R02-Events.html']]
])
const selected = albums.get(process.argv[2])
const [page, defaultName] = selected || ['index.html', 'LastCitadel-A-R02.html']
const html = read(page)
  .replace('<link rel="stylesheet" href="album.css">', () => '<style>' + style + '</style>')
  .replace('</head>', () => '<script type="text/plain" id="font-licenses">' + licenses + '</script>\n</head>')
  .replace('<script src="album.js"></script>', () => '<script>\n' + read('album.js') + '</script>')
  .replace(/(href|data-night)="((?:frames|themes)\/[^"]+\.png)"/g,
    (_, attr, file) => attr + '="' + url(file, 'image/png') + '"')
const output = process.argv[selected ? 3 : 2] || defaultName
fs.writeFileSync(output, html, {flag:'wx'})
console.log(output)
