'use strict';

const areas = [
  ['◇', 'Весь район'],
  ['I', 'Застава солеваров', 24, 70],
  ['II', 'Площадь весов', 24, 30],
  ['III', 'Сухой водосброс', 50, 30],
  ['IV', 'Стекольный ряд', 76, 30],
  ['V', 'Двор красильщиков', 76, 70],
  ['VI', 'Площадь Глухого звона', 50, 70],
  ['↻', 'Стык с поворотом на 90°']
];

const shots = [
  [0, 'atlas_district', 'От заставы до звонницы', 'Старт внизу слева. Выберите метку на плане или пройдите весь маршрут стрелками.'],
  [0, 'wide_harbour', 'Вид с воды', 'Слева за дозорными башнями видна крыша гильдии. Справа над домами поднимаются часы.'],
  [1, 'pier', 'На пристани', 'Точка входа на нижнюю улицу. От причала до первых ворот тянется полоса тёмной брусчатки.'],
  [1, 'approach', 'Брошенный обоз', 'У навесов остались телеги и связки оружия. Середина дороги свободна.'],
  [1, 'tolane', 'Под сводом заставы', 'Сквозь два проёма видна следующая площадь. Бирюзовые розетки обрамляют дорогу.'],
  [2, 'scale', 'Дом гильдии', 'Торговые ряды отступают к фасадам. Посреди открытой площади расколота зелёная печать.'],
  [2, 'barter', 'У торговых рядов', 'У прилавков сохранились щиты с гербом короны. За ними виден поворот к водосбросу.'],
  [3, 'wide_spill', 'Две дороги через русло', 'Верхний путь идёт по мосту к витражу. Ниже пролёта видны ступени и остатки шлюзов.'],
  [3, 'channel', 'Сломанное колесо', 'Из сухого канала видны ось, уцелевшие лопасти и обвалившаяся обвязка колеса.'],
  [3, 'ribs', 'Под мостом', 'Нижняя дорога проходит между каменными рёбрами моста на высоте 79 блоков.'],
  [3, 'stairs', 'Восточная лестница', 'Подъём из русла выводит на верхнюю улицу. На опорах остались старые отметки воды.'],
  [4, 'outlook', 'С моста к мастерской', 'На высоте 88 блоков сквозь створ уже виден круглый витраж Стекольного ряда.'],
  [4, 'hall', 'Двор стекольщиков', 'Широкая лестница в глубине двора ведёт к торговой галерее под витражом.'],
  [4, 'came', '«Роза затмения»', 'Сорок девять плиток образуют кольцо цветного стекла с тёмным диском в центре.'],
  [4, 'flame', 'Печи стекольщиков', 'Под выгоревшими стропилами ещё светятся две печи. Сквозь пролом виден двор.'],
  [5, 'wash', 'Дом красильщиков', 'Малиновые и синие полотна отмечают вход на площадь со стороны мастерской.'],
  [5, 'tenter', 'Сушильные рамы', 'Ткань перекинута через деревянные поперечины у края двора. Ниже остаётся проход.'],
  [5, 'looms', 'Внутри мастерской', 'Под низкими балками стоят столы и табуреты. Из окна над ними видны крыши соседних домов.'],
  [5, 'avenue', 'Дорога к часам', 'За полотнами видна башня с часами. К ней ведёт прямой проход между домами.'],
  [6, 'chord', 'Площадь Глухого звона', 'Последний двор открывается перед расколотой башней. В центре мостовой выложена астролябия.'],
  [6, 'dial', 'Остановившиеся часы', 'Трещина проходит сквозь медную окантовку циферблата и спускается по кладке башни.'],
  [6, 'court', 'Галерея суда', 'Взгляд поперёк площади. За каменной лестницей видны стрельчатые окна и красное полотно.'],
  [6, 'bell', 'Под колоколом', 'От подножия башни видны медные грани колокола и тёмные балки над ним.'],
  [6, 'mourner', 'У подножия башни', 'Между двумя группами свечей стоит крылатая фигура из одобренного набора «Пепел короны».'],
  [6, 'inlay', 'Обратный взгляд', 'От статуи виден путь по каменной астролябии обратно ко двору красильщиков.'],
  [7, 'atlas_turn', 'Два шаблона, четверть оборота', 'Отдельная копия. Площадь весов справа, водосброс слева. Оба шаблона повёрнуты по часовой стрелке.'],
  [7, 'wide_turn', 'Проём сверху', 'Торговые ряды выходят к лестнице. Между гранями двух шаблонов нет зазора.'],
  [7, 'turn_arch', 'От рынка к мосту', 'На высоте 84 блоков сходятся южный выход площади и северный вход в водосброс.'],
  [7, 'turn_reverse', 'Обратно к площади', 'Вид с другой стороны того же стыка. За створом видны навесы рыночной площади.']
];

