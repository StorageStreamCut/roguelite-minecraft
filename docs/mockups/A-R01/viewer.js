/* Навигация только по иллюстрациям. #раздел/кадр — постоянная ссылка на ракурс. */
const sections = [
  {key:'hud', name:'HUD', render:combat, states:[
    ['king','Проклятый король','Настоящий кадр Minecraft из прогона CitadelFull. Воин с топором. «Таран» готов, «Бастион» восстанавливается. Кнопка «Исходник» показывает весь исходный PNG.'],
    ['field','Зачистка','Кадр из прогона Citadel1. Задача и счётчик справа, второй слот свободен. Затемнение показывает, сколько осталось до готовности «Тарана».'],
    ['effects','Эффекты','Удержание B раскрывает панель справа. Значки совпадают с компактной строкой у здоровья.'],
    ['ghost','Наблюдение','Статус погибшего. Боевые клавиши скрыты. Прицел и части оружия на снимке принадлежат исходному кадру.'],
    ['return','Возвращение','Половина запаса здоровья, снаряжение и усиления после возрождения.']
  ]},
  {key:'map', name:'Карта', render:chart, states:[
    ['leader','Выбор лидера','Наведите на узел или выберите его клавишей Tab. Нажатие закрепляет просмотр. Подпись у нижней границы оставляет все ветви открытыми для обзора.'],
    ['atlas','Знаки узлов','Отдельный лист для сравнения двенадцати рисунков. Это приложение к макету. В игровую карту справочник не добавляется.'],
    ['start','Начало пути','Группа завершила первый бой. Видны три соседних варианта и финальная точка. У боевого зала нет подсказки о неизвестном типе задачи.'],
    ['hover','Осмотр отдыха','Выделено безопасное восстановление. Наведите на другую точку для сравнения.'],
    ['member','Вид участника','Открытые варианты можно осмотреть. Решение принимает лидер Runa.'],
    ['later','Новая развилка','После торговца открылись четыре соседних узла. Сквозь пустые круги нельзя узнать следующие задачи.'],
    ['final','Перед Королём','Позади восемь этапов. Финальная точка стала доступной.']
  ]},
  {key:'party', name:'Группа', render:s=>s==='invite'?directory():party(s), states:[
    ['hold','Ждём игрока','Лидер у портала. Мир один, сменить можно сложность. Подсветка на переключателе, запуск заблокирован.'],
    ['member','Вид участника','Экран Orin. Участник меняет свой класс и готовность. Для сложности показан замок.'],
    ['start','Все готовы','Все четверо готовы. Лидеру у портала доступен запуск.'],
    ['invite','Приглашения','Входящее приглашение стоит первым. Ниже видны свободный игрок и тот, кто ещё не ответил.']
  ]},
  {key:'shop', name:'Торговец', render:market, states:[
    ['buy','Покупка','Доступная лавка. Один кошелёк на группу, оружие получает покупатель. Данные выделенного варианта видны справа.'],
    ['revive','Возрождение','Две души ждут возвращения. Выделен Orin. Его имя повторяется у цены, чтобы различать получателей.'],
    ['poor','Мало монет','У недоступного лука можно прочитать свойства. Виден дефицит. Все живы, поэтому предложений возрождения нет.'],
    ['confirm','Подтверждение','Предложение для интерфейса. Перед тратой общей валюты видны вещь, цена и сумма после покупки.'],
    ['stale','Баланс изменился','Пока игрок выбирал товар, другой участник потратил монеты. Старый выбор снят, повторного списания нет.']
  ]},
  {key:'class', name:'Класс', render:classes, states:[
    ['ranger','Следопыт','Дистанция и подвижность. Короткий лук с бесконечными обычными стрелами, кинжал для ближнего боя.'],
    ['warrior','Воин','Ближний бой. Блок щитом готовит усиленный удар, таран помогает войти в строй врагов.'],
    ['mage','Маг','Контроль пространства и урон по области.'],
    ['priest','Жрец','Урон светом и лечение союзников. В лобби показывается стартовое оружие, предметы выдаются при запуске.']
  ]},
  {key:'rewards', name:'Награды', render:rewards, states:[
    ['gold','С реликвией','Золотой сундук. Среди доступных вариантов есть уникальная награда следопыта, ранее открытая в коллекции. Щелчок по карточке меняет рамку.'],
    ['regular','Без реликвии','Три золотых усиления. Золото под иллюстрациями показывает редкость, светлая рамка выделяет текущую карточку.'],
    ['bronze','Бронзовый сундук','Обычные усиления. Зелёная полоса, один ромб и подпись редкости.'],
    ['silver','Серебряный сундук','Пример трёх редких усилений с голубой полосой и двумя ромбами.'],
    ['two','Два варианта','Две доступные награды занимают середину. Ширина карточек и расположение подписей прежние.'],
    ['last','Один вариант','Остался один доступный вариант. Мало времени, цвет счётчика изменился.']
  ]}
]

