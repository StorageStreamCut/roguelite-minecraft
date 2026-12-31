/* Локальный просмотр A-R01. Клавиши меняют лишь демонстрацию. */
const frame = document.querySelector('#frame')
const controls = document.querySelector('#controls')
const viewer = document.querySelector('#viewer')
const tabs = [...document.querySelectorAll('nav a')]
const exportView = new URLSearchParams(location.search).has('frame')
const examples = {
  start: 'I · Начало пути',
  leader: 'IV · Выбор лидера',
  member: 'IV · Вид участника',
  later: 'V · Четыре пути',
  final: 'VIII · Перед Королём'
}
let view, example = 'leader', controller
const say = text => { document.querySelector('#announce').textContent = text }

function fit() {
  const stage = document.querySelector('#stage')
  const scale = Math.min(stage.clientWidth / 1600, stage.clientHeight / 900)
  document.querySelector('#sheet').style.cssText = `width:${1600*scale}px;height:${900*scale}px`
  frame.style.transform = `scale(${scale})`
}

function display() {
  controller?.dispose?.()
  const [page, state] = location.hash.slice(1).split('/')
  view = tabs.some(t => t.dataset.view === page) ? page : 'hud'
  if (view === 'map' && Object.hasOwn(examples, state)) example = state
  const label = {hud:'Боевой HUD', map:'Выбор маршрута', atlas:'12 иконок узлов'}[view]
  document.title = `LastCitadel · A-R01 · V3 · ${label}`
  document.querySelector('#sheet').setAttribute('aria-label', label)
  tabs.forEach(tab => {
    if (tab.dataset.view === view) tab.setAttribute('aria-current', 'page')
    else tab.removeAttribute('aria-current')
  })
  controls.replaceChildren()
  if (view === 'hud') controller = showCombat()
  if (view === 'map') {
    controls.innerHTML = `<select aria-label="Состояние маршрута" title="Состояние маршрута (↑ ↓)">
      ${Object.entries(examples).map(([id,title]) => `<option value="${id}">${title}</option>`).join('')}
    </select>`
    const select = controls.querySelector('select')
    select.value = example
    select.onchange = () => { location.hash = 'map/' + select.value }
    controller = showRoute(example)
  }
  if (view === 'atlas') {
    controls.innerHTML = '<span class="hint">Нажмите на рисунок, чтобы рассмотреть его</span>'
    controller = showAtlas()
  }
  say(label)
  fit()
}

function clean(value) {
  viewer.classList.toggle('clean', value)
  fit()
}
document.querySelector('#hide').onclick = () => clean(true)
document.querySelector('#stage').addEventListener('click', e => {
  if (!e.target.closest('button,dialog,.point') && viewer.classList.contains('clean')) clean(false)
})
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || document.querySelector('dialog[open]')) return
  if (e.target.matches('select') && !/^(Digit[123]|Key[AZXBOF])$/.test(e.code) && e.key !== 'Escape') return
  if (controller?.key?.(e)) {
    e.preventDefault()
    return
  }
  const i = tabs.findIndex(t => t.dataset.view === view)
  const pages = {Digit1:0, Digit2:1, Digit3:2, ArrowLeft:(i+2)%3, ArrowRight:(i+1)%3}
  if (Object.hasOwn(pages, e.code)) location.hash = tabs[pages[e.code]].hash
  else if (e.code === 'KeyF') clean(!viewer.classList.contains('clean'))
  else if (e.key === 'Escape') clean(false)
  else if (e.code === 'KeyA' && view !== 'hud') location.hash = view === 'map' ? 'atlas' : 'map/' + example
  else if (view === 'map' && ['ArrowDown','ArrowUp'].includes(e.key)) {
    const keys = Object.keys(examples)
    const n = keys.indexOf(example) + (e.key === 'ArrowDown' ? 1 : -1)
    location.hash = 'map/' + keys[(n + keys.length) % keys.length]
  } else return
  e.preventDefault()
})
window.addEventListener('hashchange', display)
new ResizeObserver(fit).observe(document.querySelector('#stage'))
clean(exportView)
display()
