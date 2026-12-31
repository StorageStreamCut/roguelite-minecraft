/* Кадр CitadelFull из V2. Числа поверх него — пример интерфейса, без чтения клиента. */
function hpBar(value, boss = false) {
  return `<span class="hp" aria-hidden="true">
    <i style="width:${value}%"></i>
    ${boss ? '<b style="left:35%"></b><b style="left:70%"></b>' : ''}
  </span>`
}

function partyLine(index, hp, state = 'alive') {
  const hero = heroes[index]
  const status = {fallen:'Погиб', reviving:'Возвращается'}[state]
  return `<li class="${index ? 'friend' : 'hero'} ${state}">
    <span class="emblem" role="img" aria-label="${hero.name}" title="${hero.name}">${paint(hero.id)}</span>
    <div>
      <div class="bill"><b>${hero.user}</b>${status ? '' : `<span>${hp} <em>/ 20</em></span>`}</div>
      ${status ? `<span class="life">${status}</span>` : hpBar(hp * 5)}
      ${index ? '' : `<button class="passive" title="Эффекты (B)">
        <span>${paint('hard')}</span>Закалённый
        <i></i><span aria-label="Сила">${paint('strength')}</span>
        <span aria-label="Рваная рана">${paint('bleed')}</span>
      </button>`}
    </div>
  </li>`
}

function ability(index, key) {
  const [id, label, duration, effect] = heroes[0].skills[index]
  return `<button class="ability" data-skill="${id}" title="${label} · ${duration}. ${effect}"
      aria-label="${key} · ${label}">
    ${medal(id)}
    <i class="shade"></i>
    <svg class="coolArc" viewBox="0 0 100 100" aria-hidden="true">
      <circle cx="50" cy="50" r="46" pathLength="1" transform="rotate(-90 50 50)"/>
    </svg>
    <span class="seconds"></span><kbd>${key}</kbd>
  </button>`
}

function showCombat() {
  frame.innerHTML = `<section class="scene hud">
    <div class="capture" role="img" aria-label="Minecraft · бой в тронном зале, CitadelFull"></div>
    <div class="veil"></div>
    <ul class="party-hp">${[16,18,12,10].map((hp,i) => partyLine(i,hp)).join('')}</ul>
    <div class="boss-hp">
      <h2>Проклятый король</h2>${hpBar(86,true)}
      <p>Фаза I <i></i> Клинок &nbsp;1 / 3</p>
    </div>
    <div class="mission">
      <div class="bill"><span>Этап 9 / 9</span>${coins(80)}</div>
      <h2>Одолейте короля</h2>
    </div>
    <div class="weapons">
      <h2>Боевой топор</h2>
      <span class="slot spare" title="Меч и щит">${paint('sword_shield')}<kbd>R</kbd></span>
      <span class="slot active" title="Боевой топор">${paint('battle_axe')}<kbd>V</kbd></span>
    </div>
    <div class="abilities">${ability(0,'Z')}${ability(1,'X')}</div>
    <button class="info" aria-expanded="false" aria-controls="effects"><kbd>B</kbd>Эффекты</button>
    <aside id="effects" hidden>
      <h2>Эффекты</h2>
      ${[
        heroes[0].skills[2],
        ['strength','Сила','','Урон атак увеличен на 10% до конца забега.'],
        ['bleed','Рваная рана','','После критического удара враг трижды получает по 1,5 урона с интервалом 0,75 с.']
      ].map(([id,label,,desc]) => `<div><span>${paint(id)}</span><b>${label}</b><p>${desc}</p></div>`).join('')}
    </aside>
  </section>`
  controls.innerHTML = `<select aria-label="Состояние союзников" title="Состояние союзников">
      <option value="alive">Все в строю</option>
      <option value="fallen">Orin погиб</option>
      <option value="reviving">Orin возвращается</option>
    </select>
    <button id="compare" title="Исходный снимок (O)">Исходник</button>
    <button id="pause" title="Пауза, продолжение или повтор перезарядки"></button>`

  const hud = frame.querySelector('.hud')
  const compare = controls.querySelector('#compare')
  const pause = controls.querySelector('#pause')
  const allies = controls.querySelector('select')
  const info = hud.querySelector('.info')
  const effects = hud.querySelector('#effects')
  const skills = [...hud.querySelectorAll('.ability')].map((button,i) => ({
    button, text:button.querySelector('.seconds'), duration:parseInt(heroes[0].skills[i][2]),
    remaining:i === 0 ? 0 : 8.2
  }))
  let source = false
  let paused = exportView || matchMedia('(prefers-reduced-motion: reduce)').matches
  let animation, last

  function details(on) {
    effects.hidden = !on
    info.setAttribute('aria-expanded', String(on))
  }
  info.onclick = hud.querySelector('.passive').onclick = () => details(effects.hidden)
  allies.onchange = () => {
    hud.querySelector('.party-hp li:last-child').outerHTML = partyLine(3,10,allies.value)
    say(allies.selectedOptions[0].textContent)
  }
  compare.onclick = () => {
    source = !source
    hud.classList.toggle('original',source)
    compare.textContent = source ? 'К HUD' : 'Исходник'
    pause.hidden = allies.hidden = source
    refresh()
  }

  // Дуга и затемнение получают одно и то же дробное значение времени.
  function render(skill) {
    const {button,remaining,duration,text} = skill
    const tenths = Math.ceil(remaining * 10)
    if (skill.tenths !== tenths) {
      button.classList.toggle('cooling',remaining > 0)
      text.classList.toggle('long',tenths >= 100)
      text.textContent = tenths ? (tenths / 10).toFixed(1).replace('.',',') : ''
      skill.tenths = tenths
    }
    button.style.setProperty('--ready', 1 - remaining / duration)
  }
  function tick(now) {
    const elapsed = Math.max(0,now - last) / 1000
    last = now
    for (const skill of skills) {
      if (skill.remaining > 0) {
        skill.remaining = Math.max(0,skill.remaining - elapsed)
        render(skill)
      }
    }
    if (skills.some(s => s.remaining)) animation = requestAnimationFrame(tick)
    else pause.textContent = 'Повторить'
  }
  function refresh() {
    cancelAnimationFrame(animation)
    last = performance.now()
    skills.forEach(render)
    const active = skills.some(s => s.remaining)
    pause.textContent = !active ? 'Повторить' : paused ? 'Пуск' : 'Пауза'
    if (!source && !paused && active) animation = requestAnimationFrame(tick)
  }
  function replay(skill, seconds = skill.duration) {
    skill.remaining = seconds
    paused = false
    refresh()
  }
  pause.onclick = () => {
    if (!skills.some(s => s.remaining)) replay(skills[1],8.2)
    else { paused = !paused; refresh() }
  }
  skills.forEach(skill => { skill.button.onclick = () => replay(skill) })
  refresh()
  return {
    key(e) {
      if (e.repeat) return false
      if (e.code === 'KeyO') compare.click()
      else if (e.key === 'Escape' && source) compare.click()
      else if (source) return false
      else if (e.code === 'KeyB') info.click()
      else if (e.key === 'Escape' && !effects.hidden) details(false)
      else if (e.code === 'KeyZ' || e.code === 'KeyX') replay(skills[e.code === 'KeyZ' ? 0 : 1])
      else return false
      return true
    },
    dispose() { cancelAnimationFrame(animation) }
  }
}