function keypoints(page,state) {
  // Координаты меток в единицах композиции, затем заголовок и пояснение.
  switch(page){
    case 'hud':return [
      [374,66,'Воин','Эмблема вместо лица. Текущее и максимальное здоровье, пассивное умение, значки эффектов.'],
      [263,182,'Группа','Класс, имя и HP союзника. У погибшего серый знак, череп и подпись.'],
      [1300,52,'Группа и этап','Значок монеты обозначает общий кошелёк. Рядом этап из девяти.'],
      [1300,120,'Задача',state==='field'?'Число побеждённых врагов и таймер.':'Текущая цель у правого края.'],
      ...(state==='field'?[]:[[800,127,'Король','Деления на полосе здоровья отвечают границам трёх фаз. Под полосой видна текущая атака.']]),
      ...(state==='ghost'||state==='return'?
        [[800,642,'Статус','В этом состоянии оружие и умения недоступны.']]:
        [[229,805,'Слоты','Оружие R или V. Активный слот крупнее. В зачистке второй слот пуст.'],
         [800,737,'Умения','Цветной рисунок и зелёная черта означают готовность. Тень, отсечка и секунды показывают восстановление.']]),
      ...(state==='effects'?[[1088,564,'Эффекты','При удержании B раскрываются детали.']]:[])
    ]
    case 'map':return state==='atlas'?[
      [73,282,'Задачи боя','Четыре рисунка для уже известной задачи. Если известен только боевой зал, используются скрещённые мечи.'],
      [73,494,'Сундуки и лавка','Сундуки различаются крышкой, замком и материалом. У торговца полосатый навес.'],
      [73,697,'Другие узлы','Костёр, свиток с костью, шлем Чёрной Стражи и корона Короля.']
    ]:[
      ...(state==='start'?[]:[[169,324,'Пройдено','Бирюзовая линия и галочки. Тусклые ветви остались позади.']]),
      [xRoute[routeViews[state][0]]-64,449,'Положение','Флаг отмечает текущую точку группы.'],
      [xRoute[routeViews[state][0]+1]+64,state==='final'?347:336,'Развилка','У доступных узлов есть рисунки. Скобки и сплошная линия показывают выделенный вариант.'],
      ...(state==='final'?[]:[[1221,367,'Скрыто','Пустые круги без типа и описания содержимого. Финальная точка показана изначально.']]),
      [57,753,'Подсказка','Наведите курсор на точку, чтобы прочитать её название и описание. Выбор пути доступен лидеру.']
    ]
    case 'party':return state==='invite'?[
      [231,304,'Принять','Входящее приглашение и имя лидера.'],
      [231,425,'Пригласить','Свободный игрок в лобби.'],
      [231,545,'Ожидание','Повторная отправка недоступна, пока игрок выбирает.']
    ]:[
      [52,307,'Состав','Корона у лидера, «Вы» у своего героя. Под именем указан класс. Готовность подтверждает каждый.'],
      [809,318,'Мир','Превью единственного мира. При одном варианте стрелки смены мира не нужны.'],
      [809,520,'Сложность','Только лидер меняет режим. После смены группе нужно снова подтвердить готовность.'],
      [810,649,'Личные действия','Смена класса, приглашения и собственная готовность.'],
      [52,742,'Портал','Строка указывает, кого ждут. Начать забег может лидер у портала.']
    ]
    case 'shop':return state==='confirm'?[
      [426,367,'Предмет','Подтверждение относится к выбранному арбалету.'],
      [426,491,'Платёж','Баланс группы, цена и остаток.'],
      [426,604,'Решение','Отмена и покупка разделены.']
    ]:[
      [34,194,'Оружие класса','Имя товара и цена остаются видны при просмотре.'],
      [35,445,'Возрождение','Предложение привязано к погибшему. Когда погибших нет, секция не нужна.'],
      [1190,86,'Общий кошелёк','Покупка изменяет сумму для всей группы.'],
      [814,188,'Лавка','В центре модель NPC из сборки B. Прилавок и навес показывают окружение для макета.'],
      [1072,465,'Детали','Справа показаны свойства, блокировка или причина отмены.'],
      [1072,736,'Стоимость','Перед оплатой виден остаток либо сумма, которой не хватает.'],
      [36,716,'Завершить покупки','Только лидер открывает порталы. Esc закрывает своё окно.']
    ].filter((_,i)=>!(state==='stale'&&i===5||state==='poor'&&i===1))
    case 'class':return [
      [52,295,'Четыре класса','Макетные 3D-фигуры с предметами B. Эмблема повторяется в составе и на HUD. Нажатие на карточку переключает класс в галерее.'],
      [52,641,'Комплект','Показано только начальное снаряжение класса.'],
      [51,725,'Навыки','Две активные способности с клавишами и временем восстановления. Справа пассивное умение.'],
      [1137,641,'Подтверждение','Обводка показывает фокус. Класс закрепляется на забег после старта.']
    ]
    case 'rewards':return [
      [52,131,'Общая награда','Сумма за сундук начисляется группе один раз.'],
      [1454,139,'Личный таймер','Закрытие окна не останавливает отсчёт.'],
      [1036,244,'Фокус','Рамка с отметкой выделяет карточку. Щелчок по рисунку меняет выделение.'],
      [1036,417,'Редкость','Под картинкой видны цвет, подпись и от одного до четырёх ромбов. Редкость и состояние фокуса независимы.'],
      [1036,663,'Ограничения','Предел накопления или интервал эффекта вынесен из описания.'],
      [1050,760,'Получение','Один вариант получает только этот игрок. До истечения времени окно можно открыть снова.']
    ]
  }
}
const el = id => document.getElementById(id)
const reader = el('viewer')
const tabs = el('sections')
const stateList = el('state')
const sidebar = el('notes')
let pageIndex=0, stateIndex=0, annotated=false, sourceVisible=false
let previousMap='leader'
const cleanFrame = new URLSearchParams(location.search).has('frame')
annotated=!cleanFrame && matchMedia('(max-width: 630px) and (orientation:portrait)').matches
reader.classList.toggle('clean',cleanFrame)
tabs.innerHTML=sections.map((s,i)=>`<button data-index="${i}" title="${i+1} · ${s.name}"><small>${i+1}</small>${s.name}</button>`).join('')