const embeddedFrames = {};
const byId = id => document.getElementById(id);
const photo = byId('photo');
const plate = byId('plate');
const pins = byId('pins');
const route = byId('route');
const strip = byId('strip');
const number = n => String(n).padStart(2, '0');
const imagePath = id => embeddedFrames[id] || 'frames/' + id + '.webp';
let current = 0;
let showPins = true;
let showData = false;

function button(parent, label, action) {
  const b = document.createElement('button');
  b.type = 'button';
  b.title = label;
  b.setAttribute('aria-label', label);
  b.addEventListener('click', action);
  parent.append(b);
  return b;
}

areas.forEach(([symbol, name, x, y], group) => {
  const go = () => select(shots.findIndex(s => s[0] === group));
  const row = button(route, name, go);
  const marker = document.createElement('b');
  marker.textContent = symbol;
  row.append(marker, name);
  if (x != null) {
    const pin = button(pins, name, go);
    pin.style.left = x + '%';
    pin.style.top = y + '%';
    pin.textContent = symbol;
  }
});
shots.forEach(([, id, title], i) => {
  const b = button(strip, title, () => select(i));
  const miniature = new Image();
  miniature.alt = '';
  miniature.loading = 'lazy';
  miniature.src = imagePath(id);
  b.append(miniature);
});

function fitPins() {
  const w = plate.clientWidth, h = plate.clientHeight;
  const scale = Math.min(w/3, h/2);
  Object.assign(pins.style, {
    width: (scale*3)+'px', height: (scale*2)+'px',
    left: ((w-scale*3)/2)+'px', top: ((h-scale*2)/2)+'px'
  });
}
new ResizeObserver(fitPins).observe(plate);

function overlays() {
  pins.hidden = current !== 0 || !showPins;
  byId('unpin').hidden = current !== 0;
  byId('unpin').setAttribute('aria-pressed', showPins);
  byId('unpin').textContent = showPins ? 'Скрыть метки' : 'Показать метки';
  byId('details').setAttribute('aria-expanded', showData);
  byId('data').hidden = !showData;
  fitPins();
}

function select(index) {
  current = (index+shots.length) % shots.length;
  const [group, id, title, description] = shots[current];
  const [time, x, y, z, yaw, pitch, fov] = cameras[id];
  photo.src = imagePath(id);
  photo.alt = title + '. ' + description;
  byId('caption').textContent = title;
  byId('description').textContent = description;
  byId('num').textContent = number(current+1) + ' / ' + shots.length;
  byId('data').textContent = (group===7 ? 'turn08' : 'joined09') + ' · ' + id +
    '\n/tp @s ' + [x, y, z, yaw, pitch].join(' ') + '\n/time set ' + time + '   FOV ' + fov + '°';
  byId('plan').setAttribute('aria-pressed', current===0);
  Array.from(route.children).forEach((b, i) => b.setAttribute('aria-current', i === group));
  Array.from(strip.children).forEach((b, i) => b.setAttribute('aria-current', i === current));
  const thumb = strip.children[current];
  strip.scrollLeft += thumb.getBoundingClientRect().left - strip.getBoundingClientRect().left
                    - (strip.clientWidth-thumb.clientWidth)/2;
  overlays();
}
function enlarge(value) {
  document.body.classList.toggle('big', value);
  for (const selector of ['header', '.titlebar', 'aside', '#strip', 'footer']) {
    document.querySelector(selector).inert = value;
  }
  byId(value ? 'shrink' : 'full').focus({preventScroll:true});
  fitPins();
}
const big = () => document.body.classList.contains('big');
byId('plan').onclick = () => select(0);
byId('prev').onclick = () => select(current-1);
byId('forward').onclick = () => select(current+1);
byId('full').onclick = () => enlarge(true);
byId('shrink').onclick = () => enlarge(false);
byId('unpin').onclick = () => { showPins = !showPins; overlays(); };
byId('details').onclick = () => { showData = !showData; overlays(); };
photo.onclick = () => enlarge(!big());
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.key === 'ArrowLeft') select(current-1);
  else if (e.key === 'ArrowRight') select(current+1);
  else if (e.code === 'KeyM' || e.key === 'Home') select(0);
  else if (e.code === 'KeyF') enlarge(!big());
  else if (e.key === 'Escape' && big()) enlarge(false);
  else return;
  e.preventDefault();
});
let touch;
plate.addEventListener('touchstart', e => { touch = e.touches.length===1 ? e.touches[0] : null; }, {passive:true});
plate.addEventListener('touchend', e => {
  if (!touch || e.touches.length) return;
  const dx = e.changedTouches[0].clientX - touch.clientX;
  const dy = e.changedTouches[0].clientY - touch.clientY;
  if (Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(dy)*1.5) {
    if (e.cancelable) e.preventDefault();
    select(current + (dx<0 ? 1 : -1));
  }
  touch = null;
}, {passive:false});
select(0);
