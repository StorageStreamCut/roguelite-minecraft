const heroes = [
  {id:'warrior', name:'Воин', user:'Bran', role:'Ближний бой', gear:'Меч и щит',
    skills:[['ram','Таран','12 с','Рывок оглушает и отбрасывает врагов.'],
            ['bastion','Бастион','25 с','На 5 с снижает урон и провоцирует врагов.'],
            ['hard','Закалённый','','Блок усиливает следующий удар.']]},
  {id:'ranger', name:'Следопыт', user:'Runa', role:'Дальний бой', gear:'Короткий лук и кинжал',
    skills:[['arrows','Шквал стрел','10 с','Веер стрел пробивает врагов.'],
            ['dash','Ускользание','8 с','Перекат даёт краткую неуязвимость.'],
            ['hunt','Охотник','','Серия попаданий по одной цели повышает урон.']]},
  {id:'mage', name:'Маг', user:'Silas', role:'Контроль', gear:'Посох мага',
    skills:[['meteor','Метеор','15 с','Взрыв в точке прицела.'],
            ['ice','Ледяное кольцо','18 с','Замораживает врагов рядом.'],
            ['charge','Перегрузка','','Каждое третье попадание вызывает взрыв.']]},
  {id:'priest', name:'Жрец', user:'Orin', role:'Поддержка', gear:'Боевой жезл',
    skills:[['smite','Кара','10 с','Волна света бьёт врагов перед вами.'],
            ['sanctify','Освящение','30 с','Союзники в круге восстанавливают здоровье.'],
            ['grace','Благодать','','Добивание врага восстанавливает здоровье.']]}
]
/* Визуальные срезы A-R01. Характеристики заданы только для подписи кадра. */
function health(ratio,extra=''){
  return `<div class="health ${extra}"><i style="width:${ratio}%"></i></div>`
}
function ally(index,hp,state='') {
  const h=heroes[index]
  const tag=state==='fallen'?'Погиб':state==='reviving'?'Возвращается':''
  return `<div class="ally ${state}">${art(h.id,35)}
    <div><div class="paired ally-name">${h.user}${tag?'':`<span>${hp} / 20</span>`}</div>
    ${tag?`<div class="life">${icon(state==='fallen'?'skull':'soul',17)}${tag}</div>`:health(hp*5)}</div>
  </div>`
}
function skill(symbol,key,time,shade) {
  return `<div class="skill ${time?'waiting':'ready'}">${art(symbol,62)}
    ${time?`<div class="cool" style="height:${shade}%"></div><strong>${time}<small> с</small></strong>`:''}
    <kbd>${key}</kbd></div>`
}
function combat(state) {
  const king=state!=='field', observer=state==='ghost', back=state==='return', detailed=state==='effects'
  const own=observer?0:back?10:king?16:6
  const scene=king?'king':'clear'
  const mission=king?'Одолейте короля':'Зачистка'
  return `<section class="scene hud ${scene} ${observer?'spectator':''} ${back?'back':''}">
    <div class="capture"></div>
    <div class="vignette"></div>
    <div class="team">
      <div class="self">
        ${art('warrior',65)}
        <div class="selfInfo">
          <div class="paired"><span class="player">Bran</span><span class="hpVal">${own} / 20</span></div>
          ${health(own*5,own<8?'alert':'')}
          <div class="buffs">${observer?'Наблюдение':back?'Возвращение':
            `${art('hard',22)}<span>Закалённый</span><b></b>${art('strength',21)}${king?art('bleed',22):''}`}
          </div>
        </div>
      </div>
      <div class="allies">
        ${ally(1,king?18:9)}${ally(2,king?12:6)}
        ${king?ally(3,10,detailed?'reviving':''):ally(3,0,'fallen')}
      </div>
    </div>
    <div class="objective">
      <div class="paired"><span>Этап ${king?'9':'1'} / 9</span>${cash(king?80:10,25)}</div>
      <div class="mission">${mission}${king?'':art('clear',34)}</div>
      ${king?'':`<div class="counts">Враги &nbsp; 1 / 2 ${icon('sand',19)} 07:14</div>`}
    </div>
    ${king?`<div class="kingBar">
      <div class="kingTitle">Проклятый король</div>
      <div class="kingRail">${health(86)}<b style="left:35%"></b><b style="left:70%"></b></div>
      <div class="phase">Фаза I &nbsp; · &nbsp; Клинок &nbsp; 1 / 3</div>
    </div>`:''}
    ${observer||back?`<div class="watch">
       ${icon(back?'soul':'eye',33)}<h2>${back?'Вы возвращаетесь':'Вы погибли'}</h2>
       <p>${back?'Снаряжение и усиления сохранены.':'Вы наблюдаете за группой. Душа ждёт возрождения.'}</p>
      </div>`:`
      <div class="hands">
        <div class="equipment ${king?'':'active'}">${gear('sword_shield',king?46:58)}<kbd>R</kbd></div>
        ${king?`<div class="equipment active">${gear('battle_axe',58)}<kbd>V</kbd></div>`:
          `<div class="equipment spare">${icon('plus',23)}<kbd>V</kbd></div>`}
        <div class="activeWeapon">${king?'Боевой топор':'Меч и щит'}</div>
      </div>
      <div class="skills">
        ${skill('ram','Z',king?'':'4,8',40)}${skill('bastion','X',king?'8,2':'',33)}
      </div>
      ${detailed?`<aside class="effectsPanel">
        <div class="eyebrow labelLine">Активные эффекты</div>
        <div class="effectRow">${art('hard',46)}<div><h3>Закалённый</h3>
          <p>Блок усиливает следующий удар.</p></div></div>
        <div class="effectRow">${art('strength',46)}<div><h3>Сила</h3>
          <p>+10% к урону атак до конца забега.</p></div></div>
        <div class="effectRow">${art('bleed',46)}<div><h3>Рваная рана</h3>
          <p>Критический удар наносит ещё 3 × 1,5 урона с интервалом 0,75 с.</p></div></div>
      </aside>`:''}
      <div class="detailKey">${detailed?'Отпустите <kbd>B</kbd>':'<kbd>B</kbd> Эффекты'}</div>`}
  </section>`
}
function starDust() {
  const stars=Array.from({length:612},(_,i)=>{
    const x=(i*4957+i*i*109)%1600,y=(i*413+i*i*17)%790+15
    const radius=[.75,1,1.3,1.6][i%4]
    const flare=i%19===0 && y>208 && y<675 && x>30?`<path fill="#f3dea0" d="M${x} ${y-7}l1 6 6 1-6 1-1 6-1-6-6-1 6-1z"/>`:''
    return `<circle cx="${x}" cy="${y}" r="${radius}" fill="${i%3?'#d4e4eb':'#ffe0ae'}" opacity="${.16+i%7*.09}"/>${flare}`
  }).join('')
  return `<svg aria-hidden="true" class="dust" width="1600" height="900">${stars}</svg>`
}
/* Состояния одного рисунка. Граф и открытые подписи проставлены вручную.
   Для скрытых точек тип и содержимое не задаются. */