function fitSheet(){
  const area=el('canvasArea')
  const vertical=getComputedStyle(area).flexDirection==='column'
  const width=area.clientWidth-(vertical?0:sidebar.offsetWidth)
  const height=vertical && annotated && !reader.classList.contains('clean') ? area.clientHeight*.6 : area.clientHeight
  const k=Math.max(.01,Math.min(width/1600,height/900))
  el('sheet').style.width=1600*k+'px'
  el('sheet').style.height=900*k+'px'
  el('frame').style.transform='scale('+k+')'
}
function notes(){
  const chapter=sections[pageIndex]
  const [id,title,copy]=chapter.states[stateIndex]
  const points=keypoints(chapter.key,id)
  el('pins').innerHTML=points.map(([x,y],i)=>`<span style="left:${x/16}%;top:${y/9}%">${i+1}</span>`).join('')
  el('pins').hidden=!annotated||sourceVisible
  sidebar.hidden=!annotated
  el('explain').setAttribute('aria-pressed',String(annotated))
  sidebar.innerHTML=`<header><div class="caption">A-R01 · ${chapter.name}</div>
    <button id="closeNotes" aria-label="Скрыть пояснения">×</button></header>
    <h2>${title}</h2><p>${sourceVisible?'Полный снимок из прогона Minecraft с исходным интерфейсом. Нажмите O, чтобы вернуться к макету.':copy}</p>
    <ol>${(sourceVisible?[]:points).map(([, ,name,body],i)=>`<li><span>${i+1}</span><div><b>${name}</b>${body}</div></li>`).join('')}</ol>
    <div class="instructions">Это макет. Игровые команды недоступны. На карте работает осмотр узлов, в классах и наградах — выбор карточки для сравнения.<br><br>
    O &nbsp; Сравнить HUD с исходником<br>A &nbsp; Знаки карты<br>
    1–6 или ← → &nbsp; Экраны<br>↑ ↓ &nbsp; Состояния<br>H &nbsp; Зоны<br>F &nbsp; Только кадр<br>Esc или щелчок по свободному фону вернёт панель.</div>`
  sidebar.scrollTop=0
  el('closeNotes').onclick=()=>{toggleNotes();el('explain').focus()}
  fitSheet()
}

