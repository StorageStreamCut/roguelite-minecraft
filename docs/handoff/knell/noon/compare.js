'use strict';
const embedded = {};
const scenes = [
  { id: 'market', name: 'Площадь весов', camera: '−55,5  84  −12,5   ·   −178° / −14°   ·   FOV 70°',
    note: 'Слева от герба обрушилась крыша. Сквозь пролом видны сломанные стропила. На мостовой зелёную печать сменили тёмные плиты со следами ржавчины.' },
  { id: 'cloth', name: 'Улица красильщиков', camera: '55,5  88  11,5   ·   2° / −15°   ·   FOV 69°',
    note: 'За синим полотном обвалился чердак. Стёкла потемнели, а ткань на рамах выцвела и порвалась. Над входом уцелел ромб гильдии.' },
  { id: 'arch', name: 'Под мостом', camera: '−2,5  79  −40,5   ·   −10° / −10°   ·   FOV 68°',
    note: 'Вместо ряда светящихся знаков на опорах остались ржавые стяжки. Из швов свисают корни. По краям русла лежат обломки, середина прохода свободна.' }
];
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const modal = $('dialog');
let light = 'plain';
let mode = 'pair';
let active = 0;
let side = 'after';

function frame(id, state) {
  const name = id + '-' + light + '-' + state + '.webp';
  return embedded[name] || 'frames/' + name;
}

function attachRange(box, scene) {
  const range = $('input', box);
  range.setAttribute('aria-label', scene.name + ' · доля исходного кадра');
  function slide() {
    box.style.setProperty('--cut', range.value + '%');
    range.setAttribute('aria-valuetext', 'До ' + Math.round(range.value) + '%');
  }
  range.addEventListener('input', slide);
  range.addEventListener('dblclick', () => { range.value = 50; slide(); });
  slide();
}

function showPair(box, scene, layout) {
  box.className = 'images ' + layout;
  for (const [state, label] of [['before', 'до'], ['after', 'после']]) {
    const img = $('.' + state + ' img', box);
    const key = [scene.id, light, state].join('/');
    if (img.dataset.key !== key) {
      img.alt = scene.name + ', ' + label + (light === 'plain' ? ', без шейдера' : ', Grey Noon 0.2');
      img.src = frame(scene.id, state);
      img.dataset.key = key;
    }
  }
}

function updateGroup(key, value) {
  for (const btn of $$('[data-' + key + ']')) btn.setAttribute('aria-pressed', btn.dataset[key] === value);
}

function showLarge() {
  const scene = scenes[active];
  $('.zoomtitle h2').textContent = scene.name;
  $('#switch').textContent = light === 'plain' ? 'Без шейдера' : 'Grey Noon';
  $('#switch').setAttribute('aria-pressed', light === 'shader');
  $('#switch').title = light === 'plain' ? 'Включить Grey Noon' : 'Выключить Grey Noon';
  updateGroup('side', side);
  showPair($('#zoom .images'), scene, side === 'wipe' ? 'wipe' : 'just-' + side);
}

function update() {
  updateGroup('light', light);
  updateGroup('mode', mode);
  $('#paper-mode').textContent = (light === 'plain' ? 'Без шейдера' : 'С шейдером Grey Noon 0.2') + '  ·  8400';
  $$('#scenes .images').forEach((box, index) => showPair(box, scenes[index], mode));
  if (modal.open) showLarge();
}

function enlarge(index) {
  active = index;
  side = mode === 'wipe' ? 'wipe' : 'after';
  const copy = $('.images', $('#row').content).cloneNode(true);
  $('#zoom').replaceChildren(copy);
  attachRange(copy, scenes[active]);
  showLarge();
  modal.showModal();
}

scenes.forEach((scene, i) => {
  const row = $('.scene', $('#row').content).cloneNode(true);
  row.id = scene.id;
  $('.number', row).textContent = '0' + (i + 1);
  $('h2', row).textContent = scene.name;
  $('.note', row).textContent = scene.note;
  $('.camera', row).textContent = scene.camera;
  $('.expand', row).setAttribute('aria-label', 'Увеличить · ' + scene.name);
  $('.expand', row).addEventListener('click', () => enlarge(i));
  attachRange($('.images', row), scene);
  $('#scenes').append(row);
});

for (const btn of $$('[data-light]')) btn.addEventListener('click', () => { light = btn.dataset.light; update(); });
for (const btn of $$('[data-mode]')) btn.addEventListener('click', () => { mode = btn.dataset.mode; update(); });
for (const btn of $$('[data-side]')) btn.addEventListener('click', () => { side = btn.dataset.side; showLarge(); });
$('#close').addEventListener('click', () => modal.close());
$('#switch').addEventListener('click', () => { light = light === 'plain' ? 'shader' : 'plain'; update(); });
modal.addEventListener('keydown', (event) => {
  if (event.target.type === 'range' || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
    event.preventDefault();
    side = event.key === 'ArrowLeft' ? 'before' : 'after';
    showLarge();
  }
});
update();
