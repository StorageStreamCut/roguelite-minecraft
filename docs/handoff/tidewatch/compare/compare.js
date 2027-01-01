'use strict';

const $ = selector => document.querySelector(selector);
const embedded = $('#photos');
const files = embedded ? JSON.parse(embedded.textContent) : null;
embedded?.remove();
const modes = ['split', 'before', 'after', 'grid'];
const periods = {day: 'День', night: 'Ночь'};
const names = {before: 'До', after: 'После'};
const route = $('#route');
const jump = $('#jump');
const stage = $('.stage');
const wipe = $('#wipe');
const details = $('#details');
const points = [];
let generation = 0;
let state;

function source(folder, key) {
  const name = folder + '/' + key;
  return files ? 'data:image/webp;base64,' + files[name] : name + '.webp';
}

function buildRoute() {
  for (const [area, scenes] of sections) {
    const heading = document.createElement('h3');
    heading.textContent = area;
    route.append(heading);
    jump.add(new Option(area, String(points.length)));
    for (const [id, title, note] of scenes) {
      const index = points.length;
      const button = document.createElement('button');
      button.className = 'point';
      button.dataset.id = id;
      const thumb = new Image(256, 144);
      thumb.removeAttribute('height');
      thumb.alt = '';
      thumb.decoding = 'async';
      const text = document.createElement('span');
      text.textContent = title;
      button.append(thumb, text);
      button.addEventListener('click', () => select({index}));
      route.append(button);
      points.push({id, area, title, note, thumb, button});
    }
  }
}

function fromHash() {
  const [id, time, mode] = location.hash.slice(1).split('/');
  const index = Math.max(0, points.findIndex(p => p.id === id));
  return {index, time: time === 'night' ? time : 'day', mode: modes.includes(mode) ? mode : 'split'};
}

function reveal(button) {
  const frame = button.getBoundingClientRect();
  const box = route.getBoundingClientRect();
  // Scroll only the catalogue, never the main image on narrow screens.
  if (frame.top < box.top) route.scrollTop += frame.top - box.top - 26;
  if (frame.bottom > box.bottom) route.scrollTop += frame.bottom - box.bottom + 5;
  if (frame.left < box.left || frame.right > box.right) {
    route.scrollLeft += (frame.left + frame.right - box.left - box.right) / 2;
  }
}

async function paint(point, time, mode) {
  const current = ++generation;
  const status = $('#status');
  stage.setAttribute('aria-busy', 'true');
  stage.dataset.mode = mode;
  wipe.disabled = mode !== 'split';
  status.textContent = 'Загрузка кадров…';
  const times = mode === 'grid' ? ['day', 'night'] : [time];
  const phases = mode === 'grid' || mode === 'split' ? ['before', 'after'] : [mode];
  const pictures = [];
  const ready = [];
  for (const period of times) {
    for (const phase of phases) {
      const figure = document.createElement('figure');
      figure.className = phase;
      const image = new Image(1920, 1080);
      image.alt = [point.title, periods[period], names[phase]].join(' · ');
      image.src = source(phase, point.id + '_' + period);
      const label = document.createElement('figcaption');
      label.textContent = mode === 'grid' ? periods[period] + ' · ' + names[phase] : names[phase];
      figure.append(image, label);
      pictures.push(figure);
      ready.push(image.decode());
    }
  }
  try {
    await Promise.all(ready);
    if (current !== generation) return;
    $('#pictures').replaceChildren(...pictures);
    status.textContent = '';
  } catch {
    if (current !== generation) return;
    $('#pictures').replaceChildren();
    status.textContent = 'Не удалось открыть кадр. Проверьте, что альбом скачан целиком.';
  } finally {
    if (current === generation) stage.setAttribute('aria-busy', 'false');
  }
}

