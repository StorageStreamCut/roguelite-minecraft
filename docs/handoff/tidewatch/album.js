'use strict';
const $ = id => document.getElementById(id);
const pad = n => String(n).padStart(2, '0');
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const urls = new Map();

// The standalone album lazily decodes the very same WebP files as the checkout.
function image(id) {
  if (!window.packed) return 'views/' + id + '.webp';
  if (!urls.has(id)) {
    const bytes = Uint8Array.from(atob(window.packed[id]), c => c.charCodeAt(0));
    urls.set(id, URL.createObjectURL(new Blob([bytes], {type:'image/webp'})));
    delete window.packed[id];
  }
  return urls.get(id);
}

const photos = guide.chapters.flatMap((c, chapter) => c.views.map(([id, title, caption]) =>
  ({id, title, caption, chapter, preview:id, mode:'photos'})));
const tours = guide.panoramas.map(([key, preview, title, caption, yaw, pitch]) =>
  ({id:'pano_' + key, preview, title, caption, yaw, pitch, mode:'tour'}));
const plans = ['day','night'].map((light, i) => ({
  id:'atlas_' + light, mode:'plan', title:i ? 'Остров в сумерках' : 'План цитадели',
  caption:'Север вверху. Выберите номер на плане или название места, чтобы открыть снимок.'
}));
const groups = {photos, tour:tours, plan:plans};
const lookup = new Map([...photos, ...tours, ...plans].map(v => [v.id,v]));
const chosen = {photos:photos[0], tour:tours[0], plan:plans[0]};
const mini = $('mini'), reel = $('reel'), stage = $('stage'), pano = $('pano');
const frame = $('frame'), atlas = $('atlas'), pins = $('pins'), list = $('chapters');
let current, menuKey, roll;

function failed() { $('error').hidden = false; }
for (const el of [frame, atlas.querySelector('img'), mini.querySelector('img')]) el.onerror = failed;
mini.querySelector('img').src = image('atlas_day');
mini.onclick = () => show(chosen.plan);
for (const btn of document.querySelectorAll('[data-tab]')) btn.onclick = () => show(chosen[btn.dataset.tab]);
for (const btn of document.querySelectorAll('[data-light]')) btn.onclick = () => show(lookup.get('atlas_' + btn.dataset.light));
$('togglePins').onclick = () => {
  pins.hidden = !pins.hidden;
  $('togglePins').setAttribute('aria-pressed',String(!pins.hidden));
};

function highlight(btn, on) {
  if (on) btn.setAttribute('aria-current','true');
  else btn.removeAttribute('aria-current');
}

function makeButton(title, action) {
  const b = document.createElement('button');
  b.type = 'button';
  b.title = title;
  b.setAttribute('aria-label', title);
  b.onclick = action;
  return b;
}

guide.plan.forEach(([id, name, x, y], i) => {
  const b = makeButton(name, () => show(lookup.get(id)));
  b.textContent = i + 1;
  b.style.left = x + '%';
  b.style.top = y + '%';
  const label = document.createElement('span');
  label.textContent = name;
  b.append(label);
  b.onmouseenter = b.onfocus = () => list.children[i]?.classList.add('hot');
  b.onmouseleave = b.onblur = () => list.children[i]?.classList.remove('hot');
  pins.append(b);
});

function sidebar() {
  const mode = current.mode;
  const items = mode === 'photos' ? guide.chapters.map(c => [c.views[0][0], c.name])
    : mode === 'tour' ? tours.map(v => [v.id, v.title]) : guide.plan;
  const active = mode === 'photos' ? current.chapter : mode === 'tour' ? tours.indexOf(current) : -1;
  if (menuKey !== mode) {
    menuKey = mode;
    $('listTitle').textContent = {photos:'Маршрут', tour:'Точки обзора', plan:'Места на плане'}[mode];
    list.parentElement.classList.toggle('place', mode === 'plan');
    mini.hidden = mode === 'plan';
    list.replaceChildren();
    items.forEach(([id,name], i) => {
      const btn = makeButton(name, () => show(lookup.get(id)));
      const index = document.createElement('span');
      index.textContent = pad(i + 1);
      btn.append(index,name);
      if (mode === 'plan') {
        btn.onmouseenter = btn.onfocus = () => pins.children[i].classList.add('hot');
        btn.onmouseleave = btn.onblur = () => pins.children[i].classList.remove('hot');
      }
      list.append(btn);
    });
  }
  [...list.children].forEach((el,i) => highlight(el, i === active));
  if (mode !== 'plan') {
    // Project the camera's feet onto the day plan. Cameras over open water can be outside the chart.
    const [,x,y,z] = cameras[current.id];
    const [,ax,ay,az,,,fov] = cameras.atlas_day;
    const scale = 50 / ((ay + 1.62 - y) * Math.tan(fov * Math.PI / 360));
    const u = 50 + (x-ax)*scale, v = 50 + (z-az)*scale;
    $('here').hidden = u < 3 || v < 3 || u > 97 || v > 97;
    $('here').style.left = u + '%';
    $('here').style.top = v + '%';
  }
}

