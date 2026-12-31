'use strict';

// Works directly from disk. The optional single-file edition supplies the same WebP files inline.
const byId = id => document.getElementById(id);
const reel = byId('reel'), photo = byId('photo'), pano = byId('panorama');
const sections = {
  inn: album.gallery.filter(item => !item.sha),
  oaths: album.gallery.filter(item => item.sha === oathsSha),
  tour: album.tour
};
const chosen = {inn: '05-hall', oaths: '35-party', tour: 'hall'};
const previews = {bridge: '03-arrival', hall: '05-hall', fire: '08-fire', loft: '11-gallery', table: '35-party'};
const paths = new Map();
function asset(path) {
  if (typeof archive === 'undefined') return path;
  if (!paths.has(path)) {
    const bytes = Uint8Array.fromBase64
      ? Uint8Array.fromBase64(archive[path])
      : Uint8Array.from(atob(archive[path]), c => c.charCodeAt(0));
    paths.set(path, URL.createObjectURL(new Blob([bytes], {type:'image/webp'})));
    delete archive[path];
  }
  return paths.get(path);
}
const view = id => asset('views/' + id + '.webp');
let mode, current, index;
const pad = n => String(n).padStart(2, '0');
const clamp = (v, min, max) => Math.min(max, Math.max(min, v));

function strip() {
  reel.replaceChildren();
  reel.classList.toggle('tour', mode === 'tour');
  for (const tab of document.querySelectorAll('header [data-mode]')) {
    if (tab.dataset.mode === mode) tab.setAttribute('aria-current', 'page');
    else tab.removeAttribute('aria-current');
  }
  sections[mode].forEach((item, i) => {
    const btn = document.createElement('button');
    btn.title = item.title;
    btn.setAttribute('aria-label', item.title);
    const img = new Image();
    img.alt = '';
    img.loading = 'lazy';
    img.src = view(previews[item.id] || item.id);
    btn.append(img);
    if (mode === 'tour') {
      const label = document.createElement('strong');
      label.textContent = item.title;
      btn.append(label);
    }
    btn.onclick = () => show(mode, i);
    reel.append(btn);
  });
}

function show(nextMode, i) {
  const change = nextMode !== mode;
  mode = nextMode;
  const list = sections[mode];
  index = (i + list.length) % list.length;
  current = list[index];
  chosen[mode] = current.id;
  if (change) strip();

  const immersive = mode === 'tour';
  document.querySelector('main').classList.toggle('still', !immersive);
  byId('error').hidden = true;
  photo.hidden = byId('backdrop').hidden = immersive;
  pano.hidden = byId('look').hidden = !immersive;
  if (immersive) {
    for (const img of faces) img.src = asset('tour/' + current.id + '-' + img.dataset.side + '.webp');
    center();
  } else {
    photo.alt = current.title + '. ' + current.caption;
    photo.src = view(current.id);
    byId('backdrop').style.backgroundImage = 'url("' + photo.src + '")';
  }
  byId('title').textContent = current.title;
  byId('caption').textContent = current.caption;
  byId('count').textContent = pad(index + 1) + ' / ' + pad(list.length);
  for (const b of reel.children) b.removeAttribute('aria-current');
  const active = reel.children[index];
  active.setAttribute('aria-current', 'true');
  centerThumbnail();
  try { history.replaceState(null, '', '#' + current.id); } catch { /* Local previews can restrict history. */ }
}

function centerThumbnail() {
  const active = reel.children[index];
  if (!active || !reel.clientWidth) return;
  reel.scrollLeft = active.offsetLeft - reel.offsetLeft + (active.offsetWidth - reel.clientWidth) / 2;
  if (reel.scrollHeight > reel.clientHeight) {
    const top = active.offsetTop - reel.offsetTop;
    if (top < reel.scrollTop + 3 || top + active.offsetHeight > reel.scrollTop + reel.clientHeight - 3) {
      reel.scrollTop = top + (active.offsetHeight - reel.clientHeight) / 2;
    }
  }
}
new ResizeObserver(centerThumbnail).observe(reel);

