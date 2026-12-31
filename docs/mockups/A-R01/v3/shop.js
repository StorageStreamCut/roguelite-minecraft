/* Сценарии лавки. Деньги и ответы здесь демонстрационные, только в памяти кадра. */
function showShop(state) {
  const weapons = [
    {id:'arbalest',name:'Арбалет',price:18,copy:'Одиночный мощный выстрел.',damage:17,range:36,delay:'1,15'},
    {id:'swift_bow',name:'Скорострельный лук',price:20,copy:'Быстрые серии на близкой дистанции.',damage:3,range:20,delay:'0,2'}
  ]
  const dead = (state === 'revive' ? [2,3] : state === 'poor' ? [] : [3]).map(i => ({
    id:heroes[i].id,name:heroes[i].user,hero:heroes[i],price:15
  }))
  const owner = state !== 'member'
  let balance = state === 'poor' ? 19 : state === 'stale' ? 16 : 36
  let stock = [...weapons,...dead], current, picker, feedback
  const mark = item => item.hero ? face(item.hero) : smallArt(item.id)

  function list(title, items) {
    if (!items.length) return ''
    return `<div class="stock">
      <div class="overline">${title}</div>
      ${items.map(item => `<button data-pick="${item.id}" class="lot ${item.price > balance ? 'short' : ''}">
        ${mark(item)}
        <span class="product">${item.name}${item.hero ? `<small>${item.hero.name}</small>` : ''}</span>
        ${item.price > balance ? icon('lock',22) : ''}${coinCount(item.price)}
      </button>`).join('')}
    </div>`
  }
  function detail(id) {
    current = stock.find(item => item.id === id)
    const {name,price,hero,damage,range,delay,copy} = current
    const action = hero ? 'Возродить '+name : 'Купить'
    const left = balance-price
    const stats = hero ? [['Здоровье при возврате','50%']] :
      [['Урон',damage],['Дальность',range+' блоков'],['Между выстрелами',delay+' с']]
    const text = hero ? 'Вернётся к группе со снаряжением и усилениями.' : copy
    const remaining = left >= 0 ? `Останется у группы ${coinCount(left)}` :
      `${icon('lock',22)} Не хватает ${coinCount(-left)}`
    const alert = feedback || (state === 'stale' && id === 'arbalest'
      ? `<div class="alert bad">${icon('warning',24)}<span>Баланс изменился · 36 → 16<br>За арбалет монеты не списаны.</span></div>` : '')
    frame.querySelector('.inspector').innerHTML = `
      <div class="specimen ${hero ? 'returning' : ''}">${mark(current)}</div>
      <div class="overline">${hero ? 'Возрождение · '+hero.name : 'Оружие · Следопыт'}</div>
      <h2>${name}</h2><p>${text}</p>
      <div class="attributes">${stats.map(([label,value]) =>
        `<div class="bill"><span>${label}</span><b>${value}</b></div>`).join('')}</div>
      ${alert}
      <div class="price">
        <div class="bill ${left < 0 ? 'bad' : ''}">${remaining}</div>
        ${menuButton('buy',`${left < 0 ? icon('lock',24) : '<kbd>Enter</kbd>'}
          ${action} ${coinCount(price)}`,'choose',left < 0)}
      </div>`
    listen('buy',confirmPurchase)
  }

  function confirmPurchase() {
    const item = current
    if (!item || balance < item.price) return
    const revive = Boolean(item.hero)
    const action = revive ? 'Возродить' : 'Купить'
    const label = revive ? item.name : item.name.toLowerCase()
    menuDialog({mark:mark(item),title:`${action} ${label}?`,
      body:`<p>Общий кошелёк</p>
        <div class="equation">${coinCount(balance)} − ${coinCount(item.price)} = ${coinCount(balance-item.price)}</div>
        <p>${revive ? `${item.name} вернётся с 50% здоровья.` : 'Оружие получит ваш Следопыт.'}</p>`,
      accept:action,proceed:() => {
        balance -= item.price
        stock = stock.filter(o => o !== item)
        const message = revive ? `${item.name} возвращается · 50% здоровья` : `Куплено · ${item.name}`
        feedback = `<div class="alert good">${icon('tick',26)}${message}</div>`
        draw(stock[0]?.id)
        say(message)
        frame.querySelector('[data-pick]')?.focus({preventScroll:true})
      }})
  }
  function draw(initial) {
    frame.innerHTML = `<section class="scene sky menu exchange">
      <div class="trader"></div>
      ${menuTitle('merchant','Проклятое королевство','Торговец')}
      <div class="purse" data-zone="Кошелёк группы"><span>Общий кошелёк</span>${coins(balance)}</div>
      <div class="shelves" data-zone="Предложения и адресаты">
        ${list('Оружие следопыта',stock.filter(item => !item.hero))}
        ${list('Возродить союзника',stock.filter(item => item.hero))}
      </div>
      <div class="checkout" data-zone="Только для лидера">
        ${owner ? menuButton('finish',icon('crown',28)+'Завершить покупки') : ''}
        <p>${owner ? 'Порталы откроются для всей группы.' : 'Только лидер завершает покупки.'}</p>
      </div>
      <div class="inspector" data-zone="Параметры, остаток и оплата" aria-live="polite"></div>
      ${menuKeys([...(stock.length ? [['Tab','Осмотреть']] : []),['Esc','Закрыть']],
        `${owner ? 'Лидер группы' : 'Участник'} <i></i> Этап 5 из 9`)}
    </section>`
    if (stock.length) picker = bindSelection(initial,detail)
    else {
      picker = undefined
      frame.querySelector('.inspector').innerHTML = `<div class="empty-shop">
        ${feedback}<p>Больше нет предложений.</p></div>`
    }
    listen('finish',() => menuDialog({mark:medal('merchant'),title:'Завершить покупки?',
      body:'<p>Порталы откроются для всей группы.<br>Вернуться к торговцу будет нельзя.</p>',
      accept:'К порталам',proceed:() => { location.hash = 'map/later' }}))
  }

  draw(state === 'revive' ? 'priest' : state === 'poor' ? 'swift_bow' : 'arbalest')
  if (state === 'confirm') confirmPurchase()
  return {key(e) {
    if (frame.querySelector('.tucked')) return false
    if (e.key === 'Escape') {
      foldMenu('merchant','Вернуться к торговцу','Enter')
      return true
    }
    if (!picker) return false
    if (e.target.closest('[data-pick]') && ['ArrowDown','ArrowUp'].includes(e.key)) {
      picker.step(e.key === 'ArrowDown' ? 1 : -1)
      return true
    }
    return picker.key(e,'buy')
  }}
}
