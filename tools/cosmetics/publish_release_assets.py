"""Publish encoded MP4 demo videos as GitHub Release Assets via the official GitHub REST API.
Never prints, logs, or stores credentials; stops cleanly on any HTTP/auth error.
"""
from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VID_DIR = ROOT / ".tools/cosmetics/videos"
OUT_JSON = ROOT / "docs/handoff/cosmetics/release_assets.json"
REPO = "StorageStreamCut/roguelite-minecraft"
TAG = "cosmetics-media-v2"


def get_token() -> str:
    p = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True, text=True, check=True,
    )
    for line in p.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    return ""


def api_req(method: str, url: str, token: str, data: bytes | None = None, content_type: str = "application/json"):
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "LastCitadel-Cosmetics-Art-Agent")
    if data is not None:
        req.add_header("Content-Type", content_type)
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read()
        return json.loads(raw) if raw else {}


def main():
    mp4s = sorted(VID_DIR.glob("*.mp4"))
    if not mp4s:
        raise RuntimeError(f"No MP4 files in {VID_DIR}")

    token = get_token()
    if not token:
        print("NO_TOKEN: cannot publish automatically; keep local files + videos.sha256")
        return

    # Reuse existing release for tag if present, otherwise create prerelease targeting feature/cosmetic-accessories
    try:
        rel = api_req("GET", f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}", token)
        print(f"REUSING RELEASE: {rel.get('html_url')}")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            print(f"RELEASE_CHECK_ERROR: HTTP {e.code} {e.reason}")
            return
        body = json.dumps({
            "tag_name": TAG,
            "target_commitish": "feature/cosmetic-accessories",
            "name": "Cosmetics Media v2 — 20 animated prototypes (Minecraft 1.21.1, 1x & 0.25x)",
            "body": (
                "Демонстрационные видео H.264 (1280×720, 30 fps) для 20 анимированных прототипов коллекции "
                "«Реликвии Пепла и Клятвы» в изолированном клиенте Minecraft 1.21.1 / NeoForge 21.1.269.\n\n"
                "Хранятся как GitHub Release Assets согласно правилам QA-I03 (вне Git).\n"
                "Контрольные суммы: `docs/handoff/cosmetics/videos.sha256` в ветке `feature/cosmetic-accessories`."
            ),
            "draft": False,
            "prerelease": True,
            "make_latest": "false",
        }).encode("utf-8")
        try:
            rel = api_req("POST", f"https://api.github.com/repos/{REPO}/releases", token, body)
            print(f"CREATED RELEASE: {rel.get('html_url')}")
        except urllib.error.HTTPError as ce:
            print(f"RELEASE_CREATE_ERROR: HTTP {ce.code} {ce.reason}")
            return

    import sys
    replace_ids = set()
    if "--replace" in sys.argv:
        raw = sys.argv[sys.argv.index("--replace") + 1]
        replace_ids = {x.strip() for x in raw.split(",") if x.strip()}

    upload_base = rel["upload_url"].split("{", 1)[0]
    existing = {a["name"]: a for a in rel.get("assets", [])}
    results = []
    for p in mp4s:
        base_id = p.stem.rsplit("_", 1)[0]
        if p.name in existing and base_id not in replace_ids:
            a = existing[p.name]
            results.append({"name": p.name, "size": a["size"], "url": a["browser_download_url"]})
            print(f"EXISTS {p.name}")
            continue
        if p.name in existing and base_id in replace_ids:
            old_id = existing[p.name]["id"]
            api_req("DELETE", f"https://api.github.com/repos/{REPO}/releases/assets/{old_id}", token)
            print(f"DELETED OLD {p.name} (asset {old_id})")
        q = urllib.parse.urlencode({"name": p.name})
        try:
            a = api_req("POST", f"{upload_base}?{q}", token, p.read_bytes(), content_type="video/mp4")
            results.append({"name": p.name, "size": a["size"], "url": a["browser_download_url"]})
            print(f"UPLOADED {p.name} ({a['size']/1024:.1f} KiB)")
        except urllib.error.HTTPError as ue:
            print(f"UPLOAD_ERROR {p.name}: HTTP {ue.code} {ue.reason}")
            return

    OUT_JSON.write_text(json.dumps({
        "release_tag": TAG,
        "release_url": rel["html_url"],
        "asset_count": len(results),
        "assets": results,
    }, indent=2), encoding="utf-8")
    print(f"\nPUBLISHED: {len(results)} / {len(mp4s)} assets -> {rel['html_url']}")


if __name__ == "__main__":
    main()