function centerThumb() {
  const selected = reel.querySelector('[aria-current]');
  if (!selected || !reel.clientWidth) return;
  const box = selected.getBoundingClientRect();
  reel.scrollLeft += box.left + box.width/2 - reel.getBoundingClientRect().left - reel.clientWidth/2;
}

function thumbnails() {
  const key = current.mode + (current.chapter ?? '');
  if (reel.dataset.list !== key) {
    reel.dataset.list = key;
    reel.replaceChildren();
    roll = groups[current.mode].filter(item => item.chapter === current.chapter);
    if (current.mode !== 'plan') {
      for (const item of roll) {
        const btn = makeButton(item.title, () => show(item));
        const img = new Image();
        img.alt = '';
        img.loading = 'lazy';
        img.onerror = failed;
        img.src = image(item.preview);
        btn.append(img);
        reel.append(btn);
      }
    }
  }
  const i = roll.indexOf(current);
  $('counter').textContent = pad(i + 1) + ' / ' + pad(roll.length);
  [...reel.children].forEach((el,n) => highlight(el,n === i));
  centerThumb();
}
new ResizeObserver(centerThumb).observe(reel);

function show(item, jump = true) {
  current = item || photos[0];
  const {mode,id,title,caption} = current;
  chosen[mode] = current;
  $('error').hidden = true;
  stage.className = mode;
  frame.hidden = mode !== 'photos';
  pano.hidden = mode !== 'tour';
  atlas.hidden = $('daylight').hidden = mode !== 'plan';
  reel.hidden = mode === 'plan';
  if (mode === 'tour') {
    for (const face of faces) face.src = image(id + '_' + face.dataset.side);
    center();
  } else if (mode === 'photos') {
    frame.src = image(id);
    frame.alt = title + '. ' + caption;
  } else {
    atlas.querySelector('img').src = $('rawPlan').href = image(id);
    for (const btn of document.querySelectorAll('[data-light]')) highlight(btn,id.endsWith(btn.dataset.light));
    for (const pin of pins.children) pin.classList.remove('hot');
  }
  for (const btn of document.querySelectorAll('[data-tab]')) highlight(btn,btn.dataset.tab === mode);
  $('title').textContent = title;
  $('text').textContent = mode === 'tour' ? caption + ' Потяните кадр для осмотра.' : caption;
  sidebar();
  thumbnails();
  cameraInfo();
  if (jump && window.innerWidth <= 900 && window.scrollY > stage.offsetTop) window.scrollTo(0,0);
  try { history.replaceState(null,'','#' + id); } catch { /* Local viewers may restrict history. */ }
}

function step(direction) {
  const choices = groups[current.mode], i = choices.indexOf(current);
  show(choices[(i + direction + choices.length) % choices.length]);
}
$('prev').onclick = () => step(-1);
$('next').onclick = () => step(1);
window.addEventListener('hashchange', () => show(lookup.get(location.hash.slice(1))));

// Camera convention in Minecraft Java: yaw 0 points south. Positive pitch looks down.
// Each unwarped face is placed 540 CSS pixels from the eye. A 1 px overlap hides subpixel gaps.
const turns = {s:'Y(0deg)', w:'Y(-90deg)', n:'Y(180deg)', e:'Y(90deg)', u:'X(-90deg)', d:'X(90deg)'};
const faces = Object.entries(turns).map(([side, turn]) => {
  const img = new Image();
  img.draggable = false;
  img.alt = '';
  img.dataset.side = side;
  img.dataset.transform = 'rotate' + turn + ' translateZ(-540px)';
  img.onerror = failed;
  $('cube').append(img);
  return img;
});
let yaw, pitch, fov;
function render() {
  if (pano.hidden) return;
  const focal = Math.max(pano.clientHeight,pano.clientWidth / 2.45) / (2 * Math.tan(fov * Math.PI / 360));
  const transform = 'perspective(' + focal + 'px) translateZ(' + (focal - 0.5) + 'px) ' +
    'rotateX(' + (-pitch) + 'deg) rotateY(' + yaw + 'deg) ';
  for (const img of faces) img.style.transform = transform + img.dataset.transform;
  $('wheel').style.transform = 'rotate(' + (180-yaw) + 'deg)';
  if (!$('camera').hidden) cameraInfo();
}

function center() {
  yaw = current.yaw;
  pitch = current.pitch;
  fov = 77;
  render();
}
function zoom(delta) {
  fov = clamp(fov + delta, 30, 96);
  render();
}
function pan(dx,dy) {
  yaw = (yaw + dx) % 360;
  pitch = clamp(pitch + dy, -90, 90);
  render();
}

