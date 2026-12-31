/* Неподвижные образцы A-R01. Данные нужны только для показа состояний.
   Меню внутри кадра не принимают ввод и не воспроизводят логику забега. */
const heroes = [
  {id:'warrior', name:'Воин', user:'Bran', role:'Ближний бой', gear:'Меч и щит',
    skills:[['horn','Таран','12 с','Рывок оглушает и отбрасывает врагов.'],
            ['shield','Бастион','25 с','На 5 с снижает урон и провоцирует врагов.'],
            ['swords','Закалённый','','Блок усиливает следующий удар.']]},
  {id:'ranger', name:'Следопыт', user:'Runa', role:'Дальний бой', gear:'Короткий лук и кинжал',
    skills:[['fan','Шквал стрел','10 с','Веер стрел пробивает врагов.'],
            ['wind','Ускользание','8 с','Перекат даёт краткую неуязвимость.'],
            ['target','Охотник','','Серия попаданий по одной цели повышает урон.']]},
  {id:'mage', name:'Маг', user:'Silas', role:'Контроль', gear:'Посох мага',
    skills:[['meteor','Метеор','15 с','Взрыв в точке прицела.'],
            ['snow','Ледяное кольцо','18 с','Замораживает врагов рядом.'],
            ['spark','Перегрузка','','Каждое третье попадание вызывает взрыв.']]},
  {id:'priest', name:'Жрец', user:'Orin', role:'Поддержка', gear:'Боевой жезл',
    skills:[['sun','Кара','10 с','Волна света бьёт врагов перед вами.'],
            ['spark','Освящение','30 с','Союзники в круге восстанавливают здоровье.'],
            ['soul','Благодать','','Добивание врага восстанавливает здоровье.']]}
]
const focusTip = `<i class="focusTip">${icon('star',18)}</i>`
const cash = (n, size=24) => `<span class="currency">${icon('coin',size)}${n}</span>`
const wallet = (n) => `<div class="wallet"><span class="eyebrow">Общий кошелёк</span>${cash(n)}</div>`
const heading = (mark, label, title) => `<div class="title">${seal(mark,88)}<div>
    <div class="eyebrow">${label}</div><h1>${title}</h1></div></div>`
const centered = (label, title) => `<div class="centerTitle">
    <div class="eyebrow">${label}</div><h1>${title}</h1>${rule(410)}</div>`

