"""Проверка автономного HTML и экспорт кадров A-R01. Нужен Playwright с Chromium."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright


FRAMES = {
    'party/leader': '04-party',
    'party/member': '04b-member',
    'party/invites': '04c-invites',
    'shop/weapon': '05-shop',
    'shop/revive': '05b-revive',
    'shop/confirm': '05c-confirm',
    'shop/stale': '05d-stale',
    'class/ranger': '06-class',
    'rewards/gold': '07-rewards',
    'rewards/silver': '07b-silver',
    'rewards/bronze': '07c-bronze',
}

# Браузер получает один документ из памяти, веб-сервер и сеть не нужны.
URL = 'http://localhost/index.html?frame'
READY = """async () => {
    await document.fonts.ready
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))
    const box = frame.getBoundingClientRect()
    const issues = []
    const walker = document.createTreeWalker(frame, NodeFilter.SHOW_TEXT)
    while (walker.nextNode()) {
        const node = walker.currentNode
        if (!node.textContent.trim() || node.parentElement.closest('.sr, [hidden]')) continue
        const range = document.createRange()
        range.selectNodeContents(node)
        for (const r of range.getClientRects()) {
            if (r.left < box.left-1 || r.right > box.right+1 ||
                r.top < box.top-1 || r.bottom > box.bottom+1) issues.push(node.textContent)
        }
    }
    const assets = new Set()
    for (const el of frame.querySelectorAll('.paint,.portrait,.trader,.capture,.scene.sky')) {
        const image = getComputedStyle(el).backgroundImage
        if (image === 'none') issues.push(el.className)
        for (const m of image.matchAll(/url\\("(data:image[^"]+)"\\)/g)) assets.add(m[1])
    }
    await Promise.all([...assets].map(src => {
        const img = new Image()
        img.src = src
        return img.decode()
    }))
    return issues
}"""


def snapshot(client, path):
    picture = client.send('Page.captureScreenshot', {'format': 'webp', 'quality': 95})
    with path.open('xb') as file:
        file.write(base64.b64decode(picture['data']))
    print(path)


def overview(browser, output):
    frames = ('party/leader', 'shop/weapon', 'class/ranger', 'rewards/gold')
    page = browser.new_page(viewport=dict(width=2572, height=1452), offline=True)
    html = """<style>body{display:grid;grid-template-columns:1fr 1fr;gap:12px;
        margin:0;background:#201e19}img{width:1280px;height:720px}</style>"""
    for state in frames:
        data = (output / (FRAMES[state] + '.webp')).read_bytes()
        html += '<img src="data:image/webp;base64,' + base64.b64encode(data).decode() + '">'
    page.set_content(html)
    page.evaluate('Promise.all(Array.from(document.images, img => img.decode()))')
    snapshot(page.context.new_cdp_session(page), output / '00-menus.webp')
    page.close()


def render(browser, document, output):
    page = browser.new_page(reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def local(route):
        if route.request.url == URL:
            route.fulfill(path=document, content_type='text/html; charset=utf-8')
        else:
            errors.append('Внешний запрос в автономной сборке')
            route.abort()

    page.route('**/*', local)
    page.goto(URL, timeout=60000)
    page.context.set_offline(True)
    client = page.context.new_cdp_session(page)
    states = page.evaluate("""() => Object.entries(examples).flatMap(([screen, states]) =>
        Object.keys(states).map(key => screen + '/' + key))""")
    for width, height in [(1280, 720), (1920, 1080)]:
        page.set_viewport_size(dict(width=width, height=height))
        for state in ['hud', 'atlas', *states]:
            page.evaluate("s => { location.hash = s }", state)
            page.wait_for_function("""s => s === view || s === view + '/' + example""", arg=state)
            issues = page.evaluate(READY)
            if issues or errors:
                raise RuntimeError(f'{state} {width}×{height} | {issues} {errors}')
            if width == 1920 and output and state in FRAMES:
                snapshot(client, output / (FRAMES[state] + '.webp'))
        print(f'{width}×{height} · {len(states)+2} кадров · текст и изображения в порядке')
    page.close()


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('html', type=Path, help='Результат node v3/pack.cjs')
    args.add_argument('--chromium', help='Путь к установленному Chromium')
    args.add_argument('--output', type=Path, help='Каталог для новых WebP. Без него только проверка.')
    options = args.parse_args()
    if options.output:
        options.output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        chromium = pw.chromium.launch(executable_path=options.chromium)
        render(chromium, options.html.resolve(strict=True), options.output)
        if options.output:
            overview(chromium, options.output)
        chromium.close()
