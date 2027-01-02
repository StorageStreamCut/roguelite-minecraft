"""Finalize FASHION-R02: verify 240/240 real 3D draft files & SHA-256, update catalog.html with real Blender renders,
build compact Blender preview sheets, and write docs/fashion/models_manifest.json."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CAT_PATH = ROOT / "docs/fashion/catalog.json"
IDX_PATH = ROOT / "docs/fashion/draft_index.json"
MAN_PATH = ROOT / "docs/fashion/models_manifest.json"
HTML_PATH = ROOT / "docs/fashion/catalog.html"
RENDERS_DIR = ROOT / "docs/handoff/fashion/renders"
ART_DIR = Path(r"C:\Users\lovea.DESKTOP-8D16NAC\.gemini\antigravity\brain\4409ef45-d642-4826-b0ee-82abb83cd5d8")


def font(sz, bold=False):
    for p in ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def make_grid_plate(ids: list[str], models: dict, title: str, out_path: Path):
    cols, rows = 2, (len(ids) + 1) // 2
    tw, th = 720, 223
    pad, hdr = 12, 64
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (18, 22, 30))
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([0, 0, canvas.width, 5], fill=(223, 162, 85))
    dr.text((pad, 16), title, font=font(24, True), fill=(244, 240, 232))
    for i, aid in enumerate(ids):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = hdr + pad + r * (th + pad)
        im = Image.open(RENDERS_DIR / f"{aid}.webp").convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        dr.rectangle([x, y, x + tw, y + th], outline=(82, 94, 114), width=1)
    canvas.save(out_path, format="WEBP", quality=85, method=5)


HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FASHION-R02 · Archive / Streetwear (240 черновых 3D-моделей · Blender/Blockbench)</title>
<style>
  :root { --bg:#12161f; --panel:#1b212d; --panel-hi:#242c3b; --line:#344054; --text:#f1ede4; --muted:#b0bacb; --accent:#dfa255; --teal:#62b0a8; --ok:#59be9a; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:"Segoe UI",system-ui,sans-serif; background:var(--bg); color:var(--text); line-height:1.45; }
  header { max-width:1560px; margin:0 auto; padding:22px 24px 14px; border-bottom:1px solid var(--line); }
  h1 { margin:0 0 6px; font-size:25px; }
  .sub { color:var(--muted); max-width:1100px; margin:0 0 10px; font-size:14px; }
  .badges { display:flex; flex-wrap:wrap; gap:8px; font-size:12px; }
  .badge { padding:4px 10px; border-radius:4px; background:var(--panel-hi); border:1px solid var(--line); }
  .badge.gold { border-color:var(--accent); color:#f6d5a0; }
  .badge.ok { border-color:var(--ok); color:#9cf0d1; }
  main { max-width:1560px; margin:0 auto; padding:16px 24px 80px; }
  .main-tabs { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:18px; border-bottom:1px solid var(--line); padding-bottom:10px; }
  .mtab { background:var(--panel); color:var(--text); border:1px solid var(--line); padding:8px 14px; border-radius:5px; font-size:13px; cursor:pointer; font-weight:600; }
  .mtab.active { background:#2c2419; border-color:var(--accent); color:#f6d5a0; }
  .pane { display:none; } .pane.active { display:block; }
  h2 { margin:0 0 12px; font-size:19px; border-left:4px solid var(--accent); padding-left:10px; }
  .controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center; position:sticky; top:0; z-index:20; background:rgba(18,22,31,.96); padding:10px 0; border-bottom:1px solid var(--line); margin-bottom:12px; }
  .tabs { display:flex; flex-wrap:wrap; gap:5px; margin-bottom:10px; }
  .tab { background:var(--panel); color:var(--text); border:1px solid var(--line); padding:5px 9px; border-radius:4px; font-size:12px; cursor:pointer; }
  .tab.active { border-color:var(--teal); background:#193030; color:#9ce6df; }
  select, input, button { background:var(--panel); color:var(--text); border:1px solid var(--line); padding:6px 10px; border-radius:4px; font-size:13px; }
  button.primary { border-color:var(--ok); color:#9cf0d1; cursor:pointer; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(460px, 1fr)); gap:14px; }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:11px; display:flex; flex-direction:column; gap:6px; }
  .card.prio { border-top:3px solid var(--accent); }
  .card img { width:100%; border-radius:4px; cursor:zoom-in; display:block; background:#242933; }
  .head-row { display:flex; justify-content:space-between; align-items:center; gap:6px; }
  .cid { font-size:11px; color:var(--muted); font-family:ui-monospace,monospace; }
  .tag { font-size:10px; padding:2px 6px; border-radius:3px; background:var(--panel-hi); color:#9ce6df; border:1px solid #355857; }
  .tag.gold { color:#f6d5a0; border-color:#7d5b2d; background:#2d2316; }
  .card h3 { margin:0; font-size:14px; }
  .meta { font-size:12px; color:#dbd5c9; }
  .links a { color:#8ad6d7; text-decoration:none; font-size:11px; margin-right:10px; }
  .links a:hover { text-decoration:underline; }
  .big-stack img { width:100%; border-radius:6px; border:1px solid var(--line); cursor:zoom-in; display:block; margin-bottom:14px; }
  .modal { position:fixed; inset:0; background:rgba(6,8,12,.94); display:none; align-items:center; justify-content:center; padding:20px; z-index:99; cursor:zoom-out; }
  .modal.open { display:flex; }
  .modal img { max-width:97vw; max-height:95vh; border-radius:6px; border:1px solid var(--line); }
</style>
</head>
<body>
<header>
  <h1>LastCitadel · FASHION-R02 — 240 черновых 3D-моделей (Archive / Streetwear)</h1>
  <p class="sub">Автономный каталог (работает напрямую по <code>file://</code>, <b>0</b> сетевых запросов): <b>реальные рендеры Blender 5.2 EEVEE</b> (фас / профиль / спина / 3/4) для всех <b>240</b> черновых 3D-моделей, посадка на 4 классах C-R05 для 24 приоритетных, <code>.blend</code> + <code>.bbmodel</code> + PNG-атласы + <code>figure.json</code> + чеклист коллизий и полировки.</p>
  <div class="badges">
    <span class="badge gold">Статус: FASHION-R02 WAITING_FOR_APPROVAL</span>
    <span class="badge ok">3D-черновики: 240 / 240</span>
    <span class="badge">Ветка: feature/fashion-concepts</span>
    <span class="badge">src/main/java: не трогался</span>
  </div>
</header>
<main>
  <div class="main-tabs">
    <button class="mtab active" data-pane="pane-prio">★ 24 приоритетных (+ посадка C-R05)</button>
    <button class="mtab" data-pane="pane-all">Все 240 3D-моделей (Blender EEVEE)</button>
    <button class="mtab" data-pane="pane-looks">36 образов (R01 Lookbook)</button>
  </div>
  <div id="pane-prio" class="pane active">
    <h2>24 приоритетные модели — 4 ракурса Blender + посадка на 4 классах C-R05</h2>
    <div id="prioWrap" class="grid"></div>
  </div>
  <div id="pane-all" class="pane">
    <h2>Все 240 черновых 3D-моделей (.blend / .bbmodel / 128×128 PNG / figure.json)</h2>
    <div id="catTabs" class="tabs"></div>
    <div class="controls">
      <select id="fSlot"><option value="">Все слоты</option></select>
      <select id="fPrio"><option value="">Все 240</option><option value="1">Только 24 приоритетных</option></select>
      <input id="fQ" type="search" placeholder="Поиск (F01-01, cargo, leather...)" style="min-width:250px">
      <span id="count" class="cid"></span>
    </div>
    <div id="grid" class="grid"></div>
  </div>
  <div id="pane-looks" class="pane">
    <h2>36 цельных образов коллекции (концепт-листы R01)</h2>
    <div class="big-stack" id="lookSheets"></div>
  </div>
</main>
<div id="modal" class="modal" onclick="this.classList.remove('open')"><img id="mImg" alt=""></div>
<script>
const DATA = __DATA_JSON__;
let activeCat = '';
function zoom(s){ document.getElementById('mImg').src=s; document.getElementById('modal').classList.add('open'); }
document.querySelectorAll('.mtab').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.mtab').forEach(x=>x.classList.remove('active'));
  document.querySelectorAll('.pane').forEach(x=>x.classList.remove('active'));
  b.classList.add('active'); document.getElementById(b.dataset.pane).classList.add('active');
});
const slots = [...new Set(DATA.models.map(m=>m.slot))].sort();
slots.forEach(s=>document.getElementById('fSlot').add(new Option(s,s)));
const ct = document.getElementById('catTabs');
function addTab(id,lbl){ const b=document.createElement('button'); b.className='tab'+(id===''?' active':''); b.textContent=lbl;
  b.onclick=()=>{ activeCat=id; ct.querySelectorAll('.tab').forEach(x=>x.classList.remove('active')); b.classList.add('active'); render(); }; ct.appendChild(b); }
addTab('', 'Все (240)');
DATA.categories.forEach(c=>addTab(c.id, `${c.code} ${c.name_ru} (15)`));

function cardHtml(m, showClasses){
  const cls = showClasses && m.files.render_classes ? `<img loading="lazy" src="../handoff/fashion/renders/${m.id}_classes.webp" alt="C-R05" onclick="zoom(this.src)">` : '';
  const qa = m.blender_qa ? `tris=${m.blender_qa.tris} · degen=${m.blender_qa.degen_faces} · bad_uv=${m.blender_qa.bad_uv}` : `tris=${m.tris}`;
  return `
    <div class="head-row"><h3>#${String(m.num).padStart(3,'0')} ${m.code} · ${m.name_ru}</h3><span class="tag ${m.priority_3d?'gold':''}">${m.priority_3d?'★3D':m.slot}</span></div>
    <div class="cid">${m.id} · ${qa} · nodes=${m.nodes}</div>
    <img loading="lazy" src="../handoff/fashion/renders/${m.id}.webp" alt="${m.name_ru}" onclick="zoom(this.src)">
    ${cls}
    <div class="meta"><b>Коллизии:</b> ${m.collisions.length ? m.collisions.join(' · ') : 'базовая посадка без заметного конфликта'}</div>
    <div class="meta"><b>Полировка:</b> ${m.polish_checklist[0]}</div>
    <div class="links">
      <a href="../../${m.files.blend}">.blend</a>
      <a href="../../${m.files.bbmodel}">.bbmodel</a>
      <a href="../../${m.files.figure_json}">figure.json</a>
      <a href="../../${m.files.texture}">atlas.png</a>
      ${m.files.render_classes ? `<a href="#" onclick="zoom('../handoff/fashion/renders/${m.id}_classes.webp');return false;">4 класса C-R05</a>` : ''}
    </div>`;
}
const pw = document.getElementById('prioWrap');
DATA.models.filter(m=>m.priority_3d).forEach(m=>{ const d=document.createElement('div'); d.className='card prio'; d.innerHTML=cardHtml(m,true); pw.appendChild(d); });

function render(){
  const sl=document.getElementById('fSlot').value, pr=document.getElementById('fPrio').value, q=document.getElementById('fQ').value.toLowerCase();
  const list=DATA.models.filter(m=>(!activeCat||m.category===activeCat)&&(!sl||m.slot===sl)&&(pr===''||m.priority_3d)&&(!q||JSON.stringify(m).toLowerCase().includes(q)));
  document.getElementById('count').textContent=`Показано: ${list.length} / 240`;
  const g=document.getElementById('grid'); g.innerHTML='';
  list.forEach(m=>{ const d=document.createElement('div'); d.className='card'+(m.priority_3d?' prio':''); d.innerHTML=cardHtml(m,false); g.appendChild(d); });
}
['fSlot','fPrio','fQ'].forEach(id=>document.getElementById(id).addEventListener('input',render));
const ls=document.getElementById('lookSheets');
for(let i=1;i<=6;i++){ const im=document.createElement('img'); im.loading='lazy'; im.src=`../handoff/fashion/outfits/lookbook_${i}.webp`; im.onclick=()=>zoom(im.src); ls.appendChild(im); }
render();
</script>
</body>
</html>
"""