function action(label, state='', mark='') {
  return `<div class="action ${state}">${mark ? icon(mark,24) : ''}${label}</div>`
}
function footer(keys, note='') {
  return `<div class="footer">${keys.map(([key,label]) =>
    `<span><kbd>${key}</kbd>${label}</span>`).join('')}${note?`<span class="last">${note}</span>`:''}</div>`
}
function face(hero, size, state='') {
  return `<div class="face ${state}" style="--diam:${size}px">${portrait(hero)}
    ${state==='fallen'?icon('skull',size*.55):state==='reviving'?icon('soul',size*.56):''}</div>`
}
function health(width, ratio, extra='') {
  return `<div class="health ${extra}" style="width:${width}px"><i style="width:${ratio}%"></i></div>`
}
function ally(index, hp, state='') {
  const h=heroes[index]
  const tag=state==='fallen'?'Погиб':state==='reviving'?'Возвращается':''
  return `<div class="ally ${state}">${face(h.id,51,state)}
    <div><div class="paired ally-name">${h.user}${tag?'':`<span>${hp} / 20</span>`}</div>
    ${tag ? `<div class="life">${tag}</div>` : health(183,hp*5)}</div></div>`
}
function skill(symbol, key, time, fraction) {
  return `<div class="skill ${time?'waiting':'ready'}">
    ${orbit(104)}<div class="cap">${icon(symbol,60)}</div>
    ${time?`<div class="coolArc" style="--fill:${fraction}%"></div><strong>${time}<small> с</small></strong>`:''}
    <kbd>${key}</kbd></div>`
}
function combat(state) {
  const boss=state==='king', observer=state==='ghost', back=state==='return'
  const detailed=state==='effects'
  const own=observer?0:back?10:boss?5:16
  const portraitState=observer?'fallen':back?'reviving':''
  return `<section class="scene hud ${boss?'boss':''} ${observer?'spectator':''} ${back?'back':''}">
    <div class="vignette"></div>
    <div class="team">
      <div class="self">
        <div class="medal">${orbit(104)}${face('ranger',85,portraitState)}${icon('star',22)}</div>
        <div class="selfInfo">
          <div class="paired"><span class="player">Runa</span><span class="hpVal">${own} / 20</span></div>
          ${health(304,own*5, boss?'alert':'')}
          <div class="buffs">${observer?'Наблюдение':back?'Возвращение':
            `${icon('target',25)}<span>Охотник ×${boss?4:2}</span><b></b>${icon('spark',23)}<span>Сила</span>`}
          </div>
        </div>
      </div>
      <div class="allies">
        ${ally(0,boss?11:18)}${ally(2,boss?4:13)}
        ${boss?ally(3,10,'reviving'):observer||back?ally(3,9):ally(3,0,'fallen')}
      </div>
    </div>
    ${wallet(boss?82:36)}
    <div class="objective">
      <div class="eyebrow">Этап ${boss?'9':'4'} / 9</div>
      <div class="mission">${boss?'Одолейте короля':'Зачистка'}</div>
      ${boss?'':`<div class="counts">Враги &nbsp; 3 / 6<span></span>${icon('sand',20)} 02:41</div>`}
    </div>
    ${boss ? `<div class="kingBar">
      <div class="kingTitle">${icon('crown',39)} Проклятый король</div>
      <div class="kingRail">${health(580,55)}<b style="left:35%"></b><b style="left:70%"></b></div>
      <div class="phase">Фаза II &nbsp;·&nbsp; Королевская стража</div>
    </div>`:''}
    ${observer||back?`<div class="watch">
        ${icon(back?'soul':'eye',42)}
        <h2>${back?'Вы возвращаетесь':'Вы погибли'}</h2>${rule(335)}
        <p>${back?'Снаряжение и усиления сохранены.':'Вы наблюдаете за группой. Душа ждёт возрождения.'}</p>
      </div>`:`
      <div class="aim">${icon('pin',23)}</div>
      <div class="hands">
         <div class="equipment selected">${corners()}${gear('bow')}<kbd>R</kbd></div>
         <div class="equipment">${gear('dagger')}<kbd>V</kbd></div>
         <div class="activeWeapon">Короткий лук</div>
      </div>
      <div class="skills">
        ${skill('fan','Z',boss?'6,2':'',38)}${icon('star',18)}${skill('wind','X',boss?'':'3,2',60)}
      </div>
      ${detailed?`<aside class="effectsPanel">
        <div class="eyebrow labelLine">Активные эффекты</div>
        <div class="effectRow">${icon('target',31,'gold')}<div><h3>Охотник ×2</h3>
          <p>Серия попаданий по одной цели повышает урон.</p></div></div>
        <div class="effectRow">${icon('spark',31,'gold')}<div><h3>Сила</h3>
          <p>+10% к урону атак до конца забега.</p></div></div>
      </aside>`: ''}
      <div class="detailKey">${detailed?'Отпустите <kbd>B</kbd>':'<kbd>B</kbd> Эффекты'}</div>`}
  </section>`
}
/* Карта — нарисованная пластина, все позиции и связи расставлены вручную.
   Для пустых кругов здесь нет ни типа, ни содержимого. */
