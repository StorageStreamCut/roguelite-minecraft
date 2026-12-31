// Только просмотр оригинальных кадров. Игровые экраны и контролы остаются в Minecraft.
const one = selector => document.querySelector(selector)
const links = [...document.querySelectorAll('nav a')]
const list = one('select')
const image = one('#image')
const stage = one('#stage')
const dialog = one('dialog')
const number = n => String(n).padStart(2, '0')
let current = 0

function show(index) {
  current = (index + links.length) % links.length
  const link = links[current]
  const title = link.textContent
  for (const other of links) other.removeAttribute('aria-current')
  link.setAttribute('aria-current', 'step')
  list.selectedIndex = current
  image.alt = title + '. ' + link.dataset.caption
  image.src = link.href
  one('#counter').textContent = number(current + 1) + ' / ' + number(links.length)
  one('#name').textContent = title
  one('#caption').textContent = link.dataset.caption
  one('#download').href = link.href
  one('#download').download = 'LastCitadel-' + number(current + 1) + '-' + link.dataset.id + '.png'
  if (location.hash !== '#' + link.dataset.id) location.replace('#' + link.dataset.id)
}

function openHash() {
  const match = links.findIndex(a => a.dataset.id === location.hash.slice(1))
  if (match !== current || !image.hasAttribute('src')) show(Math.max(0, match))
}

function zoom() {
  const full = document.body.classList.toggle('zoom')
  for (const item of document.querySelectorAll('header, aside, .bar, footer')) item.inert = full
  stage.title = full ? 'Вернуть панели (Esc)' : 'Показать только кадр (F)'
  stage.setAttribute('aria-label', stage.title)
  stage.focus({preventScroll:true})
}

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
  if (dialog.open || event.altKey || event.metaKey || event.ctrlKey || event.target === list) return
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
