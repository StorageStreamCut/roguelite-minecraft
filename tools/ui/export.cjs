// Export the original, unlabelled illustrations used by the native screens.
// No mock player, offer, label, clock, selection, route or HUD screenshot enters the JAR.
const { chromium } = require('playwright')
const { mkdirSync, writeFileSync, readFileSync } = require('node:fs')
const { resolve, extname, sep } = require('node:path')
const source = resolve(__dirname, '../../docs/mockups')
const target = resolve(__dirname, '../../src/main/resources/assets/lastcitadel/textures/gui/themes')
const tones = ['graphite', 'night']
const symbols = require('./symbols.cjs')

function save(name, bytes) {
  const dst = resolve(target, name + '.png')
  mkdirSync(resolve(dst, '..'), {recursive:true})
  writeFileSync(dst, bytes)
  writeFileSync(dst+'.mcmeta','{"texture":{"blur":true,"clamp":true}}\n')
  console.log(name, bytes.length)
}
async function layer(page, name, clip) {
  await page.evaluate(async () => {
    await Promise.all([...document.images].filter(el=>el.offsetWidth).map(el=>el.decode()))
    const assets = [...document.querySelectorAll('body *')].flatMap(e =>
      [...getComputedStyle(e).backgroundImage.matchAll(/url\("([^"]+)"\)/g)].map(m=>m[1]))
    await Promise.all([...new Set(assets)].map(src => {
      const img = new Image()
      img.src = src
      return img.decode()
    }))
    if (document.body.innerText.trim()) throw Error('A texture contains a label')
  })
  const bytes = await page.screenshot({clip,omitBackground:true})
  const valid = await page.evaluate(async b64 => {
    const img = new Image()
    img.src='data:image/png;base64,'+b64
    await img.decode()
    const ctx = new OffscreenCanvas(img.width,img.height).getContext('2d')
    ctx.drawImage(img,0,0)
    const p = ctx.getImageData(0,0,img.width,img.height).data
    for (let i=3;i<p.length;i+=4) if (p[i]>120) return true
    return false
  },bytes.toString('base64'))
  if (!valid) throw Error('Empty UI layer: '+name)
  save(name,bytes)
}

async function exportLayers(browser) {
  const page = await browser.newPage({viewport:{width:1600,height:900},reducedMotion:'reduce'})
  await page.route('**/*', route => {
    const url = new URL(route.request().url())
    const file = resolve(source, '.' + url.pathname)
    if (url.origin !== 'http://localhost' || !file.startsWith(source+sep)
        || !['.html','.webp','.png','.woff2','.css','.js'].includes(extname(file))) return route.abort()
    return route.fulfill({path:file})
  })
  await page.goto('http://localhost/A-R01/index.html?frame#map/leader')
  await page.waitForSelector('.chart')
  // Reuse the painted landscape, merchant and sky, without the brass orbits.
  const art = await page.evaluate(() => {
    const icons = {}
    for (const [k,v] of cells) icons[k]=paint(k)
    const sky = '<section class="scene sky chart">'+starDust()+'</section>'
    document.body.replaceChildren()
    return {icons,sky}
  })
  await page.addStyleTag({content:'html,body{background:transparent!important;overflow:hidden}'})
  const backdrops = {sky:art.sky, citadel:'<section class="scene sky menu company"></section>',
    merchant:'<section class="scene sky menu exchange"><i class="trader"></i></section>'}
  for (const [name,markup] of Object.entries(backdrops)) {
    await page.evaluate(html=>{document.body.innerHTML=html},markup)
    for (const tone of tones) {
      // A gradient map gives the darkest shades a blue cast without losing silver highlights.
      await page.evaluate(tone=>{
        const night = tone==='night'
        const colors=night ? ['030a18','091a32','16365a','31587d','547fa6','7da6c9','a8cbe3','d8edfb','f8fcff']
          : ['06080b','171c22','343b42','565c61','757c80','979da1','bfc2c4','e1e3e3','fafaf5']
        const channel=n=>colors.map(rgb=>parseInt(rgb.slice(n,n+2),16)/255).join(' ')
        const svg='<svg width="0" height="0"><filter id="grade" color-interpolation-filters="sRGB">'+
          '<feColorMatrix type="saturate" values="0"/><feComponentTransfer>'+
          ['R','G','B'].map((c,i)=>'<feFunc'+c+' type="table" tableValues="'+channel(i*2)+'"/>').join('')+
          '</feComponentTransfer></filter></svg>'
        document.querySelector('#grade')?.parentElement.remove()
        document.body.insertAdjacentHTML('beforeend',svg)
        document.querySelector('section').style.filter='url(#grade)'
      },tone)
      await layer(page,tone+'/'+name)
    }
  }
  // Rasterise the approved masks at their original proportions. The weapon is its own
  // transparent layer so the preview renderer can be replaced without editing the scene.
  await page.setViewportSize({width:1920,height:1080})
  await page.goto('http://localhost/A-R02/index.html?hero=warrior')
  const pigments=await page.locator('#pigments').evaluate(node=>node.outerHTML)
  await page.evaluate(()=>{
    document.querySelectorAll('#combat,#review,.reading,#select,.hints,.foothold').forEach(e=>e.remove())
    document.querySelector('#object').hidden=true
  })
  await page.addStyleTag({content:'html,body{background:transparent!important}'})
  for (const tone of tones) {
    await page.evaluate(t=>{document.documentElement.dataset.tone=t},tone)
    await layer(page,tone+'/cliff')
  }
  await page.addStyleTag({content:'#classes{background:transparent}#classes::after,.sky,.mist,#landscape{display:none} .relic{filter:saturate(.9) contrast(1.07)}'})
  for (const key of ['sword','bow','staff','book']) {
    await page.evaluate(key=>{
      document.querySelector('#object').hidden=false
      for (const img of document.querySelectorAll('.relic')) img.hidden=!img.classList.contains(key)
    },key)
    await layer(page,'weapons/'+key,{x:864,y:0,width:864,height:888})
  }

  // Match the Java order directly. In particular there are no rim, glow or button cells.
  const java=readFileSync(resolve(__dirname,'../../src/main/java/dev/lastcitadel/client/CitadelUi.java'),'utf8')
  const order=java.match(/public enum Art \{([^}]+)\}/)[1].split(',').map(k=>k.trim().toLowerCase())
  if (order.length>64 || new Set(order).size!==order.length) throw Error('Invalid atlas')
  await page.setViewportSize({width:1536,height:1536})
  await page.addStyleTag({content:'.paint{display:block;position:absolute;inset:0;background-repeat:no-repeat}'+
    '.mark{filter:url(#etched) brightness(1.1)} .piece{position:absolute;inset:0}'+
    '.soft{mask-image:radial-gradient(closest-side,black 65%,#000c 80%,transparent 100%)}'})
  await page.addStyleTag({url:'http://localhost/A-R01/v3/design.css'})
  await page.addStyleTag({url:'http://localhost/A-R01/v3/menus.css'})
  await page.addStyleTag({url:'http://localhost/A-R02/stage.css'})
  for (const tone of tones) {
    await page.evaluate(({order,base,pigments,symbols,tone})=>{
      document.documentElement.dataset.tone=tone
      document.body.innerHTML=pigments
      const events=['battle','banner','bronze','silver','golden','merchant','event','rest','mini','king']
      const transparent=['arbalest','swift_bow','judge','glass','battle_axe','sword_shield','strength','bleed']
      const tint=tone==='night'?'grayscale(1) sepia(.65) hue-rotate(164deg) saturate(1.8) brightness(1.4)':'grayscale(1) brightness(1.25)'
      const markup=order.map((key,i)=>{
        const id=symbols.alias[key]||key
        let svg
        if (symbols.paths[id]) {
          svg=Marks('sword',186).replace(/(<svg[^>]+>).*<\/svg>/,'$1'+symbols.paths[id]+'</svg>')
        } else if (symbols.painted.includes(key)) {
          if (!base[id]) throw Error('Missing artwork: '+id)
          const filter=events.includes(key)?'saturate(1.3) brightness(1.35)':tint
          svg='<div style="filter:'+filter+'" class="piece '+(transparent.includes(key)?'':'soft')+'">'+base[id]+'</div>'
        } else {
          svg=Marks(id,186)
          if (svg.includes('undefined')) throw Error('No symbol for '+key)
        }
        return '<div style="position:absolute;width:186px;height:186px;left:'+(i%8*192+3)+'px;top:'+
          (Math.floor(i/8)*192+3)+'px">'+svg+'</div>'
      })
      document.body.insertAdjacentHTML('beforeend',markup.join(''))
    },{order,base:art.icons,pigments,symbols,tone})
    await layer(page,tone+'/atlas')
  }
  await page.setViewportSize({width:256,height:128})
  await page.evaluate(()=>{
    document.body.innerHTML='<div style="position:absolute;inset:0;background:radial-gradient(closest-side,white 0%,#fffffff2 46%,#ffffff66 73%,transparent 100%)"></div>'
  })
  await layer(page,'shade')
  await page.close()
}
;(async()=>{
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM || undefined})
  try { await exportLayers(browser) } finally { await browser.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
