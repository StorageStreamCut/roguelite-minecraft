/* Общие элементы четырёх меню. Здесь нет клиента Minecraft и команд серверу. */
function menuTitle(mark, context, title) {
  return `<header class="map-title">${medal(mark,'compass')}
    <div><div class="overline">${context}</div><h1>${title}</h1></div>
  </header>`
}

function menuKeys(keys, note) {
  return `<footer class="map-keys">
    ${keys.map(([key,label]) => `<span><kbd>${key}</kbd>${label}</span>`).join('')}
    <span class="role">${note}</span>
  </footer>`
}

function menuButton(id, label, style = 'minor', disabled = false) {
  return `<button type="button" class="${style}" data-act="${id}" ${disabled ? 'disabled' : ''}>${label}</button>`
}

function listen(id, handler) {
  const button = frame.querySelector(`[data-act="${id}"]`)
  if (button) button.onclick = handler
}

function menuFocus(id) {
  frame.querySelector(`[data-act="${id}"]`)?.focus({preventScroll:true})
}

function coinCount(value) {
  return `<span class="money"><i>${paint('coin')}</i>${value}</span>`
}

function smallArt(name) {
  return `<span class="miniature">${paint(name)}</span>`
}

function face(hero, rim = 'brass') {
  return `<span class="medal face" aria-hidden="true">
    <i class="picture"><i class="portrait" style="--column:${heroes.indexOf(hero)}"></i></i>
    ${paint(rim)}
  </span>`
}

function bindSelection(initial, change) {
  const items = [...frame.querySelectorAll('[data-pick]')]
  let chosen
  function select(button) {
    if (chosen === button) return
    chosen = button
    for (const item of items) item.setAttribute('aria-pressed',String(item === chosen))
    change(button.dataset.pick)
  }
  for (const button of items) {
    button.onfocus = button.onclick = () => select(button)
  }
  select(items.find(el => el.dataset.pick === initial) || items[0])
  return {
    step(offset) {
      items[(items.indexOf(chosen) + offset + items.length) % items.length].focus({preventScroll:true})
    },
    key(e,action) {
      if (e.key === 'Enter' && (e.target.closest('[data-pick]') || e.target === frame || e.target === document.body)) {
        if (!e.repeat) frame.querySelector(`[data-act="${action}"]`)?.click()
        return true
      }
      return false
    }
  }
}

// Вне Minecraft закрытое меню можно вернуть к тому же примеру.
function foldMenu(mark, label, key) {
  const scene = frame.querySelector('.scene')
  const previous = document.activeElement
  const curtain = document.createElement('div')
  curtain.className = 'tucked sky'
  curtain.innerHTML = medal(mark) + menuButton('return',`<kbd>${key}</kbd> ${label}`,'choose')
  curtain.querySelector('button').dataset.zone = 'Вернуться к примеру'
  scene.inert = true
  frame.append(curtain)
  listen('return',() => {
    curtain.remove()
    scene.inert = false
    const target = previous?.isConnected && scene.contains(previous) ? previous : frame
    target.focus({preventScroll:true})
  })
  curtain.onkeydown = e => {
    if (e.key === 'Escape' || (key === 'G' && e.code === 'KeyG')) {
      e.preventDefault()
      e.stopPropagation()
      curtain.querySelector('button').click()
    }
  }
  menuFocus('return')
}

/* Подтверждение поверх кадра. Фон и его действия не получают ввод. */
function menuDialog({mark, title, body, accept, proceed, back = 'Отмена'}) {
  const previous = document.activeElement
  const scene = frame.querySelector('.scene')
  scene.inert = true
  const layer = document.createElement('div')
  layer.className = 'curtain sky'
  layer.setAttribute('role','dialog')
  layer.setAttribute('aria-modal','true')
  layer.setAttribute('aria-labelledby','question')
  layer.innerHTML = `<div class="decision" data-zone="Ответ на действие">
    ${mark || ''}<h2 id="question">${title}</h2>${body}
    <div class="dialog-actions">${menuButton('cancel',`<kbd>Esc</kbd> ${back}`)}
      ${accept ? menuButton('agree',`<kbd>Enter</kbd> ${accept}`,'choose') : ''}</div>
  </div>`
  frame.append(layer)
  function close() {
    layer.remove()
    scene.inert = false
    if (previous?.isConnected) previous.focus({preventScroll:true})
  }
  listen('cancel',close)
  listen('agree',() => { close(); proceed() })
  const actions = [...layer.querySelectorAll('button')]
  layer.onkeydown = e => {
    if (e.key === 'Escape') close()
    else if (e.key === 'Tab') {
      actions.find(button => button !== document.activeElement)?.focus({preventScroll:true})
    } else if (!(e.repeat && ['Enter',' '].includes(e.key))) return
    e.preventDefault()
    e.stopPropagation()
  }
  actions.at(-1).focus({preventScroll:true})
}
