#!/usr/bin/env python3
"""写真が主役の3ページ（トップ・メニュー・アクセス）の型（"layout": "a1trace3"）  2026/12/28 SD-1226-60

ココナラの見本（成果物/2026-12-26/ココナラ/CN-1226-01_エステサロンHP_v2）を道具にした物。お店の情報と写真を site.json に入れるだけで
index.html・menu.html・access.html・style.css・images/s3/ ができる。make_site.py が "layout": "a1trace3" のときに呼ぶ（単独では動かさない）。
今あるお店（"layout" を書かない・ほかの型）は通らないので、1 字も変わらない。

配置（配置の型 A1 の3ページ版）：すき間をはさんだ2枚・その間をまたぐ縦書き・全幅の写真・ずらして重ねた2枚・角は丸めない・細い明朝

site.json で読む物（無い物は出さない）：
  name・short_name・kind（最初の画面の小さな一言）・catch（仕掛けを外したときの見出し）・lead・sample_note（見本のとき。noindex になる）
  address・hours・last_order（最後の受付）・holiday・parking・payment・tel・line_url・reserve_url・dm_url・map_query（地図と道順のボタン）
  station（例「こもれび駅から歩いて4分」）・access_lead・walk:[{title,text,min}]・flow_title・flow:[{title,text}]（3つまで）
  menu_title（既定「メニュー」）・courses_label（トップのメニューの欄の小さな見出し。既定「<menu_title>と時間」）・courses_title・menu_lead・menus:[{id,name,price,minutes,text,detail,for,image,alt,sub_image,sub_alt}]
  about:{tag,title_html,text}・goods:{tag,title_html,items:[{name,price}]}・faq:[{q,a}]（4つまで）・reserve_lead・menu_end:{title,text}
  a1_words:{hero,w1,w2,stag,menu,access} … 縦書きの大きな言葉（1列12字まで）。hero・menu・access は書かなければ 店名の短い形・menu_title・「アクセス」。
           w1・w2・stag は書かなければ出さない（同じ縦書きの言葉を2つのお店に使わない・SD-1226-60）
  jikan … 「今日、何分ありますか。」の仕掛け。{"plus": 20（施術に足すお話・お茶の分）, "open": "10:00", "catch": "…", "hint": "…"}。
          false と書くと外す（外したときは catch の見出しとメニューへのボタン）。minutes のあるメニューが2つ未満でも外す（⚠️）
  photos:[写真の場所,…]（site.json の置き場所か作るフォルダから見た場所。「素材:美容室/hair_cut.jpg」で ~/src/_素材写真/ の写真）… 上から順に、トップ→メニュー→アクセスの写真の役に当てる。
          足りなければ "業種" の素材写真（make_site の stock_photos。素材一覧で「使わない」の写真は入らない）で埋める（⚠️ を出す）
  crops:{役: [横の中心0〜1, 縦の中心0〜1, 寄り(1=そのまま), 左右反転true/false]} … 役ごとの切り方（役の名前は ROLES）
  iro … 写真の色をそろえる。"cha"（既定。少し色を抜いて茶へ寄せ、明るさをそろえる）・"none"（そのまま）・{"sat":0.82,"gain":[1.02,0.995,0.95],"akarusa":true}
  theme:{milk,almond,mocha,sun,cocoa,ink,soft,line} … 色（書かなければ茶系）
  url_base・card_v・og_image・analytics_token … make_site と同じ
子どもが写った写真は使わない（本人 12/6）。photos に入れない（素材写真は素材一覧で「使わない」にしてある物は入らない）
"""
import html, json, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))

def e(t): return html.escape(str(t or ''), quote=True)

