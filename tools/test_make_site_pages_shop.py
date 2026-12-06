#!/usr/bin/env python3
"""お店の型の複数ページ "page_plan"（2026/12/3 ココナラHP 竹=3ページ・松=5ページ。pages_shop.py）の検査
使い方: python3 tools/test_make_site_pages_shop.py
  1. "page_plan" を書かない（梅）は、今までと 1 字も同じ 1 ページ（版の印だけ除く）
  2. "take"：index・menu・access の 3 ページ。"matsu"：＋about・faq の 5 ページ（区画が無いページは作らない）
  3. 全ページ：同じメニュー（ページの一覧）・今のページに aria-current・ご予約のボタン・スマホ下の帯がある
  4. ページの中の飛び先（#menu・#reserve・#form など）は、その区画のあるページを指す（行き先の無いリンクが無い）
  5. 道順（地図の枠・「道順を見る」）はアクセスのページの 1 か所だけ。アクセスのページは地図が先
  6. 梅の区画は、竹・松のどこかのページに全部ある（2026/12/4 から竹・松は中身を厚くするので、1字同じかは見ない）
  8. 竹・松の中身（2026/12/4 pages_naka.py）：竹のトップ＝お店の紹介・こだわり・メニューの一部・よくある質問／メニューのページ＝料金と所要時間の表／
     竹のご予約＝フォーム・松＝カレンダー（見た目だけの仮）／松のトップ＝紹介・メニュー・質問3つ・場所の案内／工務店はページ名とボタンが「ご相談」「サービス・料金」
  9. 松の予約カレンダーを前に（2026/12/4 23:05 本人）：最初の画面・下の帯の 1 つめがカレンダー（entry_order が電話でも）・トップに小さなカレンダー・ご予約のページはカレンダーが先／竹は今までどおり／
     お休み（第N曜日・定休日の欄の曜日・祝日・日付）を選べない／工務店は「ご相談の内容」・飲食は「ご用件」と人数／飲食のカードの説明は「メニューと料金」
  7. classic のお店・使えない値（"page_plan": "ume"）は止まる
合格：全部 OK"""
import json, os, re, subprocess, sys, tempfile, glob, base64
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)

ok = True
def check(cond, msg):
    global ok
    print(('OK ' if cond else 'NG ') + msg)
    ok = ok and cond

BASE = {
    'slug': 'test-pages', 'name': 'テスト美容室（架空）', 'short_name': 'テスト美容室', 'address': '山口県防府市テスト町1-2-3', 'map_query': '防府駅',
    'kind': '美容室｜防府市', '業種': '美容室', 'tel': '090-0000-0099', 'hours': '9:00〜18:00', 'holiday': '月曜', 'style': 'v2',
    'catch': 'テストの見出し', 'lead': 'テストの文。', 'description': 'テスト', 'theme_base': 'salon',
    'menus': [{'id': 'm1', 'name': 'カット', 'price': '4,000円〜', 'time': '約60分', 'detail': ['テストの詳しい文。'], 'image': 'images/m1.jpg', 'alt': 'カット'}, {'id': 'm2', 'name': 'カラー', 'price': '6,000円〜', 'image': 'images/m2.jpg', 'alt': 'カラー'}],
    'hero': {'image': 'images/hero.jpg', 'alt': 'テスト', 'w': 1, 'h': 1}, 'sec_photos': False, 'hero_style': 'light',
    'greeting': {'title': 'ごあいさつの見出し（テスト）', 'text': ['テストの文です。']},
    'faq': [{'q': 'テストの質問？', 'a': 'テストの答え。'}],
    'flow': [{'title': 'ご予約'}, {'title': 'ご来店'}],
    'parts': {'form': {'endpoint': ''}, 'strengths': {'items': [{'title': 'テストの理由1'}, {'title': 'テストの理由2'}]}},
    'kodawari': {'items': [{'title': 'テストのこだわり', 'text': ['テストのこだわりの文。']}]},
}

JPG = base64.b64decode('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==')

def build(extra, expect_fail=False):
    d = tempfile.mkdtemp(prefix='pages_shop_')
    os.makedirs(os.path.join(d, 'images'))
    for n in ('hero', 'm1', 'm2'): open(os.path.join(d, 'images', n + '.jpg'), 'wb').write(JPG)   # 素材写真のフォルダに頼らない(テストの中で写真を置く)
    c = json.loads(json.dumps(BASE)); c.update(extra)
    p = os.path.join(d, 'site.json'); json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(here, 'make_site.py'), p, d], capture_output=True, text=True)
    if expect_fail: return r, d
    if r.returncode: print(r.stdout[-1200:], r.stderr[-1200:])
    pages = {os.path.basename(f): open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(d, '*.html')) if not f.endswith(('404.html', 'index.old.html'))}
    return pages, r.stdout

