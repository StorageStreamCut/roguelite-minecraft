'use strict';
const byId = id => document.getElementById(id);
function readData(id) {
  const block = byId(id);
  const data = JSON.parse(block.textContent);
  block.remove();
  return data;
}
const courts = readData('courts-data');
const frames = readData('frame-data');
const panel = byId('panel'), light = byId('lightbox'), full = byId('full');
const number = n => String(n + 1).padStart(2, '0');
const guards = c => c.guards.length + (c.guards.length === 4 ? ' стража' : ' стражей');
const escapeText = text => String(text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const label = (c, n) => n === 0 ? 'До боя' : n === 1 ? c.station : c.frames[n].title;
const setPressed = (btn, yes) => btn.setAttribute('aria-pressed', String(yes));
const all = selector => [...document.querySelectorAll(selector)];
let room = -1, shot = 0, overlay = true, nativeSize = false;

for (const [i, court] of courts.entries()) {
  const button = document.createElement('button');
  button.dataset.key = court.key;
  button.innerHTML = '<svg aria-hidden="true"><use href="#' + court.key + '"/></svg>' +
    '<span><b>' + escapeText(court.title) + '</b><small>' + escapeText(court.type) +
    ' · ' + guards(court) + '</small></span>';
  // Hold the view when switching between courts, for quick comparisons.
  button.onclick = () => show(i, shot);
  byId('courts').append(button);
}
for (const [n] of courts[0].frames.entries()) {
  const button = document.createElement('button');
  button.append(new Image());
  button.firstChild.alt = '';
  button.onclick = () => show(room, n);
  byId('strip').append(button);
}

function drawPlan(court) {
  // The trace records the player's feet. Project each block at its own elevation.
  const frame = court.frames[7];
  const [width, height] = frame.pixels;
  const eye = frame.eyeY - court.street;
  const focal = height / (2 * Math.tan(frame.fov * Math.PI / 360));
  function project([x, y, z]) {
    const k = focal / (eye - y);
    return (width / 2 + x * k).toFixed(1) + ',' + (height / 2 + z * k).toFixed(1);
  }
  const lines = court.paths.map((points, i) => {
    const path = ' points="' + points.map(project).join(' ') + '" fill="none"';
    return '<polyline' + path + ' stroke="#102023" stroke-width="23" opacity=".82"/>' +
      '<polyline' + path + ' stroke-width="11" ' +
      (i ? 'stroke="#9ee3da" stroke-dasharray="22 22"' : 'stroke="#ffe5a0"') + '/>';
  });
  const point = (p, mark) => '<g transform="translate(' + project(p) + ')" stroke="#12181b" stroke-width="8">' + mark + '</g>';
  const enemy = '<circle r="23" fill="#f47859"/><circle r="7" stroke="none" fill="#381d1c"/>';
  const start = '<rect x="-28" y="-28" width="56" height="56" fill="#83e3d1"/><path d="M-12 6L0-9 12 6" fill="none"/>';
  const station = '<path d="M0 -43L43 0 0 43 -43 0Z" fill="#ffe5a0"/><circle r="12" fill="#48351d" stroke="none"/>';
  return lines.join('') + court.guards.map(p => point(p, enemy)).join('') +
    point(court.paths[0][0], start) + point(court.goal, station);
}

function markMap() {
  const plan = shot === 7;
  const active = plan && overlay;
  const court = courts[room];
  byId('overlay').hidden = !plan;
  byId('legend').hidden = !active;
  byId('detour').hidden = court.paths.length === 1;
  setPressed(byId('overlay'), overlay);
  document.querySelector('article').classList.toggle('atlas', plan);
  for (const layer of all('.marks')) {
    layer.setAttribute('viewBox', '0 0 ' + court.frames[7].pixels.join(' '));
    layer.innerHTML = active ? drawPlan(court) : '';
  }
}

function show(i, n) {
  const changed = i !== room;
  room = i;
  shot = n;
  const court = courts[i], frame = court.frames[n];
  if (changed) {
    all('#courts button').forEach((b, j) => setPressed(b, j === i));
    all('#strip button').forEach((b, j) => {
      b.title = number(j) + ' · ' + label(court, j);
      b.setAttribute('aria-label', b.title);
      b.firstChild.src = frames[court.frames[j].id];
    });
  }
  all('#strip button').forEach((b, j) => setPressed(b, j === n));
  all('[data-shot]').forEach(b => setPressed(b, +b.dataset.shot === (n >= 2 && n <= 6 ? 2 : n)));
  byId('num').textContent = number(n);
  byId('shot').src = frames[frame.id];
  byId('shot').alt = court.title + '. ' + frame.caption;
  byId('caption').textContent = court.title + ' · ' + label(court, n);
  byId('description').textContent = frame.caption;
  document.title = court.title + ' · ' + label(court, n) + ' · Last Citadel';
  markMap();
  if (light.open) showLarge();
  const next = '#' + court.key + '/' + (n + 1);
  if (location.hash !== next) {
    // Some local file viewers restrict the History API.
    try { history.replaceState(null, '', next); } catch { /* Navigation still works offline. */ }
  }
}
function openHash() {
  const [key, index] = location.hash.slice(1).split('/');
  const i = courts.findIndex(c => c.key === key);
  show(Math.max(0, i), /^[1-8]$/.test(index) ? Number(index) - 1 : 0);
}
function step(amount) {
  const count = courts[room].frames.length;
  show(room, (shot + amount + count) % count);
}
all('[data-step]').forEach(b => b.onclick = () => step(+b.dataset.step));
all('[data-shot]').forEach(b => b.onclick = () => show(room, +b.dataset.shot));
byId('overlay').onclick = () => { overlay = !overlay; markMap(); };

function showPanel(title, html, matrix = false) {
  byId('heading').textContent = title;
  byId('content').innerHTML = html;
  panel.classList.toggle('matrix', matrix);
  panel.showModal();
  panel.scrollTop = 0;
}
byId('review').onclick = () => {
  showPanel('Четыре двора', '<p>По два постановочных кадра Minecraft. Выберите снимок, чтобы перейти к этому двору. Охрану и станции снимали раздельно, без прохождения боя.</p>', true);
  for (const [i, court] of courts.entries()) {
    const title = document.createElement('h3');
    title.textContent = number(i) + ' · ' + court.title;
    const row = document.createElement('div');
    row.className = 'row';
    for (const n of [0, 1]) {
      const btn = document.createElement('button');
      const img = new Image();
      img.src = frames[court.frames[n].id];
      img.alt = court.title;
      btn.append(img, n ? court.station : 'До боя · ' + guards(court));
      btn.onclick = () => { panel.close(); show(i, n); byId('enlarge').focus({preventScroll:true}); };
      row.append(btn);
    }
    byId('content').append(title, row);
  }
};
panel.onclose = () => byId('content').replaceChildren();
byId('params').onclick = () => {
  const court = courts[room], frame = court.frames[shot];
  const source = shot === 0 ? 'Съёмка неподвижной охраны' :
    shot === 1 ? (court.key === 'keel' ? 'Пустая площадка у стойки' : 'Отдельная постановка сундука') :
    'Вид архитектуры';
  showPanel('Камера и координаты',
    '<p><strong>' + escapeText(court.title + ' · ' + label(court, shot)) + '</strong></p>' +
    '<p>' + source + '. Кадр ' + frame.pixels.join(' × ') + ' пикселей. Время 8400, поле зрения ' + frame.fov + '°.</p>' +
    '<h3>Повторить ракурс</h3><p>В копии мира Creative задайте поле зрения, выполните команду и скройте интерфейс клавишей F1.</p>' +
    '<pre><code>' + frame.tp + '</code></pre>' +
    '<p>В сохранении остаётся архитектура. Положение стражей и сундуков показано только на снимках.</p>' +
    '<h3>Съёмка охраны</h3><p>' + guards(court) + ', один игрок на обычной сложности. Этап ' + court.stage + ', seed ' + court.seed + '.</p>' +
    '<p>Исходный снимок в комплекте — <code>frames/' + frame.id + '.webp</code>. Параметры всех камер находятся в <code>frames/sources.json</code>.</p>');
};
byId('guide').onclick = () => {
  const starts = courts.map(c => '<li>' + escapeText(c.title) + ' &nbsp; <code>' +
    c.frames[2].tp + '</code></li>').join('');
  showPanel('Мир и файлы',
    '<p><strong>Серый полдень · Боевые подходы</strong></p>' +
    '<p>Оцените, как от ворот читается путь к станции, где можно обойти охрану и насколько различаются четыре двора. На плане показаны вход, позиции стражей и цель. Разметку можно скрыть.</p>' +
    '<h3>Как открыть мир</h3>' +
    '<p>Распакуйте <code>BR02-Approaches.zip</code>. Создайте отдельный профиль Minecraft Java 1.21.1 с NeoForge 21.1.269 и Java 21. Перенесите содержимое <code>profile</code> в новый каталог игры. Оставьте единственный JAR LastCitadel из комплекта.</p>' +
    '<p>В одиночной игре выберите <code>LastCitadel-BR02-Approaches</code>. Это Creative с четырьмя дворами и встроенным паком Streets 1.1. Открывайте модовый мир только с JAR показа, иначе можно потерять блоки. Для правки без мода возьмите копию из <code>vanilla</code> с приблизительными заменами материалов.</p>' +
    '<h3>К воротам в Creative</h3><ul>' + starts + '</ul>' +
    '<p>Стражи, сундуки и NPC в мире отсутствуют. На снимках стражи неподвижны, три сундука поставлены отдельно. У торговца видна свободная площадка перед прилавком. Бой, снятие блокировки, лут и покупки не проверялись.</p>' +
    '<h3>Свет и исходники</h3>' +
    '<p>Кадры сняты с Grey Noon 0.2. Шейдер для редактирования не нужен. Совместимость Iris с 1.21.1 вне съёмки не подтверждена. Сведения о профиле и составе комплекта приведены в <code>README.txt</code>.</p>' +
    '<p>В папке <code>art/knell/approaches</code> находятся manifest v1, blueprints.json, NBT, схемы Sponge v3 и редактируемый оригинал. Материалы для A лежат в <code>art/knell/noon</code>. Файлы альбома работают без сети.</p>');
};

function fitLarge() {
  if (!light.open) return;
  const [w, h] = courts[room].frames[shot].pixels;
  const plate = full.firstElementChild;
  const k = nativeSize ? 1 : Math.min(full.clientWidth / w, full.clientHeight / h);
  plate.style.width = Math.floor(w * k) + 'px';
  plate.style.height = Math.floor(h * k) + 'px';
}
function zoom(on, point) {
  const area = full.firstElementChild.getBoundingClientRect();
  const x = point ? (point.clientX - area.left) / area.width : .5;
  const y = point ? (point.clientY - area.top) / area.height : .5;
  nativeSize = on;
  full.classList.toggle('native', on);
  setPressed(byId('scale'), on);
  byId('scale').textContent = on ? 'Вписать' : '1 : 1';
  fitLarge();
  full.scrollLeft = on ? full.scrollWidth * x - full.clientWidth / 2 : 0;
  full.scrollTop = on ? full.scrollHeight * y - full.clientHeight / 2 : 0;
}
function showLarge() {
  byId('light-title').textContent = number(shot) + ' / 08   ·   ' + byId('caption').textContent;
  byId('light-desc').textContent = byId('description').textContent;
  byId('large').src = byId('shot').src;
  byId('large').alt = byId('shot').alt;
  zoom(false);
}
byId('enlarge').onclick = () => { light.showModal(); showLarge(); };
byId('scale').onclick = () => zoom(!nativeSize);
full.onclick = event => zoom(!nativeSize, event);
new ResizeObserver(fitLarge).observe(full);
light.onclose = () => { byId('large').removeAttribute('src'); nativeSize = false; };
all('[data-close]').forEach(btn => btn.onclick = () => btn.closest('dialog').close());
panel.onclick = event => {
  if (event.target !== panel) return;
  const r = panel.getBoundingClientRect();
  if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom)
    panel.close();
};
document.addEventListener('keydown', e => {
  if (panel.open || e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) return;
  if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
    if (light.open && nativeSize) return;
    step(e.key === 'ArrowRight' ? 1 : -1);
  } else if (/^[1-4]$/.test(e.key)) {
    show(Number(e.key) - 1, shot);
  } else if (e.code === 'KeyF' && !e.repeat) {
    if (light.open) light.close();
    else byId('enlarge').click();
  } else return;
  e.preventDefault();
});
for (const el of [byId('enlarge'), full]) {
  let start;
  el.addEventListener('touchstart', e => {
    start = !nativeSize && e.touches.length === 1 ? e.touches[0] : null;
  }, {passive: true});
  el.addEventListener('touchend', e => {
    if (!start) return;
    const dx = e.changedTouches[0].clientX - start.clientX;
    const dy = e.changedTouches[0].clientY - start.clientY;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.5) {
      if (e.cancelable) e.preventDefault();
      step(dx < 0 ? 1 : -1);
    }
    start = null;
  }, {passive: false});
}
window.addEventListener('hashchange', openHash);
openHash();
