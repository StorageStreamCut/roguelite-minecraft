/* Навигация только по иллюстрациям. #раздел/кадр — постоянная ссылка на ракурс. */
const sections = [
  {key:'hud', name:'HUD', render:combat, states:[
    ['field','Зачистка','Компактный боевой HUD. Красная полоса показывает только здоровье. Небольшой ромб оставляет цель в поле зрения.'],
    ['king','Проклятый король','Плашка босса занимает верхнюю середину. Деления отвечают порогам фаз. «Ускользание» готово, «Шквал стрел» восстанавливается.'],
    ['effects','Эффекты','Пока вы держите B, можно прочитать описания усилений. Панель занимает только правый нижний угол.'],
    ['ghost','Наблюдение','Погибший видит союзников и ход задания. Прицел, экипировка и боевые клавиши скрыты.'],
    ['return','Возвращение','Переходный кадр при возрождении. Вернулись половина здоровья, снаряжение и усиления.']
  ]},
  {key:'map', name:'Карта', render:chart, states:[
    ['leader','Выбор лидера','Лидер у четвёртого узла. Светлая линия и ромб отмечают фокус клавиатуры. Пунктир ведёт к другим доступным узлам.'],
    ['hover','Наведение','Курсор над отдыхом. Тёплая подсветка без ромба фокуса. При движении мыши подсветка с клавиатуры исчезает.'],
    ['member','Вид участника','Можно осмотреть ближайшие узлы. Подтверждение скрыто, имя лидера видно под графом.']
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
    ['gold','Три варианта','Золотой сундук. Светлая рамка отмечает рассматриваемый вариант. Выбор касается только вашего персонажа.'],
    ['two','Два варианта','Две доступные награды занимают середину. Ширина карточек и расположение подписей прежние.'],
    ['last','Один вариант','Остался один доступный вариант. Мало времени, цвет счётчика изменился.']
  ]}
]

function keypoints(page,state) {
  // Координаты меток в единицах композиции, затем заголовок и пояснение.
  switch(page){
    case 'hud':return [
      [497,80,'Персонаж','Портрет, текущее и максимальное здоровье, пассивное умение и усиление.'],
      [330,239,'Группа','Подписи и знаки различают гибель и возвращение. У живых союзников показано здоровье.'],
      [1210,70,'Общие монеты','Одна и та же монета в бою, на карте, в лавке и у сундука.'],
      [1272,152,'Текущая цель','Этап, задание и его прогресс. Для босса фаза вынесена наверх.'],
      ...(state==='king'?[[800,162,'Король','Две метки отделяют три фазы на общей полосе здоровья.']]:[]),
      ...(state==='ghost'||state==='return'?
        [[800,626,'Статус игрока','Короткое сообщение под полем боя. Действия недоступны.']]:
        [[287,777,'Оружие','R и V переключают слоты. Активный слот крупнее, с рамкой и именем.'],
         [800,703,'Умения','Светлый знак означает готовность. Дуга и секунды показывают восстановление.']]),
      ...(state==='effects'?[[1119,593,'Эффекты','Знаки здесь и под полосой здоровья совпадают.']]:[])
    ]
    case 'map':return [
      [319,250,'Пройдено','Золотые звёзды связаны непрерывным путём. Тусклые ветви остались позади.'],
      [568,514,'Текущее положение','Ромб отмечает завершённый этап. Доступен только следующий столбец.'],
      [855,350,'Варианты','Сверху вниз видны сундук, торговец и отдых. Подпись выбранного варианта вынесена из графа.'],
      [1173,362,'Неизвестные узлы','Пустые круги и связи без скрытых типов. Корона на последнем этапе видна сразу.'],
      [680,707,'Выбор пути','Лидер подтверждает путь для группы. Для участника эта область служит подсказкой.']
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
      [1072,465,'Детали','Справа показаны свойства, блокировка или причина отмены.'],
      [1072,736,'Стоимость','Перед оплатой виден остаток либо сумма, которой не хватает.'],
      [36,716,'Завершить покупки','Только лидер открывает порталы. Esc закрывает своё окно.']
    ].filter((_,i)=>!(state==='stale'&&i===4||state==='poor'&&i===1))
    case 'class':return [
      [52,295,'Четыре класса','Портрет, имя и роль. Портрет переходит в состав группы и HUD.'],
      [52,611,'Комплект','Показано только начальное снаряжение класса.'],
      [51,725,'Навыки','Две активные способности с клавишами и временем восстановления. Справа пассивное умение.'],
      [1137,611,'Подтверждение','Обводка показывает фокус. Класс закрепляется на забег после старта.']
    ]
    case 'rewards':return [
      [52,131,'Общая награда','Сумма за сундук начисляется группе один раз.'],
      [1454,139,'Личный таймер','Закрытие окна не останавливает отсчёт.'],
      [800,183,'Фокус','Золотая метка означает предварительный выбор. Незаполненные места не рисуются.'],
      [800,663,'Ограничения','Срок действия и предел накопления отделены от описания эффекта.'],
      [1050,760,'Получение','Один вариант получает только этот игрок. До истечения времени окно можно открыть снова.']
    ]
  }
}
const el = id => document.getElementById(id)
const reader = el('viewer')
const tabs = el('sections')
const stateList = el('state')
const sidebar = el('notes')
let pageIndex=0, stateIndex=0, annotated=false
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
  el('pins').hidden=sidebar.hidden=!annotated
  el('explain').setAttribute('aria-pressed',String(annotated))
  sidebar.innerHTML=`<header><div class="caption">A-R01 · ${chapter.name}</div>
    <button id="closeNotes" aria-label="Скрыть пояснения">×</button></header>
    <h2>${title}</h2><p>${copy}</p>
    <ol>${points.map(([, ,name,body],i)=>`<li><span>${i+1}</span><div><b>${name}</b>${body}</div></li>`).join('')}</ol>
    <div class="instructions">Это макет. Кнопки внутри кадра показаны для оценки дизайна. Фоны боя иллюстративные.<br><br>
    1–6 или ← → &nbsp; Экраны<br>↑ ↓ &nbsp; Состояния<br>H &nbsp; Зоны<br>F &nbsp; Только кадр<br>Esc или щелчок по чистому кадру вернёт панель.</div>`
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
  el('sheet').setAttribute('aria-label',el('status').textContent)
  document.title=`LastCitadel · A-R01 · ${chapter.name} · ${title}`
  notes()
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
el('sheet').onclick=()=>{if(reader.classList.contains('clean'))toggleRail()}
addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing)return
  if(e.key==='Escape'){
    if(reader.classList.contains('clean'))toggleRail()
    else if(annotated)toggleNotes()
    return
  }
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
