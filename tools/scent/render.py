"""系の味道與旅行牙刷盒的產品圖：編譯 rt.cpp（自己寫的光線追蹤，造型、材質、燈光都在裡面）→ 算圖 → 去雜訊、去背 → assets/img/scent、assets/img/tb
不是照片，也不是 AI 生圖。需要 g++、numpy、OpenCV、Pillow 與 Montserrat（OFL）。兩核心電腦約 40 分鐘；python3 render.py 20 可先看低畫質。"""
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from post import run
HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / 'assets/img/scent'
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'


def label(path):
    f = ImageFont.truetype(FONT, 90); f.set_variation_by_axes([600])
    t, sp = 'THU HOSPITALITY', 26
    im = Image.new('L', (int(sum(f.getlength(c) + sp for c in t) - sp) + 8, 100)); d = ImageDraw.Draw(im); x = 4
    for c in t:
        d.text((x, -8), c, font=f, fill=255); x += f.getlength(c) + sp
    b = im.getbbox(); im.crop((0, b[1] - 3, im.width, b[3] + 3)).save(path)


def label_tb(path):
    """牙刷盒的雕刻字：和規格一致，思源黑體 Regular、字距 0.42 em"""
    f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 100, index=3)
    t, sp = 'THU HOSPITALITY', 42
    im = Image.new('L', (int(sum(f.getlength(c) + sp for c in t)), 170)); d = ImageDraw.Draw(im); x = 4
    for c in t:
        d.text((x, 0), c, font=f, fill=255); x += f.getlength(c) + sp
    b = im.getbbox(); im.crop((0, b[1] - 3, b[2] + 4, b[3] + 3)).save(path)


def save(im, name, q=88, out=OUT):
    out.mkdir(parents=True, exist_ok=True)
    im.save(out / f'{name}.webp', quality=q, method=6, alpha_quality=90)


TB = OUT.parent / 'tb'


def save_tb(src, png, name):
    im = run(src, png, bg=(255, 255, 255), e=.63)
    save(im, name, out=TB)
    if name == 'hero':
        save(im.resize((750, 508), Image.LANCZOS), 'hero-s', out=TB)


if __name__ == '__main__':
    n = sys.argv[1] if len(sys.argv) > 1 else None
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); label(td / 'text.pgm')
        subprocess.run(['g++', '-Ofast', '-march=native', '-std=c++17', '-pthread', str(HERE / 'rt.cpp'), '-o', str(td / 'rt')], check=True)
        for name, w, h, s in (('diffuser', 640, 840, 320), ('cards', 640, 840, 320), ('sachet', 640, 840, 320), ('roller', 640, 840, 320), ('group', 1500, 1160, 260)):
            subprocess.run([str(td / 'rt'), name, str(w), str(h), str(n or s), str(td / 'o.bin')], check=True, cwd=td, stderr=subprocess.DEVNULL)
            im = run(str(td / 'o.bin'), str(td / 'o.png')); save(im, name)
            if name == 'group':
                save(im.resize((750, 580), Image.LANCZOS), 'group-s')
        label_tb(td / 'text.pgm')
        for name, w, h, q in (('hero', 1500, 1016, 200), ('closed', 540, 720, 240), ('open', 540, 720, 240), ('cup', 540, 720, 240), ('brush', 540, 720, 240), ('wash', 720, 720, 240)):
            subprocess.run([str(td / 'rt'), f't-{name}', str(w), str(h), str(n or q), str(td / 'o.bin')], check=True, cwd=td, stderr=subprocess.DEVNULL)
            save_tb(str(td / 'o.bin'), str(td / 'o.png'), name)