const atlas = [
  [442], [315,436,576], [294,401,550], [297,465,592],
  [289,426,582], [267,369,493,603], [305,454,577], [328,439,573], [421]
]
const links = [
  [[0,0],[0,1],[0,2]],
  [[0,0],[0,1],[1,1],[1,2],[2,2]],
  [[0,0],[1,0],[1,1],[2,1],[2,2]],
  [[0,0],[1,0],[1,1],[1,2],[2,2]],
  [[0,0],[0,1],[1,1],[1,2],[2,2],[2,3]],
  [[0,0],[1,0],[1,1],[2,1],[2,2],[3,2]],
  [[0,0],[0,1],[1,1],[2,1],[2,2]],
  [[0,0],[1,0],[2,0]]
]
const atlasX=[133,298,465,630,800,974,1143,1310,1467]
const venues=[
  ['chest','Золотой сундук','Личная награда на выбор'],
  ['scales','Торговец','Оружие класса и возрождение за монеты группы'],
  ['fire','Отдых','Безопасное восстановление здоровья']
]
function atlasOrbits() {
  const ticks=Array.from({length:180},(_,i)=>
    `<path d="M800 41v${i%5===0?14:6}" transform="rotate(${i*2} 800 425)"/>`).join('')
  return `<g stroke="#c6a463" stroke-width="1" opacity=".21" fill="none">
    <circle cx="800" cy="425" r="385"/><circle cx="800" cy="425" r="364"/>
    <circle cx="800" cy="425" r="278" stroke-dasharray="2 7"/>
    <circle cx="800" cy="425" r="262"/><circle cx="800" cy="425" r="180" stroke-dasharray="9 3 2 3"/>
    <ellipse cx="800" cy="425" rx="680" ry="265" transform="rotate(-12 800 425)"/>
    <ellipse cx="800" cy="425" rx="680" ry="265" transform="rotate(12 800 425)"/>
    <path d="M800 0V820M36 425H1564M415 40 1185 810M415 810 1185 40" stroke-dasharray="4 7"/>
    ${ticks}</g>`
}
function starDust() {
  const stars=Array.from({length:415},(_,i)=>{
    const x=(i*4957+i*i*109)%1600,y=(i*413+i*i*17)%790+15
    const radius=[.75,1,1.3,1.6][i%4]
    const flare=i%19===0 && y>208 && y<675 && x>30?`<path fill="#f3dea0" d="M${x} ${y-7}l1 6 6 1-6 1-1 6-1-6-6-1 6-1z"/>`:''
    return `<circle cx="${x}" cy="${y}" r="${radius}" fill="${i%3?'#d4e4eb':'#ffe0ae'}" opacity="${.16+i%7*.09}"/>${flare}`
  }).join('')
  return `<svg aria-hidden="true" class="dust" width="1600" height="900">${stars}</svg>`
}
function connections(choice) {
  const past=[0,0,1,1]
  function strand(c,i,j) {
    const x1=atlasX[c], y1=atlas[c][i], x2=atlasX[c+1], y2=atlas[c+1][j]
    const done=c<3 && i===past[c] && j===past[c+1]
    const open=c===3 && i===1
    const selected=open && j===choice
    const style=done?'walked':open?(selected?'lit':'next'):c<=3?'skipped':'unknown'
    const d=`M${x1} ${y1}L${x2} ${y2}`
    return `<path class="${style}" d="${d}"/>`
  }
  const lines=links.flatMap((group,c)=>group.map(([i,j])=>strand(c,i,j)))
  const bright=l=>l.includes('walked')||l.includes('lit')||l.includes('next')
  return `<svg class="connections" width="1600" height="900" stroke-linecap="round" fill="none" aria-hidden="true">
     ${atlasOrbits()}
     <g>${lines.filter(l=>!bright(l)).join('')}</g><g>${lines.filter(bright).join('')}</g></svg>`
}
function chart(state) {
  const watching=state==='member', choice=watching?0:state==='hover'?2:1
  const indices=['I','II','III','IV','V','VI','VII','VIII','IX']
  const numerals=atlasX.map((x,i)=>`<span class="numeral n${i}" style="left:${x}px">${indices[i]}</span>`).join('')
  const nodes=atlas.flatMap((col,c)=>col.map((y,r)=>{
    let style='',art=''
    if (c<3 && [0,0,1][c]===r) {
      style='passed';art=icon('star',32)
    } else if (c<4 && !(c===3 && r===1)) {
      style='faded'
    } else if (c===3) {
      style='current';art=`${orbit(90)}${icon('pin',46)}<span class="location">Вы здесь</span>`
    } else if (c===4) {
      const current=r===choice
      style='available '+(current?(state==='hover'?'pointer':'highlight'):'')
      art=`${current?orbit(98):''}${icon(venues[r][0],current?44:34)}${current&&state!=='hover'?focusTip:''}`
    } else if (c===8) {
      style='final';art=`${orbit(120,72)}${icon('crown',54)}<span class="location">Король</span>`
    } else style='hollow'
    return `<div class="node ${style}" style="left:${atlasX[c]}px;top:${y}px">${art}</div>`
  })).join('')
  const [mark,title,desc]=venues[choice]
  return `<section class="scene map">
    ${starDust()}${connections(choice)}
    ${heading('way','Проклятое королевство','Выбор маршрута') }
    ${wallet(36)}
    ${numerals}${nodes}
    ${state==='hover'?'<svg class="cursor" viewBox="0 0 28 35" aria-hidden="true"><path fill="#fff3cd" stroke="#181304" stroke-width="1.8" d="M3 3 25 21 15 22 22 32 17 34 10 24 3 31Z"/></svg>':''}
    <div class="routeCaption">
      <div class="routeDetail">${seal(mark,76)}<div>
        <div class="row"><h2>${title}</h2><span class="eyebrow">Этап 5 / 9</span></div>
        <p class="fine">${desc}</p>
      </div></div>
      <div class="routePick">${watching?
        `<div class="row cold">${icon('eye',32)} Маршрут выбирает лидер Runa</div>`:
        action('Выбрать путь','prime','pin')}</div>
    </div>
    ${footer([['Tab','Осмотреть узлы'],...(watching?[]:[['Enter','Подтвердить']]),['Esc','Закрыть']],
      `${icon(watching?'group':'crown',24,'gold')} ${watching?'Участник':'Лидер'} &nbsp;·&nbsp; Этап 4 из 9`)}
  </section>`
}
function party(state) {
  const member=state==='member', ready=state==='start'
  const personal=member?3:1
  const rows=[1,0,2,3].map(idx=>{
    const h=heroes[idx], ok=idx!==3||ready
    return `<div class="memberRow">
       ${face(h.id,70)}
       <div class="identity">
         <div class="row"><h3>${h.user}</h3>${idx===1?icon('crown',26,'gold'):''}
           ${personal===idx?'<span class="you">Вы</span>':''}</div>
         <p class="fine">${h.name}</p>
       </div>
       <span class="row ${ok?'good':'soft'}">${icon(ok?'tick':'sand',24)}${ok?'Готов':'Не готов'}</span>
    </div>`
  }).join('')
  return `<section class="scene party">
    ${heading('group','Последняя цитадель','Группа')}
    <div class="partyRole">${icon(member?'group':'crown',28)}${member?'Участник':'Лидер группы'} <span></span> ${heroes[personal].user}</div>
    <div class="roster">
      <div class="eyebrow paired"><span>Состав &nbsp;·&nbsp; 4 / 4</span><span>Готовы &nbsp; ${ready?'4':'3'} / 4</span></div>
      ${rows}
      <div class="rosterActions">
        ${action('Игроки','','group') }${action('Сменить класс','','crest') }
      </div>
    </div>
    <div class="journey">
      <div class="eyebrow labelLine">Мир забега</div>
      <div class="world">${corners()}<h2>Проклятое королевство</h2></div>
      <div class="difficulty">
        <div class="eyebrow">Сложность</div>
        <div class="setting ${!member&&!ready?'litRow':''}">
          ${member?icon('lock',22):'<i></i>'} Обычная ${member?'':'<i></i>'}
        </div>
      </div>
      <div class="fine">${member?'Сложность выбирает лидер группы.':'Смена сложности сбросит готовность группы.'}</div>
      <div class="readyActions">
        ${action(member?'Я готов':'Снять готовность',member?'prime':'',member?'tick':'')}
      </div>
    </div>
    <div class="portal">
       <div class="portalHint">
         ${seal(member?'group':ready?'crest':'sand',60)}
         <div><h3>${member?'Участие в забеге':ready?'Все готовы':'Ждём готовности'}</h3>
         <div class="fine">${member?'Подтвердите готовность. Забег начинает Runa.':ready?'Вся группа пройдёт через портал.':'Orin ещё не подтвердил готовность.'}</div></div>
       </div>
       ${member?'':action('Начать забег',ready?'prime':'disabled',ready?'pin':'lock')}
    </div>
    ${footer([['Tab','Перейти'],['Enter','Выбрать'],['Esc','Закрыть']],'<b>Выйти из группы</b><em></em><b>В свой мир</b>')}
  </section>`
}

