#!/usr/bin/env python3
"""見本のサイトを、パソコン(960×600)とスマホ(300×600)の画像に撮る  2026/12/7 システム開発
元は 成果物/2026-12-07/HP制作/…/本体v9の台本/shoot_mihon.py(HP制作)。make_jisha.py の見本帳・トップが使う画像。

使い方:
  python3 tools/mihon/shoot_mihon.py               … samples_list.json の見本を全部撮る(本番の img/mihon/ へ)
  python3 tools/mihon/shoot_mihon.py cafe relax    … 名前を付けたものだけ
  python3 tools/mihon/shoot_mihon.py --out v9 cafe … 見比べ用 v9/img/mihon/ へ
見本を足したとき:samples_list.json に1つ足す → これで撮る → make_jisha.py(足し忘れ・撮り忘れは make_jisha.py が止める)
要るもの:playwright(chromium)と Pillow
"""
import os, sys, io, json, time, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:]
OUT = ''
if '--out' in args:
    i = args.index('--out'); OUT = args[i + 1].strip('/') + '/'; del args[i:i + 2]
DST = os.path.join(ROOT, OUT, 'img', 'mihon')
ALL = [s['dir'] for s in json.load(open(os.path.join(HERE, 'samples_list.json'), encoding='utf-8'))['samples']]
names = args or ALL
bad = [n for n in names if n not in ALL]
if bad: sys.exit('samples_list.json に無い名前です:%s(先に json に1つ足す)' % '・'.join(bad))
nai = [n for n in names if not os.path.exists(os.path.join(ROOT, 'samples', n, 'index.html'))]
if nai: sys.exit('見本のページがありません:%s' % '・'.join('samples/%s/index.html' % n for n in nai))
os.makedirs(DST, exist_ok=True)
OOKII = ('cafe', 'izakaya', 'reform', 'hair')  # トップで大きく見せる見本。元の大きさ(-l.jpg)でも残す
PORT = 8765
srv = subprocess.Popen(['python3', '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for kind, (w, h), size in (('pc', (1280, 800), (960, 600)), ('sp', (390, 780), (300, 600))):
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, is_mobile=(kind == 'sp'),
                                has_touch=(kind == 'sp'), reduced_motion='reduce')
            pg = ctx.new_page()
            for n in names:
                pg.goto('http://127.0.0.1:%d/samples/%s/index.html' % (PORT, n), wait_until='networkidle'); pg.wait_for_timeout(1500)
                pg.add_style_tag(content='a.mihon{display:none !important}')  # 見本帳にもどる札は写さない(2026/12/29)
                full = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                if n in OOKII: full.save(os.path.join(DST, '%s-%s-l.jpg' % (n, kind)), quality=78, optimize=True, progressive=True)  # トップの大きい見本(2026/12/29)
                im = full.resize(size, Image.LANCZOS)
                im.save(os.path.join(DST, '%s-%s.jpg' % (n, kind)), quality=74, optimize=True, progressive=True)
                print(kind, n, flush=True)
            ctx.close()
        b.close()
finally:
    srv.terminate()
print('撮った:%s(%d)' % (os.path.relpath(DST, ROOT), len(names)))
