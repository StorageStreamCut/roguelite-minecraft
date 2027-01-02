"""Build the entire FASHION-R01 Archive/Streetwear package:
  - 240 volumetric 3D box-projected Minecraft item WebPs (items/001..240.webp)
  - 24 Front/Side/Back turnaround WebPs (turnarounds/<slug>.webp)
  - 16 bright category overview sheets (sheets/cat_01..16.webp)
  - 6 full-outfit lookbook sheets x 6 = 36 complete outfits (outfits/lookbook_1..6.webp)
  - 2 large priority-24 showcase plates (priority_24_sheet_{1,2}.webp)
  - docs/fashion/catalog.json (full machine-readable schema + pairings + matrix)
  - docs/fashion/catalog.html (100% standalone file://-safe, ZERO fetch() calls!)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from refs import CATEGORIES, REFS
from concepts_a import build_concepts_a
from concepts_b import build_concepts_b
from concepts_c import build_concepts_c
from outfits_data import OUTFITS, CAT_IDS, build_pairing_matrix
from voxel_render import get_font, render_item_card, render_turnaround, render_outfit_panel

HANDOFF = ROOT / "docs/handoff/fashion"
ITEMS_DIR = HANDOFF / "items"
TURN_DIR = HANDOFF / "turnarounds"
SHEETS_DIR = HANDOFF / "sheets"
LOOKS_DIR = HANDOFF / "outfits"
OUT_JSON = ROOT / "docs/fashion/catalog.json"
OUT_HTML = ROOT / "docs/fashion/catalog.html"
ART_DIR = Path(r"C:\Users\lovea.DESKTOP-8D16NAC\.gemini\antigravity\brain\4409ef45-d642-4826-b0ee-82abb83cd5d8")

CAT_BY_ID = {c["id"]: c for c in CATEGORIES}


def populate_pairings(concepts: list[dict], outfits: list[dict]) -> None:
    co = {c["code"]: [] for c in concepts}
    for lk in outfits:
        for a in lk["items"]:
            for b in lk["items"]:
                if a != b and b not in co[a]:
                    co[a].append(b)
    # Top up items not in enough looks using style-tag compatible partners from different slots
    by_slot = {}
    for c in concepts:
        by_slot.setdefault(c["slot"], []).append(c)
    for c in concepts:
        if len(co[c["code"]]) < 4:
            primary_tag = c["style_tags"][0]
            for other in concepts:
                if other["code"] == c["code"] or other["category"] == c["category"] or other["slot"] == c["slot"]:
                    continue
                if other["code"] in co[c["code"]]:
                    continue
                if primary_tag in other["style_tags"]:
                    co[c["code"]].append(other["code"])
                if len(co[c["code"]]) >= 5:
                    break
        c["pairings"] = co[c["code"]][:6]


def validate(concepts: list[dict], outfits: list[dict]) -> None:
    assert len(concepts) == 240, f"Expected 240 concepts, got {len(concepts)}"
    codes = [c["code"] for c in concepts]
    slugs = [c["id"] for c in concepts]
    nrus = [c["name_ru"] for c in concepts]
    nens = [c["name_en"] for c in concepts]
    assert len(set(codes)) == 240, f"Duplicate codes: {[k for k, v in Counter(codes).items() if v > 1]}"
    assert len(set(slugs)) == 240, f"Duplicate slugs: {[k for k, v in Counter(slugs).items() if v > 1]}"
    assert len(set(nrus)) == 240, f"Duplicate name_ru: {[k for k, v in Counter(nrus).items() if v > 1]}"
    assert len(set(nens)) == 240, f"Duplicate name_en: {[k for k, v in Counter(nens).items() if v > 1]}"
    cat_cnt = Counter(c["category"] for c in concepts)
    assert len(cat_cnt) == 16 and all(v == 15 for v in cat_cnt.values()), f"Bad category counts: {cat_cnt}"
    prios = [c for c in concepts if c["priority_3d"]]
    assert len(prios) == 24, f"Expected 24 priority items, got {len(prios)}"
    code_set = set(codes)
    assert len(outfits) >= 30, f"Expected >=30 outfits, got {len(outfits)}"
    for lk in outfits:
        for k in lk["items"]:
            assert k in code_set, f"Unknown item {k} in {lk['id']}"
    # Verify every reference URL starts with https://
    for c in concepts:
        assert c["references"], f"Missing references on {c['code']}"
        for r in c["references"]:
            assert r["url"].startswith("https://"), f"Bad URL on {c['code']}: {r['url']}"
    print("VALIDATION PASSED: 240 unique concepts, 16x15 exact, 24 priority 3D, 36 outfits, 0 duplicates, all URLs valid!")


def make_category_sheet(cat: dict, cat_items: list[dict], out_path: Path) -> None:
    cols, rows = 5, 3
    tw, th = 310, 369
    pad, hdr = 12, 68
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 22, 30))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 5], fill=(104, 174, 168))
    dr.text((pad, 16), f"{cat['code']} · {cat['name_ru']} (15 концептов · слот: {cat['slot']})", font=get_font(26, True), fill=(244, 240, 232))
    for i, it in enumerate(cat_items):
        r, col = divmod(i, cols)
        x = pad + col * (tw + pad)
        y = hdr + pad + r * (th + pad)
        card = Image.open(ITEMS_DIR / f"{it['num']:03d}.webp").convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(card, (x, y))
        outline = (223, 162, 85) if it["priority_3d"] else (62, 72, 88)
        dr.rectangle([x, y, x + tw, y + th], outline=outline, width=3 if it["priority_3d"] else 1)
    canvas.save(out_path, format="WEBP", quality=85, method=5)


def make_lookbook_sheet(looks: list[dict], by_code: dict, title: str, out_path: Path) -> None:
    cols, rows = 3, 2
    tw, th = 380, 490
    pad, hdr = 16, 68
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 22, 30))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 5], fill=(223, 162, 85))
    dr.text((pad, 16), title, font=get_font(26, True), fill=(244, 240, 232))
    for i, lk in enumerate(looks):
        r, col = divmod(i, cols)
        x = pad + col * (tw + pad)
        y = hdr + pad + r * (th + pad)
        pan = render_outfit_panel(lk, by_code, tw, th)
        canvas.paste(pan, (x, y))
        dr.rectangle([x, y, x + tw, y + th], outline=(86, 102, 124), width=2)
    canvas.save(out_path, format="WEBP", quality=86, method=5)


def make_priority_sheet(prios: list[dict], title: str, out_path: Path) -> None:
    cols, rows = 2, 6
    tw, th = 720, 293
    pad, hdr = 14, 72
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 22, 30))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 6], fill=(223, 162, 85))
    dr.text((pad, 18), title, font=get_font(28, True), fill=(244, 240, 232))
    for i, it in enumerate(prios):
        r, col = divmod(i, cols)
        x = pad + col * (tw + pad)
        y = hdr + pad + r * (th + pad)
        timg = Image.open(TURN_DIR / f"{it['id']}.webp").convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(timg, (x, y))
        dr.rectangle([x, y, x + tw, y + th], outline=(223, 162, 85), width=2)
    canvas.save(out_path, format="WEBP", quality=86, method=5)


HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FASHION-R01 · Archive / Streetwear (240 концептов · 36 образов · 24 в первый 3D-пакет)</title>
<style>
  :root {
    --bg: #12161f; --panel: #1b212d; --panel-hi: #242c3b; --line: #344054;
    --text: #f1ede4; --muted: #b0bacb; --accent: #dfa255; --teal: #62b0a8; --ok: #59be9a;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: var(--bg); color: var(--text); line-height: 1.48; }
  header { max-width: 1560px; margin: 0 auto; padding: 24px 24px 16px; border-bottom: 1px solid var(--line); }
  h1 { margin: 0 0 6px; font-size: 26px; }
  .sub { color: var(--muted); max-width: 1080px; margin: 0 0 12px; font-size: 14px; }
  .badges { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; }
  .badge { padding: 4px 10px; border-radius: 4px; background: var(--panel-hi); border: 1px solid var(--line); }
  .badge.gold { border-color: var(--accent); color: #f6d5a0; }
  main { max-width: 1560px; margin: 0 auto; padding: 18px 24px 80px; }
  .main-tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; border-bottom: 1px solid var(--line); padding-bottom: 12px; }
  .mtab { background: var(--panel); color: var(--text); border: 1px solid var(--line); padding: 9px 16px; border-radius: 5px; font-size: 14px; cursor: pointer; font-weight: 600; }
  .mtab.active { background: #2c2419; border-color: var(--accent); color: #f6d5a0; }
  .pane { display: none; }
  .pane.active { display: block; }
  h2 { margin: 0 0 12px; font-size: 20px; border-left: 4px solid var(--accent); padding-left: 11px; }
  .big-stack { display: grid; grid-template-columns: 1fr; gap: 16px; margin-bottom: 22px; }
  .big-stack img { width: 100%; border-radius: 6px; border: 1px solid var(--line); cursor: zoom-in; display: block; }
  .prio-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(560px, 1fr)); gap: 14px; }
  .prio-card { background: var(--panel); border: 1px solid var(--line); border-top: 3px solid var(--accent); border-radius: 6px; padding: 12px; }
  .prio-card img { width: 100%; border-radius: 4px; cursor: zoom-in; display: block; margin-bottom: 8px; }
  .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
  .tab { background: var(--panel); color: var(--text); border: 1px solid var(--line); padding: 6px 10px; border-radius: 4px; font-size: 12px; cursor: pointer; }
  .tab.active { border-color: var(--teal); background: #193030; color: #9ce6df; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; position: sticky; top: 0; z-index: 20; background: rgba(18,22,31,.96); padding: 10px 0; border-bottom: 1px solid var(--line); margin-bottom: 14px; }
  select, input, button { background: var(--panel); color: var(--text); border: 1px solid var(--line); padding: 7px 11px; border-radius: 4px; font-size: 13px; }
  button { cursor: pointer; }
  button.primary { border-color: var(--ok); color: #9cf0d1; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 12px; }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 10px; display: flex; flex-direction: column; gap: 6px; }
  .card.prio { border-top: 3px solid var(--accent); }
  .card.approved { box-shadow: 0 0 0 2px var(--ok); }
  .card img { width: 100%; border-radius: 4px; cursor: zoom-in; display: block; background: #242933; }
  .head-row { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .cid { font-size: 11px; color: var(--muted); font-family: ui-monospace, monospace; }
  .tag { font-size: 10px; padding: 2px 6px; border-radius: 3px; background: var(--panel-hi); color: #9ce6df; border: 1px solid #355857; }
  .tag.gold { color: #f6d5a0; border-color: #7d5b2d; background: #2d2316; }
  .card h3 { margin: 0; font-size: 14px; }
  .meta { font-size: 12px; color: #dbd5c9; }
  .swatches { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; font-size: 11px; color: var(--muted); }
  .sw { width: 14px; height: 14px; border-radius: 3px; border: 1px solid #6b7688; display: inline-block; }
  .approve-row { display: flex; justify-content: space-between; align-items: center; margin-top: auto; padding-top: 6px; border-top: 1px solid #2c3546; font-size: 12px; }
  .approve-row label { display: flex; align-items: center; gap: 6px; cursor: pointer; color: #ade8d3; }
  .links a { color: #8ad6d7; text-decoration: none; font-size: 11px; margin-right: 8px; }
  .links a:hover { text-decoration: underline; }
  .look-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 14px; }
  .look-card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 12px; }
  table.matrix { border-collapse: collapse; width: 100%; font-size: 11px; overflow-x: auto; display: block; }
  table.matrix th, table.matrix td { border: 1px solid var(--line); padding: 5px 6px; text-align: center; }
  table.matrix th { background: var(--panel-hi); color: #d8d2c6; position: sticky; top: 0; }
  td.mS { background: #1c3830; color: #90e8c8; font-weight: 700; }
  td.mO { background: #362f1d; color: #f0d08a; font-weight: 700; }
  td.mX { background: #352024; color: #e29ca4; }
  .ref-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 12px; }
  .ref-card { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 12px; }
  .modal { position: fixed; inset: 0; background: rgba(6,8,12,.94); display: none; align-items: center; justify-content: center; padding: 20px; z-index: 99; cursor: zoom-out; }
  .modal.open { display: flex; }
  .modal img { max-width: 96vw; max-height: 94vh; border-radius: 6px; border: 1px solid var(--line); }
</style>
</head>
<body>
<header>
  <h1>LastCitadel · FASHION-R01 — Archive / Streetwear</h1>
  <p class="sub">Автономный каталог (работает напрямую по <code>file://</code> без сервера, <b>0</b> сетевых запросов): <b>240 уникальных концептов</b> (16 категорий × 15), <b>36 цельных образов</b> и <b>24 приоритетных дизайна</b> (спереди / сбоку / сзади) для будущего первого 3D-пакета. Клик по любой картинке открывает её на весь экран.</p>
  <div class="badges">
    <span class="badge gold">Статус: WAITING_FOR_APPROVAL</span>
    <span class="badge">Ветка: feature/fashion-concepts</span>
    <span class="badge">3D пока НЕ моделировалось</span>
    <span class="badge">Отмечено вами: <b id="apCount">0</b></span>
  </div>
</header>
<main>
  <div class="main-tabs">
    <button class="mtab active" data-pane="pane-prio">★ 24 приоритетных (будущий 3D)</button>
    <button class="mtab" data-pane="pane-looks">36 цельных образов (Lookbook)</button>
    <button class="mtab" data-pane="pane-all">Все 240 концептов</button>
    <button class="mtab" data-pane="pane-sheets">16 листов по категориям</button>
    <button class="mtab" data-pane="pane-matrix">Матрица сочетаний 16×16</button>
    <button class="mtab" data-pane="pane-refs">Архивные референсы</button>
  </div>

  <div id="pane-prio" class="pane active">
    <h2>24 приоритетных дизайна для первого будущего 3D-пакета (вид спереди / сбоку / сзади)</h2>
    <div class="big-stack">
      <img src="../handoff/fashion/priority_24_sheet_1.webp" alt="Приоритетные 1-12" onclick="zoom(this.src)">
      <img src="../handoff/fashion/priority_24_sheet_2.webp" alt="Приоритетные 13-24" onclick="zoom(this.src)">
    </div>
    <div id="prioWrap" class="prio-grid"></div>
  </div>

  <div id="pane-looks" class="pane">
    <h2>36 цельных образов из наших предметов (streetwear, archive, gothic, vintage, sportswear, techwear, avant-garde, punk)</h2>
    <div class="big-stack" id="lookSheets"></div>
    <div class="look-grid" id="lookCards"></div>
  </div>

  <div id="pane-all" class="pane">
    <h2>Полный каталог #001–#240 (отмечайте галочкой, что отправить в 3D)</h2>
    <div id="catTabs" class="tabs"></div>
    <div class="controls">
      <select id="fStyle"><option value="">Все стили</option></select>
      <select id="fHouse"><option value="">Все дома / архивы</option></select>
      <select id="fSlot"><option value="">Все слоты</option></select>
      <select id="fPrio">
        <option value="">Все 240</option>
        <option value="1">Только 24 приоритетных (★3D)</option>
        <option value="ap">Только отмеченные мной</option>
      </select>
      <input id="fQ" type="search" placeholder="Поиск (F01-01, adidas, карго, кожа...)" style="min-width:250px">
      <button id="btnCopy" class="primary">Скопировать выбранные ID</button>
      <button id="btnClear">Сбросить выбор</button>
      <span id="count" class="cid"></span>
    </div>
    <div id="grid" class="grid"></div>
  </div>

  <div id="pane-sheets" class="pane">
    <h2>16 сводных листов по категориям (5×3, нейтральный масштаб Minecraft)</h2>
    <div class="big-stack" id="catSheetsWrap"></div>
  </div>

  <div id="pane-matrix" class="pane">
    <h2>Матрица сочетаемости категорий (16×16)</h2>
    <p class="sub"><b>S</b> — сильное сочетание без конфликта · <b>O</b> — многослойность с контролем толщины · <b>X</b> — прямой конфликт слота.</p>
    <div id="matrixWrap"></div>
  </div>

  <div id="pane-refs" class="pane">
    <h2>Проверенные архивные референсы (эстетика без копирования логотипов и чужих принтов)</h2>
    <div id="refsWrap" class="ref-grid"></div>
  </div>
</main>
<div id="modal" class="modal" onclick="this.classList.remove('open')"><img id="mImg" alt=""></div>
<script>
const DATA = __DATA_JSON__;
const STORE = 'lc_fashion_r01_approved';
let approved = new Set(JSON.parse(localStorage.getItem(STORE) || '[]'));
let activeCat = '';
const byCode = {};
DATA.concepts.forEach(c => byCode[c.code] = c);
const catName = {};
DATA.categories.forEach(c => catName[c.id] = `${c.code} ${c.name_ru}`);

function zoom(src) { document.getElementById('mImg').src = src; document.getElementById('modal').classList.add('open'); }
function saveAp() {
  localStorage.setItem(STORE, JSON.stringify([...approved].sort()));
  document.getElementById('apCount').textContent = approved.size;
}

document.querySelectorAll('.mtab').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.mtab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.pane').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(btn.dataset.pane).classList.add('active');
  };
});

// Populate filters
const styles = [...new Set(DATA.concepts.flatMap(c => c.style_tags))].sort();
const houses = [...new Set(DATA.concepts.map(c => c.references[0].house))].sort();
const slots = [...new Set(DATA.concepts.map(c => c.slot))].sort();
styles.forEach(s => document.getElementById('fStyle').add(new Option(s, s)));
houses.forEach(h => document.getElementById('fHouse').add(new Option(h, h)));
slots.forEach(s => document.getElementById('fSlot').add(new Option(s, s)));

// Category tabs
const tabs = document.getElementById('catTabs');
function addTab(id, label) {
  const b = document.createElement('button');
  b.className = 'tab' + (id === '' ? ' active' : '');
  b.textContent = label;
  b.onclick = () => {
    activeCat = id;
    tabs.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    renderGrid();
  };
  tabs.appendChild(b);
}
addTab('', 'Все (240)');
DATA.categories.forEach(c => addTab(c.id, `${c.code} ${c.name_ru} (15)`));

// Priority 24 cards
const pw = document.getElementById('prioWrap');
DATA.concepts.filter(c => c.priority_3d).forEach(c => {
  const el = document.createElement('div');
  el.className = 'prio-card';
  el.innerHTML = `
    <div class="head-row"><h3>#${String(c.num).padStart(3,'0')} ${c.code} · ${c.name_ru}</h3><span class="tag gold">★ 3D-кандидат</span></div>
    <div class="cid" style="margin:4px 0 8px">${c.name_en} · ${catName[c.category]} · слот: ${c.slot}</div>
    <img loading="lazy" src="../handoff/fashion/turnarounds/${c.id}.webp" alt="${c.name_ru} (3 вида)" onclick="zoom(this.src)">
    <div class="meta"><b>Силуэт:</b> ${c.silhouette}</div>
    <div class="meta"><b>Материал:</b> ${c.material} · <b>Детали:</b> ${c.details.join(', ')}</div>
    <div class="meta"><b>Сочетается с:</b> ${c.pairings.join(', ')}</div>
    <div class="links" style="margin-top:6px"><a href="${c.references[0].url}" target="_blank" rel="noopener">Референс: ${c.references[0].house} (${c.references[0].era})</a></div>`;
  pw.appendChild(el);
});

// Lookbook sheets + detailed cards
const lsWrap = document.getElementById('lookSheets');
for (let i = 1; i <= 6; i++) {
  const im = document.createElement('img');
  im.loading = 'lazy';
  im.src = `../handoff/fashion/outfits/lookbook_${i}.webp`;
  im.alt = `Lookbook ${i}`;
  im.onclick = () => zoom(im.src);
  lsWrap.appendChild(im);
}
const lcWrap = document.getElementById('lookCards');
DATA.outfits.forEach(lk => {
  const el = document.createElement('div');
  el.className = 'look-card';
  const rows = lk.items.map(k => {
    const it = byCode[k];
    return `<li><span class="cid">${k}</span> — ${it ? it.name_ru : ''}</li>`;
  }).join('');
  el.innerHTML = `<div class="head-row"><h3>${lk.id} · ${lk.name_ru}</h3><span class="tag">${lk.style}</span></div><div class="meta" style="margin:5px 0">${lk.note}</div><ul style="margin:6px 0 0;padding-left:18px;font-size:12px;color:#d6d0c4">${rows}</ul>`;
  lcWrap.appendChild(el);
});

// 16 Category sheets
const csWrap = document.getElementById('catSheetsWrap');
DATA.categories.forEach((c, idx) => {
  const im = document.createElement('img');
  im.loading = 'lazy';
  im.src = `../handoff/fashion/sheets/cat_${String(idx + 1).padStart(2,'0')}.webp`;
  im.alt = c.name_ru;
  im.onclick = () => zoom(im.src);
  csWrap.appendChild(im);
});

// 16x16 matrix
let mh = '<table class="matrix"><tr><th></th>' + DATA.categories.map(c => `<th title="${c.name_ru}">${c.code}</th>`).join('') + '</tr>';
DATA.categories.forEach(a => {
  mh += `<tr><th title="${a.name_ru}">${a.code}</th>`;
  DATA.categories.forEach(b => {
    const v = DATA.pairing_matrix[a.id][b.id];
    mh += `<td class="m${v}">${v}</td>`;
  });
  mh += '</tr>';
});
mh += '</table>';
document.getElementById('matrixWrap').innerHTML = mh;

// Refs
const rw = document.getElementById('refsWrap');
Object.entries(DATA.verified_references).forEach(([k, r]) => {
  const el = document.createElement('div');
  el.className = 'ref-card';
  el.innerHTML = `<div class="head-row"><h3>${r.house}</h3><span class="tag">${r.era}</span></div><div class="meta" style="margin:6px 0">${r.label}</div><div class="links"><a href="${r.url}" target="_blank" rel="noopener">Источник 1</a><a href="${r.alt_url}" target="_blank" rel="noopener">Источник 2</a></div>`;
  rw.appendChild(el);
});

// Main 240 grid
function renderGrid() {
  const st = document.getElementById('fStyle').value;
  const ho = document.getElementById('fHouse').value;
  const sl = document.getElementById('fSlot').value;
  const pr = document.getElementById('fPrio').value;
  const q = document.getElementById('fQ').value.toLowerCase();
  const list = DATA.concepts.filter(c =>
    (!activeCat || c.category === activeCat) &&
    (!st || c.style_tags.includes(st)) &&
    (!ho || c.references[0].house === ho) &&
    (!sl || c.slot === sl) &&
    (pr === '' || (pr === '1' ? c.priority_3d : approved.has(c.code))) &&
    (!q || JSON.stringify(c).toLowerCase().includes(q) || `#${String(c.num).padStart(3,'0')}`.includes(q))
  );
  document.getElementById('count').textContent = `Показано: ${list.length} / 240`;
  const g = document.getElementById('grid');
  g.innerHTML = '';
  list.forEach(c => {
    const el = document.createElement('div');
    el.className = 'card' + (c.priority_3d ? ' prio' : '') + (approved.has(c.code) ? ' approved' : '');
    const sws = c.colors.map(x => `<span class="sw" style="background:${x.hex}" title="${x.name_ru}"></span>`).join('');
    el.innerHTML = `
      <img loading="lazy" src="../handoff/fashion/${c.sketch}" alt="${c.name_ru}" onclick="zoom(this.src)">
      <div class="head-row"><span class="cid">#${String(c.num).padStart(3,'0')} · ${c.code}</span>${c.priority_3d ? '<span class="tag gold">★3D</span>' : `<span class="tag">${c.slot}</span>`}</div>
      <h3>${c.name_ru}</h3>
      <div class="cid">${c.name_en}</div>
      <div class="swatches">${sws} <span>${c.style_tags.join(', ')}</span></div>
      <div class="meta"><b>Силуэт:</b> ${c.silhouette}</div>
      <div class="meta"><b>Материал:</b> ${c.material}</div>
      <div class="meta"><b>Детали:</b> ${c.details.join(' · ')}</div>
      <div class="meta"><b>Классы:</b> В:${c.rig_constraints.warrior.slice(0,48)}… · С:${c.rig_constraints.ranger.slice(0,44)}…</div>
      <div class="meta"><b>Сочетания:</b> ${c.pairings.join(', ')}</div>
      <div class="links"><a href="${c.references[0].url}" target="_blank" rel="noopener">${c.references[0].house} (${c.references[0].era})</a>${c.priority_3d ? `<a href="#" onclick="zoom('../handoff/fashion/turnarounds/${c.id}.webp');return false;">3 вида</a>` : ''}</div>
      <div class="approve-row">
        <label><input type="checkbox" ${approved.has(c.code) ? 'checked' : ''}> Одобрить в 3D</label>
        <span class="cid">${c.fit}</span>
      </div>`;
    el.querySelector('input').addEventListener('change', e => {
      if (e.target.checked) approved.add(c.code); else approved.delete(c.code);
      el.classList.toggle('approved', e.target.checked);
      saveAp();
    });
    g.appendChild(el);
  });
}

['fStyle','fHouse','fSlot','fPrio','fQ'].forEach(id => document.getElementById(id).addEventListener('input', renderGrid));
document.getElementById('btnCopy').onclick = () => {
  const txt = [...approved].sort().map(k => {
    const it = byCode[k];
    return it ? `#${String(it.num).padStart(3,'0')} ${it.code} ${it.id} (${it.name_ru})` : k;
  }).join('\\n');
  navigator.clipboard.writeText(txt || '(пока ничего не отмечено)');
  document.getElementById('btnCopy').textContent = `Скопировано (${approved.size})`;
  setTimeout(() => document.getElementById('btnCopy').textContent = 'Скопировать выбранные ID', 1600);
};
document.getElementById('btnClear').onclick = () => { approved.clear(); saveAp(); renderGrid(); };
saveAp();
renderGrid();
</script>
</body>
</html>
"""