def strip_ver(s): return re.sub(r'道具の版[^）)"]*', '', s)
def sections(s):
    m = re.search(r'<main id="top">(.*)</main>', s, re.S)
    return {x.group(1): x.group(0) for x in re.finditer(r'<section id="([^"]+)".*?</section>', m.group(1), re.S)} if m else {}

one, _ = build({})
check(sorted(one) == ['index.html'], '梅(書かない)は index.html だけ')
take, out_t = build({'page_plan': 'take'})
check(sorted(take) == ['access.html', 'index.html', 'menu.html'], '竹は 3 ページ:' + ','.join(sorted(take)))
matsu, _ = build({'page_plan': 'matsu'})
check(sorted(matsu) == ['about.html', 'access.html', 'faq.html', 'index.html', 'menu.html'], '松は 5 ページ:' + ','.join(sorted(matsu)))
nog, _ = build({'page_plan': 'matsu', 'greeting': None, 'kodawari': None, 'flow': None, 'parts': {'form': {'endpoint': ''}}})
check('about.html' not in nog and len(nog) == 4, '松でも区画の無いページ(お店の紹介)は作らない')
check('❌ 直す 0' in out_t, '竹:公開前チェック ❌0(全部のページ)')

for name, pages in (('竹', take), ('松', matsu)):
    all_ids = {fn: set(re.findall(r'\bid="([^"]+)"', s)) for fn, s in pages.items()}
    for fn, s in pages.items():
        nav = re.search(r'<nav class="nav" id="gnav"[^>]*>(.*?)</nav>', s, re.S).group(1)
        check(all(f'href="{f2}"' in nav for f2 in pages), f'{name}/{fn}:メニューに全部のページ')
        check(len(re.findall(r'aria-current="page"', nav)) == 1 and f'href="{fn}" aria-current="page"' in nav, f'{name}/{fn}:今のページに印が1つ')
        check('class="rsv"' in nav and '<nav class="spbar' in s, f'{name}/{fn}:ご予約のボタンとスマホ下の帯')
        bad = []
        for href in re.findall(r'<a\b[^>]*?href="([^"]+)"', s):
            if href.startswith('#'):
                if href[1:] not in all_ids[fn]: bad.append(href)
            elif re.match(r'^[a-z]+\.html(#|$)', href):
                f2, _, frag = href.partition('#')
                if f2 not in pages or (frag and frag not in all_ids[f2]): bad.append(href)
        check(not bad, f'{name}/{fn}:行き先の無いリンクが無い' + (':' + ' '.join(bad[:5]) if bad else ''))
        check(s.count('<h1') == 1, f'{name}/{fn}:見出し(h1)は1つ')
    body_only = lambda s: re.sub(r'<style.*?</style>|<!--.*?-->|<script.*?</script>', '', s, flags=re.S)
    maps = {fn: len(re.findall(r'<iframe[^>]*maps|道順を見る</a>', body_only(s))) for fn, s in pages.items()}
    check(maps.get('access.html') == 2 and all(v == 0 for fn, v in maps.items() if fn != 'access.html'), f'{name}:道順はアクセスのページだけ:{maps}')
    acc = sections(pages['access.html'])
    order = list(acc)
    want0 = 'reserve' if name == '松' else 'access'  # 松は予約カレンダーが先(2026/12/4 23:05 本人)。竹は地図が先(お客さん役 12/3)
    check(order and order[0] == want0, f'{name}:アクセスのページは{"カレンダー" if name == "松" else "地図(店舗情報)"}が先:{order}')
    check('menu.html#menu' in pages['index.html'] or 'href="menu.html"' in pages['index.html'], f'{name}:トップからメニュー・料金へ行ける')
    check('access.html#reserve' in pages['menu.html'], f'{name}:メニューのページのご予約はアクセスのページへ')

# 梅の区画は、竹・松のどこかのページに全部ある
src = sections(one['index.html'])
for name, pages in (('竹', take), ('松', matsu)):
    got = {}
    for s in pages.values(): got.update(sections(s))
    check(set(src) <= set(got), f'{name}:梅の区画は全部どこかのページにある:' + ','.join(sorted(set(src) - set(got))))
check('kodawari' not in one['index.html'] and 'mspec' not in one['index.html'] and 'tz-' not in one['index.html'], '梅には竹・松の中身(こだわり・料金の表・案内)が出ない')

