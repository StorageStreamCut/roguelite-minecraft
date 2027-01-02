"""Build a 100% standalone, file://-safe docs/cosmetics/catalog.html with ZERO fetch() calls."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONCEPTS = ROOT / "docs/cosmetics/concepts.json"
OUT = ROOT / "docs/cosmetics/catalog.html"
REL_BASE = "https://github.com/StorageStreamCut/roguelite-minecraft/releases/download/cosmetics-media-v2"

HTML = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LastCitadel — Реликвии Пепла и Клятвы (240 концептов · 24 3D-прототипа)</title>
<style>
  :root {
    --bg: #11151d; --panel: #191f2a; --panel-hi: #222a38; --line: #343d50;
    --text: #f0ece2; --muted: #aeb6c7;
    --common: #7b8492; --rare: #52a4a5; --epic: #a272c4; --mythic: #dfa255;
    --ok: #59be9a;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: "Segoe UI", system-ui, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.48;
  }
  header {
    padding: 24px 24px 16px; border-bottom: 1px solid var(--line);
    max-width: 1520px; margin: 0 auto;
  }
  h1 { margin: 0 0 6px; font-size: 26px; }
  .subtitle { color: var(--muted); max-width: 1000px; margin: 0 0 12px; font-size: 14px; }
  .badges { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; }
  .badge { padding: 4px 10px; border-radius: 4px; background: var(--panel-hi); border: 1px solid var(--line); }
  main { max-width: 1520px; margin: 0 auto; padding: 18px 24px 70px; }
  section { margin-bottom: 34px; }
  h2 { font-size: 20px; margin: 0 0 12px; border-left: 4px solid var(--mythic); padding-left: 11px; }
  .big-grid { display: grid; grid-template-columns: 1fr; gap: 16px; }
  .big-grid img { width: 100%; border-radius: 6px; border: 1px solid var(--line); cursor: zoom-in; display: block; }
  .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
  .tab {
    background: var(--panel); color: var(--text); border: 1px solid var(--line);
    padding: 6px 11px; border-radius: 4px; font-size: 12px; cursor: pointer;
  }
  .tab.active { border-color: var(--mythic); background: #2c2419; color: #f6d5a0; }
  .controls {
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px;
    position: sticky; top: 0; z-index: 20; background: rgba(17,21,29,.96); padding: 10px 0; border-bottom: 1px solid var(--line);
  }
  select, input, button {
    background: var(--panel); color: var(--text); border: 1px solid var(--line);
    padding: 7px 11px; border-radius: 4px; font-size: 13px;
  }
  button { cursor: pointer; }
  button.primary { border-color: var(--ok); color: #9cf0d1; }
  button.primary:hover { background: #1a3129; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 12px; }
  .card {
    background: var(--panel); border: 1px solid var(--line); border-top: 3px solid var(--common);
    border-radius: 6px; padding: 10px; display: flex; flex-direction: column; gap: 6px;
  }
  .card.rare { border-top-color: var(--rare); }
  .card.epic { border-top-color: var(--epic); }
  .card.mythic { border-top-color: var(--mythic); }
  .card.approved { box-shadow: 0 0 0 2px var(--ok); }
  .sketch { width: 100%; border-radius: 4px; border: 1px solid #2d3546; cursor: zoom-in; display: block; background: #161b24; }
  .card-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .cid { font-size: 11px; color: var(--muted); font-family: ui-monospace, monospace; }
  .tier { font-size: 10px; padding: 2px 6px; border-radius: 3px; text-transform: uppercase; letter-spacing: .5px; }
  .tier.common { color: #c8cfd9; background: rgba(123,132,146,.22); }
  .tier.rare { color: #8ad6d7; background: rgba(82,164,165,.24); }
  .tier.epic { color: #d1aaec; background: rgba(162,114,196,.24); }
  .tier.mythic { color: #f6c982; background: rgba(223,162,85,.24); }
  .card h3 { margin: 0; font-size: 14px; }
  .meta { font-size: 12px; color: #d8d3c9; }
  .approve-row { display: flex; justify-content: space-between; align-items: center; margin-top: auto; padding-top: 6px; border-top: 1px solid #2a3242; font-size: 12px; }
  .approve-row label { display: flex; align-items: center; gap: 6px; cursor: pointer; color: #ade8d3; }
  .proto-links { display: flex; flex-wrap: wrap; gap: 5px; font-size: 11px; margin-top: 4px; }
  .proto-links a { color: #96d8d2; text-decoration: none; padding: 3px 7px; border: 1px solid #355857; border-radius: 3px; }
  .proto-links a:hover { background: #1d3232; }
  .proto-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(460px, 1fr)); gap: 16px; }
  .proto-card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 12px; }
  .proto-card img { width: 100%; border-radius: 4px; border: 1px solid #2c3445; cursor: zoom-in; display: block; margin-bottom: 8px; }
  .modal { position: fixed; inset: 0; background: rgba(6,8,12,.94); display: none; align-items: center; justify-content: center; padding: 20px; z-index: 99; cursor: zoom-out; }
  .modal.open { display: flex; }
  .modal img { max-width: 96vw; max-height: 94vh; border-radius: 6px; border: 1px solid var(--line); }
</style>
</head>
<body>
<header>
  <h1>LastCitadel · Реликвии Пепла и Клятвы</h1>
  <p class="subtitle">Полностью автономный каталог (работает напрямую по <code>file://</code> без сервера): <b>240 оригинальных концептов</b> (12 категорий × 20), <b>240 эскизов</b> и <b>24 3D-прототипа</b> (20 анимированных + 4 статичных). Клик по любой картинке открывает её на весь экран.</p>
  <div class="badges">
    <span class="badge">Статус: WAITING_FOR_APPROVAL</span>
    <span class="badge">Minecraft 1.21.1 / NeoForge 21.1.269</span>
    <span class="badge">40 видео H.264 на GitHub Releases</span>
    <span class="badge">Отмечено вами: <b id="apCount">0</b></span>
  </div>
</header>
<main>
  <section>
    <h2>Крупный просмотр: все 24 прототипа в Minecraft 1.21.1</h2>
    <div class="big-grid">
      <img src="../handoff/cosmetics/mc_page_1.webp" alt="Minecraft 1-12" onclick="zoom(this.src)">
      <img src="../handoff/cosmetics/mc_page_2.webp" alt="Minecraft 13-24" onclick="zoom(this.src)">
    </div>
  </section>
  <section>
    <h2>24 готовых 3D-прототипа (крупные карточки, 4 ракурса, посадка, видео)</h2>
    <div id="protos" class="proto-grid"></div>
  </section>
  <section>
    <h2>Полный каталог #001–#240 (отмечайте галочкой для одобрения)</h2>
    <div id="catTabs" class="tabs"></div>
    <div class="controls">
      <select id="fTheme"><option value="">Все темы (12)</option></select>
      <select id="fRar"><option value="">Вся редкость</option></select>
      <select id="fProto">
        <option value="">Все 240</option>
        <option value="1">Только 24 3D-прототипа</option>
        <option value="0">Только концепты (216)</option>
        <option value="ap">Только отмеченные мной</option>
      </select>
      <input id="fQ" type="search" placeholder="Поиск (#042, название, материал...)" style="min-width:240px">
      <button id="btnCopy" class="primary">Скопировать одобренные ID</button>
      <button id="btnClear">Сбросить выбор</button>
      <span id="count" class="cid"></span>
    </div>
    <div id="grid" class="grid"></div>
  </section>
</main>
<div id="modal" class="modal" onclick="this.classList.remove('open')"><img id="mImg" alt=""></div>
<script>
const data = __DATA_JSON__;
const REL_BASE = '__REL_BASE__';
const RAR_RU = { common: "Ремесленный", rare: "Орденский", epic: "Реликтовый", mythic: "Печать Ночи" };
const THEME_RU = {};
const STORE = 'lc_cosmetics_approved_v2';
let approved = new Set(JSON.parse(localStorage.getItem(STORE) || '[]'));
let activeCat = '';

function zoom(src) { document.getElementById('mImg').src = src; document.getElementById('modal').classList.add('open'); }
function saveApproved() {
  localStorage.setItem(STORE, JSON.stringify([...approved].sort()));
  document.getElementById('apCount').textContent = approved.size;
}

data.themes.forEach(t => THEME_RU[t.id] = t.name_ru);
const fTheme = document.getElementById('fTheme'), fRar = document.getElementById('fRar');
data.themes.forEach(t => fTheme.add(new Option(`${t.name_ru} (${t.count})`, t.id)));
data.rarity_tiers.forEach(t => fRar.add(new Option(t.name_ru, t.id)));

const tabs = document.getElementById('catTabs');
function addTab(id, label) {
  const b = document.createElement('button');
  b.className = 'tab' + (id === '' ? ' active' : '');
  b.textContent = label;
  b.onclick = () => {
    activeCat = id;
    tabs.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    render();
  };
  tabs.appendChild(b);
}
addTab('', `Все (${data.concepts.length})`);
data.categories.forEach(c => addTab(c.id, `${c.code} ${c.name_ru} (${c.count})`));

const pWrap = document.getElementById('protos');
data.concepts.filter(c => c.prototype).forEach(c => {
  const el = document.createElement('div');
  el.className = `proto-card ${c.rarity}`;
  const vidLinks = c.animated
    ? `<a href="${REL_BASE}/${c.asset_id}_1x.mp4" target="_blank" rel="noopener">Видео 1×</a><a href="${REL_BASE}/${c.asset_id}_025x.mp4" target="_blank" rel="noopener">Видео 0,25×</a>`
    : '';
  el.innerHTML = `
    <div class="card-head"><h3>#${String(c.num).padStart(3,'0')} · ${c.name_ru}</h3><span class="tier ${c.rarity}">${RAR_RU[c.rarity]}</span></div>
    <div class="cid" style="margin-bottom:6px">${c.code} · ${c.category_ru} · ${c.animated ? 'анимированный' : 'статичный'} · socket: ${c.socket}</div>
    <img loading="lazy" src="../handoff/cosmetics/mc_${c.asset_id}.webp" alt="${c.name_ru} в Minecraft" onclick="zoom(this.src)">
    <div class="proto-links">
      <a href="#" onclick="zoom('../handoff/cosmetics/${c.asset_id}_sheet.webp');return false;">4 ракурса Blender</a>
      <a href="#" onclick="zoom('../handoff/cosmetics/${c.asset_id}_classes.webp');return false;">4 класса / фазы</a>
      ${vidLinks}
      <a href="../../art/cosmetics/sources/${c.asset_id}.bbmodel">.bbmodel</a>
      <a href="../../art/cosmetics/sources/${c.asset_id}.blend">.blend</a>
    </div>`;
  pWrap.appendChild(el);
});

function render() {
  const th = fTheme.value, rar = fRar.value, prt = document.getElementById('fProto').value;
  const q = document.getElementById('fQ').value.toLowerCase();
  const list = data.concepts.filter(c =>
    (!activeCat || c.category === activeCat) &&
    (!th || c.theme === th) && (!rar || c.rarity === rar) &&
    (prt === '' || (prt === '1' ? c.prototype : (prt === '0' ? !c.prototype : approved.has(c.code)))) &&
    (!q || JSON.stringify(c).toLowerCase().includes(q) || `#${String(c.num).padStart(3,'0')}`.includes(q))
  );
  document.getElementById('count').textContent = `Показано: ${list.length} / ${data.concepts.length}`;
  const g = document.getElementById('grid');
  g.innerHTML = '';
  list.forEach(c => {
    const card = document.createElement('div');
    card.className = `card ${c.rarity}` + (approved.has(c.code) ? ' approved' : '');
    const numStr = `#${String(c.num).padStart(3,'0')}`;
    card.innerHTML = `
      <img loading="lazy" class="sketch" src="../handoff/cosmetics/${c.sketch}" alt="${c.name_ru}" onclick="zoom(this.src)">
      <div class="card-head"><span class="cid">${numStr} · ${c.code}${c.prototype ? ' · 3D' : ''}</span><span class="tier ${c.rarity}">${RAR_RU[c.rarity]}</span></div>
      <h3>${c.name_ru}</h3>
      <div class="cid">${THEME_RU[c.theme] || c.theme} · ${c.name_en}</div>
      <div class="meta">${c.description}</div>
      <div class="meta"><b>Силуэт:</b> ${c.silhouette}</div>
      <div class="meta"><b>Материалы:</b> ${c.materials}</div>
      <div class="meta"><b>Анимация:</b> ${c.motion}</div>
      ${c.prototype ? `<div class="proto-links"><a href="#" onclick="zoom('../handoff/cosmetics/mc_${c.asset_id}.webp');return false;">Minecraft</a><a href="#" onclick="zoom('../handoff/cosmetics/${c.asset_id}_sheet.webp');return false;">Blender 4x</a></div>` : ''}
      <div class="approve-row">
        <label><input type="checkbox" ${approved.has(c.code) ? 'checked' : ''} data-code="${c.code}"> Одобрить</label>
        <span class="cid">${c.socket}</span>
      </div>`;
    card.querySelector('input').addEventListener('change', e => {
      if (e.target.checked) approved.add(c.code); else approved.delete(c.code);
      card.classList.toggle('approved', e.target.checked);
      saveApproved();
    });
    g.appendChild(card);
  });
}

['fTheme','fRar','fProto','fQ'].forEach(id => document.getElementById(id).addEventListener('input', render));
document.getElementById('btnCopy').onclick = () => {
  const out = [...approved].sort().map(code => {
    const it = data.concepts.find(x => x.code === code);
    return it ? `#${String(it.num).padStart(3,'0')} ${it.code} ${it.asset_id} (${it.name_ru})` : code;
  }).join('\\n');
  navigator.clipboard.writeText(out || '(пока ничего не отмечено)');
  document.getElementById('btnCopy').textContent = `Скопировано (${approved.size})`;
  setTimeout(() => document.getElementById('btnCopy').textContent = 'Скопировать одобренные ID', 1600);
};
document.getElementById('btnClear').onclick = () => { approved.clear(); saveApproved(); render(); };
saveApproved();
render();
</script>
</body>
</html>
"""


def main():
    raw = json.loads(CONCEPTS.read_bytes())
    payload = json.dumps(raw, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = HTML.replace("__DATA_JSON__", payload).replace("__REL_BASE__", REL_BASE)
    assert "fetch(" not in out, "No fetch() allowed in standalone file:// catalog!"
    OUT.write_text(out, encoding="utf-8")
    print(f"WROTE standalone {OUT} ({OUT.stat().st_size / 1024:.1f} KiB, 0 fetch() calls)")


if __name__ == "__main__":
    main()
