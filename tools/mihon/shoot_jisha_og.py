#!/usr/bin/env python3
"""自社サイトの LINE のカード画像(og:image・1200×630)を、トップの最初の画面から撮る  2026/12/7 システム開発
「押して開くページと同じ見た目」(CLAUDE.md)にするため、make_jisha.py が作ったトップをそのまま撮る。

使い方:
  python3 tools/mihon/shoot_jisha_og.py [--out v9]   … v9/ のトップを撮って img/<make_jisha.py の OG_IMG(本番の名前)> に書く
                                                      (--out なしは本番のトップ / を撮る)
同じ名前の画像があれば止まる(LINE が古い画像を覚えるので、作り直すときは make_jisha.py の OG_IMG の名前と CARD_V を次にする)
"""
import os, re, io, sys, time, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
src = open(os.path.join(HERE, 'make_jisha.py'), encoding='utf-8').read()
name = re.search(r"OG_IMG = '([^']+)' if HONBAN", src).group(1)
OUT = sys.argv[sys.argv.index('--out') + 1].strip('/') + '/' if '--out' in sys.argv else ''
dst = os.path.join(ROOT, 'img', name)
if os.path.exists(dst) and '--uwagaki' not in sys.argv:
    sys.exit('img/%s はもうあります。作り直すときは make_jisha.py の OG_IMG を新しい名前に・CARD_V を次の数字にしてから' % name)
PORT = 8768
srv = subprocess.Popen(['python3', '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=2, reduced_motion='reduce')
        pg.goto('http://127.0.0.1:%d/%s' % (PORT, OUT), wait_until='networkidle'); pg.wait_for_timeout(1500)
        # 見出しと料金と机の写真が 630 の高さに入るようにする(ページそのものは変えない)
        pg.add_style_tag(content='.gnav,.menu,.h-r .lead,.h-r .btn,.h-ph p{display:none !important}.hd-in{height:92px !important}.logo img{height:64px !important}.hero{padding:0 !important}.h-ue{padding-bottom:22px !important;align-items:flex-end !important}.h-ue h1{font-size:54px !important}.h-r{padding:0 0 10px !important}.nedan{margin:0 !important;font-size:18px !important}.nedan b{font-size:26px !important}.h-ph{height:380px !important}.h-ph img{object-position:50% 58% !important}')
        pg.wait_for_timeout(500)
        png = pg.screenshot()
        b.close()
finally:
    srv.terminate()
im = Image.open(io.BytesIO(png)).convert('RGB').resize((1200, 630), Image.LANCZOS)
im.save(dst, quality=86, optimize=True, progressive=True)
print('撮った: img/%s(1200×630)' % name)
