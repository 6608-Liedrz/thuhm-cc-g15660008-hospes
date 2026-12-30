"""口布打開後的平面圖 pocket-open.webp（需要 Playwright 與 Pillow）。改了 custom-v1-open.svg 就重跑。"""
import io, re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/img/env'
svg = re.sub(r'viewBox="[^"]*"', 'viewBox="0 0 238.6 220"', (ROOT / 'src/partials/custom-v1-open.svg').read_text(), count=1)
VARS = '--cz-body:#7C2032;--cz-grid:#913D4D;--cz-on-body:#F5F1E8;--cz-card:#F5F1E8;--cz-accent:#7C2032'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    g = b.new_page(viewport={'width': 924, 'height': 852}, device_scale_factor=2)
    g.set_content(f'<meta charset=utf8><style>body{{margin:0;background:transparent;{VARS}}}svg{{display:block;width:924px;height:852px}}</style>{svg}')
    g.wait_for_timeout(500)
    im = Image.open(io.BytesIO(g.screenshot(omit_background=True)))
    im.save(OUT / 'pocket-open.webp', quality=88, method=6)
    im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS).save(OUT / 'pocket-open-s.webp', quality=82, method=6)
    b.close()
