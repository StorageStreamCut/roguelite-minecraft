/* Ручные снимки V2 (boards.js), без генерации пути и команд в Minecraft. */
function heavens() {
  // Разметка астролябии из V1. Все отметки ниже основного графа.
  return `${starDust()}
    <svg class="orbits" width="1600" height="900" aria-hidden="true">
      <g transform="translate(800 435)" fill="none" stroke="#b89960">
        <circle r="374"/><circle r="350"/><circle r="266" stroke-dasharray="3 7"/>
        <circle r="247"/><circle r="174" stroke-dasharray="8 4 2 4"/>
        <ellipse rx="688" ry="256" transform="rotate(-12)"/>
        <ellipse rx="688" ry="256" transform="rotate(12)"/>
        <path d="M0 -430V430 M-784 0H784 M-389 -389L389 389 M-389 389L389 -389" stroke-dasharray="3 9"/>
        <g transform="scale(3.74)" stroke-width=".28">${dial(180,5,4.2)}</g>
      </g>
    </svg>`
}

const completed = ['battle','bronze','event','battle','merchant','silver','mini','battle']
const nodeInfo = {
  walked: ['Пройдено','Группа уже прошла этот участок пути.'],
  here: ['Вы здесь','Следующие открытые узлы соединены с вашей позицией.'],
  closed: ['Ветка закрыта','Группа прошла этот этап по другому пути.'],
  hidden: ['Неизвестный узел','Содержимое этой точки маршрута ещё не открыто.']
}

function mapPoint(c, r, now, options) {
  const visited = c < now && r === passed[c]
  const current = c === now && r === passed[c]
  const adjacent = c === now + 1 && roads[now].some(([from,to]) => from === passed[now] && to === r)
  const final = c === chapters.length-1
  const type = visited ? completed[c] : adjacent ? options[r] : final ? 'king' : ''
  const state = visited ? 'walked' : current ? 'here' : adjacent ? 'available'
    : final ? 'end' : c <= now ? 'closed' : 'hidden'
  const title = type ? destinations[type][0] : nodeInfo[state][0]
  const tag = adjacent || final ? 'button' : 'div'
  let center = ''
  if (type) {
    const rim = visited ? 'patina' : final ? 'thorns' : 'brass'
    center = medal(type,rim)
    if (visited) center += `<i class="check">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12l5 5 10-11" fill="none" stroke="currentColor" stroke-width="2.6"/></svg>
    </i>`
    if (adjacent && !final) center += paint('compass')
    if (final) center += '<strong>Король</strong>'
  } else if (current) {
    center = medal('banner','compass') + '<strong>Вы здесь</strong>'
  }
  return `<${tag} class="point ${state}${final ? ' monarch' : ''}" data-col="${c}" data-row="${r}"
    ${type ? `data-kind="${type}"` : ''} data-state="${state}"
    aria-label="${visited?'Пройдено · ':''}${title} · Этап ${c+1}"
    style="left:${xRoute[c]}px;top:${yRoute[c][r]}px">${center}</${tag}>`
}