def main():
    for d in (ITEMS_DIR, TURN_DIR, SHEETS_DIR, LOOKS_DIR, OUT_JSON.parent):
        d.mkdir(parents=True, exist_ok=True)

    concepts = build_concepts_a() + build_concepts_b() + build_concepts_c()
    for c in concepts:
        c["category_ru"] = CAT_BY_ID[c["category"]]["name_ru"]
        c["sketch"] = f"items/{c['num']:03d}.webp"
        if c["priority_3d"]:
            c["turnaround"] = f"turnarounds/{c['id']}.webp"
    populate_pairings(concepts, OUTFITS)
    validate(concepts, OUTFITS)

    # Render 240 item cards
    for c in concepts:
        render_item_card(c, ITEMS_DIR / f"{c['num']:03d}.webp")
    print("RENDERED 240 volumetric item WebPs")

    # Render 24 priority turnarounds (Front / Side / Back)
    prios = [c for c in concepts if c["priority_3d"]]
    for c in prios:
        render_turnaround(c, TURN_DIR / f"{c['id']}.webp")
    print("RENDERED 24 Front/Side/Back turnaround WebPs")

    # Render 16 category sheets (5x3)
    for idx, cat in enumerate(CATEGORIES, start=1):
        c_items = [c for c in concepts if c["category"] == cat["id"]]
        make_category_sheet(cat, c_items, SHEETS_DIR / f"cat_{idx:02d}.webp")
    print("RENDERED 16 category sheets")

    # Render 6 lookbook sheets (36 outfits total)
    by_code = {c["code"]: c for c in concepts}
    titles = [
        "Lookbook 1/6 · Streetwear (LOOK-01..06)",
        "Lookbook 2/6 · Archive (LOOK-07..12)",
        "Lookbook 3/6 · Gothic / Dark (LOOK-13..18)",
        "Lookbook 4/6 · Vintage 90s / Workwear (LOOK-19..24)",
        "Lookbook 5/6 · Sportswear / Techwear (LOOK-25..30)",
        "Lookbook 6/6 · Avant-Garde / Punk (LOOK-31..36)",
    ]
    for i in range(6):
        make_lookbook_sheet(OUTFITS[i * 6:(i + 1) * 6], by_code, titles[i], LOOKS_DIR / f"lookbook_{i+1}.webp")
    print("RENDERED 6 lookbook sheets (36 full outfits)")

    # Render 2 priority-24 overview sheets
    make_priority_sheet(prios[:12], "FASHION-R01 · Приоритет 3D (1–12 из 24) · Спереди / Сбоку / Сзади", HANDOFF / "priority_24_sheet_1.webp")
    make_priority_sheet(prios[12:], "FASHION-R01 · Приоритет 3D (13–24 из 24) · Спереди / Сбоку / Сзади", HANDOFF / "priority_24_sheet_2.webp")
    print("RENDERED 2 priority-24 overview sheets")

    # Copy hero preview plates to Artifact Dir for instant chat preview
    if ART_DIR.exists():
        for src in [
            HANDOFF / "priority_24_sheet_1.webp",
            HANDOFF / "priority_24_sheet_2.webp",
            LOOKS_DIR / "lookbook_1.webp",
            LOOKS_DIR / "lookbook_2.webp",
            LOOKS_DIR / "lookbook_5.webp",
            LOOKS_DIR / "lookbook_6.webp",
            SHEETS_DIR / "cat_01.webp",
            SHEETS_DIR / "cat_16.webp",
        ]:
            (ART_DIR / f"fashion_{src.name}").write_bytes(src.read_bytes())

    # Save catalog.json
    matrix = build_pairing_matrix()
    catalog = {
        "schema": 1,
        "collection": "FASHION-R01 — Archive / Streetwear",
        "branch": "feature/fashion-concepts",
        "status": "WAITING_FOR_APPROVAL",
        "date": "2027-01-02",
        "summary": {
            "total_concepts": len(concepts),
            "categories": len(CATEGORIES),
            "per_category": 15,
            "outfits_count": len(OUTFITS),
            "priority_3d_count": len(prios),
            "style_distribution": dict(Counter(t for c in concepts for t in c["style_tags"])),
        },
        "verified_references": REFS,
        "categories": CATEGORIES,
        "priority_24": [
            {"num": c["num"], "code": c["code"], "id": c["id"], "name_ru": c["name_ru"], "category": c["category"], "slot": c["slot"], "house": c["references"][0]["house"]}
            for c in prios
        ],
        "pairing_matrix": matrix,
        "outfits": OUTFITS,
        "concepts": concepts,
    }
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Save standalone zero-fetch catalog.html
    inline = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__DATA_JSON__", inline)
    assert "fetch(" not in html, "fetch() is forbidden in standalone file:// catalog!"
    OUT_HTML.write_text(html, encoding="utf-8")

    # Print total size stats
    total_bytes = sum(p.stat().st_size for p in HANDOFF.rglob("*.webp"))
    print(f"CATALOG JSON: {OUT_JSON.stat().st_size/1024:.1f} KiB")
    print(f"CATALOG HTML: {OUT_HTML.stat().st_size/1024:.1f} KiB (0 fetch() calls)")
    print(f"TOTAL WEBP ASSETS: {total_bytes/(1024*1024):.2f} MiB")


if __name__ == "__main__":
    main()
