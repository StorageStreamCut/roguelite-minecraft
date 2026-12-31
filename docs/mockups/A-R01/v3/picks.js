/* Каталог героев, описания и разрешённые сочетания взяты из boards.js. */
function showClasses(state, onChoose, onBack) {
  const cards = heroes.map((h,i) => `<button data-pick="${h.id}" class="champion">
    <i class="portrait" aria-hidden="true" style="--column:${i}"></i>
    <span class="hero-caption">${smallArt(h.id)}
      <span><b>${h.name}</b><span>${h.role}</span></span>
    </span>
  </button>`).join('')
  frame.innerHTML = `<section class="scene sky menu barracks">
    ${heavens()}
    <header class="center-title"><div class="overline">Казармы · Последняя цитадель</div>
      <h1>Выбор класса</h1></header>
    <div class="champions" data-zone="Четыре класса и их роли">${cards}</div>
    <div class="ability-row" data-zone="Два умения и пассивная способность" aria-live="polite"></div>
    <div class="menu-base" data-zone="Стартовый комплект и подтверждение">
      <div class="starter"></div>
      ${menuButton('pick','<kbd>Enter</kbd> Выбрать класс','choose')}
    </div>
    ${menuKeys([['Tab','Сравнить классы'],['Esc','К группе']],'Класс сохраняется до конца забега')}
  </section>`
  let selected
  const picker = bindSelection(state, id => {
    selected = heroes.find(h => h.id === id)
    if (!onChoose) {
      controls.querySelector('select').value = id
      example = id
    }
    frame.querySelector('.ability-row').innerHTML = selected.skills.map(([name,title,delay,copy],i) =>
      `<div class="talent">
        ${medal(name)}
        <div><div class="skill-name"><b>${title}</b>
          ${delay ? `<kbd>${i ? 'X' : 'Z'}</kbd>${delay}` : '<small>Пассивная</small>'}
        </div><p>${copy}</p></div>
      </div>`).join('')
    frame.querySelector('.starter').innerHTML = `${smallArt(selected.id)}
      <div><div class="overline">На старте</div><h2>${selected.gear}</h2></div>`
  })
  listen('pick',() => {
    if (onChoose) onChoose(selected)
    else menuDialog({mark:smallArt(selected.id),title:`Ваш класс · ${selected.name}`,
      body:`<p>Готовность снята. В начале забега вы получите ${selected.gear.toLowerCase()}.</p>`,
      back:'Сравнить',accept:'К группе',proceed:() => { location.hash = 'party/solo/' + selected.id }})
  })
  return {key(e) {
    if (e.key === 'Escape') {
      if (onBack) onBack()
      else location.hash = 'party'
    } else if (['ArrowLeft','ArrowRight'].includes(e.key)) picker.step(e.key === 'ArrowLeft' ? -1 : 1)
    else return picker.key(e,'pick')
    return true
  }}
}

function giftImage(id) {
  return {strength:'might', bleed:'wound'}[id] || id
}

function giftCard(id) {
  const [name,kind,copy,limit,grade] = giftBook[id]
  const [rarity,n] = ranks[grade]
  const mark = giftImage(id)
  return `<button class="treasure tier-${grade}" data-pick="${id}">
    <span class="trophy">${medal(mark)}</span>
    <span class="quality"><i aria-hidden="true">${'<b></b>'.repeat(n)}</i>${rarity}</span>
    <b class="treasure-name">${name}</b>
    <span class="benefit">${copy.replace('3 × 1,5','3 × 1,5')}</span>
    <span class="term"><span>${kind}</span>${limit}</span>
  </button>`
}

function showRewards(state) {
  const expired = state === 'expired'
  const [chest,credit,items] = offerings[expired ? 'last' : state]
  const single = items.length === 1
  const chestMark = ['bronze','silver'].includes(state) ? state : 'gold'
  let chosen, accepted
  const timer = expired ? '00' : single ? '04' : '23'
  frame.innerHTML = `<section class="scene sky menu vault">
    ${heavens()}
    <header class="center-title">
      <div class="overline">${chest} сундук · Личная награда</div>
      <h1>${expired ? 'Время вышло' : single ? 'Ваша награда' : 'Выберите награду'}</h1>
    </header>
    <div class="income" data-zone="Общее начисление">${medal(chestMark)}
      <div>${coinCount('+'+credit)}<span>В общий кошелёк</span></div></div>
    <div class="countdown ${single ? 'bad' : ''}" data-zone="Осталось времени">
      ${smallArt('glass')} 00:${timer}
    </div>
    <div class="treasures-row" data-zone="Эффект, редкость и ограничение">
      ${expired ? '' : items.map(giftCard).join('')}
    </div>
    <div class="menu-base" data-zone="Личное решение">
      <div class="award-copy"></div>
      ${menuButton('take','<kbd>Enter</kbd> Принять награду','choose')}
    </div>
    ${menuKeys([...(items.length > 1 ? [['Tab','Сравнить награды']] : []),['Esc','Закрыть']],
      '<kbd>G</kbd> Вернуться к выбору, пока есть время')}
  </section>`
  const scene = frame.querySelector('.vault')
  const row = scene.querySelector('.treasures-row')
  const title = scene.querySelector('h1')
  const take = scene.querySelector('[data-act=take]')
  const detail = scene.querySelector('.award-copy')
  const keys = scene.querySelector('footer')
  const time = scene.querySelector('.countdown')
  function result() {
    title.textContent = expired ? 'Время вышло' : 'Награда получена'
    const name = expired ? 'Выбор завершён' : giftBook[chosen][0]
    const copy = expired ? 'Личная награда не выбрана. Монеты остались у группы.' :
      'До конца забега · Следопыт'
    row.innerHTML = `<div class="claimed">${medal(expired ? chestMark : giftImage(chosen))}
      <h2>${name}</h2><p>${copy}</p></div>`
    row.dataset.zone = 'Итог личного выбора'
    take.parentElement.hidden = true
    time.hidden = !expired
    keys.innerHTML = '<span><kbd>Esc</kbd> К макету</span><span class="role">Проклятое королевство</span>'
  }
  if (expired) {
    result()
    return {key(e) {
      if (e.key !== 'Escape') return false
      location.hash = 'rewards/last'
      return true
    }}
  }
  const picker = bindSelection(items[items.length === 3 ? 1 : 0], id => {
    chosen = id
    detail.innerHTML = `${smallArt('ranger')}<div><div class="overline">${single ? 'Личная награда' : 'Одна на выбор'} · Следопыт</div>
      <h2>${id === 'order' ? 'Открытая реликвия на этот забег' : 'Усиление до конца забега'}</h2></div>`
  })
  listen('take',() => {
    if (accepted) return
    accepted = true
    result()
    say('Выбрано · '+giftBook[chosen][0])
  })
  return {key(e) {
    if (frame.querySelector('.tucked')) return false
    if (accepted) {
      if (e.key !== 'Escape') return false
      display()
    } else if (e.key === 'Escape') foldMenu(chestMark,'Вернуться к выбору','G')
    else if (['ArrowLeft','ArrowRight'].includes(e.key)) picker.step(e.key === 'ArrowLeft' ? -1 : 1)
    else return picker.key(e,'take')
    return true
  }}
}