function showRoute(id) {
  const [now,chosen,options] = routeViews[id]
  const member = id === 'member'
  const numbers = chapters.map((n,c) =>
    `<span class="roman ${c <= now ? 'past' : ''} ${c === now ? 'current' : c === now+1 ? 'ahead' : ''}"
      style="left:${xRoute[c]}px">${n}</span>`).join('')
  const nodes = yRoute.flatMap((rows,c) => rows.map((_,r) => mapPoint(c,r,now,options))).join('')
  frame.innerHTML = `<section class="scene sky chart ${options.length===4?'dense':''}">
    ${heavens()}
    <header class="map-title">${compass()}<div>
      <div class="overline">Проклятое королевство</div><h1>Выбор маршрута</h1>
    </div></header>
    <div class="purse"><span>Общий кошелёк</span>${coins(36)}</div>
    ${numbers}${connections(now)}${nodes}
    <div class="route-bottom">
      <div class="summary" aria-live="polite"></div>
      <button class="choose"><kbd>Enter</kbd><span>Выбрать путь</span></button>
      <div class="inspection"></div>
    </div>
    <div class="map-keys">
      <span><kbd>Tab</kbd> Осмотреть узлы</span><span><kbd>Esc</kbd> Закрыть</span>
      <span class="role">${member ? 'Участник' : 'Лидер группы'} <i></i> Этап ${now+1} из 9</span>
    </div>
  </section>`
  const choices = [...frame.querySelectorAll('.available')]
  const button = frame.querySelector('.choose')
  const note = frame.querySelector('.inspection')
  const summary = frame.querySelector('.summary')
  let selected = choices[chosen], focus = selected, pinned = false
  function inspect(point) {
    const {state,kind,col} = point.dataset
    const pick = state === 'available'
    const [label,desc] = kind ? destinations[kind] : nodeInfo[state]
    const active = pick ? point : selected
    focus = point
    choices.forEach(n => {
      n.classList.toggle('selected', n === active)
      n.setAttribute('aria-pressed',String(n === selected && pinned))
    })
    frame.querySelectorAll('[data-to]').forEach(path =>
      path.classList.toggle('lit',path.dataset.to === active.dataset.row))
    const art = kind ? medal(kind, kind === 'king' ? 'thorns' : 'brass') : compass()
    const hint = state === 'walked' ? 'Пройдено · ' : state === 'end' ? 'Финал · ' : ''
    summary.innerHTML = `${art}<div><div class="caption"><h2>${label}</h2>
      <span class="overline">${hint}Этап ${Number(col)+1} / 9</span></div>
      <p>${desc}</p></div>`
    button.hidden = member || !pick
    const chosenHere = pinned && point === selected
    button.querySelector('span').textContent = chosenHere ? 'Путь выбран' : 'Выбрать путь'
    button.setAttribute('aria-pressed',String(chosenHere))
    note.hidden = !button.hidden
    note.textContent = member ? 'Путь выбирает Runa' : state === 'end' ? 'Финальная точка' : 'Осмотр маршрута'
  }
  function choose(point) {
    if (member || point.dataset.state !== 'available') return
    pinned = !pinned || selected !== point
    selected = pinned ? point : choices[chosen]
    inspect(selected)
  }
  for (const point of frame.querySelectorAll('.point')) {
    point.onpointerenter = () => inspect(point)
    point.onpointerleave = () => inspect(document.activeElement.closest('.point') || selected)
    point.onfocus = () => inspect(point)
    point.onblur = () => inspect(selected)
    point.onclick = () => choose(point)
  }
  button.onclick = () => choose(selected)
  inspect(selected)
  return {
    key(e) {
      if (e.key === 'Enter' && !e.target.closest('button,a,select')) choose(focus)
      else if (e.key === 'Escape' && (pinned || focus !== choices[chosen])) {
        pinned = false
        selected = choices[chosen]
        document.activeElement.blur()
        inspect(selected)
      } else return false
      return true
    }
  }
}

function showAtlas() {
  frame.innerHTML = `<section class="scene sky atlas">
    ${heavens()}
    <header><span class="overline">Проклятое королевство</span>
      <h1>Узлы маршрута</h1>
    </header>
    <div class="collection">
      ${nodeAtlas.map(([id]) => `<button data-entry="${id}">
        ${medal(id,id==='king' ? 'thorns' : 'brass')}
        <strong>${destinations[id][0]}</strong>
      </button>`).join('')}
    </div>
    <dialog aria-labelledby="enlarged-name">
      <button class="close" aria-label="Закрыть">×</button>
      <button class="step previous" aria-label="Предыдущий рисунок">‹</button>
      <button class="step next" aria-label="Следующий рисунок">›</button>
      <div class="enlarged" aria-live="polite"></div>
    </dialog>
  </section>`
  const dialog = frame.querySelector('dialog')
  const entries = [...frame.querySelectorAll('[data-entry]')]
  let current = 0
  function zoom(index) {
    current = (index + entries.length) % entries.length
    const id = entries[current].dataset.entry
    const [name,desc] = destinations[id]
    dialog.querySelector('.enlarged').innerHTML = `${medal(id,id==='king'?'thorns':'brass')}
      <h2 id="enlarged-name">${name}</h2><p>${desc}</p>`
  }
  entries.forEach((entry,index) => {
    entry.onclick = () => {
      zoom(index)
      dialog.showModal()
    }
  })
  dialog.querySelector('.previous').onclick = () => zoom(current - 1)
  dialog.querySelector('.next').onclick = () => zoom(current + 1)
  dialog.onkeydown = e => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault()
      zoom(current + (e.key === 'ArrowRight' ? 1 : -1))
    }
  }
  dialog.onclose = () => {
    if (dialog.isConnected) entries[current].focus({preventScroll:true})
  }
  dialog.onclick = e => {
    if (e.target === dialog || e.target.closest('.close')) dialog.close()
  }
  return {dispose(){dialog.close()}}
}
