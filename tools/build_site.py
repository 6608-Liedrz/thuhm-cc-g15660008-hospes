"""組裝網站：把 src/ 的頁面模板與 src/partials/ 的共用片段合併，輸出到專案根目錄。

用法：
    python3 tools/build_site.py

模板語法：
    {{HEAD:頁面標題|頁面說明}}  共用 <head>
    {{NAV:index|envelope|toothbrush|sachet|privacy}}  導覽列（標出目前頁面）
    {{RAIL:錨點=名稱;…}}  章節列（頁首下方的橫列）
    {{SIDES:客人得到|主人得到}}  一顆心、兩半
    {{NEXT:envelope}}  產品頁最後的「下一位客人」
    {{FOOT}}  頁尾
    {{PART:檔名}}  直接插入 src/partials/ 裡的檔案
    {{PIC:heart-front|替代文字|顯示寬度|eager}}  信封圖片，自動配大小兩種尺寸
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, PARTS = ROOT / 'src', ROOT / 'src' / 'partials'
REPO = 'https://github.com/6608-Liedrz/thuhm-cc-g15660008-hospes'
SITE = 'https://6608-liedrz.github.io/thuhm-cc-g15660008-hospes/'

# 導覽列直接列出每件產品，不必先點「產品」才知道有什麼
NAV_ITEMS = [('index', 'index.html', '首頁'), ('envelope', 'envelope.html', '酬勞袋'), ('toothbrush', 'toothbrush.html', '牙刷盒'),
             ('sachet', 'sachet.html', '系の味道'), ('customize', 'customize.html', '訂製')]
NAV_PARENT = {}
PAGES = [('index', 'index.html', '首頁'), ('products', 'products.html', '轉址'), ('envelope', 'envelope.html', '酬勞袋'),
         ('toothbrush', 'toothbrush.html', '旅行牙刷盒'), ('sachet', 'sachet.html', '系の味道'),
         ('customize', 'customize.html', '訂製'), ('privacy', 'privacy.html', '隱私與 Cookie')]
EXTRA = []


def head(title, desc, href):
    page = SITE + ('' if href == 'index.html' else href)
    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="assets/img/thu-hospitality-logo.svg" type="image/svg+xml">
<meta name="theme-color" content="#FDDB5D">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; upgrade-insecure-requests">
<meta name="referrer" content="no-referrer">
<script src="assets/js/guard.js"></script>
<link rel="canonical" href="{page}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="東海大學餐旅管理學系・文化創意產業研究">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{page}">
<meta property="og:image" content="{SITE}assets/img/share.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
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


def rail(spec, key):
    """章節列：左邊是本頁章節，右邊（主選單原本的位置）是「首頁 › 這一頁」，點這一頁可換到別頁。
    系徽只出現在頁首一次，這裡不再放。{{RAIL:錨點=名稱;錨點=名稱}}"""
    pairs = [p.split('=') for p in spec.split(';')]
    li = ''.join(f'<li><a href="#{i}">{n}</a></li>' for i, n in pairs)
    name = dict((k, n) for k, _, n in NAV_ITEMS)[key]
    pages = ''.join(f'<li><a href="{h}"' + (' aria-current="page"' if k == key else '') + f'>{n}</a></li>' for k, h, n in NAV_ITEMS)
    return f'''<div class="chapters"><div class="wrap"><nav class="toc" aria-label="本頁章節"><ol>{li}</ol></nav>
<nav class="crumbs" aria-label="所在位置"><ol><li><a href="index.html">首頁</a></li>
<li class="here"><button type="button" aria-expanded="false" aria-controls="pages"><svg class="i-menu" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span class="vh">換到別頁，目前在：</span><span class="nm">{name}</span><svg class="i-down" viewBox="0 0 24 24" aria-hidden="true"><path d="m7 10 5 5 5-5"/></svg></button><ul id="pages" hidden>{pages}</ul></li></ol></nav></div></div>'''


def crumb(spec):
    """沒有章節列的頁面用的麵包屑。{{CRUMB:酬勞袋=envelope.html;訂製}}"""
    li = '<li><a href="index.html">首頁</a></li>'
    for p in spec.split(';'):
        n, _, h = p.partition('=')
        li += f'<li><a href="{h}">{n}</a></li>' if h else f'<li aria-current="page">{n}</li>'
    return f'<nav class="crumbs is-plain" aria-label="所在位置"><ol>{li}</ol></nav>'


def ver(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]


def stamp(t):
    """每個素材的網址帶上內容指紋：檔案一改，網址就變，瀏覽器不會拿舊圖配新頁。
    外部連結一律不透露來源、不給對方操控原頁的權限。"""
    t = re.sub(r'((?:src|href|data-src)=")(assets/[^"?#]+)"', lambda m: f'{m[1]}{m[2]}?v={ver(m[2])}"', t)
    t = re.sub(r'srcset="([^"]+)"', lambda m: 'srcset="' + re.sub(r'(assets/[^\s,?]+)', lambda x: f'{x[1]}?v={ver(x[1])}', m[1]) + '"', t)
    art = hashlib.sha256(b''.join(p.read_bytes() for d in ('art', 'img/evo') for p in sorted((ROOT / 'assets' / d).iterdir()))).hexdigest()[:8]
    t = t.replace('<body class="cz-page">', f'<body class="cz-page" data-v="{art}">')
    return re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" rel="noopener noreferrer"', t)


SIDE_N = [0]


def sides(guest, host):
    """兩邊都得到：同一顆心，左半是客人、右半是主人。{{SIDES:客人得到|主人得到}}"""
    # 「／」是斷行；行尾的逗號、頓號掛在版心外，左右邊界才會齊
    guest, host = ('<br>'.join(re.sub(r'([，、。])$', r'<span class="hang">\1</span>', x) for x in t.split('／')) for t in (guest, host))
    SIDE_N[0] += 1
    n = SIDE_N[0]
    d = re.search(r'id="h3-heart" d="([^"]*)"', (PARTS / 'heart3-defs.svg').read_text()).group(1)
    return f'''<div class="sides"><svg viewBox="-97 20 194 142" aria-hidden="true"><defs><clipPath id="sd-l{n}"><rect x="-97" y="20" width="96" height="142"/></clipPath><clipPath id="sd-r{n}"><rect x="1" y="20" width="96" height="142"/></clipPath></defs><path clip-path="url(#sd-l{n})" fill="#FDDB5D" d="{d}"/><path clip-path="url(#sd-r{n})" fill="#595757" d="{d}"/><text x="-46" y="79" fill="#595757">客人</text><text x="46" y="79" fill="#fff">主人</text></svg>
<p class="s-guest"><span class="vh">客人得到：</span>{guest}</p><p class="s-host"><span class="vh">主人得到：</span>{host}</p></div>'''


NEXT = {
    'envelope': ('toothbrush.html', '下一位客人：出門住宿的高中生', '旅館不再擺牙刷了，他們怎麼辦？', '看旅行牙刷盒', '{{TB:hero|340px|deco}}'),
    'toothbrush': ('sachet.html', '最後一位客人：系上自己', '照顧別人的人，記得自己是什麼味道嗎？', '看系の味道', '{{SCENT:group|340px|deco}}'),
    'sachet': ('index.html#epilogue', '三位客人都見過了', '接下來，想請系上一起決定三件事。', '看要決定的事', '<span class="next-env">{{PIC:heart-front||200px}}{{PIC:pocket-front||200px}}</span>'),
}


def next_products(key):
    """產品頁的最後：只指向一個下一步，用一句話勾起興趣"""
    href, who, hook, go, pic = NEXT[key]
    return (f'<section class="next-guest" aria-labelledby="oth"><a class="wrap" href="{href}"><div><h2 id="oth">{who}</h2><p>{hook}</p>'
            f'<span class="btn">{go}</span></div><div class="ng-pic" aria-hidden="true">{pic}</div></a></section>')


SIZE = {'old-front': (912, 1673, 520), 'old-open': (1842, 1673, 900), 'pocket-open': (1848, 1704, 900),
        'heart-front': (1180, 2163, 520), 'pocket-front': (1180, 2163, 520), 'pocket-p3-front': (1160, 2163, 520), 'heart-open': (2360, 2163, 900)}


def pic(name, alt, sizes, eager=False):
    """信封圖片：小螢幕載小圖、大螢幕載大圖。{{PIC:檔名|替代文字|顯示寬度|eager}}"""
    w, h, sm = SIZE[name]
    return (f'<img src="assets/img/env/{name}-s.webp" srcset="assets/img/env/{name}-s.webp {sm}w, assets/img/env/{name}.webp {w}w" sizes="{sizes}" '
            f'alt="{alt}" width="{w}" height="{h}"' + (' fetchpriority="high">' if eager else ' loading="lazy">'))


SCENT_ALT = {
    'group': '系の味道四件產品：相思木蓋的厚底玻璃擴香杯、插在木座上的三色香片卡、摺成三層的亞麻香包、相思木蓋的精油滾珠',
    'diffuser': '藤枝擴香：厚底玻璃杯裝著淡綠茶色的香，相思木杯蓋，放在深灰陶托上',
    'cards': '香片卡：米白棉紙卡壓著四道茶湯弧線，插在茶綠、暖黃、酒紅三色斜口卡套裡，立在相思木座上',
    'sachet': '衣櫃香包：亞麻布斜斜摺出由淺到深的四層，縫線外露，上方有相思木珠和酒紅掛繩',
    'roller': '精油滾珠：淡綠玻璃瓶、金色細環、相思木瓶蓋，一瓶立著，一瓶打開露出鋼珠'}


TB_ALT = {
    'hero': '旅行牙刷盒三種樣子：闔起來的白色膠囊；打開後露出木柄牙刷和牙膏；上蓋倒過來當杯子，放在摺好的毛巾上',
    'closed': '闔起來的旅行牙刷盒，霧面白膠囊，底部一行很小的字', 'open': '打開上蓋，裡面有木柄牙刷和一條旅行牙膏',
    'cup': '上蓋倒過來就是漱口杯', 'brush': '當刷具筒：插著兩支化妝刷和一支筆', 'wash': '打開的盒子，旁邊是倒過來當漱口杯的上蓋'}
TB_SIZE = {'hero': (1500, 1016), 'wash': (720, 720)}


def tb(spec):
    """旅行牙刷盒圖。{{TB:名稱|顯示寬度|eager 或 deco}}，由 tools/scent 同一支程式算出"""
    name, sizes, mode = (spec.split('|') + ['', ''])[:3]
    alt = '' if mode == 'deco' else TB_ALT[name]
    load = ' fetchpriority="high"' if mode == 'eager' else ' loading="lazy"'
    w, h = TB_SIZE.get(name, (540, 720))
    if name == 'hero':
        return (f'<img src="assets/img/tb/hero-s.webp" srcset="assets/img/tb/hero-s.webp 750w, assets/img/tb/hero.webp 1500w" sizes="{sizes}" '
                f'alt="{alt}" width="{w}" height="{h}"{load}>')
    return f'<img src="assets/img/tb/{name}.webp" alt="{alt}" width="{w}" height="{h}"{load}>'


def scent(spec):
    """系の味道產品圖。{{SCENT:名稱|顯示寬度|eager 或 deco}}。圖由 tools/scent 算出，不是照片也不是 AI 生圖"""
    name, sizes, mode = (spec.split('|') + ['', ''])[:3]
    alt = '' if mode == 'deco' else SCENT_ALT[name]
    load = ' fetchpriority="high"' if mode == 'eager' else ' loading="lazy"'
    if name == 'group':
        return (f'<img src="assets/img/scent/group-s.webp" srcset="assets/img/scent/group-s.webp 750w, assets/img/scent/group.webp 1500w" sizes="{sizes}" '
                f'alt="{alt}" width="1500" height="1160"{load}>')
    return f'<img src="assets/img/scent/{name}.webp" alt="{alt}" width="640" height="840"{load}>'


INLINE = r'(?:a|b|i|em|small|span|kbd|cite)'
SKIP = ('vh', 'w-text', 'swap', 'last-line-raw', 'f-num', 'brand', 'pick')


def clauses(t, marks):
    """把一段 HTML 依標點切開；標籤（連結、粗體）裡面不切，標點跟著前一句走"""
    out, cur, depth = [], '', 0
    for tok in re.findall(r'<[^>]+>|&[a-z#0-9]+;|[^<]', t):
        if tok.startswith('<'):
            depth += -1 if tok.startswith('</') else (0 if tok.startswith(('<br', '<wbr')) else 1)
            cur += tok
            continue
        if depth == 0 and out and not cur and tok in '」』）〉》，。；？！：':      # 標點後面的下引號要留在同一行
            out[-1] += tok
            continue
        cur += tok
        if depth == 0 and tok in marks:
            out.append(cur); cur = ''
    if cur.strip():
        out.append(cur)
    return out


WORDS = {}


def learn(pages):
    """用 Node 內建的中文斷詞（Intl.Segmenter）先把全站句子斷好；沒有 Node 就跳過，只少了「不拆詞」這一層"""
    runs = sorted({x for t in pages for x in re.findall(r'[\u4e00-\u9fffの]{2,}', re.sub(r'<(style|script|svg)\b.*?</\1>', '', t, flags=re.S))})
    js = ('const s=new Intl.Segmenter("zh-Hant",{granularity:"word"});let d="";process.stdin.on("data",c=>d+=c).on("end",()=>'
          'console.log(JSON.stringify(JSON.parse(d).map(x=>[...s.segment(x)].map(y=>y.segment)))))')
    try:
        got = json.loads(subprocess.run(['node', '-e', js], input=json.dumps(runs), capture_output=True, text=True, check=True).stdout)
    except (OSError, subprocess.CalledProcessError):
        return
    fixed = json.loads((ROOT / 'tools/words.json').read_text())
    for run, seg in zip(runs, got):
        cut, n = set(), 0
        for w in seg:
            n += len(w); cut.add(n)
        for w in fixed:                                  # 專有名詞不拆
            i = run.find(w)
            while i >= 0:
                cut -= set(range(i + 1, i + len(w))); i = run.find(w, i + 1)
        out = ''
        for i, ch in enumerate(run):
            # 行首不放「的、了」這類虛字；行尾不留單獨一個字
            if i in cut and ch not in '的了嗎呢吧著過得地們裡上下中後前時們' and i >= 2 and len(run) - i >= 2:
                out += '<wbr>'
            out += ch
        WORDS[run] = out


def words(t):
    """只在詞與詞之間允許換行"""
    return ''.join(x if x.startswith('<') else re.sub(r'[\u4e00-\u9fffの]{2,}', lambda m: WORDS.get(m[0], m[0]), x) for x in re.split(r'(<[^>]+>)', t))


def verse(t):
    """換行照著語氣走：主文（.lead、.hook）一句一行；其他文字放不下時，只在標點處換行。"""
    plain = lambda x: re.sub(r'<[^>]+>|\s', '', x)

    def one(m):
        tag, attr, inner = m[1], m[2] or '', m[3]
        cls = re.search(r'class="([^"]*)"', attr)
        names = cls[1].split() if cls else []
        if ' id=' in attr and tag not in ('h1', 'h2', 'h3') or 'aria-live' in attr or set(names) & set(SKIP):
            return m[0]
        if re.search(r'<(?!/?' + INLINE + r'\b)', inner) or not re.search(r'[\u4e00-\u9fff]', plain(inner)):
            return m[0]
        poem = 'lead' in names and 'flow' not in names
        attr2 = re.sub(r'class="', 'class="zh ', attr, count=1) if cls else attr + ' class="zh"'
        lead = ''
        if not poem and (k := re.match(r'\s*<(b|small)\b[^>]*>[^<]*</\1>', inner)):       # 開頭的小標不併進句子
            lead, inner = k[0], inner[k.end():]
        parts = clauses(inner, '，。；？！：' if poem else '，。；？！：' if tag in ('h2', 'h3') else '，。；？！：、')
        if not poem:                                 # 頓號隔開的短詞（摺、斟、備、迎）連在一起
            joined = []
            for x in parts:
                if joined and plain(joined[-1])[-1:] == '、' and (len(plain(x)) <= 4 or len(plain(joined[-1])) <= 4):
                    joined[-1] += x
                else:
                    joined.append(x)
            parts = joined
        if poem:                                     # 太短的開頭（四個字以內）和下一句同一行
            merged = []
            for x in parts:
                if merged and len(plain(merged[-1])) <= 5 and merged[-1][-1] == '，':
                    merged[-1] += x
                else:
                    merged.append(x)
            parts = merged
        if len(parts) < 2:
            return f'<{tag}{attr2}>{lead}{words(inner)}</{tag}>'
        c = 'vl' if poem else 'ph'
        return f'<{tag}{attr2}>{lead}' + ''.join(f'<span class="{c}">{words(x.strip())}</span>' for x in parts) + f'</{tag}>'
    return re.sub(r'<(p|li|dd|td|figcaption|h2|h3)((?:\s[^>]*)?)>((?:(?!<(?:p|li|dd|td|figcaption|h2|h3|ul|ol|div|svg|img)\b).)*?)</\1>', one, t, flags=re.S)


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
<p>© 2026 立言。保留所有權利。系徽為東海大學所有。</p>
</div>
<nav aria-label="頁尾連結"><a href="index.html">首頁</a><a href="envelope.html">酬勞袋</a><a href="toothbrush.html">牙刷盒</a><a href="sachet.html">系の味道</a><a href="customize.html">訂製</a><a href="privacy.html">隱私與 Cookie</a><a href="{REPO}">GitHub</a></nav>
</div></footer>'''


def build():
    SIDE_N[0] = 0
    done = []
    for key, href, _ in PAGES + EXTRA:
        t = (SRC / href).read_text()
        t = re.sub(r'\{\{HEAD:(.*?)\|(.*?)\}\}', lambda m: head(m.group(1), m.group(2), href), t)
        t = re.sub(r'\{\{NAV:(\w+)\}\}', lambda m: nav(m.group(1)), t)
        if '{{HEARTPATH}}' in t:   # 3D「剪下心形」用的外形
            t = t.replace('{{HEARTPATH}}', re.search(r'<path id="h3-heart"[^>]*/>', (PARTS / 'heart3-defs.svg').read_text()).group(0))
        if '{{HALVES}}' in t:   # 一顆心的兩半，給三個原則的圖用
            h = re.search(r'id="h3-heart" d="([^"]*)"', (PARTS / 'heart3-defs.svg').read_text()).group(1)
            t = t.replace('{{HALVES}}', ''.join(f'<clipPath id="rc-{k}"><rect x="{x}" y="0" width="100" height="170"/></clipPath><g id="ru-{k}"><path clip-path="url(#rc-{k})" d="{h}"/></g>' for k, x in (('l', -100), ('r', 0))))
        t = re.sub(r'\{\{RAIL:(.*?)\}\}', lambda m: rail(m.group(1), key), t)
        t = re.sub(r'\{\{CRUMB:(.*?)\}\}', lambda m: crumb(m.group(1)), t)
        t = re.sub(r'\{\{SIDES:(.*?)\|(.*?)\}\}', lambda m: sides(m.group(1), m.group(2)), t)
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
        t = re.sub(r'\{\{TB:(.*?)\}\}', lambda m: tb(m.group(1)), t)
        t = re.sub(r'\{\{SCENT:(.*?)\}\}', lambda m: scent(m.group(1)), t)
        assert '{{' not in t, f'{href}: 尚有未替換的模板標記'
        done.append((href, t))
    learn([t for _, t in done])                          # 全部頁面組好之後，再一起斷詞、斷句
    for href, t in done:
        h, body = t.split('<body', 1)
        t = h + '<body' + ''.join(x if x.startswith('<nav') else verse(x) for x in re.split(r'(<nav\b.*?</nav>)', body, flags=re.S))   # 選單不斷句
        t = stamp(t)
        (ROOT / href).write_text(t)
        print(f'{href:18s} {len(t):>8,d} bytes')


if __name__ == '__main__':
    build()
