// Export the unlabelled, non-interactive layers of our A-R01 V3. No sample game data.
const { chromium } = require('playwright')
const { mkdirSync, writeFileSync } = require('node:fs')
const { resolve } = require('node:path')
const { extname, sep } = require('node:path')

const root = resolve(__dirname, '../..')
const target = resolve(root, 'src/main/resources/assets/lastcitadel/textures/gui/v3')
const source = resolve(root, 'docs/mockups/A-R01')
mkdirSync(target, {recursive:true})

async function exportLayers(browser) {
  const page = await browser.newPage({viewport:{width:1600,height:900},reducedMotion:'reduce'})
  // Fulfil only local mockup files. No live web server or outside connections.
  await page.route('**/*', route => {
    const url = new URL(route.request().url())
    const file = resolve(source, '.' + url.pathname)
    if (url.origin !== 'http://localhost' || !file.startsWith(source+sep)
        || !['.html','.webp','.png','.woff2','.css','.js'].includes(extname(file))) return route.abort()
    return route.fulfill({path:file})
  })
  await page.goto('http://localhost/index.html?frame#map/leader')
  await page.waitForSelector('.chart')
  await page.evaluate(() => {
    document.body.replaceChildren()
    const style = document.createElement('style')
    style.textContent = 'html,body{background:transparent!important} body{overflow:hidden}'
    document.head.append(style)
  })
  async function save(name, width, height, html) {
    await page.setViewportSize({width,height})
    await page.evaluate(async content => {
      document.body.innerHTML = content
      const assets = [...document.querySelectorAll('body *')].flatMap(e =>
        [...getComputedStyle(e).backgroundImage.matchAll(/url\("([^"]+)"\)/g)].map(m=>m[1]))
      await Promise.all([...new Set(assets)].map(src => {
        const image = new Image()
        image.src = src
        return image.decode()
      }))
      if (document.body.innerText.trim()) throw Error('A texture contains a label')
    },html)
    const png = await page.screenshot({path:target+'/'+name+'.png',omitBackground:true})
    // A percentage height on a body without a fixed height can yield a valid but empty PNG.
    const empty = await page.evaluate(async data => {
      const source = new Image()
      source.src = 'data:image/png;base64,' + data
      await source.decode()
      const canvas = new OffscreenCanvas(source.width, source.height)
      const context = canvas.getContext('2d')
      context.drawImage(source,0,0)
      const pixels = context.getImageData(0,0,source.width,source.height).data
      for (let i=3;i<pixels.length;i+=4) if (pixels[i]) return false
      return true
    },png.toString('base64'))
    if (empty) throw Error('Empty UI layer: '+name)
    writeFileSync(target+'/'+name+'.png.mcmeta','{"texture":{"blur":true,"clamp":true}}\n')
  }
  await save('sky',1600,900,'<section class="scene sky chart">'+await page.evaluate(()=>heavens())+'</section>')
  await save('citadel',1600,900,'<section class="scene sky menu company"></section>')
  await save('merchant',1600,900,'<section class="scene sky menu exchange"><i class="trader"></i></section>')
  await save('veil',800,450,'<section class="scene"><i class="veil"></i></section>')
  // The runtime has independent control over the symbol, rim and focus.
  const glyphs = await page.evaluate(() => {
    const flat = ['warrior','ranger','mage','priest','sword_shield','battle_axe','coin','arbalest',
      'swift_bow','judge','glass','brass','compass','patina','thorns','strength','bleed','hard']
    let parts = Array.from(cells.keys(),key=>[key,flat.includes(key) ? paint(key)
      : '<i class="medal"><i class="picture">'+paint(key)+'</i></i>'])
    parts.push(['rose',compass()],['glow','<i style="position:absolute;inset:0;background:radial-gradient(closest-side,#eab46594,transparent)"></i>'])
    for (const name of ['crown','group','crest','tick','sand','warning','lock']) {
      const color = name === 'tick' ? '#b5dfbf' : name === 'warning' ? '#ffa698' : '#dfbe82'
      parts.push([name,'<div style="color:'+color+'">'+icon(name,254)+'</div>'])
    }
    return parts.map(([key,markup],index)=>({key,html:
      '<div style="width:254px;height:254px;--d:254px;position:absolute;left:'+(1+index%8*256)+'px;top:'+
      (1+Math.floor(index/8)*256)+'px">'+markup+'</div>'}))
  })
  if (glyphs.length>64) throw Error('Expand the art grid before adding more symbols')
  await save('atlas',2048,2048,glyphs.map(g=>g.html).join(''))
  console.log('Cells in V3.atlas order:',glyphs.map(g=>g.key).join(' '))
  await save('wash',512,64,'<div style="position:absolute;inset:0;background:linear-gradient(to right,transparent,#a579407d 18%,#8158316e 68%,transparent)"></div>')
  await save('rule',512,8,'<div style="position:absolute;inset:0;background:linear-gradient(to right,transparent,#dbba7bab 15%,#bd9b5b88 80%,transparent)"></div>')
  await page.close()
}
;(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM || undefined})
  try { await exportLayers(browser) } finally { await browser.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