const destinations={
  clear:['Зачистка','Уничтожьте всех врагов в зале.'],
  siege:['Осада','Защитите алтарь от волн врагов.'],
  ritual:['Ритуал','Активируйте все обелиски.'],
  rift:['Разломы','Закройте разломы и добейте врагов.'],
  bronze:['Бронзовый сундук','Общие монеты и обычное усиление.'],
  silver:['Серебряный сундук','Редкое усиление или оружие.'],
  gold:['Золотой сундук','Мощная награда на выбор. В числе вариантов могут быть открытые реликвии.'],
  merchant:['Торговец','Купите оружие своего класса или возродите союзника за общие монеты.'],
  rest:['Отдых','Безопасное место для восстановления здоровья всей группы.'],
  event:['Случайное событие','Узнайте, что ждёт группу, и выберите, как поступить.'],
  mini:['Мини-босс','Рыцарь Чёрной Стражи. За победу полагается редкая награда.'],
  king:['Проклятый король','Финальный босс Проклятого королевства. Бой проходит в три фазы.'],
  battle:['Боевой зал','Выполните задачу в боевом зале. Подробности станут известны на месте.']
}
const xRoute=[117,288,459,630,800,974,1144,1313,1481]
const yRoute=[[431],[291,441,569],[271,417,549],[298,458,579],
  [277,434,591],[262,378,498,611],[300,449,568],[319,441,559],[431]]