new ResizeObserver(render).observe(pano);
const pointers = new Map();
const span = () => {
  const [a,b] = pointers.values();
  return Math.hypot(a.x - b.x, a.y - b.y);
};
pano.onpointerdown = e => {
  if (e.target.closest('button') || e.button !== 0) return;
  pano.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX, y:e.clientY});
};
pano.onpointermove = e => {
  const point = pointers.get(e.pointerId);
  if (!point) return;
  const two = pointers.size === 2;
  const old = two ? span() : 0;
  const dx = point.x - e.clientX, dy = point.y - e.clientY;
  point.x = e.clientX;
  point.y = e.clientY;
  if (two) {
    zoom((old - span()) * .16);
  } else {
    const speed = fov / Math.max(220, pano.clientHeight);
    pan(dx * speed, dy * speed);
  }
};
pano.onlostpointercapture = pano.onpointerup = pano.onpointercancel = e => pointers.delete(e.pointerId);
pano.addEventListener('wheel', e => {
  e.preventDefault();
  zoom(Math.sign(e.deltaY) * 4);
}, {passive:false});
for (const b of document.querySelectorAll('[data-step]')) {
  b.onclick = () => b.dataset.step === 'reset' ? center() : zoom(b.dataset.step === 'in' ? -8 : 8);
}

const help = 'Для высотных видов сначала включите полёт в творческом режиме.';
function cameraInfo() {
  const [time,x,y,z,angle,tilt,field] = cameras[current.id];
  const tour = current.mode === 'tour';
  const a = tour ? Math.round((yaw + 540) % 360 - 180) : angle;
  const p = tour ? Math.round(pitch) : tilt;
  $('tp').value = '/tp @s ' + [x,y,z,a,p].join(' ');
  $('cameraText').textContent = '/time set ' + time + '   ·   Поле зрения ' + (tour ? Math.round(fov) : field) + '°';
  $('copyNotice').textContent = help;
}
function toggleCamera(on) {
  $('camera').hidden = !on;
  $('coords').setAttribute('aria-expanded', String(on));
  if (on) cameraInfo();
}
$('coords').onclick = () => toggleCamera($('camera').hidden);
$('tp').onclick = e => e.target.select();
$('copyButton').onclick = async () => {
  const cmd = $('tp');
  let done = false;
  try {
    await navigator.clipboard.writeText(cmd.value);
    done = true;
  } catch {
    cmd.select();
    try { done = document.execCommand('copy'); } catch { /* Leave a selectable command. */ }
  }
  $('copyNotice').textContent = done ? 'Команда скопирована.' : 'Скопируйте выделенную команду.';
};
document.addEventListener('pointerdown', e => {
  if (!$('camera').hidden && !e.target.closest('#camera, #coords')) toggleCamera(false);
});

function setFocus(on) {
  toggleCamera(false);
  document.body.classList.toggle('focus',on);
  $('leave').hidden = !on;
  window.scrollTo(0,0);
  if (on) $('leave').focus({preventScroll:true});
  else $('expand').focus({preventScroll:true});
}
async function expand() {
  const on = !document.body.classList.contains('focus');
  setFocus(on);
  try {
    if (on && document.fullscreenEnabled) await document.documentElement.requestFullscreen();
    if (!on && document.fullscreenElement) await document.exitFullscreen();
  } catch { /* CSS focus mode also works when the embed or browser disallows fullscreen. */ }
}
document.onfullscreenchange = () => { if (!document.fullscreenElement) setFocus(false); };
$('expand').onclick = $('leave').onclick = expand;
let start;
frame.onpointerdown = e => { start = [e.clientX,e.clientY]; };
frame.onpointercancel = () => { start = undefined; };
frame.onclick = e => {
  if (start && Math.abs(e.clientX - start[0]) > 50 && Math.abs(e.clientY - start[1]) < 40) {
    step(e.clientX < start[0] ? 1 : -1);
  } else expand();
  start = undefined;
};
window.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    if (!$('camera').hidden) toggleCamera(false);
    else if (document.body.classList.contains('focus')) expand();
    return;
  }
  if (e.ctrlKey || e.metaKey || e.altKey || e.target instanceof HTMLInputElement) return;
  const moving = current.mode === 'tour';
  switch (e.key) {
    case 'ArrowLeft': moving ? pan(-7,0) : step(-1); break;
    case 'ArrowRight': moving ? pan(7,0) : step(1); break;
    case 'ArrowUp': if (!moving) return; pan(0,-6); break;
    case 'ArrowDown': if (!moving) return; pan(0,6); break;
    case '+': case '=': if (!moving) return; zoom(-5); break;
    case '-': if (!moving) return; zoom(5); break;
    case '0': if (!moving) return; center(); break;
    case 'PageUp': step(-1); break;
    case 'PageDown': step(1); break;
    default: if (e.code === 'KeyF') expand(); else return;
  }
  e.preventDefault();
});

show(lookup.get(location.hash.slice(1)), false);