# 竹・松の中身(2026/12/4)
ti = sections(take['index.html'])
check(all(k in ti for k in ('greeting', 'kodawari', 'strengths', 'tz-menu', 'faq')), '竹のトップ:お店の紹介・こだわり・選ばれる理由・メニューの一部・よくある質問:' + ','.join(ti))
tm = take['menu.html'].replace('<wbr>', '')
check('<dt>所要時間</dt><dd>約60分</dd>' in tm and 'テストの詳しい文。' not in tm and 'テストの詳しい文。' in matsu['menu.html'].replace('<wbr>', ''), '竹のメニュー:料金と所要時間の表(詳しい文は松だけ)')
check('id="cform"' in take['access.html'] and 'id="rform"' not in take['access.html'], '竹のご予約はフォーム')
check('id="rform"' in matsu['access.html'] and 'id="cform"' not in matsu['access.html'] and '準備中' in matsu['access.html'], '松のご予約はカレンダー(送ると準備中)')
mi = sections(matsu['index.html'])
check(all(k in mi for k in ('tz-about', 'tz-menu', 'tz-faq', 'tz-access')) and 'faq' not in mi and 'greeting' not in mi, '松のトップ:各ページの案内(本体はそれぞれのページ):' + ','.join(mi))
check(all(k in sections(matsu['about.html']) for k in ('greeting', 'kodawari', 'strengths')), '松のお店の紹介:ごあいさつ・こだわり・選ばれる理由')
check('href="about.html"' in matsu['index.html'] and 'href="faq.html"' in matsu['index.html'], '松のトップの「読む・すべて見る」はそのページへ')
check('<span class="nw">電話する</span>' in take['index.html'], '竹・松:電話するのボタンの字は切れない(幅320)')
# 竹と松の差(2026/12/4 お客さん役「竹と松の中身が同じ」):竹＝こだわりは写真なしの短い形・質問は 6 問まで／松＝経歴の表・質問は種類ごとに全部・ご来店の流れはお店の紹介に
many = [{'q': f'テストの質問{i}？', 'a': 'テストの答え。', 'cat': 'はじめて' if i < 4 else '料金'} for i in range(9)]
gp = dict(BASE['greeting'], profile=[['経歴', 'テストの経歴']])
t2, _ = build({'page_plan': 'take', 'faq': many, 'greeting': gp})
m2_, _ = build({'page_plan': 'matsu', 'faq': many, 'greeting': gp})
check('kd-short' in t2['index.html'] and t2['index.html'].count('<summary>') == 6 and 'class="g-profile"' not in t2['index.html'], '竹:こだわりは短い形・質問は6問・経歴の表なし')
fq = m2_['faq.html'].replace('<wbr>', '')
check(fq.count('<summary>') == 9 and 'class="faq-cat"' in fq and '>はじめて</a>' in fq and 'class="g-profile"' in m2_['about.html'] and 'id="flow"' in m2_['about.html'], '松:質問は種類ごとに全部・経歴の表・流れはお店の紹介に')
check('.tz-cta .btn-ghost' in t2['menu.html'], '下の帯のボタンの字は地の色で読める(白い字にしない)')
# 本人 19:20・19:21：カードと すぐ行くボタンに絵文字を使わない・説明は短い 1 行・店舗情報は 1 か所(下の帯は店名と電話だけ。梅にも)
import check_site as _cs
for name, pages in (('梅', one), ('竹', take), ('松', matsu)):
    em = [fn for fn, h in pages.items() if _cs.EMOJI_RE.search(re.sub(r'<(style|script)\b.*?</\1>', '', h, flags=re.S))]
    check(not em, f'{name}:絵文字が0(本文):' + ','.join(em))
    ft = [fn for fn, h in pages.items() if re.search(r'<div class="foot-info">.*?(住所|営業時間|定休日).*?</div>', h, re.S)]
    check(not ft, f'{name}:下の帯は店名と電話だけ(店舗情報は1か所):' + ','.join(ft))
check(all(len(x) <= 10 for x in re.findall(r'<span class="ps">([^<]*)</span>', matsu['index.html'])), '松:カードの説明は短い(10字まで)')
kt, _ = build({'page_plan': 'take', '業種': '工務店', 'kind': '工務店｜防府市'})
nav = re.search(r'<nav class="nav" id="gnav"[^>]*>(.*?)</nav>', kt['index.html'], re.S).group(1)
jump = re.search(r'<ul class="pg-jump">(.*?)</ul>', kt['access.html'], re.S)
check('アクセス・ご相談' in nav and 'サービス・料金' in nav and 'ご予約' not in nav and jump and 'ご相談' in jump.group(1) and 'ご予約' not in jump.group(1),
      '工務店:ページ名とボタンは「ご相談」「サービス・料金」(ご予約と出ない。整備の箱88)')

