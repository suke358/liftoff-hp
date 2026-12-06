#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""お店の型(style v2)を複数ページに分ける(2026/12/3 システム開発・j20261203-omise-fukusu-page。ココナラHP 松竹梅)。

make_site.py が作った1ページ(index.html の中身)を、区画(section の id)ごとにページへ分けるだけ。区画の中身・色・文は1字も変えない。
  site.json に "page_plan": "take" … 竹＝3ページ(トップ／メニュー・料金／アクセス・ご予約)
                         "matsu" … 松＝5ページ(竹＋お店の紹介＋よくある質問)
  書かなければ(梅)今までどおり1ページ。"style": "v2" のお店だけ(classic のお店は分けない)
全ページ共通:同じメニュー(今のページに印)・トップに各ページへの入口・スマホ下の予約・相談ボタン・道順は店舗情報(アクセス・ご予約のページ)の1か所だけ
法人の型(make_houjin・"pages")とは別。会社向けの文言・料金の作りは持ちこまない
2026/12/4(j20261204-kata-takematsu・本人 15:01「ページが増えた分、中身を薄くしない」):区画の中身は pages_naka.py が竹・松のときだけ厚くする(お店のこだわり・メニューの詳しい形・
  トップの案内 tz-…・ご予約の帯・松の予約カレンダー)。ここはその区画をページに振り分ける。ページ名とボタンは業種の言葉(ご予約／ご相談。整備の箱88)。
  竹＝トップ(短い紹介・お店の紹介・よくある質問)／メニュー・料金／アクセス・ご予約(フォーム)。松＝トップ(各ページの案内)／メニュー・料金／お店の紹介／よくある質問／アクセス・ご予約(カレンダー)
