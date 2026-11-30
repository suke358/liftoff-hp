#!/usr/bin/env python3
"""新しい型（v2）の見た目の直し（2026/11/30 聞き取りの通しで見つかった所）の検査
使い方: python3 tools/test_make_site_v2_kikitori.py
  1. 下の帯：最初の画面が見えている間は隠す JS と CSS が v2 にだけ入る
  2. 「(案)」は本文だけ小さく（<span class="an">）。meta・title は触らない。wbr.py が分けた形も戻す
  3. tel_note が "" なら電話の欄に文を出さない
  4. 手がかりの無いカードには、ほかの物の名前の写真（roof など）を後に回す（v2 だけ。classic は今までどおり）
合格：全部 OK"""
import json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import make_site as ms

ok = True
def check(cond, msg):
    global ok
    print(('OK ' if cond else 'NG ') + msg); ok = ok and cond

def build(c):
    d = tempfile.mkdtemp(prefix='v2k_'); p = os.path.join(d, 'site.json')
    json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(here, 'make_site.py'), p, d], capture_output=True, text=True)
    if r.returncode: print(r.stdout[-600:], r.stderr[-600:])
    return open(os.path.join(d, 'index.html'), encoding='utf-8').read()

base = json.load(open(os.path.join(here, 'templates', 'site_sample.json'), encoding='utf-8'))
base.update(tel='090-0000-0000', catch='(案)見本のひとこと'); base.pop('catch_html', None)
c = json.loads(json.dumps(base)); c['style'] = 'v2'; c['tel_note'] = ''
s2 = build(c); s1 = build(json.loads(json.dumps(base)))
check("classList.add('hide')" in s2 and '.spbar.hide' in s2, '1 v2：下の帯を最初の画面で隠す')
check("classList.add('hide')" not in s1, '1 classic には入らない')
check('<span class="an">(案)</span>' in s2 and '<span class="an">' not in s1, '2 v2 の本文の (案) は小さく・classic は今までどおり')
t = ms.small_an('<head><title>(案)店</title><meta content="(案)x"></head><body><h1>(<span class="nw">案)</span>見本</h1><script>var a="(案)"</script></body>')
check(t.count('<span class="an">(案)</span>') == 1 and '<title>(案)店' in t and 'content="(案)x"' in t and 'var a="(案)"' in t, '2 title・meta・script は触らない／分かれた形も戻す')
check('<h3>お電話</h3><a class="tel"' in s2, '3 tel_note "" なら電話の欄に文を出さない')
ph = [('shuzen_plaster.jpg', 'a'), ('shuzen_roof.jpg', 'b'), ('shuzen_washitsu.jpg', 'c'), ('shuzen_itakabe.jpg', 'd')]
m = [{'name': '家の小さな修繕'}, {'name': '水まわりの修理'}, {'name': '網戸・障子の張り替え'}]
got = {mm['name']: src[0] for mm, src, how in ms.match_menus(m, ph, None, True)}
check(got['水まわりの修理'] == 'shuzen_itakabe.jpg' and got['網戸・障子の張り替え'] == 'shuzen_washitsu.jpg', '4 v2：水まわりに屋根を当てない・障子に和室')
got1 = {mm['name']: src[0] for mm, src, how in ms.match_menus(m, ph)}
check(got1['水まわりの修理'] == 'shuzen_roof.jpg', '4 classic は今までどおり')
print('合格' if ok else '不合格'); sys.exit(0 if ok else 1)
