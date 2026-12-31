/* Локальный просмотр A-R01. Клавиши меняют лишь демонстрацию. */
const frame = document.querySelector('#frame')
const controls = document.querySelector('#controls')
const viewer = document.querySelector('#viewer')
const tabs = [...document.querySelectorAll('nav a')]
const zones = document.querySelector('#zones')
const guide = document.querySelector('#guide')
const exportView = new URLSearchParams(location.search).has('frame')
const examples = {
  map: {
    leader:'IV · Выбор лидера', member:'IV · Вид участника',
    start:'I · Начало пути', later:'V · Четыре пути', final:'VIII · Перед Королём'
  },
  party: {
    leader:'Лидер · ждём Orin', member:'Участник · Orin', ready:'Все готовы',
    solo:'Один в цитадели', invites:'Приглашения', offline:'Нет связи с Silas'
  },
  shop: {
    weapon:'Покупка оружия', revive:'Два погибших', poor:'Не хватает монет',
    confirm:'Подтверждение', stale:'Баланс изменился', member:'Участник группы'
  },
  class: {ranger:'Следопыт', warrior:'Воин', mage:'Маг', priest:'Жрец'},
  rewards: {
    gold:'Золото · реликвия', regular:'Золото · без реликвии', silver:'Серебро',
    bronze:'Бронза', two:'Две награды', last:'Одна награда', expired:'Время вышло'
  }
}
const screens = {
  hud:['Боевой HUD',showCombat], map:['Выбор маршрута',showRoute],
  atlas:['12 иконок узлов',showAtlas], party:['Сбор группы',showParty],
  shop:['Торговец',showShop], class:['Выбор класса',showClasses],
  rewards:['Личная награда',showRewards]
}
let view, example, lastMap = 'leader', controller
const say = text => { document.querySelector('#announce').textContent = text }

function changeExample(name) {
  const hash = '#' + view + '/' + name
  if (location.hash === hash) display()
  else location.hash = hash
}

function fit() {
  const stage = document.querySelector('#stage')
  const scale = Math.min(stage.clientWidth / 1600, stage.clientHeight / 900)
  document.querySelector('#sheet').style.cssText = `width:${1600*scale}px;height:${900*scale}px`
  frame.style.transform = zones.style.transform = `scale(${scale})`
}

function display() {
  controller?.dispose?.()
  const [page, state, role] = location.hash.slice(1).split('/')
  view = Object.hasOwn(screens,page) ? page : 'hud'
  const [label,draw] = screens[view]
  document.title = `LastCitadel · A-R01 · V3 · ${label}`
  document.querySelector('#sheet').setAttribute('aria-label', label)
  tabs.forEach(tab => {
    if (tab.dataset.view === view) tab.setAttribute('aria-current','page')
    else tab.removeAttribute('aria-current')
  })
  controls.replaceChildren()
  const options = examples[view]
  if (options) {
    example = Object.hasOwn(options,state) ? state : Object.keys(options)[0]
    if (view === 'map') lastMap = example
    controls.innerHTML = `<select aria-label="Пример · ${label}" title="Состояние макета (↑ ↓)">
      ${Object.entries(options).map(([id,title]) => `<option value="${id}">${title}</option>`).join('')}
    </select>`
    const select = controls.querySelector('select')
    select.value = example
    select.onchange = () => changeExample(select.value)
  }
  controller = view === 'party' ? draw(example,role) : draw(example)
  if (!frame.querySelector('[role=dialog]')) frame.focus({preventScroll:true})
  say(label)
  fit()
  showZones(!zones.hidden)
}

// Зоны — отдельный слой галереи. Оригинальный кадр остаётся под ним.
function showZones(on) {
  zones.hidden = !on
  guide.setAttribute('aria-pressed',String(on))
  if (!on) return
  const hints = {
    hud: [[38,23,342,225,'Группа и эффекты'], [545,18,510,106,'Босс и фаза'],
      [1298,23,272,106,'Цель и кошелёк'], [30,704,235,174,'Оружие'], [683,735,234,147,'Умения и КД']],
    map: [[1240,50,298,80,'Кошелёк'], [59,160,1480,516,'Путь и доступные узлы'], [70,691,1460,119,'Осмотр и право выбора']],
    atlas: [[79,127,1440,731,'Нажмите на знак, чтобы рассмотреть его']]
  }
  const rect = frame.getBoundingClientRect()
  const scale = 1600 / rect.width
  const boxes = hints[view] || [...frame.querySelectorAll('[data-zone]')].flatMap(el => {
    if (el.closest('[inert]')) return []
    const r = el.getBoundingClientRect()
    if (!r.width || !r.height) return []
    return [[(r.left-rect.left)*scale-6,(r.top-rect.top)*scale-6,
      r.width*scale+12,r.height*scale+12,el.dataset.zone]]
  })
  zones.innerHTML = boxes.map(([x,y,w,h,title]) =>
    `<div style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><b>${title}</b></div>`).join('')
}
new MutationObserver(() => {
  if (!zones.hidden && examples[view] && view !== 'map') showZones(true)
}).observe(frame,{childList:true,subtree:true})

function clean(value) {
  viewer.classList.toggle('clean', value)
  fit()
}
guide.onclick = () => showZones(zones.hidden)
document.querySelector('#hide').onclick = () => clean(true)
document.querySelector('#stage').addEventListener('click', e => {
  if (!e.target.closest('button,dialog,.point,[role=dialog]') && viewer.classList.contains('clean')) clean(false)
})
tabs.forEach(link => link.onclick = () => {
  if (location.hash === link.hash) display()
})
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || document.querySelector('dialog[open]')) return
  if (e.target.matches('select') && !/^(Digit[1-7]|Key[AZXBOFH])$/.test(e.code) && e.key !== 'Escape') return
  if (e.key === 'Escape' && !zones.hidden) showZones(false)
  else if (e.key === 'Escape' && viewer.classList.contains('clean')) clean(false)
  else if (!frame.querySelector('[role=dialog]') && controller?.key?.(e)) {
    e.preventDefault()
    return
  }
  else if (/^Digit[1-7]$/.test(e.code)) location.hash = tabs[Number(e.code[5])-1].hash
  else if (['ArrowLeft','ArrowRight'].includes(e.key)) {
    const i = tabs.findIndex(t => t.dataset.view === view)
    location.hash = tabs[(i + (e.key === 'ArrowLeft' ? -1 : 1) + tabs.length) % tabs.length].hash
  } else if (e.code === 'KeyF') clean(!viewer.classList.contains('clean'))
  else if (e.code === 'KeyH') showZones(zones.hidden)
  else if (e.key === 'Escape') clean(false)
  else if (e.code === 'KeyA' && ['atlas','map'].includes(view)) location.hash = view === 'map' ? 'atlas' : 'map/' + lastMap
  else if (examples[view] && ['ArrowDown','ArrowUp'].includes(e.key)) {
    const keys = Object.keys(examples[view])
    const n = keys.indexOf(example) + (e.key === 'ArrowDown' ? 1 : -1)
    changeExample(keys[(n + keys.length) % keys.length])
  } else return
  e.preventDefault()
})
window.addEventListener('hashchange', display)
new ResizeObserver(fit).observe(document.querySelector('#stage'))
clean(exportView)
display()
