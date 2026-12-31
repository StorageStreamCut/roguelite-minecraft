// Автономный файл для просмотра. Node.js, без npm-зависимостей и сети.
const fs = require('node:fs')
const path = require('node:path')
const root = path.dirname(__dirname)
const read = file => fs.readFileSync(path.join(root, file), 'utf8')
const media = {'.png':'image/png', '.webp':'image/webp', '.woff2':'font/woff2'}

function embedStyle(sheet) {
  const css = read(sheet).replace(/url\('([^']+)'\)/g, (_, file) => {
    const mime = media[path.extname(file)]
    if (!mime) throw new Error('Неизвестный формат ' + file)
    const bytes = fs.readFileSync(path.join(root,path.dirname(sheet),file),'base64')
    return `url('data:${mime};base64,${bytes}')`
  })
  return `<style>${css}</style>`
}
const licenses = ['cormorant-garamond','golos-text']
  .map(f => read('fonts/' + f + '-OFL.txt')).join('\n')
const html = read('index.html')
  .replace(/<link rel="stylesheet" href="([^"]+)">/g, (_,file) => embedStyle(file))
  .replace('</head>', () => `  <script type="text/plain" id="font-licenses">${licenses}</script>\n</head>`)
  .replace(/<script src="([^"]+)"><\/script>/g, (_, file) =>
    `<script>\n${read(file).replace(/<\/script/gi,'<\\/script')}\n</script>`)
const output = process.argv[2] || 'LastCitadel-A-R01-V3.html'
fs.writeFileSync(output, html, {flag:'wx'})
console.log(output)
