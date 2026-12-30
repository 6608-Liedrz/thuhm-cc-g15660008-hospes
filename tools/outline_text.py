"""把信封圖稿裡的 <text> 轉成外框 <path>（原文留在 data-t），網頁、3D 與印刷檔就會是同一份字形。
需要 Playwright、fontTools 與 Noto Sans CJK TC（思源黑體，SIL OFL 1.1）。改字時：改回 <text> 再跑一次。"""
import re
from html import unescape
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection
from playwright.sync_api import sync_playwright
P = Path(__file__).resolve().parent.parent / 'src/partials'
FD = '/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc'
NAME = {400: 'Regular', 500: 'Medium', 600: 'Bold', 700: 'Bold'}
ART = ['custom-v2-art.svg', 'heart3-defs.svg', 'custom-v1-front.svg', 'custom-v1-back.svg', 'custom-v1-open.svg', 'envelope-closed-front.svg', 'envelope-viewer.html', 'heart3-viewer.html']
SHEETS = ['custom-print-v1.svg', 'custom-print-v2.svg']          # 刀模說明維持文字，只轉圖稿上的字
TEXT = re.compile(r'<text [^>]*>[^<]*</text>')
_f = {}


def font(w):
    if w not in _f:
        c = TTCollection(FD.format(NAME[w])).fonts
        f = next(x for x in c if x['name'].getDebugName(1).startswith('Noto Sans CJK TC'))
        _f[w] = (f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _f[w]


def outline(g, t):
    at = dict(re.findall(r'([\w-]+)="([^"]*)"', t.split('>', 1)[0]))
    raw = unescape(re.search(r'>([^<]*)<', t)[1])
    if not raw.strip():
        return ''
    w = int(at.get('font-weight', 400)); size = float(at['font-size'])
    g.set_content(f'<svg width="3000" height="200"><text id="t" x="0" y="100" xml:space="preserve" style="font-family:\'Noto Sans CJK TC\';font-weight:{w};font-size:100px;letter-spacing:{float(at.get("letter-spacing", 0)) / size * 100}px;text-anchor:{at.get("text-anchor", "start")}">{raw}</text></svg>')
    pos = g.evaluate("(()=>{const t=document.querySelector('#t');return [...Array(t.getNumberOfChars()).keys()].map(i=>t.getStartPositionOfChar(i).x/100)})()")
    gs, cm, em = font(w); k = size / em; x, y = float(at.get('x', 0)), float(at.get('y', 0)); d = ''
    for ch, q in zip(raw, pos):
        if ch.isspace():
            continue
        p = SVGPathPen(gs, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
        gs[cm[ord(ch)]].draw(TransformPen(p, (k, 0, 0, -k, x + q * size, y))); d += p.getCommands()
    keep = ' '.join(f'{a}="{at[a]}"' for a in ('style', 'fill', 'transform', 'opacity') if a in at)
    return f'<path data-t="{raw}" d="{d}" {keep}/>'


if __name__ == '__main__':
    with sync_playwright() as p:
        g = p.chromium.launch(channel='chrome').new_page()
        seen = set()
        for n in ART + SHEETS:
            q = P / n
            if not q.exists():
                continue
            s = q.read_text(); c = [0]

            def sub(m):
                raw = re.search(r'>([^<]*)<', m[0])[1]
                if n in SHEETS and raw not in seen:
                    return m[0]
                seen.add(raw); c[0] += 1
                return outline(g, m[0])
            t = TEXT.sub(sub, s); q.write_text(t); print(n, c[0], '段轉外框；剩下', [re.search(r'>([^<]*)<', x)[1] for x in TEXT.findall(t)][:20])