function draw(){
  const [chapterId,stateId]=location.hash.slice(1).split('/')
  pageIndex=Math.max(0,sections.findIndex(s=>s.key===chapterId))
  const chapter=sections[pageIndex]
  stateIndex=Math.max(0,chapter.states.findIndex(([id])=>id===stateId))
  const [id,title]=chapter.states[stateIndex]
  Array.from(tabs.children).forEach((tab,i)=>tab.setAttribute('aria-current',String(i===pageIndex)))
  stateList.innerHTML=chapter.states.map(([code,label])=>`<option value="${code}">${label}</option>`).join('')
  stateList.value=id
  el('counter').textContent=`Состояние ${stateIndex+1} / ${chapter.states.length}`
  el('status').textContent=`${chapter.name} · ${title}`
  el('frame').innerHTML=chapter.render(id)
  sourceVisible=false
  if(chapter.key==='map'&&id!=='atlas')previousMap=id
  extras()
  routeInspection(document.querySelector('.graph'))
  atlasInspection()
  document.querySelectorAll('.gift').forEach(button=>{
    button.addEventListener('click',()=>{
      document.querySelectorAll('.gift').forEach(other=>{
        other.classList.toggle('chosen',other===button)
        other.setAttribute('aria-pressed',String(other===button))
      })
    })
  })
  el('sheet').setAttribute('aria-label',el('status').textContent)
  document.title=`LastCitadel · A-R01 · ${chapter.name} · ${title}`
  notes()
}

function atlasInspection(){
  const info=document.querySelector('.atlasView .footer')
  if(!info)return
  const hint=info.textContent
  document.querySelectorAll('[data-atlas]').forEach(tile=>{
    const [label,copy]=destinations[tile.dataset.atlas]
    const show=()=>{info.innerHTML=`<b>${label}</b> ${copy}`}
    tile.addEventListener('pointerenter',show)
    tile.addEventListener('focus',show)
    tile.addEventListener('pointerleave',()=>{info.textContent=hint})
    tile.addEventListener('blur',()=>{info.textContent=hint})
    tile.addEventListener('click',show)
  })
}
function extras(){
  const chapter=sections[pageIndex], hud=chapter.key==='hud', map=chapter.key==='map'
  const atlas=map&&chapter.states[stateIndex][0]==='atlas'
  el('extra').hidden=!hud&&!map
  el('extra').textContent=hud?(sourceVisible?'К HUD':'Исходник'):(atlas?'К карте':'Знаки')
  el('extra').title=hud?'Полный кадр Minecraft или макет (O)':'Знаки маршрута или карта (A)'
  el('extra').setAttribute('aria-pressed',String(sourceVisible||atlas))
}
function compare(){
  if(sections[pageIndex].key==='hud'){
    sourceVisible=!sourceVisible
    document.querySelector('.hud').classList.toggle('source',sourceVisible)
    extras()
    notes()
  } else if(sections[pageIndex].key==='map'){
    location.hash='map/'+(sections[pageIndex].states[stateIndex][0]==='atlas'?previousMap:'atlas')
  }
}
function go(p, v=0){
  const chapter=sections[(p+sections.length)%sections.length]
  const option=chapter.states[(v+chapter.states.length)%chapter.states.length]
  location.hash=chapter.key+'/'+option[0]
}
function toggleNotes(){
  annotated=!annotated
  reader.classList.remove('clean')
  notes()
}
function toggleRail(){
  reader.classList.toggle('clean')
  fitSheet()
}
tabs.onclick=e=>{
  const btn=e.target.closest('button')
  if(btn)go(Number(btn.dataset.index))
}
stateList.onchange=()=>go(pageIndex,stateList.selectedIndex)
el('next').onclick=()=>go(pageIndex,stateIndex+1)
el('prev').onclick=()=>go(pageIndex,stateIndex-1)
el('explain').onclick=toggleNotes
el('expand').onclick=toggleRail
el('extra').onclick=compare
el('sheet').onclick=e=>{
  const button=e.target.closest('button,[data-demo],.node')
  if(button){
    if(button.dataset.demo)location.hash=button.dataset.demo
    return
  }
  if(reader.classList.contains('clean'))toggleRail()
}
addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing)return
  if(e.key==='Escape'){
    if(reader.classList.contains('clean'))toggleRail()
    else if(annotated)toggleNotes()
    return
  }
  if(e.code==='KeyO'&&sections[pageIndex].key==='hud')return compare()
  if(e.code==='KeyA'&&sections[pageIndex].key==='map')return compare()
  if(e.code==='KeyF')return toggleRail()
  if(e.code==='KeyH')return toggleNotes()
  if(/^[1-6]$/.test(e.key))return go(Number(e.key)-1)
  if(e.target===stateList && (e.key==='ArrowDown'||e.key==='ArrowUp'))return
  const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}[e.key]
  if(!delta)return
  e.preventDefault()
  const [dp,dv]=delta
  go(pageIndex+dp,dp?0:stateIndex+dv)
})
addEventListener('hashchange',draw)
addEventListener('resize',fitSheet)
new ResizeObserver(fitSheet).observe(el('canvasArea'))
draw()