function select(changes, writeHash = true) {
  const previous = state;
  state = {...state, ...changes};
  const {index, time, mode} = state;
  const point = points[index];
  const count = String(index + 1).padStart(2, '0') + ' / ' + points.length;
  $('#counter').textContent = count;
  $('#title').textContent = point.title;
  $('#note').textContent = point.note;
  jump.selectedIndex = sections.findIndex(([title]) => title === point.area);
  for (const p of points) {
    p.button.setAttribute('aria-current', String(p === point));
    if (time !== previous?.time) p.thumb.src = source('thumb', p.id + '_' + time);
  }
  for (const b of document.querySelectorAll('[data-period]')) {
    b.setAttribute('aria-pressed', String(mode === 'grid' || b.dataset.period === time));
    b.title = mode === 'grid' ? 'Показать только ' + periods[b.dataset.period].toLowerCase()
                              : periods[b.dataset.period] + ' · ' + cameras[point.id + '_' + b.dataset.period][0];
  }
  for (const b of document.querySelectorAll('button[data-mode]')) {
    b.setAttribute('aria-pressed', String(b.dataset.mode === mode));
  }
  const [ticks, ...camera] = cameras[point.id + '_' + time];
  $('#scene').textContent = count + ' · ' + point.title;
  $('#settings').textContent = 'Поле зрения ' + camera.pop() + '° · 1920 × 1080 · яркость 45%';
  $('#commands').textContent = '/tp @s ' + camera.join(' ') + '\n' +
    (mode === 'grid' ? '/time set 5400\n/time set 17500' : '/time set ' + ticks);
  if (writeHash) {
    const link = '#' + [point.id, time, mode].join('/');
    try { history.replaceState(null, '', link); }
    catch { if (location.hash !== link) location.hash = link; }
  }
  paint(point, time, mode);
  if (index !== previous?.index) requestAnimationFrame(() => reveal(point.button));
}

function step(delta) {
  select({index: (state.index + delta + points.length) % points.length});
}

function setTime(time) {
  select({time, mode: state.mode === 'grid' ? 'split' : state.mode});
}

function moveDivider() {
  stage.style.setProperty('--cut', wipe.value + '%');
  wipe.setAttribute('aria-valuetext', 'До ' + wipe.value + '%, после ' + (100 - wipe.value) + '%');
}

function immersive(on) {
  document.documentElement.classList.toggle('immersive', on);
  const title = on ? 'Свернуть' : 'На весь экран';
  $('#full').title = title + ' (F)';
  $('#full').setAttribute('aria-label', title);
  $('#full use').setAttribute('href', on ? '#shrink' : '#expand');
  requestAnimationFrame(() => reveal(points[state.index].button));
}

async function toggleFull() {
  const root = document.documentElement;
  if (document.fullscreenElement) return document.exitFullscreen();
  if (root.classList.contains('immersive')) return immersive(false);
  try { await root.requestFullscreen(); }
  catch { immersive(true); }
}

buildRoute();
moveDivider();
select(fromHash(), false);
wipe.addEventListener('input', moveDivider);
wipe.addEventListener('dblclick', () => { wipe.value = 50; moveDivider(); });
jump.addEventListener('change', () => select({index: Number(jump.value)}));
for (const b of document.querySelectorAll('[data-period]')) b.addEventListener('click', () => setTime(b.dataset.period));
for (const b of document.querySelectorAll('button[data-mode]')) b.addEventListener('click', () => select({mode: b.dataset.mode}));
$('#next').addEventListener('click', () => step(1));
$('#prev').addEventListener('click', () => step(-1));
$('#info').addEventListener('click', () => details.showModal());
$('#dismiss').addEventListener('click', () => details.close());
details.addEventListener('click', e => {
  const bounds = details.getBoundingClientRect();
  if (e.target === details && (e.clientX < bounds.left || e.clientX > bounds.right ||
      e.clientY < bounds.top || e.clientY > bounds.bottom)) details.close();
});
$('#full').addEventListener('click', toggleFull);
document.addEventListener('fullscreenchange', () => immersive(Boolean(document.fullscreenElement)));
window.addEventListener('hashchange', () => select(fromHash(), false));
window.addEventListener('keydown', event => {
  if (event.altKey || event.ctrlKey || event.metaKey || details.open || event.target === jump) return;
  if (event.target === wipe && wipe.matches(':focus-visible') && event.key.startsWith('Arrow')) return;
  if (event.key === 'ArrowRight') step(1);
  else if (event.key === 'ArrowLeft') step(-1);
  else if (event.code === 'KeyN') setTime(state.time === 'day' ? 'night' : 'day');
  else if (event.code === 'KeyF') toggleFull();
  else if (event.key === 'Escape') immersive(false);
  else if (/^[1-4]$/.test(event.key)) select({mode: modes[Number(event.key) - 1]});
  else return;
  event.preventDefault();
});
window.addEventListener('resize', () => reveal(points[state.index].button));
