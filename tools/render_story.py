"""酬勞袋頁「使用方式」的六格分鏡：用同一份向量圖稿畫出每個動作（需要 Playwright 與 Pillow）。
第六格（掛上衣櫃桿）來自 3D 模型，先啟動 http://localhost:8765/ 再執行。"""
import io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
P, OUT = ROOT / 'src/partials', ROOT / 'assets/img/story'
OUT.mkdir(parents=True, exist_ok=True)
DEFS = (P / 'custom-v2-art.svg').read_text() + (P / 'heart3-defs.svg').read_text()
VARS = '--cz-ground:#0066A1;--cz-line:#FDDB5D;--cz-mark:#0066A1;--cz-on-ground:#F5F1E8'
SH = 'style="filter:drop-shadow(0 3px 4px rgba(0,0,0,.28))"'
HAND = 'fill="none" stroke="#595757" stroke-linecap="round" stroke-linejoin="round"'
ARROW = lambda d, w=2.4: f'<path d="{d}" fill="none" stroke="#595757" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
SCISSORS = f'<g {HAND} stroke-width="1.5"><path d="M15 0-3 2.6-6 4.4M15 0-3-2.6-6-4.4"/><circle cx="-10" cy="6.4" r="4.2"/><circle cx="-10" cy="-6.4" r="4.2"/></g>'
CARD = '<clipPath id="card"><rect x="8" y="23" width="104" height="144"/></clipPath>'
HOLE = '<clipPath id="hc"><use href="#h3-heart"/></clipPath>'
F = {
    1: ('0 18 120 90', '<use href="#h3-f5"/><path d="M52,49.6c2,-3 3,2 5,-1s3,2 5,-1s3,2 5,-1M52,61c2,-3 3,2 5,-1s3,2 5,-1" ' + HAND + ' stroke-width=".9"/>'
        '<g transform="translate(68,60) rotate(-52)"><path d="M0,0L9,-3.2V3.2Z" fill="#F5F1E8" stroke="#595757" stroke-width=".6"/><path d="M0,0L3,-1.07V1.07Z" fill="#595757"/><rect x="9" y="-3.2" width="46" height="6.4" fill="#FDDB5D"/><rect x="55" y="-3.2" width="5" height="6.4" fill="#595757"/></g>'),
    2: ('-60 -74 240 180', '<g ' + SH + '><rect x="25" y="-52" width="70" height="150" fill="#A9CDB2"/><rect x="29" y="-48" width="62" height="142" fill="none" stroke="#5E8C6B" stroke-width="1"/><circle cx="60" cy="-22" r="13" fill="none" stroke="#5E8C6B" stroke-width="1"/><text x="60" y="-18.6" text-anchor="middle" font-size="9.5" font-weight="700" fill="#3F6B4C">1000</text></g><g ' + SH + '><use href="#h3-f5"/></g>' + ARROW('M120,-50V-14M111,-23L120,-14L129,-23', 3)),
    3: ('-100 -10 320 240', f'<g {SH}><svg x="0" y="0" width="120" height="220" viewBox="0 0 120 220"><use href="#heart-art"/></svg></g>'),
    4: ('-90 -10 320 240', CARD + f'<g {SH}><use href="#h3-f5"/></g><rect x="8" y="23" width="104" height="144" fill="#00527F"/><rect x="8" y="23" width="104" height="144" fill="none" stroke="#FDDB5D" stroke-width="1" stroke-dasharray="4 3"/>'
        f'<g {SH}><g transform="translate(74,30) rotate(9 60 95)"><g clip-path="url(#card)"><use href="#h3-f5"/></g></g></g><g transform="translate(-18,96) scale(1.7)">{SCISSORS}</g>'),
    5: ('-176 -22 352 264', HOLE + f'<g {SH}><svg x="-120" y="0" width="240" height="220" viewBox="-120 0 240 220"><use href="#heart-art"/></svg></g><use href="#h3-heart" fill="#F4F3F0"/>'
        f'<g {SH}><g transform="translate(46,10) rotate(10 0 110)"><g clip-path="url(#hc)"><use href="#heart-art"/></g></g></g><g transform="translate(-104,150) rotate(-40) scale(1.9)">{SCISSORS}</g>'),
}
F['bill'] = ('0 14 118 73.75', '<rect width="120" height="220" fill="#6B1A2A"/><image href="http://localhost:8765/assets/img/env/pocket-p3-front.webp" x="0" y="0" width="118" height="220"/>'
             '<rect x="24" y="60" width="70" height="160" fill="#A9CDB2" fill-opacity=".55" stroke="#DFF0E3" stroke-width=".7" stroke-dasharray="2.4 1.6"/>'
             '<circle cx="59" cy="76" r="7.5" fill="none" stroke="#DFF0E3" stroke-width=".6"/><text x="59" y="78" text-anchor="middle" font-size="5.4" font-weight="700" fill="#fff">1000</text>')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    g = b.new_page(viewport={'width': 800, 'height': 600})
    for i, (vb, body) in F.items():
        if i == 'bill':
            g.goto('http://localhost:8765/privacy.html')
            g.set_viewport_size({'width': 800, 'height': 500})
        g.set_content(f'<meta charset=utf8><style>body{{margin:0;background:#F4F3F0;font-family:"Noto Sans CJK TC";{VARS}}}</style>{DEFS}<svg width="100%" height="100%" style="position:fixed;inset:0" viewBox="{vb}">{body}</svg>')
        g.wait_for_timeout(500)
        Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(OUT / f'use-{i}.webp', quality=84, method=6)
    g = b.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
    g.goto('http://localhost:8765/envelope.html')
    g.add_style_tag(content='.vw-now,.vw-hint,.vw-restore,.vw-cut,.vw-cutbar,.site-nav,.chapters{display:none!important}.vw-stage{background:#F4F3F0!important;outline:0!important}')
    g.evaluate("document.querySelector('#vw').scrollIntoView()")
    g.wait_for_timeout(1000)
    g.locator('#vw-steps button').nth(6).click()
    g.wait_for_timeout(2500)
    im = Image.open(io.BytesIO(g.locator('#vw-stage').screenshot())).convert('RGB')
    w, h = im.size
    cw = int(w * .76); ch = int(cw * .75)
    im.crop((int(w * .2), int(h * .03), int(w * .2) + cw, int(h * .03) + ch)).resize((800, 600), Image.LANCZOS).save(OUT / 'use-6.webp', quality=84, method=6)
    b.close()