const roads=[
  [[0,0],[0,1],[0,2]],
  [[0,0],[0,1],[1,1],[1,2],[2,2]],
  [[0,0],[1,0],[1,1],[2,1],[2,2]],
  [[0,0],[1,0],[1,1],[1,2],[2,2]],
  [[0,0],[1,0],[1,1],[1,2],[1,3],[2,3]],
  [[0,0],[1,0],[1,1],[2,1],[2,2],[3,2]],
  [[0,0],[0,1],[1,1],[2,1],[2,2]],
  [[0,0],[1,0],[2,0]]
]
const routeViews={
  start:[0,0,['bronze','battle','rest']],
  leader:[3,1,['gold','merchant','rest']],
  hover:[3,2,['gold','merchant','rest']],
  member:[3,0,['gold','merchant','rest']],
  later:[4,2,['battle','event','silver','mini']],
  final:[7,0,['king']]
}
const passed=[0,0,1,1,1,2,1,1]
const chapters=['I','II','III','IV','V','VI','VII','VIII','IX']
function connections(now) {
  const muted=[],bright=[]
  roads.forEach((edges,i)=>edges.forEach(([a,b])=>{
    const past=i<now&&passed[i]===a&&passed[i+1]===b
    const open=i===now&&passed[i]===a
    const kind=past?'walked':open?'next':i<=now?'skipped':'unknown'
    const d=`M${xRoute[i]} ${yRoute[i][a]}L${xRoute[i+1]} ${yRoute[i+1][b]}`
    const wire=`<path class="${kind}" d="${d}" ${open?`data-to="${b}"`:''}/>`
    ;(open||past?bright:muted).push(wire)
  }))
  return `<svg class="connections" width="1600" height="900" stroke-linecap="round" fill="none" aria-hidden="true">${muted.join('')}${bright.join('')}</svg>`
}
const nodeAtlas=[
  ['clear','Уничтожьте всех врагов.'],['siege','Защитите алтарь.'],
  ['ritual','Активируйте обелиски.'],['rift','Закройте источники.'],
  ['bronze','Обычное усиление.'],['silver','Усиление или оружие.'],
  ['gold','Сильная личная награда.'],['merchant','Оружие и возрождение.'],
  ['rest','Восстановление здоровья.'],['event','Выбор действия.'],
  ['mini','Рыцарь Чёрной Стражи.'],['king','Финальный босс.']
]
function atlasView(){
  return `<section class="scene map atlasView">
    ${starDust()}${heading('Маршрут · лист согласования','Знаки узлов')}
    <div class="catalogNote">${art('battle',58)}<div><b>Боевой зал</b><p>Если задача ещё неизвестна</p></div></div>
    <div class="nodeAtlas">${nodeAtlas.map(([id,note])=>`<button type="button" data-atlas="${id}">
      ${art(id,109)}<b>${destinations[id][0]}</b><span>${note}</span></button>`).join('')}</div>
    <div class="footer" aria-live="polite">Наведите на знак или выберите его клавишей Tab, чтобы прочитать описание.</div>
  </section>`
}
function chart(state){
  if(state==='atlas')return atlasView()
  const [now,chosen,options]=routeViews[state]
  const member=state==='member'
  const columns=chapters.map((num,i)=>`<span class="numeral ${i===now?'now':i===now+1?'ahead':''}" style="left:${xRoute[i]}px">${num}</span>`).join('')
  const nodes=yRoute.flatMap((rows,c)=>rows.map((y,r)=>{
    let style,content='',kind='',label=''
    const here=c===now&&r===passed[now]
    const open=c===now+1&&options[r]
    if(c<now&&r===passed[c]){
      style='visited'
      label='Пройдено'
      content=icon('tick',26)
    }else if(here){
      style='here'
      label='Вы здесь'
      content=`<i class="banner"></i><strong>Вы здесь</strong>`
    }else if(c<=now){
      style='closed'
      label='Ветка закрыта'
    }else if(open||c===8){
      style=open?'available':'end'
      kind=open?options[r]:'king'
      label=destinations[kind][0]
      content=`${art(kind,kind==='king'?95:options.length===4?66:76)}${c===8?'<strong>Король</strong>':''}`
    }else{
      style='hidden'
      label='Неизвестный узел'
    }
    const tag=kind?'button':'div'
    return `<${tag} class="node ${style} ${c===8?'finalNode':''}" data-step="${c}" data-pos="${r}"
      ${kind?`data-kind="${kind}" type="button"`:''} aria-label="${label} · Этап ${c+1}"
      style="left:${xRoute[c]}px;top:${y}px">${content}</${tag}>`
  })).join('')
  return `<section class="scene map graph ${options.length===4?'dense':''}"
     data-now="${now}" data-choice="${chosen}" data-member="${member}">
    ${starDust()}${heading('Проклятое королевство','Выбор маршрута') }${wallet(36)}
    ${columns}${connections(now)}${nodes}
    <div class="routeCaption">
      <div class="routeDetail" aria-live="polite"></div><div class="routePick"></div>
    </div>
    ${footer([['Tab','Осмотреть узлы'],...(member?[]:[['Enter','Выбрать путь']]),['Esc','Закрыть']],
      `${icon(member?'group':'crown',26,'gold')} ${member?'Участник':'Лидер'} &nbsp;·&nbsp; Этап ${now+1} из 9`)}
  </section>`
}
// Подсказка на фиксированной полосе не перекрывает ни ветви, ни соседние значки.
// Выбор меняет только иллюстрацию. Подтверждения и отправки данных в игру здесь нет.
function routeInspection(map){
  if(!map)return
  const leader=map.dataset.member==='false'
  const nearby=Array.from(map.querySelectorAll('.available'))
  let current=nearby[Number(map.dataset.choice)]
  function view(node){
    const type=node.dataset.kind
    const pick=node.classList.contains('available')
    const messages={
      visited:['Пройдено','Эту часть пути группа уже завершила.'],
      here:['Вы здесь','Следующие открытые узлы соединены с вашей позицией.'],
      closed:['Ветка закрыта','Группа прошла этот этап по другому пути.'],
      hidden:['Неизвестный узел','Содержимое этой точки маршрута ещё не открыто.']
    }
    const [label,copy]=type?destinations[type]:messages[node.classList[1]]
    const active=pick?node:current
    map.querySelectorAll('[data-to]').forEach(e=>e.classList.toggle('lit',e.dataset.to===active.dataset.pos))
    nearby.forEach(n=>{
      n.classList.toggle('selected',n===active)
      n.setAttribute('aria-pressed',String(n===active))
    })
    const pic=type?art(type,83):icon(node.classList.contains('visited')?'tick':'way',56,'cold')
    map.querySelector('.routeDetail').innerHTML=`<div>${pic}</div><div>
      <div class="row"><h2>${label}</h2><span class="eyebrow">Этап ${+node.dataset.step+1} / 9</span></div>
      <p class="fine">${copy}</p></div>`
    map.querySelector('.routePick').innerHTML=!pick?`<span class="fine">${type?'Финальная точка':'Осмотр маршрута'}</span>`:
      leader?action('Выбрать путь','prime'):`<div class="row cold">${icon('eye',29)} Путь выбирает Runa</div>`
  }
  map.querySelectorAll('.node').forEach(n=>{
    n.addEventListener('pointerenter',()=>view(n))
    n.addEventListener('pointerleave',()=>view(current))
    n.addEventListener('focus',()=>view(n))
    n.addEventListener('blur',()=>view(current))
    n.addEventListener('click',()=>{
      if(n.classList.contains('available'))current=n
      view(n)
    })
  })
  view(current)
}
function party(state) {
  const member=state==='member', ready=state==='start'
  const personal=member?3:1
  const rows=[1,0,2,3].map(idx=>{
    const h=heroes[idx], ok=idx!==3||ready
    return `<div class="memberRow ${personal===idx?'mine':''}">
       ${art(h.id,54)}
       <div class="identity">
         <div class="row"><h3>${h.user}</h3>${idx===1?icon('crown',26,'gold'):''}
           ${personal===idx?'<span class="you">Вы</span>':''}</div>
         <p class="fine">${h.name}</p>
       </div>
       <span class="row ${ok?'good':'soft'}">${icon(ok?'tick':'sand',24)}${ok?'Готов':'Не готов'}</span>
    </div>`
  }).join('')
  return `<section class="scene party">
    ${heading('Последняя цитадель','Группа')}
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
      <div class="world"><h2>Проклятое королевство</h2></div>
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
         ${icon(member?'group':ready?'tick':'sand',39)}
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
    ${heading('Последняя цитадель','Игроки в цитадели')}
    <div class="partyRole">${icon('crown',28)} Ваша группа <span></span> 1 / 4</div>
    <div class="people">
      <div class="eyebrow labelLine">Приглашения и игроки</div>
      ${people.map(([name,detail,label,state])=>`<div class="person">
        ${icon(state==='prime'?'crown':state?'sand':'group',40)}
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
    {label:'Арбалет',price:18,art:'arbalest'},
    {label:'Скорострельный лук',price:20,art:'swift_bow'}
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

      ${o.art?gear(o.art,56):art(o.hero,50)}
      <div class="itemLabel">${o.label}${o.role?`<span>${o.role}</span>`:''}</div>
      ${locked?icon('lock',22,'lockIcon'):''}${cash(o.price)}
    </div>`
  }
  const stat=(label,value)=>`<div class="paired"><span>${label}</span><b>${value}</b></div>`
  const available=money>=item.price
  const target=revive?'Возродить Orin':'Купить'
  const inspector=`<div class="itemPreview ${revive?'revival':''}">
      <div class="specimen">
        ${revive?actor('priest',218):gear(item.art,197)}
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
  const error=`<div class="tradeError">${icon('warning',72,'bad')}
    <div class="eyebrow">Покупка отменена</div><h2>Баланс изменился</h2>${rule(290)}
    <p>В общем кошельке осталось 16 монет. Для покупки арбалета нужны 18.</p>
    <p class="fine">Монеты за арбалет не списаны. Выберите товар заново.</p>
  </div>`
  const consent=`<div class="veil">
    <div class="receipt">${art('merchant',78)}<div class="eyebrow">Общий кошелёк</div>
      <h2>Купить арбалет?</h2>
      <div class="receiptNumbers">${cash(36,33)} <span>−</span> ${cash(18,33)} <span>=</span> ${cash(18,33)}</div>
      <p>У группы останется 18 монет.</p>
      <div class="paired">${action('<kbd>Esc</kbd> Отмена') }${action('<kbd>Enter</kbd> Купить','prime') }</div>
    </div>
  </div>`
  return `<section class="scene merchant">
    <div class="stall"></div>
    ${heading('Проклятое королевство','Торговец') }${wallet(money)}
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
    return `<button type="button" class="heroCard ${h.id} ${current?'chosen':''}" data-demo="class/${h.id}" aria-pressed="${current}">
      ${art(h.id,42)}${actor(h.id,316)}
      <span class="heroName"><b>${h.name}</b><span>${h.role}</span></span>
    </button>`
  }).join('')
  const powers=picked.skills.map(([sign,name,delay,desc],i)=>`<div class="power">
    ${art(sign,57)}
    <div><div class="powerHead"><h3>${name}</h3>
      ${delay?`<kbd>${i?'X':'Z'}</kbd><span>${delay}</span>`:'<span>Пассивная</span>'}
    </div><p>${desc}</p></div>
  </div>`).join('')
  const kit={warrior:['sword_shield'],ranger:['short_bow','dagger'],mage:['staff'],priest:['wand']}
  return `<section class="scene classes">
    ${centered('Казармы · Последняя цитадель','Выбор класса') }
    <div class="heroes">${cards}</div>
    <div class="kit">
      <div class="row"><span class="eyebrow">На старте</span>${kit[role].map(i=>gear(i,47)).join('')}<h3>${picked.gear}</h3></div>
      ${action('Выбрать класс','prime') }
    </div>
    <div class="powers">${powers}</div>
    ${footer([['Tab','Сравнить классы'],['Enter','Выбрать'],['Esc','К группе']],'Класс закрепляется на время забега')}
  </section>`
}
/* Редкость восходит к Tier. Один сундук показывает только разрешённые для него примеры. */
const giftBook={
  guard:['Королевская защита','Защита','Вы получаете на 12% меньше урона.','До 3 раз за забег','gold','bastions'],
  rebound:['Рикошет','Следопыт','Стрела отскакивает во вторую цель и наносит ей 3,5 урона.','Один раз за забег','gold','forest'],
  order:['Стрела последнего приказа','Лук · Следопыт','Второе попадание за 3 с вызывает призрачный выстрел на 10 урона.','Эффект раз в 2,25 с','unique','peaks'],
  judge:['Приговор','Атака','На 25% больше урона по врагам, у которых меньше половины здоровья.','До 3 раз за забег','gold','peaks'],
  strength:['Сила','Атака','Ваши атаки наносят на 10% больше урона.','До 3 раз за забег','common','bastions'],
  stride:['Лёгкий шаг','Движение','Скорость передвижения повышается на 8%.','До 3 раз за забег','common','forest'],
  vital:['Стойкость','Защита','Максимальный запас здоровья увеличивается на 4.','До 3 раз за забег','common','peaks'],
  chill:['Холодная хватка','Контроль','Попадание замедляет врага на 1 с.','До 3 раз за забег','rare','peaks'],
  bleed:['Рваная рана','Атака','Критический удар наносит ещё 3 × 1,5 урона с интервалом 0,75 с.','До 3 раз за забег','rare','bastions'],
  breath:['Второе дыхание','Восстановление','Убийство сокращает время до готовности обеих способностей на 1 с.','До 3 раз за забег','rare','forest']
}
const ranks={common:['Обычная',1],rare:['Редкая',2],gold:['Золотая',3],unique:['Уникальная',4]}
const offerings={
  bronze:['Бронзовый',12,['strength','stride','vital']],
  silver:['Серебряный',18,['chill','bleed','breath']],
  gold:['Золотой',26,['guard','rebound','order']],
  regular:['Золотой',26,['guard','rebound','judge']],
  two:['Золотой',26,['guard','judge']],
  last:['Золотой',26,['judge']]
}
function backdrop(theme){
  let drawing=''
  if(theme==='bastions'){
    drawing='<path d="M0 198V126H18V110H27V120H38V110H47V128H72V97H79V106H89V97H97V134H153V105H268V130H307V50H309V73L321 119H328V97H340V113H364V84H368V98H379V84H390V130H420V225H0Z"/>'
    for(let i=0;i<17;i++)drawing+=`<path fill="#f3b568" d="M${13+i*24} ${165-i%3*12}v7h2v-7Z"/>`
  }
  if(theme==='forest'){
    for(let i=0;i<29;i++){
      const tall=36+(i*19)%120
      drawing+=`<path transform="translate(${i*15} ${216-tall}) scale(${tall/100})" d="M0 0 7 28 4 26 13 47 7 43 19 67 11 63 26 89 9 84 11 110H-10L-6 87 -25 90 -11 61 -18 66 -7 40 -12 47 -3 25 -6 28Z"/>`
    }
  }
  if(theme==='peaks'){
    drawing='<path d="M0 75 55 146 71 131 102 161 143 119 165 147 238 95 290 147 357 72 377 119 420 55V220H0Z"/><path fill="#8891cc" d="M0 75 55 146 28 128 11 107ZM357 72 346 104 329 113ZM420 55 418 97 387 106Z"/>'
  }
  return `<svg class="backdrop" aria-hidden="true" viewBox="0 0 420 216" preserveAspectRatio="none">${drawing}</svg>`
}
function rewards(state) {
  const [chest,credit,options]=offerings[state], count=options.length
  const cards=options.map((id,i)=>{
    const [title,kind,desc,limit,grade,theme]=giftBook[id]
    const [rarity,n]=ranks[grade]
    const selected=i===(count===3?1:0)
    return `<button type="button" class="gift tier-${grade} ${selected?'chosen':''}" aria-pressed="${selected}">
      <span class="relic ${theme}">${backdrop(theme)}${art(id,184)}</span>
      <span class="rank"><i>${'<b></b>'.repeat(n)}</i>${rarity}</span>
      <span class="giftName">${title}</span>
      <span class="effect">${desc}</span>
      <span class="limit"><span>${kind}</span>${limit}</span>
    </button>`
  }).join('')
  return `<section class="scene rewards">
    ${centered(chest+' сундук · Личная награда',count===1?'Ваша награда':'Выберите награду')}
    <div class="purseBonus">${cash('+'+credit,33)}<span>в общий кошелёк</span></div>
    <div class="clock ${count===1?'bad':''}">${icon('sand',28)}${count===1?'00:04':'00:23'}</div>
    <div class="prizes">${cards}</div>
    <div class="awarding">
      <div class="row">${icon('crest',31,'gold')}<span>${count===1?'Личная награда':'Одна награда на выбор'} до конца забега</span></div>
      ${action('Принять награду','prime')}
    </div>
    ${footer([...(count>1?[['Tab','Сравнить']]:[]),['Enter','Принять'],['Esc','Закрыть']],'<kbd>G</kbd> Открыть снова, пока есть время')}
  </section>`
}