function openView(id) {
  for (const [section, items] of Object.entries(sections)) {
    const i = items.findIndex(item => item.id === id);
    if (i !== -1) return show(section, i);
  }
  show('inn', sections.inn.findIndex(item => item.id === '05-hall'));
}

for (const tab of document.querySelectorAll('header [data-mode]')) {
  tab.onclick = () => openView(chosen[tab.dataset.mode]);
}
photo.onerror = () => { byId('error').hidden = false; };
byId('prev').onclick = () => show(mode, index - 1);
byId('forward').onclick = () => show(mode, index + 1);
window.addEventListener('hashchange', () => openView(location.hash.slice(1)));

// Minecraft yaw 0 faces south, positive yaw turns to the west, positive pitch looks down.
// The six photos are inside a cube, with perspective at the centre of its viewport.
const cube = byId('cube');
const turns = {s:'Y(0deg)', w:'Y(-90deg)', n:'Y(180deg)', e:'Y(90deg)', u:'X(-90deg)', d:'X(90deg)'};
const faces = Object.entries(turns).map(([side, turn]) => {
  const img = new Image();
  img.draggable = false;
  img.alt = '';
  img.dataset.side = side;
  img.dataset.transform = 'rotate' + turn + ' translateZ(-540px)';
  img.onerror = photo.onerror;
  cube.append(img);
  return img;
});
let yaw, pitch, fov;
const rad = Math.PI / 180;
function render() {
  if (pano.hidden) return;
  const focal = Math.max(pano.clientHeight, pano.clientWidth / 2.45) / (2 * Math.tan(fov * rad / 2));
  // Compose each face on its own. A common preserve-3d parent clipped at the eye plane
  // can cause the browser to discard whole faces at oblique angles.
  const camera = 'perspective(' + focal + 'px) translateZ(' + (focal - 0.5) + 'px) ' +
    'rotateX(' + (-pitch) + 'deg) rotateY(' + yaw + 'deg) ';
  for (const img of faces) img.style.transform = camera + img.dataset.transform;
}
function center() {
  yaw = current.at[3];
  pitch = current.at[4];
  fov = current.id === 'table' ? 59 : 78;
  render();
}
function zoom(step) {
  fov = clamp(fov + step, 30, 96);
  render();
}
byId('closer').onclick = () => zoom(-9);
byId('away').onclick = () => zoom(9);
byId('recenter').onclick = center;
pano.addEventListener('wheel', event => {
  if (event.ctrlKey) return;
  event.preventDefault();
  zoom(Math.sign(event.deltaY) * 5);
}, {passive:false});
new ResizeObserver(render).observe(pano);

let drag;
for (const area of [pano, photo]) {
  area.onpointerdown = e => {
    if (!e.isPrimary || e.button !== 0) return;
    area.setPointerCapture(e.pointerId);
    drag = {x:e.clientX, y:e.clientY, yaw, pitch};
  };
  area.onpointermove = e => {
    if (!drag || !area.hasPointerCapture(e.pointerId) || area !== pano) return;
    const scale = fov / Math.max(300, pano.clientHeight);
    yaw = drag.yaw - (e.clientX - drag.x) * scale;
    pitch = clamp(drag.pitch - (e.clientY - drag.y) * scale, -90, 90);
    render();
  };
  area.onpointerup = e => {
    if (!drag || !area.hasPointerCapture(e.pointerId)) return;
    const dx = e.clientX - drag.x;
    if (area === photo && Math.abs(dx) > Math.max(45, Math.abs(e.clientY - drag.y) * 1.3)) {
      show(mode, index - Math.sign(dx));
    }
    drag = null;
  };
  area.onpointercancel = () => { drag = null; };
}

function expand(on) {
  document.body.classList.toggle('expanded', on);
  byId('return').hidden = !on;
  if (on) {
    byId('return').focus({preventScroll:true});
    document.documentElement.requestFullscreen?.().catch(() => {});
  } else {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    byId('focus').focus({preventScroll:true});
    centerThumbnail();
  }
}
byId('focus').onclick = () => expand(true);
byId('return').onclick = () => expand(false);
document.onfullscreenchange = () => {
  if (!document.fullscreenElement && document.body.classList.contains('expanded')) expand(false);
};