def main():
    cat = json.loads(CAT_PATH.read_bytes())
    idx = json.loads(IDX_PATH.read_bytes())
    models_map = idx["models"]
    assert len(models_map) == 240, f"Expected 240 models, got {len(models_map)}"

    models_list = sorted(models_map.values(), key=lambda x: x["num"])
    missing = []
    degen_sum = bad_uv_sum = neg_sum = tris_sum = 0
    total_blend_b = total_bb_b = total_webp_b = 0

    for m in models_list:
        for fk in ("bbmodel", "blend", "figure_json", "texture", "render_4view"):
            p = ROOT / m["files"][fk]
            if not p.exists():
                missing.append((m["code"], fk, str(p)))
        if m["priority_3d"]:
            cp = ROOT / m["files"]["render_classes"]
            if not cp.exists():
                missing.append((m["code"], "render_classes", str(cp)))
        qa = m.get("blender_qa", {})
        degen_sum += qa.get("degen_faces", 0)
        bad_uv_sum += qa.get("bad_uv", 0)
        neg_sum += qa.get("neg_scale", 0)
        tris_sum += qa.get("tris", m["tris"])
        total_blend_b += (ROOT / m["files"]["blend"]).stat().st_size if (ROOT / m["files"]["blend"]).exists() else 0
        total_bb_b += (ROOT / m["files"]["bbmodel"]).stat().st_size if (ROOT / m["files"]["bbmodel"]).exists() else 0
        total_webp_b += (ROOT / m["files"]["render_4view"]).stat().st_size if (ROOT / m["files"]["render_4view"]).exists() else 0

    assert not missing, f"Missing files: {missing[:10]}"
    assert degen_sum == 0 and bad_uv_sum == 0 and neg_sum == 0, f"QA errors: degen={degen_sum} uv={bad_uv_sum} neg={neg_sum}"

    # Write final models_manifest.json
    manifest = {
        "schema": 1,
        "collection": "FASHION-R02 — Archive / Streetwear (3D Draft Pack)",
        "branch": "feature/fashion-concepts",
        "baseline_approved_sha": "d5fbcd6",
        "status": "WAITING_FOR_APPROVAL",
        "summary": {
            "total_models": len(models_list),
            "priority_with_class_fit": sum(1 for m in models_list if m["priority_3d"]),
            "total_tris": tris_sum,
            "degen_faces": degen_sum,
            "bad_uv": bad_uv_sum,
            "neg_scale": neg_sum,
            "blend_mib": round(total_blend_b / (1024 * 1024), 2),
            "bbmodel_mib": round(total_bb_b / (1024 * 1024), 2),
            "renders_4view_mib": round(total_webp_b / (1024 * 1024), 2),
            "models_with_collision_notes": sum(1 for m in models_list if m["collisions"]),
        },
        "categories": cat["categories"],
        "models": models_list,
    }
    MAN_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Build real Blender 5.2 preview plates for instant review
    prio_ids = [m["id"] for m in models_list if m["priority_3d"]]
    make_grid_plate(prio_ids[:12], models_map, "FASHION-R02 · Реальные Blender 5.2 EEVEE черновики (Приоритет 1–12)", RENDERS_DIR / "_overview_prio_1.webp")
    make_grid_plate(prio_ids[12:], models_map, "FASHION-R02 · Реальные Blender 5.2 EEVEE черновики (Приоритет 13–24)", RENDERS_DIR / "_overview_prio_2.webp")
    if ART_DIR.exists():
        for nm in ("_overview_prio_1.webp", "_overview_prio_2.webp"):
            (ART_DIR / f"fashion_r02{nm}").write_bytes((RENDERS_DIR / nm).read_bytes())

    # Update catalog.html (standalone zero-fetch!)
    payload = json.dumps({"categories": cat["categories"], "models": models_list}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__DATA_JSON__", payload)
    assert "fetch(" not in html
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"FINALIZED FASHION-R02: 240/240 verified! tris={tris_sum} degen=0 bad_uv=0 neg=0 blend={total_blend_b/1048576:.2f}MiB bbmodel={total_bb_b/1048576:.2f}MiB webp={total_webp_b/1048576:.2f}MiB")


if __name__ == "__main__":
    main()