# 写真の役：(幅, 高さ, 既定の切り方[横, 縦, 寄り, 反転])
ROLES = {
    'h1': (1100, 1500, [.5, .6, 1, False]), 'h2': (1700, 1500, [.5, .55, 1, False]), 'wide1': (1800, 900, [.5, .6, 1, False]),
    'sq1': (900, 900, [.5, .5, 1.1, False]), 'sq2': (900, 900, [.5, .5, 1.15, False]), 'wide2': (1200, 640, [.5, .6, 1, False]),
    'tall1': (800, 1000, [.5, .5, 1, False]), 'tall2': (1000, 1200, [.5, .4, 1, False]), 'foot': (1800, 900, [.5, .6, 1, False]),
    'm1': (1000, 1300, [.5, .3, 1, True]), 'm2': (1100, 1073, [.5, .5, 1, True]), 'g1': (900, 900, [.4, .5, 1.1, False]), 'g2': (900, 900, [.6, .6, 1.2, False]),
    'a1': (1000, 1200, [.6, .5, 1, False]), 'a2': (1800, 900, [.5, .5, 1, False]), 'room': (1700, 1300, [.55, .5, 1, False]),
}
TOP_ROLES = ['h1', 'h2', 'wide1', 'sq1', 'sq2', 'wide2', 'tall1', 'tall2', 'foot']
SUB_ROLES = ['m1', 'm2', 'a1', 'a2', 'room']
GOODS_ROLES = ['g1', 'g2']
IRO = {'cha': {'sat': .82, 'gain': [1.02, .995, .95], 'akarusa': True}, 'none': None}
THEME = {'milk': '#f7f1e8', 'almond': '#ece0d0', 'mocha': '#7d6250', 'sun': '#bf8350', 'cocoa': '#46332a', 'ink': '#46352b', 'soft': '#75604f', 'line': '#d9c8b4'}
LINE_SVG = '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 3C6.5 3 2 6.6 2 11c0 3.9 3.5 7.2 8.3 7.9.3.1.8.2.9.5.1.3.1.7 0 1l-.1.9c0 .3-.2 1 .9.5s5.9-3.5 8-6C21.4 14.3 22 12.7 22 11c0-4.4-4.5-8-10-8z"/></svg>'

# ---------- 写真
def tone(img, iro):
    """写真の色をそろえる（見本の setup2.py と同じ考え：色を少し抜く→赤を少し足し青を少し引く。akarusa のときは明るさの平均を 0.6 くらいへ寄せる）"""
    if not iro: return img
    from PIL import ImageEnhance, ImageStat
    if iro.get('akarusa'):
        m = sum(ImageStat.Stat(img.convert('L')).mean) / 255.0
        k = max(.88, min(1.15, .6 / m if m else 1))
        img = ImageEnhance.Brightness(img).enhance(k)
    img = ImageEnhance.Color(img).enhance(float(iro.get('sat', 1)))
    g = iro.get('gain') or [1, 1, 1]
    chans = [ch.point(lambda v, k=float(k): max(0, min(255, int(v * k)))) for ch, k in zip(img.split(), g)]
    from PIL import Image
    return Image.merge('RGB', chans)

def cut(src, dst, w, h, cr, iro):
    from PIL import Image, ImageOps
    a = ImageOps.exif_transpose(Image.open(src)).convert('RGB'); W, H = a.size
    cx, cy, z, flip = (list(cr) + [.5, .5, 1, False][len(cr):])[:4]
    r = min(W / w, H / h) / max(float(z), 1.0); cw, ch = w * r, h * r
    x = (W - cw) * float(cx); y = (H - ch) * float(cy)
    a = a.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, h), Image.LANCZOS)
    if flip: a = ImageOps.mirror(a)
    tone(a, iro).save(dst, quality=84, optimize=True)

STOCK = ['']
def resolve(p, conf_dir, outdir):
    if not p: return None
    p = str(p)
    if p.startswith('素材:'): p = os.path.join(STOCK[0], p[3:])  # 「素材:美容室/hair_cut.jpg」＝ ~/src/_素材写真/ の写真（どのパソコンでも同じ書き方）
    p = os.path.expanduser(p)
    for base in ('', conf_dir, outdir):
        q = os.path.join(base, p) if base else p
        if os.path.isabs(q) and os.path.exists(q): return q
        if base and os.path.exists(q): return q
    return None

