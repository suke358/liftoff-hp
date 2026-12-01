#!/usr/bin/env python3
"""聞き取りの HP の直し 8 件（2026/12/01 整備の箱 64〜72・HP制作 j20261130-hp-seido の架空3店で見つかった物）の検査
使い方: python3 tools/test_kikitori_naoshi.py        （別の版の道具で試す：TOOLS_DIR=/path/to/tools python3 tools/test_kikitori_naoshi.py）
  64 飲食の「その他（定食屋）」でも止まらず、居酒屋の素材に寄せて試作を作る（お酒の写真は使わない）
  65 トップに写真 2 枚（本人 12/1 16:00）："hero_sub": "narabi"＝横か縦に並ぶ／"slide"＝時間で切り替わる（requestAnimationFrame・動きを減らす設定で止まる）。
     小さい写真を斜めに重ねる形は出さない。美容室の2枚目にスパ（よもぎ蒸しに見える）を使わない。上の端の影は黒（店名が白い壁の上でも読める）。"hero_sub": false・classic では出さない
  66 美容室（新しい型）は予約の言葉：「フォームで相談する」「ご相談フォーム」「ご依頼の流れ」を出さない。classic のお店は今までどおり
  67 聞き取り A5 で店主が選んだ答え（ひとこと・選ばれる理由・来てほしいお客さん）に「(案)」を付けない。来てほしいお客さんは一言の文
  68 入口は答えの順（電話, 問い合わせフォーム → tel, form）
  69 定休日「第3火曜」を営業時間の表に出す（火曜の行に「第3火曜は定休日」・休みの日の一覧）
  71 選ばれる理由に「資格・保険：」の前置きを出さず「美容師歴10年以上・美容師免許」の1行
  72 仕上がりの形（しさくんの katachi.py）を当てる（"_形" が無ければ 2）
お店の情報は架空（見本の美容室・見本の食堂）。素材写真（~/src/_素材写真）としさくん（~/src/sonoba-shisaku）が要る。合格：全部 OK"""
import csv, json, os, re, subprocess, sys, tempfile
here = os.environ.get('TOOLS_DIR') or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import form_to_site as F
import make_site as M

ok = True
def check(cond, msg):
    global ok
    print(('OK ' if cond else 'NG ') + msg); ok = ok and bool(cond)

def run(rows):
    d = tempfile.mkdtemp(prefix='kn_'); p = os.path.join(d, 'a.csv')
    with open(p, 'w', encoding='utf-8', newline='') as f: csv.writer(f).writerows(rows)
    out = os.path.join(d, 'site')
    r = subprocess.run([sys.executable, os.path.join(here, 'form_to_site.py'), p, out], capture_output=True, text=True)
    html = open(os.path.join(out, 'index.html'), encoding='utf-8').read() if os.path.exists(os.path.join(out, 'index.html')) else ''
    c = json.load(open(os.path.join(out, 'site.json'), encoding='utf-8')) if os.path.exists(os.path.join(out, 'site.json')) else {}
    return r, html, c

def text(html):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', html, flags=re.S)
    return re.sub(r'<[^>]+>', '\n', t)

IRI = 'お客さんに使ってほしい入口（いくつでも・先に選んだものを先に出します）'
# ---- 美容室（66・67・68・69・71・65・72） ----
H = ['タイムスタンプ', 'お店はどの仲間ですか？', 'お店の名前', 'お店の住所', 'お店の電話番号', '【サロン】お店の種類',
     '【美容室】料金の目安：カット（1回）', '【美容室】料金の目安：カラー（1回）', '【サロン】来てほしいお客さん（いくつでも）', '【サロン】選ばれる理由（3つまで）',
     '【サロン】経験と資格・保険（いくつでも）', '【サロン】店主のひとこと（いちばん近いもの。あとで直せます）', '【サロン】開く時刻', '【サロン】閉まる時刻',
     '定休日（いくつでも）', IRI, 'お支払い（いくつでも）', 'LINEで送るもの（いくつでも）', 'お店の雰囲気と色', '答えをホームページ作りに使ってよいですか？']
