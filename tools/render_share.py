"""分享縮圖：把網址貼到 LINE、Google Classroom 等地方時出現的那張圖。改信封正面後要重跑。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
HTML = '''<!doctype html><meta charset="utf-8"><style>
*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#FDDB5D;color:#595757;font-family:"Noto Sans CJK TC";display:grid;grid-template-columns:1fr auto;gap:56px;padding:0 84px;align-items:center;overflow:hidden}
h1{font-size:68px;line-height:1.3;font-weight:700}p{font-size:30px;margin-bottom:18px}.e{display:flex;gap:28px}.e img{height:470px;box-shadow:0 18px 34px rgba(0,0,0,.18)}</style>
<div><p>東海大學餐旅管理學系</p><h1>文化創意<br>產業研究</h1></div><div class="e"><img src="assets/img/env/heart-p1-front.webp"><img src="assets/img/env/pocket-front.webp"></div>'''
with sync_playwright() as p:
    g = p.chromium.launch(channel='chrome').new_page(viewport={'width': 1200, 'height': 630})
    f = ROOT / '_share.html'
    f.write_text(HTML)
    try:
        g.goto(f.as_uri()); g.wait_for_timeout(500)
        g.screenshot(path=str(ROOT / 'assets/img/share.jpg'), type='jpeg', quality=88)
    finally:
        f.unlink()
