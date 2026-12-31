/* A-R02. Local visual study. No Minecraft connection and no stored choices. */
'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  // Hero.java, ClassScreen.style, classes.json (20 ticks/s), ru_ru.json.
  // The hero object is a class symbol. Slot items use the actual starter kit.
  const heroes = [
    {
      id: 'warrior', name: 'Воин', role: 'Ближний бой', object: 'sword', starter: 'Меч и щит',
      slots: [['sword', 'Меч стражи']], passive: 'Закалённый',
      moves: [
        ['ram', 'Таран', 'Рывок оглушает и отбрасывает врагов', 12],
        ['bastion', 'Бастион', 'Снижает урон и провоцирует врагов', 25],
        ['hardened', 'Закалённый', 'Блок усиливает следующий удар']
      ]
    }, {
      id: 'ranger', name: 'Следопыт', role: 'Дальний бой', object: 'bow', starter: 'Короткий лук и кинжал',
      slots: [['bow', 'Короткий лук'], ['dagger', 'Кинжал дозора']], passive: 'Охотник ×2',
      moves: [
        ['volley', 'Шквал стрел', 'Выпускает веер пробивающих стрел', 10],
        ['step', 'Ускользание', 'Перекат ненадолго даёт неуязвимость', 8],
        ['hunt', 'Охотник', 'Повторные попадания по цели усиливают урон']
      ]
    }, {
      id: 'mage', name: 'Маг', role: 'Контроль', object: 'staff', starter: 'Посох',
      slots: [['staff', 'Посох мага']], passive: 'Перегрузка 2/3',
      moves: [
        ['meteor', 'Метеор', 'Вызывает взрыв в точке прицела', 15],
        ['ice', 'Ледяное кольцо', 'Замораживает ближайших врагов', 18],
        ['charge', 'Перегрузка', 'Каждое третье попадание вызывает взрыв']
      ]
    }, {
      id: 'priest', name: 'Жрец', role: 'Поддержка', object: 'book', starter: 'Боевой жезл',
      slots: [['wand', 'Боевой жезл']], passive: 'Благодать',
      moves: [
        ['smite', 'Кара', 'Поражает врагов волной света', 10],
        ['ground', 'Освящение', 'Лечит жреца и союзников поблизости', 30],
        ['grace', 'Благодать', 'Добивание восстанавливает здоровье']
      ]
    }
  ];
  const url = new URLSearchParams(location.search);
  const hudStart = url.get('view') === 'hud';
  const preset = heroes.findIndex(h => h.id === url.get('hero'));
  const playerNames = ['Bran', 'Runa', 'Silas', 'Orin'];
  const allyHp = [18, 15, 11, 16];
  const state = {
    cls: preset < 0 ? (hudStart ? 1 : 0) : preset, hud: hudStart,
    tone: url.get('tone') === 'night' ? 'night' : 'graphite',
    slot: 0, day: url.get('scene') === 'day', raw: false, expanded: false
  };
  const doc = document.documentElement;
  const hero = () => heroes[state.cls];
  const scale = () => doc.style.setProperty('--scale', Math.min(innerWidth / 1920, innerHeight / 1080));
  const attr = (node, value) => node.setAttribute('aria-pressed', String(value));
  const buttons = heroes.map((h, i) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.innerHTML = '<div class="sample">' + Marks(h.object, i === 3 ? 75 : 95, 'mini') + '</div>' + h.name;
    button.addEventListener('click', () => select(i));
    $('select').append(button);
    return button;
  });
  $('directions').innerHTML = Marks('left', 34) + Marks('right', 34);
  $('mission').querySelector('.wallet').innerHTML = Marks('coin', 31) + '36';
  function paintProfile(h) {
    $('profile').innerHTML = Marks(h.id, 106) + '<div><h1>' + h.name + '</h1><div class="role">' + h.role + '</div></div>';
    $('moves').innerHTML = h.moves.map(([mark, name, desc, time], i) => {
      const shortcut = time
        ? '<kbd>' + 'ZX'[i] + '</kbd><span class="cd">·  ' + time + ' с</span>'
        : 'Пассивная';
      return '<div class="move">' + Marks(mark, 65) + '<div><div class="line"><h2>' + name +
        '</h2><span class="small">' + shortcut + '</span></div><p>' + desc + '</p></div></div>';
    }).join('');
    $('loadout').textContent = h.starter;
    all('.relic').forEach((img, i) => { img.hidden = i !== state.cls; });
    buttons.forEach((b, i) => attr(b, i === state.cls));
    $('classes').dataset.hero = h.id;
  }
  function member(n, mine = false) {
    const h = heroes[n];
    const hp = mine ? 16 : allyHp[n];
    const passive = mine ? '<div class="passive">' + Marks(h.moves[2][0], 26) + h.passive + '</div>' : '';
    return '<div class="member' + (mine ? ' own' : '') + '">' + Marks(h.id, mine ? 81 : 45) +
      '<div class="person"><div class="name">' + playerNames[n] + '<span class="count"><b>' + hp +
      '</b> / 20</span></div><div class="hp"><div style="width:' + (hp * 5) + '%"></div></div>' + passive + '</div></div>';
  }
  function equip(n) {
    if (!hero().slots[n]) return;
    state.slot = n;
    $('gear-name').textContent = hero().slots[n][1];
    all('#slots button').forEach((b, i) => attr(b, n === i));
  }
  const ends = [0, 0];
  const frozen = [0, 0];
  let timer = 0;
  function paintTimes() {
    clearTimeout(timer);
    let running = false;
    const now = performance.now();
    all('#skills button').forEach((b, i) => {
      const tenths = frozen[i] || Math.max(0, Math.ceil((ends[i] - now) / 100));
      const time = tenths ? (tenths / 10).toFixed(1).replace('.', ',') + ' с' : '';
      b.querySelector('.clock').textContent = time;
      b.classList.toggle('recovering', !!tenths);
      b.setAttribute('aria-label', hero().moves[i][1] + ' · ' + (time || 'Готово'));
      running ||= ends[i] > now;
    });
    if (running) timer = setTimeout(paintTimes, 80);
  }
  function useAbility(i) {
    if (!state.hud || state.raw || ends[i] > performance.now()) return;
    ends[i] = performance.now() + 1000 * (frozen[i] ? frozen[i] / 10 : hero().moves[i][3]);
    frozen[i] = 0;
    paintTimes();
  }
  function paintHud(h) {
    $('roster').innerHTML = member(state.cls, true) + '<div class="team">' +
      heroes.map((_, n) => n === state.cls ? '' : member(n)).join('') + '</div>';
    $('gear').innerHTML = '<div id="gear-name"></div><div id="slots">' + h.slots.map(([key, name], i) => {
      const figure = Marks(key, key === 'bow' ? 100 : 97);
      return '<button aria-label="' + name + '"><span class="fig">' + figure + '</span><kbd>' + 'RV'[i] + '</kbd></button>';
    }).join('') + '</div>';
    all('#slots button').forEach((b, i) => b.addEventListener('click', () => equip(i)));
    equip(0);
    $('skills').innerHTML = h.moves.slice(0, 2).map(([m], i) =>
      '<button><span class="fig">' + Marks(m, 82) + '<span class="clock"></span></span><kbd>' + 'ZX'[i] + '</kbd></button>'
    ).join('');
    all('#skills button').forEach((b, i) => b.addEventListener('click', () => useAbility(i)));
    ends.fill(0);
    frozen.fill(0);
    frozen[h.id === 'ranger' ? 0 : 1] = h.id === 'ranger' ? 64 : 82;
    paintTimes();
    $('detail').innerHTML = '<strong>' + h.passive + '</strong><p>' + h.moves[2][2] + '</p>';
  }
  function select(index, focus = false) {
    state.cls = (index + heroes.length) % heroes.length;
    state.expanded = false;
    state.raw = false;
    paintProfile(hero());
    paintHud(hero());
    refresh();
    if (focus && !state.hud) buttons[state.cls].focus({preventScroll:true});
  }
  function refresh() {
    doc.dataset.tone = state.tone;
    $('classes').hidden = state.hud;
    $('combat').hidden = !state.hud;
    $('overlay').hidden = state.raw;
    $('sanctuary').hidden = state.day;
    $('outside').hidden = !state.day;
    $('detail').hidden = !state.expanded;
    $('effects').setAttribute('aria-expanded', String(state.expanded));
    $('review').classList.toggle('hud', state.hud);
    $('review').querySelector('[data-command="o"]').textContent = state.raw ? 'O　Вернуть HUD' : 'O　Исходный снимок';
    all('#review button').slice(0, 2).forEach((b, i) => attr(b, (state.tone === 'night') === (i === 1)));
    document.title = 'Last Citadel · ' + (state.hud ? 'HUD' : 'Выбор класса') + ' · ' +
      (state.tone === 'night' ? 'Полярная ночь' : 'Графит') + ' · ' + hero().name;
  }
  function command(key) {
    switch (key) {
      case '1': state.tone = 'graphite'; break;
      case '2': state.tone = 'night'; break;
      case ' ': case 'p': state.tone = state.tone === 'night' ? 'graphite' : 'night'; break;
      case 'arrowleft': case 'arrowright':
        select(state.cls + (key === 'arrowright' ? 1 : -1), buttons.includes(document.activeElement));
        return true;
      case 'escape':
        if (!$('review').hidden) $('review').hidden = true;
        else if (state.raw || state.expanded) { state.raw = false; state.expanded = false; }
        else state.hud = false;
        break;
      case 'enter': case 'h': {
        if (key === 'enter' && state.hud) return false;
        const focused = buttons.indexOf(document.activeElement);
        if (key === 'enter' && focused >= 0 && focused !== state.cls) select(focused);
        state.hud = !state.hud;
        state.raw = false;
        state.expanded = false;
        $('review').hidden = true;
        break;
      }
      case 'b': if (state.hud && !state.raw) state.expanded = !state.expanded; break;
      case 'd': if (state.hud) state.day = !state.day; break;
      case 'o': if (state.hud) state.raw = !state.raw; break;
      case 'r': case 'v': if (state.hud && !state.raw) equip(key === 'r' ? 0 : 1); break;
      case 'z': case 'x': useAbility(key === 'z' ? 0 : 1); break;
      case '?': case '/': $('review').hidden = !$('review').hidden; break;
      default: return false;
    }
    refresh();
    return true;
  }
  $('browse').onclick = () => {
    command('arrowright');
    buttons[state.cls].focus({preventScroll:true});
  };
  $('choose').onclick = () => command('enter');
  $('effects').onclick = () => command('b');
  all('#review button').forEach(b => b.onclick = () => {
    if (b.dataset.command !== '?') $('review').hidden = true;
    command(b.dataset.command);
    b.blur();
  });
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
    const code = e.code;
    const key = code.startsWith('Key') ? code.slice(3).toLowerCase() :
      code.startsWith('Digit') ? code.slice(5) : e.key.toLowerCase();
    if (key === 'enter' && e.target.tagName === 'BUTTON' && !buttons.includes(e.target)) return;
    if (command(key)) e.preventDefault();
  });
  // Tap the scenery to open the comparison controls, not part of the game.
  $('stage').addEventListener('click', e => {
    if (!e.target.closest('button')) command('?');
  });
  addEventListener('resize', scale);
  scale();
  select(state.cls);
})();