V = ['2026/12/01 5:30:00', 'サロン', '見本の美容室', '山口県防府市みほん町1-2-3', '090-0000-0000', '美容室', '4,000円〜', '6,000円〜',
     '40〜50代の女性, 子育て中の方', '話をしっかり聞いてから施術する, お店の前に駐車場がある', '経験10年以上, 美容師免許', 'ていねいに、あなたのペースで。',
     '9:00', '18:00', '月, 第3火曜', '電話, 問い合わせフォーム', '現金', 'まずは素材写真で作る', 'やわらか × ピンク', '同意する']
r, html, c = run([H, V])
t = text(html)
check(r.returncode == 0 and html, '美容室：試作ができる')
check('フォームで相談' not in t and 'ご相談フォーム' not in t and 'ご依頼の流れ' not in t, '66 美容室：「フォームで相談する」「ご相談フォーム」「ご依頼の流れ」を出さない')
check('ご予約フォーム' in t and 'ご来店の流れ' in t and '予約する' in t, '66 美容室：「ご予約フォーム」「ご来店の流れ」「〜で予約する」')
check('(案)' not in t and '(案)' not in json.dumps(c, ensure_ascii=False), '67 A5 の店主の答えに (案) を付けない（ページの字にも site.json にも出ない）')
check(c.get('lead') == '40〜50代の女性、子育て中の方も、どうぞお気軽にお越しください。', '67 来てほしいお客さんは一言の文（' + str(c.get('lead')) + '）')
check(c.get('entry_order') == ['tel', 'form'], '68 入口は答えの順 tel→form（' + str(c.get('entry_order')) + '）')
hp = (c.get('parts') or {}).get('hours') or {}
check((hp.get('day_notes') or {}).get('tue') == '第3火曜は定休日' and '第3火曜は定休日' in t, '69 営業時間の表の火曜に「第3火曜は定休日」')
check(hp.get('holidays') and all(re.match(r'\d{4}-\d\d-(1[5-9]|2[01])$', x) for x in hp['holidays']), '69 休みの日の一覧は毎月の第3火曜（15〜21日）')
check('火〜日' in (c.get('hours') or ''), '69 営業時間の文は「火〜日 …」（曜日が消えない。' + str(c.get('hours')) + '）')
rs = [i.get('title') for i in ((c.get('parts') or {}).get('strengths') or {}).get('items', [])]
check('美容師歴10年以上・美容師免許' in rs and not any('資格・保険' in x for x in rs), '71 選ばれる理由「美容師歴10年以上・美容師免許」（前置きなし）')
check(c.get('hero_sub') == 'narabi' and html.count('class="poster two narabi"') == 1, '65 トップに写真 2 枚（並ぶ。site.json に "hero_sub": "narabi"）')
check('poster-sub' not in html and 'rotate(2.5deg)' not in html, '65 小さい写真を斜めに重ねる形は出さない')
check(re.search(r'<img class="p2" [^>]*data-source="stock">', html) is not None, '65 2 枚目にも「写真はイメージです」の札')
m2 = re.search(r'<img class="p2" src="([^"]+)"', html); sub = m2.group(1) if m2 else ''  # site.json は書きかえないので、ページの 2 枚目から見る
ms = re.search(r'トップの2枚目 ← _素材写真/[^/]+/(\S+)', r.stdout); used2 = ms.group(1) if ms else ''
check(used2 and 'spa' not in used2.lower(), '65 美容室の 2 枚目にスパの写真を使わない（' + used2 + '）')
check('rgba(0,0,0,.55)' in html and '.poster.two::before' in html, '65 上の端の影は黒（店名が明るい写真の上でも読める）')
cs = json.loads(json.dumps(c)); cs['hero_sub'] = 'slide'; cs.setdefault('hero', {})['sub'] = {'image': sub}
m1 = re.search(r'<img class="p1" src="([^"]+)"', html); cs['hero']['image'] = m1.group(1) if m1 else cs['hero'].get('image')
hs = M.build(cs)
check('class="poster two slide"' in hs and 'requestAnimationFrame' in hs and "prefers-reduced-motion: reduce" in hs, '65 "slide" で時間で切り替わる（requestAnimationFrame・動きを減らす設定で止まる）')
js = hs[hs.index('.poster.slide\')') - 200:] if ".poster.slide')" in hs else ''
check(js and not re.search(r'\b(const|let)\b|=>', js[:1500]), '65 切り替えの JS は古い書き方（var・function）')
check('requestAnimationFrame(step)' not in html, '65 "narabi" では動かさない')
katachi = os.path.join(here, '..', '..', 'sonoba-shisaku', 'tools', 'katachi.py')
if os.path.exists(katachi): check('id="shisakun-katachi"' in html and '形2' in html, '72 仕上がりの形 2 を当てた')
else: print('（72 は しさくん（~/src/sonoba-shisaku）が無いので見ない）')