def place_photos(c, conf_dir, outdir, ms):
    """写真を役に当てて images/s3/ に切り出す。返り：{役: 'images/s3/役.jpg'}・警告の並び"""
    warn = []
    STOCK[0] = ms.STOCK_ROOT
    pool = [q for q in (resolve(p, conf_dir, outdir) for p in (c.get('photos') or [])) if q]
    miss = [p for p in (c.get('photos') or []) if not resolve(p, conf_dir, outdir)]
    if miss: sys.exit('⚠️ 止めました（何も書きかえていません）：photos の写真が見つかりません → ' + '／'.join(map(str, miss)))
    ban = ms.stock_banned_names()
    bad = [p for p in pool if p.startswith(ms.STOCK_ROOT) and os.path.basename(p) in ban]
    if bad: sys.exit('⚠️ 止めました（何も書きかえていません）：素材一覧で「使わない」にした写真が photos にあります → ' + '／'.join(os.path.basename(p) for p in bad))
    menus = c.get('menus') or []
    need = len(TOP_ROLES) if c.get('photos') else max(len(TOP_ROLES), 2 + 2 * len(menus) + (len(GOODS_ROLES) if c.get('goods') else 0))  # 写真を書いたお店は、トップの分（9枚）あれば素材で埋めない（足りないページは切り方を変えて使う）
    stock = []
    if len(pool) < need:
        for g in ms.gyoushu_list(c):
            av = getattr(ms, 'SUB_AVOID', {}).get(g, ())  # 業種に合わない素材（美容室のスパ など。make_site の SUB_AVOID）は入れない
            stock += [p for n, p in ms.stock_photos(g) if p not in pool and p not in stock and not any(w in n for w in av)]
        if stock: warn.append(f'⚠️ 写真が {len(pool)} 枚なので、"業種" の素材写真 {min(len(stock), need - len(pool))} 枚で埋めました（見本向け。本番はお店の写真に。同じ素材を2つのお店に使わない）')
        pool += stock[:need - len(pool)]
    if not pool: sys.exit('⚠️ 止めました（何も書きかえていません）：写真が 1 枚もありません（"photos" に写真を書くか、"業種" を書いて素材を入れる）')
    if len(pool) < len(TOP_ROLES): warn.append(f'⚠️ 写真が {len(pool)} 枚しかないので、同じ写真を切り方を変えて2回以上使っています（トップは {len(TOP_ROLES)} 枚あると重なりません）')
    iro = c.get('iro', 'cha'); iro = IRO.get(iro, IRO['cha']) if isinstance(iro, str) else iro
    d = os.path.join(outdir, 'images', 's3'); os.makedirs(d, exist_ok=True)
    out, crops = {}, c.get('crops') or {}
    N = len(pool)
    # ページごとに、同じページの中では同じ写真を2回使わない（足りないときだけ、寄って・反転して使う）。ページの頭はずらして、前のページと同じ並びにしない
    m_roles = ['m1', 'm2'] + [r for n in range(1, len(menus) + 1) for r in ('c%d' % n, 'c%db' % n)] + (GOODS_ROLES if c.get('goods') else [])
    plan, off = [], 0
    for roles in (TOP_ROLES, m_roles, ['a1', 'a2', 'room']):
        for k, role in enumerate(roles): plan.append((role, pool[(off + k) % N], k >= N))
        off += len(roles)
    for role, src, again in plan:
        m = re.match(r'c(\d+)(b?)$', role)
        if m:
            mi = menus[int(m.group(1)) - 1]; key = 'sub_image' if m.group(2) else 'image'
            if mi.get(key):
                src = resolve(mi[key], conf_dir, outdir)
                if not src: sys.exit(f'⚠️ 止めました（何も書きかえていません）：メニュー「{mi.get("name")}」の写真が見つかりません → {mi.get(key)}')
            sz = 900 if m.group(2) else 1300
            w, h, cr = sz, sz, [.5, .5, 1.25 if m.group(2) else 1.1, False]
        else:
            w, h, cr = ROLES[role]
        if again and role not in crops: cr = [1 - cr[0], cr[1], max(cr[2], 1) * 1.3, not cr[3]]
        cut(src, os.path.join(d, role + '.jpg'), w, h, crops.get(role, cr), iro)
        out[role] = 'images/s3/' + role + '.jpg'
    return out, warn

# ---------- 文の部品
def yen(p):
    if isinstance(p, (int, float)): return f'{int(p):,}円'
    return str(p or '')

def contacts(c):
    """連絡の入口：(主のボタンの並び, 電話)。LINE・ネット予約・インスタのDM の順"""
    btn = []
    if c.get('line_url'): btn.append(('LINEで予約する', 'LINEで予約', c['line_url'], True))
    if c.get('reserve_url'): btn.append(('ネットで予約する', 'ネット予約', c['reserve_url'], False))
    if c.get('dm_url'): btn.append(('インスタのDMで予約', 'インスタのDM', c['dm_url'], False))
    return btn, c.get('tel', '')

def a_btn(b, short=False, cls=''):
    t, s, u, is_line = b
    return f'<a class="btn {cls}" href="{e(u)}" target="_blank" rel="noopener">{LINE_SVG if is_line else ""}<span>{e(s if short else t)}</span></a>'

def tel_btn(tel, label=None):
    d = ''.join(ch for ch in tel if ch.isdigit())
    return f'<a class="btn sub" href="tel:{d}">{e(label or tel)}</a>' if d else ''

def pic(src, alt, cls='', lazy=True, size=None):
    w, h = size
    return f'<figure class="ph {cls}"><img src="{e(src)}" alt="{e(alt)}" width="{w}" height="{h}"{" loading=lazy" if lazy else ""}></figure>'

def tate(t, cls=''):
    return f'<p class="tate {cls}" aria-hidden="true">{e(t)}</p>' if t else ''