document.onkeydown = e => {
  if (document.querySelector('dialog[open]') || e.ctrlKey || e.metaKey || e.altKey) return;
  const full = document.body.classList.contains('expanded');
  if (e.key === 'Escape' && full) return expand(false);
  if (e.code === 'KeyF') return expand(!full);
  if (mode === 'tour' && e.key.startsWith('Arrow')) {
    e.preventDefault();
    yaw += (e.key === 'ArrowRight' ? 8 : e.key === 'ArrowLeft' ? -8 : 0);
    pitch = clamp(pitch + (e.key === 'ArrowDown' ? 6 : e.key === 'ArrowUp' ? -6 : 0), -90, 90);
    render();
  } else if (['ArrowLeft','ArrowRight','PageUp','PageDown'].includes(e.key)) {
    e.preventDefault();
    show(mode, index + (e.key === 'ArrowLeft' || e.key === 'PageUp' ? -1 : 1));
  }
};

byId('position').onclick = () => {
  const [x,y,z,look,tilt] = current.at;
  const angle = mode === 'tour'
    ? [Math.round(((yaw % 360) + 540) % 360 - 180), Math.round(pitch)]
    : [look,tilt];
  const time = current.time || 12600;
  byId('tp').value = '/tp @s ' + [x,y,z,...angle].join(' ');
  byId('where').textContent = current.title;
  byId('setting').textContent = '/time set ' + time + '   ·   ' +
    (mode === 'tour' ? 'Панорама из шести снимков' : 'Угол обзора ' + current.fov + '°');
  byId('source').textContent = 'Minecraft Java 1.21.1 · NeoForge 21.1.269 · B ' + (current.sha || album.sha).slice(0,7) +
    (current.sha ? ' · Стол с фигурами C-R04' : ' · До замены сервировки на галерее');
  byId('copy').textContent = 'Копировать';
  byId('location').showModal();
};
byId('copy').onclick = async () => {
  const field = byId('tp');
  field.select();
  try {
    await navigator.clipboard.writeText(field.value);
    byId('copy').textContent = 'Скопировано';
  } catch {
    field.focus();
    field.select();
    byId('copy').textContent = 'Выделено';
  }
};
for (const dialog of document.querySelectorAll('dialog')) {
  dialog.querySelector('.exit').onclick = () => dialog.close();
  dialog.onclick = e => {
    const b = dialog.getBoundingClientRect();
    if (e.target === dialog && (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)) dialog.close();
  };
}

// Approximate positions on the central 1.05:1 crop of the actual overhead shot, north up.
const locations = [
  ['Мост', '03-arrival', 50, 15], ['Общий зал', '05-hall', 50, 45],
  ['Стойка', '07-bar', 42.5, 61], ['Кухня', '13-kitchen', 27, 62],
  ['Четыре клятвы', '27-alcove', 36, 50], ['Очаг', '08-fire', 50, 73],
  ['Терраса', '14-terrace', 76, 52], ['Пристань', '15-wharf', 50, 86]
];
locations.forEach(([label,id,x,y],i) => {
  const pin = document.createElement('button'), link = document.createElement('button');
  pin.textContent = i + 1;
  pin.setAttribute('aria-label',label);
  pin.title = label;
  pin.style.left = x + '%';
  pin.style.top = y + '%';
  const n = document.createElement('span');
  n.textContent = pad(i + 1);
  link.append(n, label);
  for (const btn of [pin,link]) {
    btn.onpointerenter = btn.onfocus = () => [pin,link].forEach(b => b.classList.add('active'));
    btn.onpointerleave = btn.onblur = () => [pin,link].forEach(b => b.classList.remove('active'));
    btn.onclick = () => { byId('mapDialog').close(); openView(id); };
  }
  byId('pins').append(pin);
  byId('places').append(link);
});
byId('whole').onclick = () => { byId('mapDialog').close(); openView('18-plan'); };
byId('plan').onclick = () => {
  byId('roof').src = view('18-plan');
  byId('mapDialog').showModal();
};
openView(location.hash.slice(1) || chosen.inn);