# ---- 定食屋（64） ----
H2 = ['タイムスタンプ', 'お店はどの仲間ですか？', 'お店の名前', 'お店の住所', 'お店の電話番号', '【飲食】お店の種類',
      '【（おまかせ・その他）】料金の目安：ランチ（1人前）', '【（おまかせ・その他）】料金の目安：お刺身・魚料理（1皿）', '【飲食】来てほしいお客さん（いくつでも）',
      '定休日（いくつでも）', IRI, 'LINEで送るもの（いくつでも）', 'お店の雰囲気と色', '答えをホームページ作りに使ってよいですか？']
V2 = ['2026/12/01 5:30:00', '飲食', '見本の食堂', '山口県防府市みほん町1-2-3', '0835-00-0000', '定食屋', '900円〜', '600円〜', 'ひとりでふらっと, 家族連れ',
      '水', '電話', 'まずは素材写真で作る', '和 × 茶色', '同意する']
r2, html2, c2 = run([H2, V2])
check(r2.returncode == 0 and html2 and c2.get('業種') == '居酒屋', '64 定食屋：止まらずに居酒屋の素材で試作を作る（' + str(c2.get('業種')) + '）')
imgs = re.findall(r'src="(images/[^"]+)"', html2)
check(not any(re.search(r'sake|drink|beer', x) for x in imgs), '64 定食屋：お酒の写真は使わない')
check(c2.get('lead') == 'おひとりの方、ご家族連れも、気軽にお立ち寄りください。', '67 飲食の一言の文（' + str(c2.get('lead')) + '）')

# ---- 今あるお店（classic）は変わらない ----
base = {'name': '見本のサロン', 'kind': '美容室', '業種': '美容室', 'tel': '090-0000-0000', 'hero': {'image': 'images/a.jpg', 'sub': {'image': 'images/b.jpg'}},
        'menus': [{'id': 'm1', 'name': 'カット', 'image': 'images/c.jpg'}], 'flow': [{'title': 'ご予約'}], 'parts': {'form': {'endpoint': ''}}}
cl = M.build(json.loads(json.dumps(base)))
check('ご相談フォーム' in cl and 'ご依頼の流れ' in cl and 'poster two' not in cl, 'classic のお店：言葉もトップも今までどおり')
v = json.loads(json.dumps(base)); v['style'] = 'v2'; v['hero_sub'] = False
check('poster two' not in M.build(v), '"hero_sub": false なら 2 枚目を出さない')
v = json.loads(json.dumps(base)); v['style'] = 'v2'
check('poster two' not in M.build(v), '"hero_sub" を書かない v2 のお店も 1 枚のまま（今あるお店は変わらない）')
v = json.loads(json.dumps(base)); v['style'] = 'v2'; v['salon'] = False
check('ご相談フォーム' in M.build(v), '"salon": false なら予約の言葉にしない')
print('合格' if ok else '不合格'); sys.exit(0 if ok else 1)