# 松の予約カレンダーを前に(2026/12/4 23:05 本人「カレンダー入れたいお店はカレンダーで予約して欲しい」)
import pages_naka
ce, _ = build({'page_plan': 'matsu', 'entry_order': ['tel', 'form']})
te, _ = build({'page_plan': 'take', 'entry_order': ['tel', 'form']})
hb = lambda h: re.search(r'<div class="hero-btns">\s*<a [^>]*href="([^"]*)"', h).group(1)
sb = lambda h: re.search(r'<nav class="spbar[^"]*"[^>]*>\s*<a [^>]*href="([^"]*)"', h).group(1)
check(hb(ce['index.html']) == 'access.html#form' and sb(ce['index.html']) == 'access.html#form' and 'カレンダーで予約' in ce['index.html'].replace('<wbr>', ''), '松:最初の画面・下の帯の 1 つめはカレンダー(entry_order が電話でも)')
check(hb(te['index.html']).startswith('tel:') and 'class="mcal"' not in te['index.html'] and 'mcal-d' not in te['index.html'], '竹:入口の順は今までどおり・小さなカレンダーなし')
check('class="mcal"' in ce['index.html'] and 'id="tz-cal"' in ce['index.html'] and ce['index.html'].index('id="tz-cal"') < ce['index.html'].index('id="tz-about"'), '松:トップに小さなカレンダー(お店の紹介より先)')
acc = ce['access.html']
check(acc.index('id="reserve"') < acc.index('id="access"') and 'ご予約・アクセス' in acc and 'カレンダーと地図' in ce['index.html'], '松:ご予約・アクセスのページはカレンダーが先・案内のカードに「カレンダーと地図」')
cl, nth, dates, _sl = pages_naka.closed_rules({'holiday': '月・第3火曜（祝日の場合は営業）・祝日'}, {'hours': {'holidays': ['2026-12-29']}})
check(cl == [1] and nth == [[3, 2]] and '2026-12-29' in dates and '2027-01-11' in dates, 'お休み:定休日の欄の曜日・第N曜日・祝日・臨時休みの日付(整備の箱92)')
cl2, *_ = pages_naka.closed_rules({'holiday': '水'}, {})
check(cl2 == [3], 'お休み:営業時間の表が無い飲食でも、定休日の欄の曜日は選べない(うみかぜ)')
kc, _ = build({'page_plan': 'matsu', '業種': '工務店', 'kind': '工務店｜防府市'})
check('<legend>ご相談の内容' in kc['access.html'] and '<legend>メニュー' not in kc['access.html'] and 'ほかに伝えたいこと' in kc['access.html'], '工務店のカレンダー:「ご相談の内容」・ほかに伝えたいこと(整備の箱92③)')
fd, _ = build({'page_plan': 'matsu', '業種': '食堂', 'kind': '食堂｜防府市', 'theme_base': 'wa', 'parts': {'form': {'endpoint': '', 'topics': ['ご予約', 'お持ち帰り']}}})
ft_, _ = build({'page_plan': 'take', '業種': '食堂', 'kind': '食堂｜防府市', 'theme_base': 'wa', 'parts': {'form': {'endpoint': '', 'topics': ['ご予約', 'お持ち帰り']}}})
fi = fd['index.html']
check(hb(fi).startswith('tel:') and sb(fi).startswith('tel:') and re.search(r'<nav class="spbar[^"]*"[^>]*>.*?access\.html#form', fi, re.S) and 'class="mcal"' in fi, '飲食の松:電話が先・カレンダーは下の帯の 2 番目・小さなカレンダーはある(本人 12/4「飲食は電話を先に」)')
check('.calbox .cal-wait{color:inherit' in fd['access.html'], '松:送ったあとの「準備中」の字は地の字の色(暗い地で見えなかった。12/5)')
check('<legend>ご用件' in fd['access.html'] and 'お持ち帰り' in fd['access.html'] and '<legend>人数' in fd['access.html'], '飲食のカレンダー:ご用件と人数')
check('メニューと料金' in fd['index.html'] and 'メニューと料金' in ft_['index.html'] and '料金と所要時間' not in ft_['index.html'] and 'value="お持ち帰り"' in ft_['access.html'] and 'value="貸し切り"' not in ft_['access.html'], '飲食:案内のカードは「メニューと料金」・電話があってもフォームの設定のまま(整備の箱93)')
r, _ = build({'page_plan': 'ume'}, expect_fail=True)
check(r.returncode != 0 and 'page_plan' in (r.stdout + r.stderr), '使えない値(ume)は止まる')
r, d = build({'page_plan': 'take', 'style': 'classic'}, expect_fail=True)
check(r.returncode != 0 and 'v2' in (r.stdout + r.stderr) and not os.path.exists(os.path.join(d, 'index.html')), 'classic のお店に page_plan は止まる(何も書かない)')
print('合格' if ok else '不合格あり')
sys.exit(0 if ok else 1)