def jikan_conf(c):
    j = c.get('jikan', {})
    if j is False: return None, []
    j = j if isinstance(j, dict) else {}
    ms_ = [m for m in (c.get('menus') or []) if isinstance(m.get('minutes'), (int, float)) and m['minutes'] > 0]
    if len(ms_) < 2: return None, ['⚠️ 「今日、何分ありますか。」の仕掛け：施術の分（minutes）のあるメニューが2つ未満なので外しました']
    return j, []

# ---------- ページ
def build_pages(c, ph, ms):
    name = c['name']; short = c.get('short_name') or name
    W = c.get('a1_words') or {}
    menu_t = c.get('menu_title') or 'メニュー'
    acc_t = '地図とアクセス' if c.get('map_query') else 'アクセス'  # 地図が無いお店は「アクセス」（言葉と中身をそろえる）
    PAGES = [('index', 'トップ'), ('menu', menu_t), ('access', acc_t)]
    btns, tel = contacts(c)
    menus = c.get('menus') or []
    for n, m in enumerate(menus, 1): m.setdefault('id', f'm{n}')
    S = lambda role: ROLES[role][:2] if role in ROLES else (1300, 1300) if re.match(r'c\d+$', role) else (900, 900)
    P = lambda role, alt, cls='', lazy=True: pic(ph[role], alt, cls, lazy, S(role))
    alt_of = c.get('photo_alts') or {}
    A = lambda role, d: alt_of.get(role) or d
    base = c.get('url_base') or ''
    warn = []
    def page(k, title, body, extra=''):
        nav = ''.join(f'<a href="{p}.html"{" aria-current=page" if p == k else ""}>{e(t)}</a>' for p, t in PAGES)
        url = (base.rstrip('/') + '/' + ('' if k == 'index' else k + '.html')) if base else ''
        cv = c.get('card_v')
        og = ''
        if base:
            u = url + (f'?v={cv}' if cv else '')
            og = (f'<link rel="canonical" href="{e(u)}">\n<meta property="og:url" content="{e(u)}">\n<meta property="og:type" content="website">\n'
                  f'<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(c.get("description", ""))}">\n')
            if c.get('og_image'): og += f'<meta property="og:image" content="{e(base.rstrip("/") + "/" + c["og_image"])}">\n'
            if cv: og += ("<script>(function(){ try { var q = location.search || ''; if (/[?&]v=/.test(q)) return;\n"
                          "  history.replaceState(history.state, '', location.pathname + (q ? q + '&' : '?') + 'v=" + str(int(cv)) + "' + (location.hash || '')); } catch (e) {} })();</script>\n")
        tok = str(c.get('analytics_token') or '').strip()
        ana = ('<script defer src=\'https://static.cloudflareinsights.com/beacon.min.js\' data-cf-beacon=\'{"token": "' + e(tok) + '"}\'></script>') if tok else ''
        sp = (a_btn(btns[0], True) if btns else '') + (tel_btn(tel, '電話する') if tel else (a_btn(btns[1], True, 'sub') if len(btns) > 1 else ''))
        foot_info = '<br>'.join(e(x) for x in [c.get('address'), '　'.join(x for x in [c.get('hours'), c.get('holiday') and c['holiday'] + '休み' if c.get('holiday') and not c['holiday'].endswith('休み') else c.get('holiday')] if x)] if x)
        return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(c.get('description', ''))}">
{'<meta name="robots" content="noindex, nofollow">' + chr(10) if c.get('sample_note') else ''}<meta name="theme-color" content="{e(TH['milk'])}">
{og}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Old+Mincho:wght@400;500&family=Zen+Kaku+Gothic+New:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<style>body{{word-break:keep-all;overflow-wrap:anywhere;line-break:strict}}</style>
<!-- tools/make_site.py で作った（設定：site.json・型 a1trace3・道具の版 {ms.TOOL_VERSION}） -->
</head>
<body class="p-{k}" data-layout="a1trace3" data-pages="index.html,menu.html,access.html">
{f'<p class="sample-note">{e(c["sample_note"])}</p>' if c.get('sample_note') else ''}
<header class="head"><a class="brand" href="index.html">{e(short)}</a><nav class="nav" aria-label="ページ">{nav}</nav><a class="btn hb" href="access.html#reserve">ご予約</a></header>
<main id="top">
{body}
</main>
<footer class="foot"><div class="wrap"><p class="fname">{e(short)}</p><p>{foot_info}</p><nav aria-label="フッター">{nav}</nav></div></footer>
<nav class="spbar" aria-label="ご予約">{sp}</nav>
{extra}{ana}
{PV}
</body>
</html>
'''
    TH = dict(THEME); TH.update({k: v for k, v in (c.get('theme') or {}).items() if k in THEME})
    PV = open(os.path.join(HERE, 'templates', 'preview_band.html'), encoding='utf-8').read().strip()
    # ---------- トップ
    jk, w2 = jikan_conf(c); warn += w2
    plus = int((jk or {}).get('plus', 20))
    op = str((jk or {}).get('open', '10:00')); oh, om = (int(x) for x in op.split(':'))
    timed = sorted([m for m in menus if isinstance(m.get('minutes'), (int, float)) and m['minutes'] > 0], key=lambda m: m['minutes'])
    if jk:
        step = 15
        stays = [int(m['minutes']) + plus for m in timed]
        lo = -(-stays[0] // step) * step; hi = -(-stays[-1] // step) * step
        if hi == lo: hi = lo + step
        v0 = -(-stays[1] // step) * step
        cur = [m for m in timed if int(m['minutes']) + plus <= v0][-1]
        t_out = oh * 60 + om + int(cur['minutes']) + plus
        panel = f'''<h1>{e(jk.get('catch') or '今日、何分ありますか。')}</h1>