function directory() {
  const people=[
    ['Bran','Приглашает вас в группу','Принять','prime'],
    ['Mora','В цитадели','Пригласить',''],
    ['Aster','Приглашение отправлено','Ждём ответа','disabled'],
  ]
  return `<section class="scene party directory">
    ${heading('group','Последняя цитадель','Игроки в цитадели')}
    <div class="partyRole">${icon('crown',28)} Ваша группа <span></span> 1 / 4</div>
    <div class="people">
      <div class="eyebrow labelLine">Приглашения и игроки</div>
      ${people.map(([name,detail,label,state])=>`<div class="person">
        ${seal(state==='prime'?'crown':state?'sand':'group',64)}
        <div><h3>${name}</h3><span class="fine">${detail}</span></div>
        ${action(label,state,state==='prime'?'tick':state?'sand':'plus')}
      </div>`).join('')}
      <div class="paired">${action('Обновить список') }${action('К группе') }</div>
    </div>
    ${footer([['Tab','Перейти'],['Enter','Выбрать'],['Esc','Закрыть']])}
  </section>`
}
function market(state) {
  const revive=state==='revive', poor=state==='poor', outdated=state==='stale'
  const confirm=state==='confirm'
  const money=poor?19:outdated?16:36
  const offers=[
    {label:'Арбалет',price:18,art:'crossbow'},
    {label:'Скорострельный лук',price:20,art:'bow'}
  ]
  const lost=[
    ...(revive?[{label:'Silas',role:'Маг',price:15,hero:'mage'}]:[]),
    {label:'Orin',role:'Жрец',price:15,hero:'priest'}
  ]
  const item=revive?lost[1]:poor?offers[1]:offers[0]
  function listing(o) {
    const locked=money<o.price
    const focused=o===item&&!outdated
    return `<div class="listing ${locked?'unavailable':''} ${focused?'litRow':''}">
      ${focused?icon('pin',22,'marker'):''}
      ${o.art?gear(o.art):face(o.hero,53)}
      <div class="itemLabel">${o.label}${o.role?`<span>${o.role}</span>`:''}</div>
      ${locked?icon('lock',22,'lockIcon'):''}${cash(o.price)}
    </div>`
  }
  const stat=(label,value)=>`<div class="paired"><span>${label}</span><b>${value}</b></div>`
  const available=money>=item.price
  const target=revive?'Возродить Orin':'Купить'
  const inspector=`<div class="itemPreview ${revive?'revival':''}">
      <div class="specimen">
        ${orbit(226,96)}${revive?face('priest',168):gear(item.art)}
        ${revive?icon('soul',60,'soulMark'):''}
      </div>
      <div class="eyebrow">${revive?'Возрождение · Жрец':'Оружие · Следопыт'}</div>
      <h2>${item.label}</h2>
      <div class="itemText">${revive?'Вернётся к группе со снаряжением и усилениями.':
        poor?'Быстрые серии на короткой дистанции.':'Один мощный выстрел за нажатие.'}</div>
      <div class="stats">
        ${revive?stat('Здоровье при возврате','50%'):
        stat('Урон',poor?'3':'17')+stat('Дальность',poor?'20 блоков':'36 блоков')+
          stat('Интервал выстрелов',poor?'0,2 с':'1,15 с')}
      </div>
      <div class="pay">
        ${available?`<div class="paired"><span>После списания</span>${cash(money-item.price)}</div>`:
          `<div class="notice bad">${icon('warning',24)} Не хватает одной монеты</div>`}
        ${action(target+' &nbsp;·&nbsp; '+cash(item.price),available?'prime':'disabled',available?'':'lock')}
      </div>
    </div>`
  const error=`<div class="tradeError">${seal('warning',88)}
    <div class="eyebrow">Покупка отменена</div><h2>Баланс изменился</h2>${rule(290)}
    <p>В общем кошельке осталось 16 монет. Для покупки арбалета нужны 18.</p>
    <p class="fine">Монеты за арбалет не списаны. Выберите товар заново.</p>
  </div>`
  const consent=`<div class="veil">
    <div class="receipt">${corners()}${seal('scales',78)}<div class="eyebrow">Общий кошелёк</div>
      <h2>Купить арбалет?</h2>
      <div class="receiptNumbers">${cash(36,33)} <span>−</span> ${cash(18,33)} <span>=</span> ${cash(18,33)}</div>
      <p>У группы останется 18 монет.</p>
      <div class="paired">${action('<kbd>Esc</kbd> Отмена') }${action('<kbd>Enter</kbd> Купить','prime') }</div>
    </div>
  </div>`
  return `<section class="scene merchant">
    <div class="stall"></div>
    ${heading('scales','Проклятое королевство','Торговец') }${wallet(money)}
    <div class="wares">
      <div class="eyebrow labelLine">Оружие следопыта</div>
      ${offers.map(listing).join('')}
      ${poor?'':`<div class="eyebrow labelLine">Возродить союзника</div>
      ${lost.map(listing).join('')}`}
    </div>
    <div class="endShop">
       ${action('Завершить покупки','','crown')}
       <p>Порталы откроются для всей группы.</p>
    </div>
    ${outdated?error:inspector}
    ${footer([['Tab','Осмотреть'],...(!outdated&&!poor?[['Enter','Выбрать']]:[]),['Esc','Закрыть']], `${icon('pin',22,'gold')} Этап 5 из 9`)}
    ${confirm?consent:''}
  </section>`
}
function classes(role) {
  const picked=heroes.find(h=>h.id===role)
  const cards=heroes.map(h=>{
    const current=h===picked
    return `<article class="heroCard ${current?'chosen':''}">
      ${portrait(h.id)}
      <div class="heroName"><h2>${h.name}</h2><p>${h.role}</p></div>
      ${current?focusTip+corners():''}
    </article>`
  }).join('')
  const powers=picked.skills.map(([sign,name,delay,desc],i)=>`<div class="power">
    <span class="miniSeal">${icon(sign,39)}</span>
    <div><div class="powerHead"><h3>${name}</h3>
      ${delay?`<kbd>${i?'X':'Z'}</kbd><span>${delay}</span>`:'<span>Пассивная</span>'}
    </div><p>${desc}</p></div>
  </div>`).join('')
  return `<section class="scene classes">
    ${centered('Казармы · Последняя цитадель','Выбор класса') }
    <div class="heroes">${cards}</div>
    <div class="kit">
      <div class="row"><span class="eyebrow">На старте</span><h3>${picked.gear}</h3></div>
      ${action('Выбрать класс','prime','pin') }
    </div>
    <div class="powers">${powers}</div>
    ${footer([['Tab','Сравнить классы'],['Enter','Выбрать'],['Esc','К группе']],'Класс закрепляется на время забега')}
  </section>`
}
const gifts=[
  {id:'aegis',title:'Королевская защита',kind:'Защита',description:'Вы получаете на 12% меньше урона.',limit:'Накапливается до 3 раз'},
  {id:'volley',title:'Рикошет',kind:'Следопыт',description:'Стрела отскакивает во вторую цель и наносит ей 3,5 урона.',limit:'Один раз за забег'},
  {id:'verdict',title:'Приговор',kind:'Атака',description:'Урон +25%, если у врага меньше половины здоровья.',limit:'Накапливается до 3 раз'}
]
function rewards(state) {
  const count=state==='two'?2:state==='last'?1:3
  const options=count===3?gifts:count===2?[gifts[0],gifts[2]]:[gifts[2]]
  const focus=count===3?'volley':count===2?'aegis':'verdict'
  const cards=options.map(g=>{
    const active=g.id===focus
    return `<article class="gift ${active?'golden':''}">
      ${corners()}${active?focusTip:''}
      <div class="relic">${orbit(204,72)}${gear(g.id)}</div>
      <div class="eyebrow">${g.kind}</div>
      <h2>${g.title}</h2>${rule(207)}
      <p>${g.description}</p>
      <div class="limit">${g.limit}</div>
    </article>`
  }).join('')
  return `<section class="scene rewards">
    ${starDust()}
    ${centered('Золотой сундук · Личная награда',count===1?'Ваша награда':'Выберите награду')}
    <div class="purseBonus">${icon('coin',36)} <strong>+26</strong><span>в общий кошелёк</span></div>
    <div class="clock ${count===1?'bad':''}">${icon('sand',28)}${count===1?'00:04':'00:23'}</div>
    <div class="prizes">${cards}</div>
    <div class="awarding">
      <div class="row">${icon('crest',30,'gold')}<span>${count===1?'Личное усиление':'Одно усиление на выбор'} до конца забега</span></div>
      ${action('Принять награду','prime','pin') }
    </div>
    ${footer([...(count>1?[['Tab','Сравнить']]:[]),['Enter','Принять'],['Esc','Закрыть']],'<kbd>G</kbd> Открыть снова, пока есть время')}
  </section>`
}
