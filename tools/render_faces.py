"""把酬勞袋的每一面從向量稿轉成圖片，給 3D 檢視器與內頁使用。

向量稿改過之後執行一次：python3 tools/render_faces.py（需要 Playwright 與 Pillow）
3D 每一面用圖片而不是 SVG，轉動和縮放時瀏覽器就不必一直重畫。
"""
import io
import re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PARTS, OUT = ROOT / 'src/partials', ROOT / 'assets/img/env'
OUT.mkdir(parents=True, exist_ok=True)
VARS = '--cz-ground:#0066A1;--cz-line:#FDDB5D;--cz-mark:#0066A1;--cz-on-ground:#F5F1E8'
DEFS = ''.join((PARTS / f).read_text() for f in ('envelope-defs.html', 'custom-v2-art.svg', 'heart3-defs.svg'))
FACE = re.compile(r'<div class="face (front|back)"><svg width="([\d.]+)mm" height="([\d.]+)mm".*?</svg></div>', re.S)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        g = b.new_page(viewport={'width': 1000, 'height': 1000}, device_scale_factor=2.6)

        def shot(svg, name, q=76):
            g.set_content(f'<meta charset=utf8><base href="http://localhost:8765/"><link rel="stylesheet" href="assets/fonts/noto-sans-tc.css">'
                          f'<style>body{{margin:0;background:transparent;font-family:"Noto Sans TC"}}#s{{display:inline-block;line-height:0;{VARS}}}#s>svg{{display:block}}.num{{display:none}}</style>{DEFS}<div id="s">{svg}</div>')
            g.evaluate('document.fonts.ready')
            g.wait_for_timeout(250)
            im = Image.open(io.BytesIO(g.locator('#s').screenshot(omit_background=True)))
            if im.mode == 'RGBA' and im.getextrema()[3][0] == 255:
                im = im.convert('RGB')
            im.save(OUT / f'{name}.webp', quality=q, method=6)
            if name in ('heart-front', 'heart-open', 'pocket-front', 'pocket-p3-front'):   # 內頁用的小尺寸
                w = 900 if name == 'heart-open' else 520
                im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(OUT / f'{name}-s.webp', quality=82, method=6)
            return im.size

        for model, src in (('pocket', 'envelope-viewer.html'), ('heart', 'heart3-viewer.html')):
            t = (PARTS / src).read_text()
            piece = [(m.start(), m.group(1)) for m in re.finditer(r'data-part="([\w-]+)"', t)]

            def face(m):
                name = f"{model}-{[n for i, n in piece if i < m.start()][-1]}-{m.group(1)}"
                w, h = m.group(2), m.group(3)
                svg = re.search(r'<svg.*</svg>', m.group(0), re.S).group(0)
                if not re.sub(r'<svg[^>]*>|</svg>|\s', '', svg):
                    return f'<div class="face {m.group(1)}"></div>'
                print(name, shot(svg, name), (OUT / f'{name}.webp').stat().st_size)
                return (f'<div class="face {m.group(1)}"><img data-src="assets/img/env/{name}.webp" alt="" decoding="async" draggable="false" '
                        f'style="width:{float(w):g}mm;height:{float(h):g}mm"></div>')
            (PARTS / f'{model}-faces.html').write_text(FACE.sub(face, t))
        # 內頁用的平面圖
        use = '<use href="#heart-art"/>'
        shot(f'<svg width="120mm" height="220mm" viewBox="0 0 120 220" style="overflow:hidden">{use}</svg>', 'heart-front')
        shot(f'<svg width="240mm" height="220mm" viewBox="-120 0 240 220" style="overflow:hidden">{use}</svg>', 'heart-open')
        thumb = (PARTS / 'envelope-closed-front.svg').read_text()
        thumb = re.sub(r'<svg ', '<svg style="width:120mm;height:220mm" ', thumb, count=1)
        print('pocket-front', shot(thumb, 'pocket-front'))
        b.close()


if __name__ == '__main__':
    main()
