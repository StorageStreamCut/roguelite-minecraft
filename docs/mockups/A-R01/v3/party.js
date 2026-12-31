/* Срезы общей группы. Выбранный пример можно в любой момент открыть заново. */
function showParty(state,role) {
  const member = state === 'member'
  const self = member ? 'Orin' : 'Runa'
  const modes = ['Обычная','Высокая','Кошмар']
  let mode = 0, picking, invited = state === 'invites', directory = invited
  let names = ['solo','invites'].includes(state) ? [self] : ['Runa','Bran','Silas','Orin']
  const roles = Object.fromEntries(heroes.map(h => [h.user,h]))
  if (state === 'solo') roles[self] = heroes.find(h => h.id === role) || roles[self]
  const ready = new Set(state === 'ready' ? names : names.filter(n => n !== 'Orin' && state !== 'solo'))
  const waiting = new Set(state === 'invites' ? ['Aster'] : [])
  const disconnected = state === 'offline' ? 'Silas' : ''
  if (disconnected) ready.delete(disconnected)
  let leader = names[0]
  function rosterRow(name) {
    const hero = roles[name]
    const noSignal = name === disconnected
    const checked = ready.has(name)
    return `<li class="companion ${name === self ? 'own' : ''} ${noSignal ? 'absent' : ''}">
      ${face(hero)}
      <div>
        <span class="identity">${name}${name === leader ? icon('crown',30) : ''}
          ${name === self ? '<small>Вы</small>' : ''}</span>
        <span class="vocation">${smallArt(hero.id)}${hero.name}</span>
      </div>
      <span class="availability ${noSignal ? 'bad' : checked ? 'good' : ''}">
        ${icon(noSignal ? 'warning' : checked ? 'tick' : 'sand',24)}
        ${noSignal ? 'Нет связи' : checked ? 'Готов' : 'Не готов'}
      </span>
    </li>`
  }
  function showRoster(focus) {
    picking = undefined
    directory = false
    const owner = self === leader
    const all = names.every(n => ready.has(n))
    const me = ready.has(self)
    const absent = names.includes(disconnected)
    const first = names.find(n => !ready.has(n))
    const headline = absent ? 'Нет связи' : all ? 'Все готовы' : 'Ждём готовности'
    const hint = absent ? `Ждём, пока ${disconnected} вернётся в группу.`
      : !me ? 'Подтвердите готовность к забегу.'
      : !owner ? `Забег у портала начинает ${leader}.`
      : all ? 'Портал перенесёт всю группу на первый этап.' : `${first} ещё не подтвердил готовность.`
    frame.innerHTML = `<section class="scene sky menu company">
      ${menuTitle('banner','Последняя цитадель','Сбор группы')}
      <div class="roll" data-zone="Класс, лидер и готовность">
        <div class="bill overline"><span>Состав · ${names.length} / 4</span><span>Готовы · ${ready.size} / ${names.length}</span></div>
        <ul>${names.map(rosterRow).join('')}
          ${names.length === 1 ? `<li class="empty-row">${icon('group',42)}
            <p>Можно отправиться в одиночку<br>или пригласить до трёх союзников.</p></li>` : ''}
        </ul>
        <div class="roll-actions">
          ${menuButton('players',icon('group',26)+'Игроки')}
          ${menuButton('classes',icon('crest',26)+'Сменить класс')}
        </div>
      </div>
      <div class="kingdom" data-zone="Мир и сложность">
        <div class="overline">Мир забега</div><h2>Проклятое королевство</h2>
        <div class="bill level"><span>Сложность</span>
          ${owner ? `<div class="stepper">
            ${menuButton('prev','<span class="sr">Предыдущая сложность</span>','arrow prev')}
            <b aria-live="polite">${modes[mode]}</b>
            ${menuButton('next','<span class="sr">Следующая сложность</span>','arrow next')}
          </div>` : `<span>${icon('lock',24)} ${modes[mode]}</span>`}
        </div>
        <p>${owner ? 'Смена сложности сбросит готовность всех игроков.' : `Сложность выбирает лидер группы · ${leader}`}</p>
      </div>
      <div class="muster" data-zone="Личная готовность и запуск">
        <div class="message">
          ${icon(absent ? 'warning' : all ? 'tick' : 'sand',42)}
          <div><h2>${headline}</h2><p>${hint}</p></div>
        </div>
        ${menuButton('ready',me ? 'Снять готовность' : icon('tick',26)+'Я готов',me ? 'minor' : 'choose')}
        ${owner ? menuButton('start',(all ? '<kbd>Enter</kbd>' : icon('lock',24))+'Начать забег','choose',!all) : ''}
      </div>
      ${menuKeys([['Tab','Перейти'],['Esc','Закрыть']],
        `${names.length > 1 ? menuButton('leave','Выйти из группы','text-action')+'<i></i>' : ''}
          ${menuButton('exit','В свой мир','text-action')}`)}
    </section>`
    listen('players',() => showDirectory())
    listen('classes',() => {
      picking = showClasses(roles[self].id, hero => {
        roles[self] = hero
        ready.delete(self)
        showRoster('ready')
        say(`${hero.name}. Подтвердите готовность.`)
      },() => showRoster('classes'))
    })
    for (const [id,delta] of [['next',1],['prev',-1]]) listen(id,() => {
      mode = (mode + delta + modes.length) % modes.length
      ready.clear()
      showRoster(id)
      say(`Сложность · ${modes[mode]}. Готовность сброшена.`)
    })
    listen('ready',() => {
      if (me) ready.delete(self)
      else ready.add(self)
      showRoster('ready')
      say(me ? 'Готовность снята' : 'Вы готовы')
    })
    listen('start',() => menuDialog({mark:medal('banner'),title:'Группа у портала',
      body:'<p>Все готовы к первому этапу. Здесь заканчивается макет запуска.</p>',back:'К группе'}))
    listen('leave',() => menuDialog({title:'Выйти из группы?',body:'<p>Вы останетесь в цитадели.</p>',
      accept:'Выйти',proceed:() => {
        names = [self]
        leader = self
        ready.clear()
        waiting.clear()
        showRoster('players')
      }}))
    listen('exit',() => menuDialog({title:'Возвращение в свой мир',
      body:'<p>При выходе из цитадели ваш инвентарь восстановится.</p>',back:'К макету'}))
    if (focus) menuFocus(focus)
  }

  function showDirectory(focus) {
    directory = true
    const available = ['Bran','Mora','Aster'].filter(n => !names.includes(n))
    const rows = available.map(n => {
      const offer = n === 'Bran' && invited
      const sent = waiting.has(n)
      const blocked = leader !== self || names.length === 4
      const copy = offer ? 'Приглашает вас в группу' : sent ? 'Приглашение отправлено' : 'В цитадели'
      const label = offer ? 'Принять' : sent ? 'Ждём ответа' : 'Пригласить'
      return `<li>${icon(offer ? 'crown' : sent ? 'sand' : 'group',34)}
        <div><h2>${n}</h2><p>${copy}</p></div>
        ${menuButton(n,label,offer ? 'choose' : 'minor',sent || blocked)}</li>`
    })
    frame.innerHTML = `<section class="scene sky menu company">
      ${menuTitle('banner','Последняя цитадель','Игроки в цитадели')}
      <div class="invites" data-zone="Входящие и отправленные приглашения">
        <div class="overline">Ваша группа · ${names.length} / 4</div>
        <ul>${rows.join('')}</ul>
        <p>${names.length === 4 ? 'В группе уже четыре игрока.' : leader !== self ?
          'Только лидер приглашает игроков.' : 'Чтобы присоединиться к другой группе, нужно быть одному.'}</p>
        ${menuButton('back','К группе')}
      </div>
      ${menuKeys([['Tab','Перейти'],['Enter','Выбрать'],['Esc','К группе']],self)}
    </section>`
    listen('back',() => showRoster('players'))
    for (const n of available) listen(n,() => {
      if (n === 'Bran' && invited) {
        invited = false
        leader = n
        names = [n,self]
        ready.clear()
        waiting.clear()
        showRoster('ready')
        say('Вы в группе Bran')
      } else {
        waiting.add(n)
        showDirectory('back')
        say(`Приглашение для ${n} отправлено`)
      }
    })
    if (focus) menuFocus(focus)
  }
  if (directory) showDirectory()
  else showRoster()
  return {key(e) {
    if (picking) return picking.key(e)
    if (frame.querySelector('.tucked')) return false
    if (e.key === 'Escape' && directory) showRoster('players')
    else if (e.key === 'Escape') foldMenu('banner','Вернуться к группе','G')
    else if (e.key === 'Enter' && !directory && (e.target === frame || e.target === document.body) && !e.repeat) {
      const start = frame.querySelector('[data-act=start]:enabled')
      if (start) start.click()
      else if (!ready.has(self)) frame.querySelector('[data-act=ready]').click()
    } else return false
    return true
  }}
}
