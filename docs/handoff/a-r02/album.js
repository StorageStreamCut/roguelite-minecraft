// Только просмотр оригинальных кадров. Игровые экраны и контролы остаются в Minecraft.
const one = selector => document.querySelector(selector)
const links = [...document.querySelectorAll('nav a')]
const list = one('select')
const image = one('#image')
const stage = one('#stage')
const dialog = one('dialog')
const palettes = [...document.querySelectorAll('button[data-palette]')]
const number = n => String(n).padStart(2, '0')
let current = 0
let palette = document.body.dataset.palette

function show(index, tone = palette) {
  current = (index + links.length) % links.length
  const link = links[current]
  const title = link.textContent
  const src = tone === 'night' ? link.dataset.night : link.href
  if (tone) {
    palette = document.body.dataset.palette = tone
    for (const button of palettes) button.setAttribute('aria-pressed', button.dataset.palette === tone)
  }
  for (const other of links) other.removeAttribute('aria-current')
  link.setAttribute('aria-current', 'step')
  if (tone) link.scrollIntoView({block:'nearest'})
  list.selectedIndex = current
  image.alt = title + '. ' + link.dataset.caption
  image.src = src
  one('#counter').textContent = number(current + 1) + ' / ' + number(links.length)
  one('#name').textContent = title
  one('#caption').textContent = link.dataset.caption
  one('#download').href = src
  one('#download').download = 'LastCitadel-' + number(current + 1) + '-' + link.dataset.id + (tone ? '-' + tone : '') + '.png'
  const hash = '#' + link.dataset.id + (tone ? '/' + tone : '')
  if (location.hash !== hash) location.replace(hash)
}

function openHash() {
  const [id, requested] = location.hash.slice(1).split('/')
  const match = links.findIndex(a => a.dataset.id === id)
  const tone = palettes.some(button => button.dataset.palette === requested) ? requested : palette
  if (match !== current || tone !== palette || !image.hasAttribute('src')) show(Math.max(0, match), tone)
}

function zoom() {
  const full = document.body.classList.toggle('zoom')
  for (const item of document.querySelectorAll('header, aside, .bar, footer')) item.inert = full
  stage.title = full ? 'Вернуть панели (Esc)' : 'Показать только кадр (F)'
  stage.setAttribute('aria-label', stage.title)
  stage.focus({preventScroll:true})
}

for (const button of palettes) button.onclick = () => show(current, button.dataset.palette)
links.forEach((link, index) => {
  list.add(new Option(number(index + 1) + ' · ' + link.textContent))
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return
    event.preventDefault()
    show(index)
  })
})
image.onload = () => {
  const scale = image.naturalWidth === 1920 ? 4 : 2
  one('#format').textContent = image.naturalWidth + '×' + image.naturalHeight + ' · Масштаб ' + scale
}
list.onchange = () => show(list.selectedIndex)
one('#prev').onclick = () => show(current - 1)
one('#next').onclick = () => show(current + 1)
one('#info').onclick = () => dialog.showModal()
stage.onclick = one('#expand').onclick = zoom
window.addEventListener('hashchange', openHash)
window.addEventListener('keydown', event => {
  if (dialog.open || event.altKey || event.metaKey || event.ctrlKey) return
  if (palette && ['1', '2', 'F8'].includes(event.key)) {
    event.preventDefault()
    if (!event.repeat) show(current, event.key === '1' || (event.key === 'F8' && palette === 'night') ? 'graphite' : 'night')
    return
  }
  if (event.target === list) return
  const expanded = document.body.classList.contains('zoom')
  if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
    show(current + (event.key === 'ArrowRight' ? 1 : -1))
    if (links.includes(event.target)) links[current].focus()
  } else if (event.code === 'KeyF' || (event.key === 'Escape' && expanded)) zoom()
  else return
  event.preventDefault()
})
document.body.classList.add('ready')
openHash()
