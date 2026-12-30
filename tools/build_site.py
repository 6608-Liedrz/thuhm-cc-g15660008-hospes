"""組裝網站：把 src/ 的頁面模板與 src/partials/ 的共用片段合併，輸出到專案根目錄。

用法：
    python3 tools/build_site.py

模板語法：
    {{HEAD:頁面標題|頁面說明}}  共用 <head>
    {{NAV:index|envelope|toothbrush|sachet|privacy}}  導覽列（標出目前頁面）
    {{RAIL:錨點=名稱;…}}  本頁目錄（寬螢幕側欄＋窄螢幕選單）
    {{NEXT:envelope}}  產品頁最後的「下一位客人」
    {{FOOT}}  頁尾
    {{PART:檔名}}  直接插入 src/partials/ 裡的檔案
    {{PIC:heart-front|替代文字|顯示寬度|eager}}  信封圖片，自動配大小兩種尺寸
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, PARTS = ROOT / 'src', ROOT / 'src' / 'partials'
REPO = 'https://github.com/6608-Liedrz/thuhm-cc-g15660008-hospes'

# 導覽列直接列出每件產品，不必先點「產品」才知道有什麼
NAV_ITEMS = [('index', 'index.html', '首頁'), ('envelope', 'envelope.html', '酬勞袋'), ('toothbrush', 'toothbrush.html', '牙刷盒'),
             ('sachet', 'sachet.html', '系的味道'), ('customize', 'customize.html', '訂製配色')]
NAV_PARENT = {}
PAGES = [('index', 'index.html', '首頁'), ('products', 'products.html', '轉址'), ('envelope', 'envelope.html', '酬勞袋'),
         ('toothbrush', 'toothbrush.html', '旅行牙刷盒'), ('sachet', 'sachet.html', '系的味道'),
         ('customize', 'customize.html', '訂製'), ('privacy', 'privacy.html', '隱私與 Cookie')]
EXTRA = []


def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="assets/img/thu-hospitality-logo.svg" type="image/svg+xml">
<meta name="theme-color" content="#FDDB5D">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="stylesheet" href="assets/fonts/noto-sans-tc.css">
<link rel="stylesheet" href="assets/css/site.css">'''


def nav(key):
    cur = NAV_PARENT.get(key, key)
    def attr(k):
        if k != cur:
            return ''
        return ' aria-current="page"' if k == key else ' aria-current="true"'
    items = ''.join(f'<li><a href="{href}"{attr(k)}>{label}</a></li>' for k, href, label in NAV_ITEMS)
    return f'''<a class="skip" href="#main">跳到主要內容</a>
<header class="site-nav"><div class="wrap">
<a class="brand" href="index.html" aria-label="東海大學餐旅管理學系｜文化創意產業研究　回到首頁">
<img src="assets/img/thu-hospitality-logo.svg" alt="" width="35" height="48">
<span class="bar" aria-hidden="true"></span>
<span class="names"><span class="dept">東海大學餐旅管理學系</span><span class="course">文化創意產業研究</span></span></a>
<div class="right"><nav aria-label="主要頁面"><ul>{items}</ul></nav></div>
</div></header>'''


def rail(spec):
    """章節目錄：寬螢幕固定在左側、直接寫出章節名稱；窄螢幕收成右下角「本頁目錄」。
    用法：{{RAIL:錨點=名稱;錨點=名稱}}"""
    pairs = [p.split('=') for p in spec.split(';')]
    li = ''.join(f'<li><a href="#{i}">{n}</a></li>' for i, n in pairs)
    return f'''<nav class="rail" aria-label="本頁目錄"><ol>{li}</ol></nav>
<details class="toc-fab"><summary><span class="vh">本頁目錄</span></summary><nav aria-label="本頁目錄（展開選單）"><ol>{li}</ol></nav></details>
<div class="progress" aria-hidden="true"><span></span></div>'''


NEXT = {
    'envelope': ('toothbrush.html', '下一位客人：出門住宿的高中生', '旅館不再擺牙刷了，他們怎麼辦？', '看旅行牙刷盒', '{{PART:toothbrush-hero.svg}}'),
    'toothbrush': ('sachet.html', '最後一位客人：系上自己', '照顧別人的人，記得自己是什麼味道嗎？', '看系的味道', '{{PART:sachet-hero.svg}}'),
    'sachet': ('index.html#epilogue', '三位客人都見過了', '接下來，想請系上一起決定三件事。', '看要決定的事', '<span class="next-env">{{PIC:heart-front||200px}}{{PIC:pocket-front||200px}}</span>'),
}


def next_products(key):
    """產品頁的最後：只指向一個下一步，用一句話勾起興趣"""
    href, who, hook, go, pic = NEXT[key]
    return (f'<section class="next-guest" aria-labelledby="oth"><a class="wrap" href="{href}"><div><h2 id="oth">{who}</h2><p>{hook}</p>'
            f'<span class="btn">{go}</span></div><div class="ng-pic" aria-hidden="true">{pic}</div></a></section>')


SIZE = {'heart-front': (1180, 2163, 520), 'pocket-front': (1180, 2163, 520), 'pocket-p3-front': (1160, 2163, 520), 'heart-open': (2360, 2163, 900)}


def pic(name, alt, sizes, eager=False):
    """信封圖片：小螢幕載小圖、大螢幕載大圖。{{PIC:檔名|替代文字|顯示寬度|eager}}"""
    w, h, sm = SIZE[name]
    return (f'<img src="assets/img/env/{name}-s.webp" srcset="assets/img/env/{name}-s.webp {sm}w, assets/img/env/{name}.webp {w}w" sizes="{sizes}" '
            f'alt="{alt}" width="{w}" height="{h}"' + (' fetchpriority="high">' if eager else ' loading="lazy">'))


def stack(m):
    """表格在手機改成一筆一張直排卡：把欄名寫進每一格的 data-th"""
    t = m.group(0)
    if '<thead>' not in t:
        return t.replace('class="ledger', 'class="ledger rows', 1)
    heads = [re.sub(r'<[^>]+>', '', h) for h in re.findall(r'<th scope="col"[^>]*>(.*?)</th>', t, re.S)]

    def row(r):
        n = iter(heads)
        return re.sub(r'<(t[hd])((?:\s[^>]*)?)>', lambda c: f'<{c.group(1)}{c.group(2)} data-th="{next(n, "")}">', r.group(0))
    head, body = t.split('<tbody>', 1)
    body = re.sub(r'<tr>.*?</tr>', row, body, flags=re.S)
    return head.replace('class="ledger', 'class="ledger stack', 1) + '<tbody>' + body




def foot():
    return f'''<footer class="site-foot"><div class="wrap">
<div>
<p><strong>東海大學餐旅管理學系・餐旅文創研究</strong>　期末產品發表　2026.12.17</p>
<p>指導老師：朱惠玲老師　設計與報告：立言</p>
<p>本網站為課程設計提案，圖面皆為模擬示意，實際成品以打樣為準。</p>
</div>
<nav aria-label="頁尾連結"><a href="index.html">首頁</a><a href="envelope.html">酬勞袋</a><a href="toothbrush.html">牙刷盒</a><a href="sachet.html">系的味道</a><a href="customize.html">訂製配色</a><a href="privacy.html">隱私與 Cookie</a><a href="{REPO}">GitHub</a></nav>
</div></footer>'''


def build():
    cache = {}
    for key, href, _ in PAGES + EXTRA:
        t = (SRC / href).read_text()
        t = re.sub(r'\{\{HEAD:(.*?)\|(.*?)\}\}', lambda m: head(m.group(1), m.group(2)), t)
        t = re.sub(r'\{\{NAV:(\w+)\}\}', lambda m: nav(m.group(1)), t)
        if '{{HEARTPATH}}' in t:   # 3D「剪下心形」用的外形
            t = t.replace('{{HEARTPATH}}', re.search(r'<path id="h3-heart"[^>]*/>', (PARTS / 'heart3-defs.svg').read_text()).group(0))
        t = re.sub(r'\{\{RAIL:(.*?)\}\}', lambda m: rail(m.group(1)), t)
        t = re.sub(r'\{\{NEXT:(\w+)\}\}', lambda m: next_products(m.group(1)), t)
        t = t.replace('{{FOOT}}', foot())
        seen = {}

        def unique(frag, key):
            # 同一頁插入同一片段兩次以上時，把片段內的 id 加上序號，避免重複
            n = seen[key] = seen.get(key, 0) + 1
            if n == 1:
                return frag
            for i in set(re.findall(r'id="([^"]+)"', frag)):
                frag = (frag.replace(f'id="{i}"', f'id="{i}-{n}"').replace(f'url(#{i})', f'url(#{i}-{n})')
                        .replace(f'aria-labelledby="{i}"', f'aria-labelledby="{i}-{n}"'))
            return frag

        t = re.sub(r'\{\{PART:([\w.-]+)\}\}', lambda m: unique((PARTS / m.group(1)).read_text(), m.group(1)), t)
        t = re.sub(r'\{\{PIC:([\w-]+)\|(.*?)\|(.*?)(\|eager)?\}\}', lambda m: pic(m.group(1), m.group(2), m.group(3), bool(m.group(4))), t)
        t = re.sub(r'<table class="ledger[^"]*"[^>]*>.*?</table>', stack, t, flags=re.S)
        assert '{{' not in t, f'{href}: 尚有未替換的模板標記'
        (ROOT / href).write_text(t)
        print(f'{href:18s} {len(t):>8,d} bytes')


if __name__ == '__main__':
    build()