<div class="dial" id="dial">
<svg viewBox="0 0 340 196" id="arc" aria-hidden="true"><path class="sky" id="sky"/><path class="track" d="M30 180a140 140 0 0 1 280 0"/><path class="done" id="done"/><g id="ticks"></g><circle class="halo" id="halo" r="25"/><circle class="sun" id="sun" r="15"/></svg>
<div class="grab" id="grab"></div><div class="num"><button type="button" class="step" data-d="-{step}" aria-label="{step}分へらす">−</button><p><b id="mins">{v0}</b><span>分</span></p><button type="button" class="step" data-d="{step}" aria-label="{step}分ふやす">＋</button></div>
<label class="vh" for="rng">お店で過ごせる時間</label><input class="vh" type="range" id="rng" min="{lo}" max="{hi}" step="{step}" value="{v0}">
</div>
<p class="hint">{e(jk.get('hint') or '太陽を動かすと、入れるコースが出ます')}</p>
<a class="fit" id="fit" href="menu.html#{e(cur['id'])}" aria-live="polite"><img src="{ph['c%d' % (menus.index(cur) + 1)]}" alt="" width="1300" height="1300" id="fimg"><span class="ft"><span class="fn" id="fname">{e(cur['name'])}</span><span class="fp" id="fprice">{e(yen(cur.get('price')))}・施術{int(cur['minutes'])}分</span><span class="fo" id="fout">{op}に来たら、{t_out // 60}:{t_out % 60:02d}に出られます</span></span></a>
<p class="also" id="also"></p>'''
        data = [dict(id=m['id'], name=m['name'], price=yen(m.get('price')), min=int(m['minutes']), stay=int(m['minutes']) + plus, pic=ph['c%d' % (menus.index(m) + 1)]) for m in timed]
        js = JS.replace('__D__', json.dumps(data, ensure_ascii=False)).replace('__LO__', str(lo)).replace('__SPAN__', str(hi - lo)).replace('__STEP2__', str(step * 2)).replace('__OPEN__', str(oh * 60 + om)).replace('__OPS__', json.dumps(op))
    else:
        panel = f'''<h1>{e(c.get('catch') or name)}</h1>{f'<p class="lead1">{e(c["lead"])}</p>' if c.get('lead') else ''}<a class="ob dk" href="menu.html">{e(menu_t)}を見る</a>'''
        js = ''
    ab = c.get('about') or {}
    about = f'''<section class="band"><div class="bl">{f'<p class="tag">{e(ab["tag"])}</p>' if ab.get('tag') else ''}<h2>{ab.get('title_html') or e(ab.get('title', ''))}</h2>
<p>{e(ab.get('text', ''))}</p><a class="ob" href="access.html">お店への行き方</a></div>
<div class="sq2">{P("sq1", A("sq1", "お店の様子"))}{P("sq2", A("sq2", "お店の様子"))}</div></section>''' if ab else ''
    mx = max([int(m['minutes']) for m in timed] or [1])
    def bar(m):
        if isinstance(m.get('minutes'), (int, float)) and m['minutes'] > 0:
            p = int(m['minutes']) / mx * 100
            return f'<span class="bar"><i style="width:{p:.0f}%"></i><b style="left:{p:.0f}%">{int(m["minutes"])}分</b></span>'
        return '<span class="bar"></span>'
    courses = f'''<section class="courses"><div class="wrap"><p class="lab">{e(c.get('courses_label') or (menu_t + ('と時間' if timed else '')))}</p><h2>{e(c.get('courses_title') or ('線の長さが、施術の時間です。' if timed else menu_t))}</h2>
<ul class="bars">{"".join(f'<li><a href="menu.html#{e(m["id"])}"><span class="bn">{e(m["name"])}</span>{bar(m)}<span class="bp">{e(yen(m.get("price")))}</span></a></li>' for m in menus)}</ul>
<a class="ob dk" href="menu.html">{e(menu_t)}を見る</a></div></section>''' if menus else ''
    faq = [f for f in (c.get('faq') or []) if f.get('q') and f.get('a') and 'お問い合わせください' not in f.get('a', '')][:4]
    stag = f'''<section class="stag"><div class="st">{P("tall2", A("tall2", "お店の様子"))}{P("tall1", A("tall1", "お店の様子"))}{tate(W.get("stag"), "s")}</div>
{f'<div class="wrap fq"><p class="lab">{e(c.get("faq_title") or "はじめての方へ")}</p><ol>' + "".join(f"<li><h3>{e(f['q'])}</h3><p>{e(f['a'])}</p></li>" for f in faq) + '</ol></div>' if faq else ''}</section>'''
    station = c.get('station') or ''
    top = f'''<section class="hero">
<div class="two">{P("h1", A("h1", "お店の様子"), "", False)}{P("h2", A("h2", "お店の様子"), "", False)}{tate(W.get("hero") or short, "big")}</div>
<div class="panel">
{f'<p class="kind">{e(c["kind"])}</p>' if c.get('kind') else ''}
{panel}
</div>
</section>
<section class="full{' dim' if W.get('w1') else ''}">{P("wide1", A("wide1", "お店の様子"), "wide")}{tate(W.get("w1"), "w")}</section>
{about}
<section class="full{' dim' if W.get('w2') else ''}">{P("wide2", A("wide2", "お店の様子"), "wide")}{tate(W.get("w2"), "w xl")}</section>
{courses}
{stag}
<section class="full last">{P("foot", A("foot", "お店の様子"), "wide")}</section>
<section class="end"><p class="lab">{acc_t}</p><h2>{e(station or c.get('address', ''))}</h2><p>{e(c.get('address', '')) if station else ''}{('<br>' + e(c['parking'])) if c.get('parking') else ''}</p><a class="ob" href="access.html">{'地図と行き方' if c.get('map_query') else '行き方'}を見る</a></section>'''
    # ---------- メニュー
    def split(a, b, w): return f'<section class="hero sub"><div class="two">{a}{b}{tate(w, "big")}</div></section>'
    def item(n, m):
        dl = ''
        if isinstance(m.get('minutes'), (int, float)) and m['minutes'] > 0:
            dl += f'<div><dt>施術</dt><dd>{int(m["minutes"])}分</dd></div>' + (f'<div><dt>お店にいる時間</dt><dd>{int(m["minutes"]) + plus}分</dd></div>' if jk else '')
        if m.get('price'): dl += f'<div><dt>料金</dt><dd class="yen">{e(yen(m["price"]))}</dd></div>'
        day = '<p class="day">' + e(m['for']) + '</p>' if m.get('for') else ''
        return (f'<section class="item" id="{e(m["id"])}"><div class="im">{P("c%d" % n, m.get("alt") or m["name"])}{P("c%db" % n, m.get("sub_alt") or "お店の様子", "sm")}</div>'
                f'<div class="tx"><p class="no">({n:02d})</p><h2>{e(m["name"])}</h2>{day}<p>{e(m.get("text", ""))}{e(m.get("detail", ""))}</p>'
                f'{"<dl>" + dl + "</dl>" if dl else ""}</div></section>')
    gd = c.get('goods') or {}
    goods = f'''<section class="band goods"><div class="bl">{f'<p class="tag">{e(gd["tag"])}</p>' if gd.get('tag') else ''}<h2>{gd.get('title_html') or e(gd.get('title', 'お店で買えるもの'))}</h2><dl>{"".join(f"<div><dt>{e(i['name'])}</dt><dd>{e(yen(i.get('price')))}</dd></div>" for i in gd.get('items') or [])}</dl></div><div class="sq2">{P("g1", A("g1", "お店で買えるもの"))}{P("g2", A("g2", "お店で買えるもの"))}</div></section>''' if gd else ''
    me = c.get('menu_end') or {}
    bt = ''.join(a_btn(b) for b in btns[:2]) + tel_btn(tel)
    mlead = c.get('menu_lead') or (f'お店にいる時間は、施術の時間に、お話やお茶の{plus}分を足した長さです。' if jk else '')
    menu = split(P("m1", A("m1", "お店の様子"), "", False), P("m2", A("m2", "お店の様子"), "", False), W.get('menu') or menu_t) + f'''<section class="ptop"><div class="wrap"><h1>{e(menu_t)}</h1>{f'<p>{e(mlead)}</p>' if mlead else ''}</div></section>
{"".join(item(n, m) for n, m in enumerate(menus, 1))}
{goods}
<section class="end lt"><h2>{e(me.get('title') or ('迷ったら、使える時間だけ教えてください。' if jk else 'ご予約・ご相談'))}</h2>{f'<p>{e(me["text"])}</p>' if me.get('text') else ''}<div class="bt">{bt}</div></section>'''
    # ---------- アクセス
    mq = c.get('map_query') or ''
    mp = (f'<iframe class="map" src="https://maps.google.com/maps?q={urllib.parse.quote(mq)}&amp;z=16&amp;output=embed" title="{e(short)}の地図" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>'
          f'<a class="ob dk route" href="https://www.google.com/maps/dir/?api=1&amp;destination={urllib.parse.quote(mq)}" target="_blank" rel="noopener">Googleマップで道順を見る</a>') if mq else ''
    walk = c.get('walk') or []
    def wli(w):
        mi = '<i>' + e(w['min']) + '分</i>' if w.get('min') else ''
        return '<li><b>' + e(w.get('title')) + '</b>' + e(w.get('text')) + mi + '</li>'
    walk_h = '<ol class="walk">' + ''.join(wli(w) for w in walk) + '</ol>' if walk else ''
    hours = e(c.get('hours', '')) + (f'<br>最後の受付は{e(c["last_order"])}' if c.get('last_order') else '')
    info = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in [('住所', e(c.get('address'))), ('駐車場', e(c.get('parking'))), ('営業時間', hours), ('お休み', e(c.get('holiday'))), ('お支払い', e(c.get('payment'))), ('電話', e(tel))] if v)
    flow = (c.get('flow') or [])[:3]
    flow_h = f'<section class="flow"><div class="wrap"><h2>{e(c.get("flow_title") or "お店に着いてから")}</h2><ol>' + ''.join(f'<li><b>{e(f.get("title"))}</b><span>{e(f.get("text"))}</span></li>' for f in flow) + '</ol></div></section>' if flow else ''
    acc = split(P("a1", A("a1", "お店の様子"), "", False), P("a2", A("a2", "お店の様子"), "", False), W.get('access') or 'アクセス') + f'''<section class="ptop"><div class="wrap"><h1>{acc_t}</h1>{f'<p>{e(c["access_lead"])}</p>' if c.get('access_lead') else ''}</div></section>
<section class="mapsec{'' if mp else ' one'}"><div class="wrap">{f'<div>{mp}</div>' if mp else ''}
<div class="tx">{walk_h}<dl class="info">{info}</dl></div></div></section>
<section class="full">{P("room", A("room", "お店の様子"), "wide")}</section>{flow_h}
<section class="end lt" id="reserve"><div class="wrap"><h2>ご予約</h2>{f'<p>{e(c["reserve_lead"])}</p>' if c.get('reserve_lead') else ''}<div class="bt">{bt}</div></div></section>'''
    tt = c.get('title') or f'{name}｜{c.get("kind", "")}'.rstrip('｜')
    pages = {'index.html': page('index', tt, top, js), 'menu.html': page('menu', f'{menu_t}｜{short}', menu), 'access.html': page('access', f'{acc_t}｜{short}', acc)}
    css = open(os.path.join(HERE, 'templates', 'salon3.css'), encoding='utf-8').read()
    css = ':root{' + ';'.join(f'--{k}:{v}' for k, v in TH.items()) + '}\n' + css
    for k, v in W.items():
        if v and len(str(v)) > 12: warn.append(f'⚠️ 縦書きの言葉「{v}」が12字を超えています（1列に入りきらず、写真に重なります）')
    if not W: warn.append('⚠️ 縦書きの言葉（a1_words）を書いていないので、店名の短い形と「' + menu_t + '」「アクセス」だけを出しました（お店ごとの言葉を書くと良くなります）')
    return pages, css, warn

JS = r'''<script>
(function(){var D=__D__,LO=__LO__,SP=__SPAN__,OP=__OPEN__,OPS=__OPS__;
var $=function(i){return document.getElementById(i)},r=$('rng'),svg=$('arc'),cx=170,cy=180,R=140;
function pt(v,q){var a=Math.PI*(1-(v-LO)/SP);return [cx+q*Math.cos(a),cy-q*Math.sin(a)]}
var st=+r.step,h='';for(var v=LO;v<=LO+SP;v+=st){var a=pt(v,R-9),b=pt(v,R-((v-LO)%__STEP2__?14:19));h+='<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'"/>'}$('ticks').innerHTML=h;
function two(n){return (n<10?'0':'')+n}
function esc(s){return String(s).replace(/[&<>"]/g,function(x){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[x]})}
function draw(){var v=+r.value,p=pt(v,R);
$('sun').setAttribute('cx',p[0]);$('sun').setAttribute('cy',p[1]);$('halo').setAttribute('cx',p[0]);$('halo').setAttribute('cy',p[1]);
$('done').setAttribute('d',v>LO?'M30 180A140 140 0 0 1 '+p[0]+' '+p[1]:'M30 180');
$('sky').setAttribute('d','M170 180L30 180A140 140 0 0 1 '+p[0]+' '+p[1]+'Z');
$('grab').style.left=p[0]/3.4+'%';$('grab').style.top=p[1]/1.96+'%';$('mins').textContent=v;
var f=D.filter(function(c){return c.stay<=v}),c=f[f.length-1],t=OP+c.stay;
$('fimg').src=c.pic;$('fname').textContent=c.name;$('fprice').textContent=c.price+'・施術'+c.min+'分';
$('fout').textContent=OPS+'に来たら、'+Math.floor(t/60)+':'+two(t%60)+'に出られます'+(v-c.stay>10?'（'+(v-c.stay)+'分のゆとり）':'');$('fit').href='menu.html#'+c.id;
$('also').innerHTML=f.length>1?'こちらも入れます　'+f.slice(0,-1).map(function(x){return '<a href="menu.html#'+esc(x.id)+'">'+esc(x.name)+'</a>'}).join(''):'';
var b=document.querySelectorAll('.step');b[0].disabled=v<=LO;b[1].disabled=v>=LO+SP}
function mv(e){var b=svg.getBoundingClientRect(),x=(e.clientX-b.left)/b.width*340-cx,y=cy-(e.clientY-b.top)/b.height*196;
var a=Math.atan2(Math.max(y,0),x);r.value=LO+Math.round((1-a/Math.PI)*SP/st)*st;draw()}
[svg,$('grab')].forEach(function(el){var on=false;el.addEventListener('pointerdown',function(e){on=true;try{el.setPointerCapture(e.pointerId)}catch(_){}if(el===svg)mv(e)});el.addEventListener('pointermove',function(e){if(on)mv(e)});['pointerup','pointercancel'].forEach(function(n){el.addEventListener(n,function(){on=false})})});
r.addEventListener('input',draw);r.addEventListener('focus',function(){$('dial').classList.add('f')});r.addEventListener('blur',function(){$('dial').classList.remove('f')});[].forEach.call(document.querySelectorAll('.step'),function(b){b.addEventListener('click',function(){r.value=+r.value+ +b.dataset.d;draw()})});draw()})();
</script>'''

def main(conf, outdir, c, ms):
    """make_site.main から呼ぶ。3ページ・style.css・images/s3/・404.html・site.json・Cloudflare の設定を書き、check_site --all を走らせる"""
    import shutil, subprocess
    if not (c.get('tel') or c.get('line_url') or c.get('reserve_url') or c.get('dm_url')):
        sys.exit('⚠️ 止めました（何も書きかえていません）：連絡の入口（tel・line_url・reserve_url・dm_url）が1つもありません')
    if not c.get('menus'): sys.exit('⚠️ 止めました（何も書きかえていません）："menus"（メニュー）が1つもありません（3ページの型はメニューのページを作ります）')
    if c.get('page_plan'): print('⚠️ 3ページの型（a1trace3）は自分で3ページを作るので、"page_plan" は使いません')
    os.makedirs(outdir, exist_ok=True)
    ph, warn = place_photos(c, os.path.dirname(os.path.abspath(conf)), outdir, ms)
    pages, css, w2 = build_pages(c, ph, ms); warn += w2
    import wbr
    total = 0
    for fn, s in pages.items():
        s, n = wbr.add_wbr(s); total += n
        p = os.path.join(outdir, fn)
        if os.path.exists(p): shutil.copy(p, os.path.join(outdir, fn.replace('.html', '.old.html')))
        open(p, 'w', encoding='utf-8').write(s)
        print('作りました：', p, f'（道具の版 {ms.TOOL_VERSION}）')
    print(f'文の折り返し：{total}か所')
    open(os.path.join(outdir, 'style.css'), 'w', encoding='utf-8').write(css)
    c404 = {k: v for k, v in c.items() if k != 'theme'}
    open(os.path.join(outdir, '404.html'), 'w', encoding='utf-8').write(ms.build_404(c404))
    keep = os.path.join(outdir, 'site.json')
    if os.path.abspath(conf) != os.path.abspath(keep): shutil.copy(conf, keep); print('設定を置きました：', keep)
    ms.write_cloudflare_files(outdir)
    for w in warn: print(w)
    chk = os.path.join(HERE, 'check_site.py')
    if os.path.exists(chk): subprocess.call([sys.executable, chk, outdir, '--no-browser', '--all'])