"""
import re, html

# ページの並び(メニューの順)。区画の id → どのページに置くか。ここに無い区画はトップに残す
# ページ名の「メニュー・料金」「ご予約」は、make_site が業種で書きかえる(_names。工務店なら「サービス・料金」「アクセス・ご相談」。整備の箱88)
PLANS = {
    'take': [
        ('index.html', 'トップ', []),
        ('menu.html', 'メニュー・料金', ['menu', 'calc', 'shop', 'tz-cta-menu']),
        ('access.html', 'アクセス・ご予約', ['flow', 'reserve', 'hours', 'areas', 'access', 'contact']),
    ],
    'matsu': [
        ('index.html', 'トップ', []),
        ('menu.html', 'メニュー・料金', ['menu', 'calc', 'shop', 'tz-cta-menu']),
        ('about.html', 'お店の紹介', ['greeting', 'kodawari', 'strengths', 'gallery', 'voices', 'cases', 'compare', 'video', 'flow', 'tz-cta-about']),  # 松はご来店の流れもお店の紹介に（2026/12/4 お客さん役「流れの説明がほしい」）
        ('faq.html', 'よくある質問', ['faq', 'tz-cta-faq']),
        ('access.html', 'アクセス・ご予約', ['reserve', 'hours', 'areas', 'access', 'contact']),  # 松の流れはお店の紹介へ
    ],
}
# ページの中の並び(ここに書いた区画を先に。書いていない区画はもとの順で後ろに)。アクセスのページは地図・道順を先に(お客さん役 12/3:地図が画面4枚分下で遠い)
# トップは最初の画面(hero)のあと。竹＝お店の紹介→メニューの一部→よくある質問、松＝各ページの案内(2026/12/4)
ORDER = {'access.html': ['access', 'hours', 'areas', 'flow', 'reserve', 'contact']}
TOP_ORDER = {'take': ['greeting', 'kodawari', 'strengths', 'worries', 'gallery', 'tz-menu', 'voices', 'cases', 'compare', 'video', 'faq'],
             'matsu': ['tz-cal', 'worries', 'tz-about', 'tz-menu', 'tz-faq', 'tz-access']}  # 松は小さな予約カレンダーを先に（2026/12/4 23:05 本人）
# 松で予約カレンダーのあるお店：アクセスのページは「ご予約・アクセス」にして、カレンダーを先に（2026/12/4 23:05 本人「カレンダーで予約して欲しい」）。竹は今までどおり
CAL_ORDER = ['reserve', 'access', 'hours', 'areas', 'flow', 'contact']
# 中身でないページ(下の帯だけ)は作らない
THIN = ('tz-cta-menu', 'tz-cta-about', 'tz-cta-faq')
# ページの見出しの下の「すぐ行く」ボタン(区画の id → 文字。ご予約は業種の言葉)。絵文字は使わない(2026/12/4 本人 19:20「安っぽい」)
JUMP = {'access': '地図・道順', 'hours': '営業時間', 'reserve': '{rsv}'}
# ページの案内のカードの説明(ページの名前 → 何があるか)。絵文字も英語の小見出しも使わず、日本語の題が主役(本人 19:20・19:21)。
# 説明は全部 1 行に収まる短さ(8 字前後)にそろえる(「よくある質問」だけ 2 行に折れて、カードの高さがそろわなかった)
GUIDE = {
    'index.html': ('', 'はじめのページへ'),
    'menu.html': ('', '料金と所要時間'),
    'about.html': ('', 'ごあいさつ・こだわり'),
    'faq.html': ('', 'はじめての方へ'),
    'access.html': ('', '地図と{rsv1}'),
}


def _names(c):
    """業種の言葉(make_site.build が c に入れる。無ければ今までの言葉)"""
    rsv = c.get('_page_rsv') or 'ご予約'
    menu = c.get('menu_title') or 'メニュー・料金'
    return rsv, menu
CSS = '''
/* 複数ページ(pages_shop.py 2026/12/3):今のページの印・トップのご案内・ページの見出し */
.nav a[aria-current="page"]{opacity:1;box-shadow:inset 0 -2px 0 currentColor}
.nav a[aria-current="page"]::before{content:"● ";font-size:.7em;vertical-align:.15em}
@media (max-width:860px){.head.open .nav a[aria-current="page"]{box-shadow:none;background:rgba(255,255,255,.26);font-weight:700}}
.pg-jump{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0;padding:0;list-style:none}
.pg-jump a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid rgba(255,255,255,.6);color:#fff;text-decoration:none;font-weight:700}
.pg-next{padding:28px 0 36px}
.pg-next h2{font-size:1.15rem;margin:0 0 12px}
.foot nav a[aria-current="page"]{font-weight:700;text-decoration:underline}
.pg-head{background:var(--dark);color:#fff;padding:112px 0 30px}
@media (max-width:860px){.pg-head{padding:96px 0 24px}}
.pg-head .pg-crumb{font-size:.88rem;margin:0 0 8px;color:#fff;opacity:.9}
.pg-head .pg-crumb a{color:#fff}
.pg-head h1{font-size:1.7rem;margin:0;line-height:1.4;color:#fff}
.pg-guide{padding:28px 0}
.pg-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:0 28px;margin:0;padding:0;list-style:none}
/* カード:絵文字・英語の小見出しは使わず、日本語の題が主役。上の細い線と余白で見せる(2026/12/4 本人 19:20・19:21)。説明は 1 行(折れない)＝高さがそろう */
.pg-links li{display:flex}
.pg-links a{position:relative;display:block;width:100%;min-height:96px;padding:20px 40px 20px 0;border-top:1px solid var(--ink);color:var(--ink);text-decoration:none;box-sizing:border-box}
.pg-links a .pt{display:block;font-family:var(--head);font-size:1.12rem;font-weight:500;letter-spacing:.14em;line-height:1.6}
.pg-links a .ps{display:block;margin-top:6px;font-size:.82rem;letter-spacing:.08em;color:var(--muted);line-height:1.6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pg-links a .pa{position:absolute;right:4px;top:50%;margin-top:-.7em;font-size:1rem;line-height:1.4;color:var(--muted);-webkit-transition:-webkit-transform .2s;transition:transform .2s}
.pg-links a:hover .pa{-webkit-transform:translateX(4px);transform:translateX(4px)}
@media (max-width:860px){.pg-links a{min-height:84px;padding:16px 36px 16px 0}.pg-links li + li a{border-top-color:var(--line)}.pg-links{border-bottom:1px solid var(--line)}}
'''


def _esc(t):
    return html.escape(str(t or ''), quote=True)


def _card(f2, t2, guide):
    """ページの案内のカード 1 枚:日本語の題(主役)と 1 行の説明と細い矢印。上に細い線(CSS)"""
    return (f'<li><a href="{f2}"><span class="pt">{_esc(t2)}</span><span class="ps">{_esc(guide.get(f2, ("", ""))[1])}</span>'
            f'<span class="pa" aria-hidden="true">→</span></a></li>')


def _chunks(main_inner):
    """main の中を、上の段の <section>…</section> ごとに分ける。section の外の文字(写真の帯など)は前の区画につける"""
    out, i, n = [], 0, len(main_inner)
    pre = ''
    while i < n:
        m = re.compile(r'<section\b').search(main_inner, i)
        if not m:
            tail = main_inner[i:]
            if out: out[-1][1] += tail
            else: pre += tail
            break
        gap = main_inner[i:m.start()]
        if out: out[-1][1] += gap
        else: pre += gap
        depth, j = 0, m.start()
        for t in re.finditer(r'<section\b|</section>', main_inner[m.start():]):
            depth += 1 if t.group(0) != '</section>' else -1
            if depth == 0:
                j = m.start() + t.end()
                break
        else:
            j = n
        body = main_inner[m.start():j]
        idm = re.match(r'<section\b[^>]*\bid="([^"]+)"', body)
        out.append([idm.group(1) if idm else '', body])
        i = j
    return pre, out


def split(s, c):
    """1ページの html から {ファイル名: html} を作る。分けないときは None"""
    pkey = c.get('page_plan') or ''
    plan = PLANS.get(pkey)
    if not plan: return None
    rsv, menu = _names(c)
    cal = pkey == 'matsu' and bool(c.get('_cal'))
    plan = [(fn, {'menu.html': menu, 'access.html': (rsv + '・アクセス') if cal else ('アクセス・' + rsv)}.get(fn, t), ids) for fn, t, ids in plan]
    rsv1 = {'ご見学・ご相談': 'ご見学'}.get(rsv, rsv)  # カードの説明を 1 行に収めるための短い言葉
    guide = {k: (v[0], v[1].format(rsv=rsv, rsv1=rsv1, menu=menu.replace('・', 'と'))) for k, v in GUIDE.items()}
    if menu != 'メニュー・料金' and not ('メニュー' in menu): guide['menu.html'] = ('', '内容と料金')  # 工務店など(サービス・料金)
    elif c.get('_food'): guide['menu.html'] = ('', 'メニューと料金')  # 飲食は所要時間でなく(整備の箱93・指示書 12/4 23:05)
    # 松でしか無いものを、カードの説明で見せる(2026/12/4 23:05「松と竹の差が値段ほど見えない」)：予約カレンダー・経歴・種類ごとの質問
    if cal: guide['access.html'] = ('', 'カレンダーと地図')
    if pkey == 'matsu' and (c.get('greeting') or {}).get('profile'): guide['about.html'] = ('', 'ごあいさつ・経歴')
    fq = c.get('faq') or []
    if pkey == 'matsu' and any(f.get('cat') for f in fq): guide['faq.html'] = ('', f'種類別に{len(fq)}問')
    jumpw = {k: v.format(rsv=rsv) for k, v in JUMP.items()}
    mm = re.search(r'(<main id="top">)(.*?)(</main>)', s, re.S)
    if not mm: raise SystemExit('⚠️ 止めました(何も書きかえていません):ページの本文(<main id="top">)が見つかりません。make_site.py の出力の形が変わったかもしれません(pages_shop.py)')
    pre, chunks = _chunks(mm.group(2))
    where = {}
    for fn, _t, ids in plan:
        for x in ids: where[x] = fn
    pages = {fn: [] for fn, _t, _i in plan}
    for cid, body in chunks: pages[where.get(cid, 'index.html')].append((cid, body))
    for fn, order in (dict(ORDER, **{'access.html': CAL_ORDER}) if cal else ORDER).items():
        if fn in pages: pages[fn].sort(key=lambda x: order.index(x[0]) if x[0] in order else len(order))
    to = TOP_ORDER.get(pkey) or []
    if pages['index.html']:  # トップは最初の画面を先頭のまま、そのあとを並べる
        hd, rest = pages['index.html'][0], pages['index.html'][1:]
        pages['index.html'] = [hd] + sorted(rest, key=lambda x: to.index(x[0]) if x[0] in to else len(to))
    # 区画が1つも無いページは作らない(例:よくある質問を書いていないお店)。下の帯(tz-cta-…)だけのページも作らない
    plan = [p for p in plan if p[0] == 'index.html' or any(cid not in THIN for cid, _b in pages[p[0]])]
    names = {fn: t for fn, t, _i in plan}
    # どの id がどのページにあるか(区画の中の id も。#form など)
    idpage = {}
    for fn in names:
        for cid, body in pages[fn]:
            for x in re.findall(r'\bid="([^"]+)"', body): idpage.setdefault(x, fn)
    rsv_page = idpage.get('reserve', 'index.html')
    head_s, tail_s = s[:mm.start()], s[mm.end():]
    out = {}
    for fn, title, _ids in plan:
        def navlinks(with_rsv, cur=fn):
            a = []
            for f2, t2, _x in plan:
                cur_attr = ' aria-current="page"' if f2 == cur else ''
                a.append(f'<a href="{f2}"{cur_attr}>{_esc(t2)}</a>')
            return ''.join(a)
        body = ''.join(b for _cid, b in pages[fn])
        if fn == 'index.html':
            # トップ:最初の画面のすぐ下に、ほかのページへの入口
            cards = ''.join(_card(f2, t2, guide) for f2, t2, _x in plan if f2 != 'index.html')
            guide_html = f'\n  <section class="pg-guide" aria-label="ご案内"><div class="wrap"><ul class="pg-links">{cards}</ul></div></section>'
            first = pages[fn][0][1] if pages[fn] else ''
            body = pre + first + guide_html + ''.join(b for _cid, b in pages[fn][1:])
        else:
            # メニュー・よくある質問のページは、ページの見出し(h1)と区画の見出し(h2)が同じ言葉で2回続くので、区画の見出しを外す(2026/12/4)
            if fn in ('menu.html', 'faq.html') and pages[fn]:
                cid0, b0 = pages[fn][0]
                if cid0 in ('menu', 'faq'):
                    b0 = re.sub(r'<div class="sec-head center"><i>.*?</i><h2>.*?</h2></div>', '', b0, count=1, flags=re.S)
                    body = b0 + ''.join(b for _cid, b in pages[fn][1:])
            here_ids = [cid for cid, _b in pages[fn]]
            jumps = [f'<li><a href="#{x}">{jumpw[x]}</a></li>' for x in here_ids if x in jumpw]
            jump = f'<ul class="pg-jump">{"".join(jumps)}</ul>' if len(jumps) >= 2 else ''
            cards = ''.join(_card(f2, t2, guide) for f2, t2, _x in plan if f2 != fn)
            nxt = f'\n  <section class="pg-next" aria-label="ほかのページ"><div class="wrap"><h2>ほかのページ</h2><ul class="pg-links">{cards}</ul></div></section>'
            body = f'\n  <section class="pg-head"><div class="wrap"><p class="pg-crumb"><a href="index.html">トップ</a> › {_esc(title)}</p><h1>{_esc(title)}</h1>{jump}</div></section>' + body + nxt
        page = head_s + mm.group(1) + body + mm.group(3) + tail_s
        # メニュー(上と下)を、ページの一覧に入れかえる(今のページに印)
        page = re.sub(r'(<nav class="nav" id="gnav" aria-label=")ページ内(">).*?(<a href="#reserve" class="rsv">)', lambda m: m.group(1) + 'ページ' + m.group(2) + navlinks(True) + m.group(3), page, count=1, flags=re.S)
        page = re.sub(r'(<nav aria-label="フッター">).*?(</nav>)', lambda m: m.group(1) + navlinks(False) + m.group(2), page, count=1, flags=re.S)
        # ページ内の飛び先(#menu など)が別のページにあれば、そのページへ(#top・図の #mk はそのまま)
        def fix(m):
            x = m.group(2)
            if x == 'top': return m.group(0)
            if x.startswith('pg-'):  # 「#pg-menu」＝そのページの頭へ(pages_naka.py のトップの案内。2026/12/4)
                f3 = x[3:] + '.html'
                return m.group(1) + (f3 if f3 in names else 'index.html') + '"'   # 上へ戻る(そのページの上)。店名の入口はあとでトップへ
            p = idpage.get(x)
            if not p or p == fn: return m.group(0)
            return m.group(1) + p + '#' + x + '"'
        page = re.sub(r'(<a\b[^>]*?\bhref=")#([A-Za-z][\w-]*)"', fix, page)
        if fn != 'index.html':
            page = page.replace('<a href="#top" class="brand"', '<a href="index.html" class="brand"', 1)
            page = re.sub(r'<title>(.*?)</title>', lambda m: f'<title>{_esc(title)}｜{m.group(1)}</title>', page, count=1)
            # LINE のカードの番号の JS(アドレスバーをトップの住所にする)はトップだけ。canonical・og:url はそのページの住所に
            page = re.sub(r'\n<!-- LINE のカードの番号 \?v=.*?</script>', '', page, count=1, flags=re.S)
            stem = fn[:-5]
            page = re.sub(r'(<link rel="canonical" href="[^"?]*?)\?v=\d+"', lambda m: m.group(1) + stem + '"', page, count=1)
            page = re.sub(r'(<meta property="og:url" content="[^"?]*?)\?v=\d+"', lambda m: m.group(1) + stem + '"', page, count=1)
        page = page.replace('</style>', CSS + '</style>', 1)
        out[fn] = page
    return out


def page_list(c):
    plan = PLANS.get(c.get('page_plan') or '')
    return [fn for fn, _t, _i in plan] if plan else ['index.html']
