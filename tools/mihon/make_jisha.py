#!/usr/bin/env python3
"""自社サイト(6ページ+見本帳)を作る道具  2026/12/7 システム開発
元は 成果物/2026-12-07/HP制作/…/本体v9の台本/make_v9.py(HP制作)。12/7 からは この道具を直す(台本は止めた)。
文(見出し・説明)はこの道具の中。料金は jisha_ryokin.json、見本の一覧は samples_list.json が元(どちらも同じフォルダ)。
見た目の決まりは jisha_kimari.css(書き出し先の kimari.css に写す)。

使い方(どちらか1つを必ず付ける):
  python3 tools/mihon/make_jisha.py --out v9     … 見比べ用 v9/ に書く(今までどおり)
  python3 tools/mihon/make_jisha.py --honban     … 本番の住所(/・/samples/・/dekiru/・/ryokin/・/nagare/・/soudan/)に書く
  付けられるもの:
  --uwagaki      安全弁を越えて上書きする(手で直したファイルが消えてよいと分かっているときだけ)
  --root=フォルダ  liftoff-hp の場所(試すとき。ふつうは付けない)
書いたあと、文の折り返し(wbr.py)はこの道具が自分でかける。check_site は
  python3 tools/check_site.py ~/src/liftoff-hp --jisha       (本番)
  python3 tools/check_site.py ~/src/liftoff-hp/v9 --jisha    (v9)

止まるとき(何も書かない):
  - samples_list.json にある見本の画像(img/mihon/〇〇-pc.jpg・-sp.jpg)など、ページが使う画像が無い → shoot_mihon.py で撮る
  - 書くファイルが、前にこの道具で書いたあとに手で直されている(指紋は jisha_hash.json) → 直しを道具に写してから作り直す
"""
import os, re, sys, json, html, hashlib, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))  # tools/(wbr.py)
ROOT = next((os.path.abspath(os.path.expanduser(a[len('--root='):])) for a in sys.argv if a.startswith('--root=')),
            os.path.dirname(os.path.dirname(HERE)))
HONBAN = '--honban' in sys.argv
OUT = '' if HONBAN else next((sys.argv[i + 1].strip('/') + '/' for i, a in enumerate(sys.argv[:-1]) if a == '--out'), None)
UP = '../' * OUT.count('/') if OUT else ''  # 書き出し先からサイトの根(/)へ戻る道(v9/ なら ../。本番は無し)
HASH_FILE = os.path.join(ROOT, 'tools', 'mihon', 'jisha_hash.json')  # --root で試すときは、その写しの側に書く
TEL = '090-1189-6726'; TELH = 'tel:09011896726'; MAIL = 'liftoff.358@gmail.com'
HOUJIN = 'https://houjin-cms-test.liftoff-358.workers.dev/'
DEMO = 'https://yoyaku-demo.liftoff-358.workers.dev/'
SITE = 'https://liftoff-hp.liftoff-358.workers.dev/'
# LINE のカード(7番):本番のトップだけに ?v=番号 を付ける。カードを変えたら番号を次に・画像の名前も変える(マニュアル 17)
CARD_V = 8
OG_IMG = 'og-20261207.jpg' if HONBAN else 'og-20261114.jpg'  # 本番の切りかえで v9 の見た目に作り直す(12/7 本人決定 2)。v9 は今までの画像のまま
CF_ANALYTICS = """<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "b06c475a618149c5a4266a7eeb4775e7"}'></script><!-- End Cloudflare Web Analytics -->"""

PAGES = [  # (キー, 住所, メニューの名前)
    ('top', '', 'ホーム'), ('samples', 'samples/', '見本'), ('dekiru', 'dekiru/', 'できること'),
    ('ryokin', 'ryokin/', '料金'), ('nagare', 'nagare/', '流れと質問'), ('soudan', 'soudan/', 'ご相談')]

# 前のトップ(1ページの index.html)の名札 → 新しいページ(6番)。本番のトップの頭の JS が、画面を描く前に送る。
# 名刺・LINE で外に出した /#contact や、見本のサイトの「../../index.html#option」などのため。表はここだけ(check_site --jisha が行き先の名札を確かめる)
UTSURI = {
    'dekiru': 'dekiru/', 'can': 'dekiru/', 'houjin': 'dekiru/#houjin', 'houjin-h': 'dekiru/#houjin',
    'ryokin': 'ryokin/', 'price': 'ryokin/', 'ptabs': 'ryokin/', 'pview': 'ryokin/', 'ptrack': 'ryokin/', 'pt-std': 'ryokin/', 'pt-web': 'ryokin/',
    'sim': 'ryokin/', 'sim-m': 'ryokin/', 'sim-out': 'ryokin/', 'sim-table': 'ryokin/',
    'incl': 'ryokin/#incl', 'total': 'ryokin/#total', 'extra': 'ryokin/#tsuika', 'pay': 'ryokin/#pay', 'option': 'ryokin/#option',
    'price-std': 'ryokin/#price-mamoru', 'price-web': 'ryokin/#price-marugoto', 'quiz': 'ryokin/#quiz',  # price-std・price-web は前の2段の名札(12/23 に3段へ)
    'nagare': 'nagare/', 'flow': 'nagare/', 'steps': 'nagare/',
    'faq': 'nagare/#faq', 'faq-start': 'nagare/#faq', 'faq-money': 'nagare/#faq', 'faq-more': 'nagare/#faq',
    'trust': 'nagare/#trust', 'data': 'nagare/#data', 'promise': 'nagare/#promise', 'person': 'nagare/#person', 'name': 'nagare/#name', 'same': 'nagare/#same',
    'soudan': 'soudan/', 'contact': 'soudan/', 'form': 'soudan/', 'formbox': 'soudan/',
    'irai': 'soudan/#irai', 'irai-top': 'soudan/#irai', 'irai-box': 'soudan/#irai', 'irai-form': 'soudan/#irai', 'irai-h': 'soudan/#irai',
    'work': 'samples/', 'cards': 'samples/',
}  # ここに無い名札(#home・#main・#jet・#voices・#update など)はトップのまま

# ───────── 料金(jisha_ryokin.json が元。文の中の {¥名前} を「5,500円」の形にする) ─────────
RYOKIN = {k: v for k, v in json.load(open(os.path.join(HERE, 'jisha_ryokin.json'), encoding='utf-8')).items() if not k.startswith('_')}
for _k in ('mamoru', 'sodateru', 'marugoto'):  # 3段(2026/12/23 HP-1221-01・本人 12/21 案B)
    RYOKIN[_k + '_1nen'] = RYOKIN['shoki'] + RYOKIN[_k + '_getsu'] * 12
    RYOKIN[_k + '_2nen'] = RYOKIN['shoki'] + RYOKIN[_k + '_getsu'] * 24


def yen(s):
    def f(m):
        if m.group(1) not in RYOKIN: sys.exit('jisha_ryokin.json に「%s」がありません' % m.group(1))
        return '{:,}円'.format(RYOKIN[m.group(1)])
    return re.sub(r'\{¥([a-z0-9_]+)\}', f, s)


# ───────── 見本の一覧(samples_list.json が元。jisha_kumi=どの組に出すか・jisha_jun=組の中の順・jisha_mood=見本帳での短い説明) ─────────
SL = json.load(open(os.path.join(HERE, 'samples_list.json'), encoding='utf-8'))['samples']
SAMPLE = {s['dir']: s for s in SL}


def kumi_of(k):
    xs = sorted((s for s in SL if s.get('jisha_kumi') == k), key=lambda s: s['jisha_jun'])
    return [(s['dir'], s['name'], s.get('jisha_mood', s['mood']), ' '.join(c for c in s['cats'] if c != 'func')) for s in xs]


USED_IMG = set()  # ページが使う画像(img/ からの道)。書く前に全部あるか確かめる
FILES = {}  # 書くファイル(根からの道 → 中身)


def kumi(r, pc, sp, alt, cap=''):
    USED_IMG.update((pc, sp))
    s = ('<span class="kumi"><span class="pc"><img src="%simg/%s" alt="%s（パソコン）" width="%d" height="%d" loading="lazy"></span>'
         '<span class="sp"><img src="%simg/%s" alt="%s（スマホ）" width="%d" height="%d" loading="lazy"></span></span>') % (
        r, pc, alt, 960 if 'mihon/' in pc else 1280, 600 if 'mihon/' in pc else 800,
        r, sp, alt, 300 if 'mihon/' in sp else 390, 600 if 'mihon/' in sp else 780)
    if cap:
        s += '<span class="kumi-cap">%s</span>' % cap
    return s


def card_tags(key, url):
    """本番だけ:LINE のカードの組(7番)。トップは canonical と og:url に ?v=CARD_V とアドレスバーから ?v= を消す JS、
    ほかの5ページは canonical と og:url を自分の住所に(?v= なし)。v9 は今までどおり og:url だけ"""
    if not HONBAN: return '<meta property="og:url" content="%s">' % url
    if key != 'top': return '<meta property="og:url" content="%s">\n<link rel="canonical" href="%s">' % (url, url)
    return ('<meta property="og:url" content="%(u)s?v=%(v)d">\n<link rel="canonical" href="%(u)s?v=%(v)d">\n<script>\n'
            '// アドレスバーから ?v= を消す（見た目をすっきり。LINE のカードは canonical の ?v=%(v)d で新しいものが出る。カードを変えたら tools/mihon/make_jisha.py の CARD_V を次の数字に）\n'
            "(function(){ try {\n"
            "  var q = location.search || '';\n"
            "  if (!/[?&]v=/.test(q)) return;\n"
            "  var r = q.replace(/^\\?/, '').split('&').filter(function (x) { return x && x.split('=')[0] !== 'v'; }).join('&');\n"
            "  history.replaceState(history.state, '', location.pathname + (r ? '?' + r : '') + (location.hash || ''));\n"
            "} catch (e) {} })();\n</script>") % dict(u=url, v=CARD_V)


def utsuri_js():
    """本番のトップだけ:前のトップの名札(/#contact など)で来た人を、画面を描く前に新しいページへ送る(6番。表は UTSURI)"""
    return ('<script>\n// 前のトップの名札(/#contact など)で来たら、新しいページへ送る(表は tools/mihon/make_jisha.py の UTSURI)\n'
            "(function(){ try {\n  var T = %s;\n  function go(){ var h = (location.hash || '').replace(/^#/, ''); if (h && T.hasOwnProperty(h)) location.replace(T[h]); }\n"
            "  go(); if (window.addEventListener) window.addEventListener('hashchange', go, false);\n} catch (e) {} })();\n</script>\n") % json.dumps(UTSURI, ensure_ascii=False, separators=(',', ':'))


def head(key, r, title, desc, css):
    url = SITE + OUT + dict((k, p) for k, p, _ in PAGES)[key]
    return '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(utsuri)s<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="noindex">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
%(card)s
<meta property="og:image" content="%(site)simg/%(og)s">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#18222E">
<link rel="icon" href="%(rr)simg/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="%(rr)simg/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500&amp;family=Shippori+Mincho:wght@500&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="%(r)skimari.css">
<style>
body{word-break:keep-all;overflow-wrap:anywhere;line-break:strict}
%(css)s
</style>
</head>
<body>
<a class="skip" href="#main">本文へ</a>
''' % dict(title=title, desc=desc, card=card_tags(key, url), site=SITE, og=OG_IMG, r=r, rr=r + UP, css=css.strip(),
           utsuri=utsuri_js() if HONBAN and key == 'top' else '')


def header(key, r, dark=False):
    links = ''.join('<a href="%s%s"%s>%s</a>' % (r, p, ' class="ima" aria-current="page"' if k == key else '', n)
                    for k, p, n in PAGES[1:5])
    links += '<a class="soudan%s" href="%ssoudan/">ご相談</a>' % (' ima' if key == 'soudan' else '', r)
    sp = ''.join('<a href="%s%s">%s</a>' % (r, p, n) for k, p, n in PAGES)
    logo = 'logo-liftoff-white-20261114.png' if dark else 'logo-liftoff-20261114.png'
    return ('<header class="hd%s"><div class="wrap hd-in"><a class="logo" href="%s"><img src="%simg/%s" alt="Lift-Off ホームページ制作" width="243" height="168"></a>'
            '<nav class="gnav" aria-label="ページの一覧">%s</nav><button class="menu" id="menu-btn" type="button" aria-expanded="false" aria-controls="spnav">メニュー</button></div>'
            '<nav class="spnav" id="spnav" aria-label="メニュー">%s</nav></header>\n') % (
        '' if dark else ' aka', r or './', r, logo, links, sp)


def soudan_obi(r):
    return '''<section class="soudan-obi ura">
 <div class="wrap">
  <span class="soe">ご相談</span>
  <h2 class="h2">どのプランが合うか、一緒に考えます</h2>
  <p class="lead">ご相談・お見積もりは無料です。決めていなくても大丈夫です。「こんなことできる？」だけでもお気軽にどうぞ。</p>
  <a class="btn btn-shu" href="%ssoudan/">無料で相談する</a><a class="yaji" href="%s">電話で相談　%s</a>
 </div>
</section>
''' % (r, TELH, TEL)


def footer(r):
    nav = ''.join('<a href="%s%s">%s</a>' % (r, p, n) for k, p, n in PAGES)
    return '''<footer class="ft">
 <div class="wrap">
  <div class="ft-in">
   <div class="ft-l">
    <a class="logo" href="%(r0)s"><img src="%(r)simg/logo-liftoff-white-20261114.png" alt="Lift-Off" width="243" height="168"></a>
    <p>防府のお店のホームページ制作・WEB担当者代行</p>
    <nav class="ft-nav" aria-label="ページの一覧">%(nav)s</nav>
   </div>
   <div class="ft-r">
    <p><a class="tel" href="%(telh)s">%(tel)s</a><br>受付 平日 10:00〜16:00<br>メール：<a href="mailto:%(mail)s">%(mail)s</a></p>
    <a class="irai" href="%(r)ssoudan/#irai">ご契約中のお店：修正のご依頼 →</a><br>
    <a class="irai" href="%(r)ssoudan/?about=batsu#form-top">伐採・草刈りのご相談もお受けしています →</a>
   </div>
  </div>
  <p class="shita">© Lift-Off　山口県防府市<a href="%(rr)sprivacy/">プライバシーポリシー</a></p>
 </div>
</footer>
<script>
(function(){
  var b = document.getElementById('menu-btn'), n = document.getElementById('spnav');
  if (!b || !n) return;
  b.onclick = function(){
    var o = n.className.indexOf('on') < 0;
    n.className = o ? 'spnav on' : 'spnav';
    b.setAttribute('aria-expanded', o ? 'true' : 'false');
    b.innerHTML = o ? '閉じる' : 'メニュー';
  };
})();
</script>
''' % dict(r=r, r0=r or './', rr=r + UP, nav=nav, tel=TEL, telh=TELH, mail=MAIL)


def page(key, title, desc, css, body, r='../', dark=False, obi=True, js=''):
    s = head(key, r, title, desc, css)
    if not dark:
        s += header(key, r)
    s += body.replace('{R}', r).replace('{RR}', r + UP)
    if obi:
        s += soudan_obi(r)
    s += footer(r) + js + (CF_ANALYTICS + '\n' if HONBAN else '') + '</body>\n</html>\n'
    FILES[OUT + dict((k, p) for k, p, _ in PAGES)[key] + 'index.html'] = yen(s)


# ───────── 見本の一覧(samples_list.json から。組ごとに (住所, 名前, 雰囲気, 業種の分け方)) ─────────
GYOSHU = kumi_of('gyoshu')
FUNIKI = kumi_of('funiki')
KINOU = [x[:3] for x in kumi_of('kinou')]
IRO = [x[:3] for x in kumi_of('iro')]


def card(r, name, title, funiki, kind='omise', cat=''):
    href = '%ssamples/%s/index.html' % (r + UP, name)
    return ('<li data-kind="%s" data-cat="%s"><a href="%s">%s<span class="gyo">%s</span><span class="mei">%s</span></a></li>' % (
        kind, cat, href, kumi(r, 'mihon/%s-pc.jpg' % name, 'mihon/%s-sp.jpg' % name, '見本「%s」の画面' % title), funiki, title))


def houjin_card(r):
    return ('<li data-kind="kaisha" data-cat="craft"><a href="%s" target="_blank" rel="noopener">%s<span class="gyo">会社案内・事業・実績・採用・お知らせ（架空の会社）</span><span class="mei">会社のホームページ</span></a></li>' % (
        HOUJIN, kumi(r, 'houjin-pc.jpg', 'houjin-sp.jpg', '会社の見本「株式会社周防設備工業」の画面')))


# ───────── 1. トップ ─────────
TOP_MIHON = ['cafe', 'relax']
TOP_SHASHIN = 'hero-tsukue-pc.jpg'  # 最初の画面の写真(12/8 本人:今の本番トップと同じ写真=机の上のノートパソコンとスマホ・画面は空。素材一覧.md の liftoff-hp/img/hero-tsukue-pc.jpg)
TOP_CSS = '''
.hero{background:#18222E;color:#F4F0E8;padding:80px 0 120px;overflow:hidden}
/* 写真は画面の幅いっぱい・下は紺に溶ける・その下に見出し(12/8 本人:今の本番トップと同じ見せ方。パソコンとスマホの両方) */
.hero-photo{display:block;position:relative;height:0;padding-top:34%;background:#18222E url("%IMG%") center 62%/cover no-repeat}
.hero-photo:after{content:"";position:absolute;left:0;right:0;bottom:0;height:45%;background:linear-gradient(180deg,rgba(24,34,46,0) 0%,rgba(24,34,46,.6) 55%,rgba(24,34,46,1) 100%)}
.hero-photo .photo-note{position:absolute;right:12px;top:10px;z-index:1;font-size:11px;line-height:1.6;color:#FFFFFF;text-shadow:0 1px 3px rgba(0,0,0,.6)}
.hero-in{position:relative;margin-top:-40px}
.hero-tx{max-width:640px}
.hero h1{font-size:48px;font-size:clamp(29px,3.6vw,48px);margin-bottom:28px}
.hero .lead{max-width:26em;margin-bottom:28px}
.hero .kingaku{font-size:14px;color:#C9CED6;border-top:1px solid rgba(244,240,232,.2);padding-top:16px;margin-bottom:36px;max-width:28em}
.hero .kingaku b{color:#F4F0E8;font-size:15px}
.hero .yaji{margin-left:32px;color:#F4F0E8}
.nayami{display:flex;justify-content:space-between;align-items:flex-start}
.nayami-h{width:36%}.nayami-b{width:56%}
.nayami-b .ichiran li{font-family:"Shippori Mincho",serif;font-size:18px;letter-spacing:.06em;line-height:1.8}
.nayami-b .bun{margin-top:32px}
.mihon-h{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:56px}
.mihon-h .lead{max-width:30em}
.mihon-shita{border-top:1px solid #D8D1C3;padding-top:28px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap}
.mihon-shita p{max-width:40em;font-size:14px;color:#6B7380;margin-right:24px}
.koushin{display:flex;justify-content:space-between;align-items:flex-start}
.koushin-tx{width:42%}.koushin-line{width:50%}
.line{background:#F4F0E8;padding:32px 28px;font-size:15px;line-height:1.8}
.line .na{display:block;font-size:12px;letter-spacing:.12em;color:#6B7380;margin-bottom:6px}
.line .fuki{background:#FFFFFF;padding:14px 18px;margin-bottom:20px;max-width:86%}
.line .fuki.lo{margin-left:auto;background:#18222E;color:#F4F0E8}
.line .fuki.lo .na{color:#A9B0BA}
.line .chu{font-size:12px;color:#6B7380;margin-top:4px}
.houjin{display:flex;justify-content:space-between;align-items:center}
.houjin-tx{width:40%}.houjin-ph{width:52%}
.houjin-tx .lead{margin-bottom:24px}
.ryokin-ichi{display:flex;justify-content:space-between;align-items:flex-end;border-top:1px solid #18222E;padding-top:32px}
.ryokin-ichi dl{display:flex;flex-wrap:wrap}
.ryokin-ichi dl div{margin-right:56px}
.ryokin-ichi dt{font-size:12px;letter-spacing:.2em;color:#846A3C}
.ryokin-ichi dd{font-family:"Shippori Mincho",serif;font-size:24px;letter-spacing:.06em}
.ryokin-ichi dd small{font-family:"Noto Sans JP",sans-serif;font-size:13px;margin-left:4px}
.ryokin-ichi .chiisa{margin-top:16px}
@media (max-width:767px){
 .hero{padding:64px 0 72px}
 .hero-photo{padding-top:66.7%}
 .hero-photo:after{height:30%}
 .hero-photo .photo-note{top:8px;right:10px}
 .hero-in{margin-top:-8px}
 .hero h1{font-size:29px;margin-bottom:20px}
 .hero .sp-mihon{margin:8px 0 32px}
 .hero .btn{display:block}.hero .yaji{margin:16px 0 0}
 .nayami,.mihon-h,.koushin,.houjin,.ryokin-ichi{display:block}
 .nayami-h,.nayami-b,.koushin-tx,.koushin-line,.houjin-tx,.houjin-ph{width:auto}
 .nayami-b,.koushin-line,.houjin-ph{margin-top:32px}
 .nayami-b .ichiran li{font-size:16px}
 .mihon-h{margin-bottom:40px}.mihon-h .yaji{margin-top:16px}
 .line{padding:24px 18px}
 .ryokin-ichi dl div{margin:0 32px 16px 0}.ryokin-ichi dd{font-size:21px}
 .ryokin-ichi .yaji{margin-top:16px}
}
'''
TOP_BODY = '''<section class="hero ura">
''' + '%HEADER%' + '''%SHASHIN%
<div class="wrap hero-in" id="main">
 <div class="hero-tx">
  <span class="soe">防府市のホームページ制作・WEB担当者代行</span>
  <h1>お店のホームページ、<br>作ったあとも<br>引き受けます。</h1>
  <div class="sp-only sp-mihon"><a class="btn btn-shu" href="{R}soudan/">まずは相談する（無料・お気軽に）</a></div>
  <p class="lead">作って終わりにせず、お休みのお知らせやメニューの変更も、LINEや電話でひと言いただければこちらで直します。パソコンが苦手でも大丈夫です。</p>
  <p class="kingaku"><b>月額 {¥mamoru_getsu}から</b>　初期費用 {¥shoki}（税込）<br>毎月のプランは3つ／契約の縛りなし</p>
  <a class="btn btn-shu pc-only" href="{R}soudan/">まずは相談する（無料・お気軽に）</a><a class="yaji" href="{R}samples/">見本を見る</a>
 </div>
</div>
</section>
<section class="obi">
 <div class="wrap nayami">
  <div class="nayami-h"><span class="soe">お悩み</span><h2 class="h2">こんなこと、<br>ありませんか？</h2></div>
  <div class="nayami-b">
   <ul class="ichiran"><li>ホームページはあるけれど、何年も前の情報のままになっている。</li><li>お休みやメニューを変えたいけれど、直し方がわからない。</li><li>お店の仕事で手いっぱいで、ネットのことまで手が回らない。</li></ul>
   <p class="bun nezu">変えたいことは、LINEでひと言だけ。あとはこちらで直して、直したことをお知らせします。作るところから、そのあとの更新まで引き受けます。</p>
  </div>
 </div>
</section>
<section class="obi usu">
 <div class="wrap">
  <div class="mihon-h"><div><span class="soe">見本</span><h2 class="h2">お店に合わせて、いろいろ作れます</h2><p class="lead">業種ごとの見本と、同じお店で雰囲気だけを変えた見本です。どれも架空のお店です。色・文字・写真は、お店に合わせて変えられます。</p></div><a class="yaji" href="{R}samples/">業種ごとの見本（%N_SAMPLES%種）を見る</a></div>
  <ul class="mihon">%CARDS%</ul>
  <div class="mihon-shita"><p class="bun">ロゴや名刺も、ホームページとそろえて作れます（見本：<a href="{RR}samples/logo/index.html">ロゴ</a>・<a href="{RR}samples/card/index.html">名刺</a>／<a href="{R}ryokin/#option">料金</a>）。実際にお作りしたお店のホームページは、打ち合わせのときにお見せします。</p></div>
 </div>
</section>
<section class="obi">
 <div class="wrap koushin">
  <div class="koushin-tx"><span class="soe">更新のしかた</span><h2 class="h2">更新は、<br>こんなふうに</h2><p class="lead">変えたいことをLINEで送るだけ。こちらで直して、直したことをお知らせします。ご依頼には原則3営業日以内に対応します。</p></div>
  <div class="koushin-line"><div class="line" aria-label="LINEのやりとりの例">
   <p class="fuki"><span class="na">お店から</span>年末年始のお休みをのせてください。あと、季節のメニューを足したいです。写真を送ります！</p>
   <p class="fuki lo"><span class="na">Lift-Off</span>受け取りました。直したらお知らせしますね。</p>
   <p class="fuki lo"><span class="na">Lift-Off</span>直しました。サイトを見てみてください。</p>
   <p class="chu">LINE（例）※架空のお店の例です</p>
  </div></div>
 </div>
</section>
<section class="obi usu">
 <div class="wrap houjin">
  <div class="houjin-tx"><span class="soe">法人のみなさまへ</span><h2 class="h2">会社のホームページも<br>作れます</h2><p class="lead">会社案内・事業・実績・採用など、ページの多い会社のホームページも作れます。お知らせや実績は、管理画面から社内で書き足せます。料金はお問い合わせください。</p><a class="yaji" href="''' + HOUJIN + '''" target="_blank" rel="noopener">会社の見本を見る（架空の会社）</a></div>
  <div class="houjin-ph">%KUMI2%</div>
 </div>
</section>
<section class="obi">
 <div class="wrap">
  <span class="soe">料金</span><h2 class="h2">料金は、すべて税込です</h2>
  <div class="ryokin-ichi">
   <div><dl><div><dt>まもる</dt><dd>月 {¥mamoru_getsu}</dd></div><div><dt>そだてる</dt><dd>月 {¥sodateru_getsu}</dd></div><div><dt>まるごと</dt><dd>月 {¥marugoto_getsu}</dd></div><div><dt>初期費用</dt><dd>{¥shoki}</dd></div></dl>
   <p class="chiisa">料金はすべて税込／差しかえ（更新）は、そだてるが月2回・まるごとが月4回まで込み／契約の縛りなし</p></div>
   <a class="yaji" href="{R}ryokin/">料金を見る</a>
  </div>
 </div>
</section>
'''


def make_top():
    r = ''
    # 最初の画面の写真(12/8 本人:周防設備工業の見本の画面をやめ、今の本番トップと同じ写真に。画面には何もはめこまない。「※写真はイメージです」も本番と同じく写真の上に)
    USED_IMG.add(TOP_SHASHIN)
    shashin = '<div class="hero-photo" role="img" aria-label="机の上のノートパソコンとスマホ"><span class="photo-note">※写真はイメージです</span></div>'
    k2 = kumi(r, 'houjin-pc-works.jpg', 'houjin-sp.jpg', '会社の見本の画面', 'パソコン：会社の実績のページ／スマホ：会社のトップ（どちらも架空の会社）')
    # トップに出す見本(会社+お店2つ)。名前と雰囲気は samples_list.json から
    cards = houjin_card(r) + ''.join(card(r, d, SAMPLE[d]['name'], SAMPLE[d]['mood']) for d in TOP_MIHON)
    body = TOP_BODY.replace('%HEADER%', header('top', r, dark=True)).replace('%SHASHIN%', shashin).replace('%KUMI2%', k2).replace('%CARDS%', cards).replace('%N_SAMPLES%', str(len(SL)))
    # トップだけ:main の目印は最初の画面の中
    page('top', 'Lift-Off｜防府のお店のホームページ制作・WEB担当者代行',
         '山口県防府市で、お店・事業者のホームページを作り、毎月の更新まで引き受けます。料金はすべて税込。',
         TOP_CSS.replace('%IMG%', '%simg/%s' % (r, TOP_SHASHIN)), body, r=r, dark=True)


# ───────── 2. 見本帳 ─────────
SAMPLES_CSS = '''
.shibori{border-top:1px solid #D8D1C3;border-bottom:1px solid #D8D1C3;margin:32px 0 24px}
.retsu{display:flex;align-items:center;white-space:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch}
.retsu+.retsu{border-top:1px solid #D8D1C3}
.retsu .na{font-size:12px;letter-spacing:.2em;color:#6B7380;width:96px;flex:none}
.retsu button{font-family:inherit;font-size:15px;letter-spacing:.08em;background:none;border:0;border-bottom:1px solid transparent;color:#18222E;padding:15px 0 14px;margin-right:30px;min-height:52px;cursor:pointer;flex:none}
.retsu button.on{border-bottom-color:#18222E}
.kensu{font-size:13px;color:#6B7380;margin-bottom:32px}
.betsu{padding:72px 0 24px;border-top:1px solid #D8D1C3}
.betsu .lead{margin-bottom:40px}
.mihon.chiisai li{width:25%}
.logo-meishi{padding:56px 0 120px;border-top:1px solid #D8D1C3}
.logo-meishi a{margin-right:32px}
@media (max-width:767px){
 .shibori{margin:24px -22px 20px}.retsu{padding:0 22px}.retsu .na{width:72px}.retsu button{margin-right:22px}
 .mihon.chiisai li{width:100%}
 .betsu{padding:56px 0 16px}.logo-meishi{padding:40px 0 96px}
}
'''


def make_samples():
    r = '../'
    main = houjin_card(r) + ''.join(card(r, n, t, f, 'omise', c) for n, t, f, c in GYOSHU + FUNIKI)
    kinou = ''.join(card(r, n, t, f, 'omise', 'func') for n, t, f in KINOU)
    iro = ''.join(card(r, n, t, f, 'omise', 'func') for n, t, f in IRO)
    body = '''<main id="main" class="wrap">
 <section class="atama">
  <span class="soe">見本帳</span>
  <h1>お店と会社の見本</h1>
  <p class="lead">どの見本も、パソコンとスマホの両方の画面を並べています。押すと見本が開きます。どれも架空のお店です。写真のところには、お店で撮った写真が入ります。</p>
  <div class="shibori" id="shibori">
   <div class="retsu" data-retsu="kind"><span class="na">種類</span><button type="button" class="on" data-v="">すべて</button><button type="button" data-v="omise">お店</button><button type="button" data-v="kaisha">会社</button></div>
   <div class="retsu" data-retsu="cat"><span class="na">業種</span><button type="button" class="on" data-v="">すべて</button><button type="button" data-v="salon">サロン・美容</button><button type="button" data-v="food">飲食</button><button type="button" data-v="craft">職人・住まい</button><button type="button" data-v="school">教室・整体・医療</button></div>
  </div>
  <p class="kensu" id="kensu" aria-live="polite">%d 件</p>
 </section>
 <ul class="mihon" id="mihon-list">%s</ul>
 <section class="betsu"><span class="soe">機能の見本</span><h2 class="h2">部品・商品の見本</h2><p class="lead">動きのある部品や、ネットで売る商品ページを入れた見本です。どれも入れる・入れないを選べます。</p><ul class="mihon chiisai">%s</ul></section>
 <section class="betsu"><span class="soe">色の見本</span><h2 class="h2">色の組み合わせ</h2><p class="lead">同じ架空の造園屋さんを、6つの色で見比べられます。</p><ul class="mihon chiisai">%s</ul></section>
 <section class="logo-meishi"><span class="soe">ホームページと一緒に作れるもの</span><p><a class="yaji" href="{RR}samples/logo/index.html">ロゴの見本（6つ）</a><a class="yaji" href="{RR}samples/card/index.html">名刺の見本（2つ）</a></p></section>
</main>
''' % (1 + len(GYOSHU) + len(FUNIKI), main, kinou, iro)
    js = '''<script>
(function(){
  var list = document.getElementById('mihon-list'), kensu = document.getElementById('kensu'), box = document.getElementById('shibori');
  if (!list || !box) return;
  var f = {kind: '', cat: ''};
  function apply(){
    var lis = list.getElementsByTagName('li'), n = 0, i, ok, cats;
    for (i = 0; i < lis.length; i++) {
      cats = ' ' + lis[i].getAttribute('data-cat') + ' ';
      ok = (!f.kind || lis[i].getAttribute('data-kind') === f.kind) && (!f.cat || cats.indexOf(' ' + f.cat + ' ') >= 0);
      lis[i].className = ok ? '' : 'kakusu';
      if (ok) n++;
    }
    kensu.innerHTML = n ? n + ' 件' : '合う見本がありません。「すべて」に戻してください。';
  }
  var rows = box.querySelectorAll('[data-retsu]'), r, b;
  for (r = 0; r < rows.length; r++) {
    b = rows[r].getElementsByTagName('button');
    for (var j = 0; j < b.length; j++) {
      b[j].onclick = (function(row, btns, btn){ return function(){
        for (var k = 0; k < btns.length; k++) btns[k].className = '';
        btn.className = 'on';
        f[row.getAttribute('data-retsu')] = btn.getAttribute('data-v');
        apply();
      }; })(rows[r], b, b[j]);
    }
  }
})();
</script>
'''
    page('samples', '見本帳｜Lift-Off ホームページ制作', 'お店と会社のホームページの見本です。パソコンとスマホの両方の画面を並べています。どれも架空のお店です。',
         SAMPLES_CSS, body, js=js)


# ───────── 3. できること ─────────
DEKIRU_CSS = '''
.dk{display:flex;align-items:flex-start;justify-content:space-between;padding-bottom:120px}
.dk-l{width:50%}.dk-r{width:44%;padding-top:8px}
.dk .ichiran .tsuki{font-family:"Noto Sans JP",sans-serif;font-size:12px;letter-spacing:.12em;color:#6B7380;margin-left:12px}
.dk .ichiran p a{color:#18222E}
.musubi{margin-top:40px;font-family:"Shippori Mincho",serif;font-size:18px;letter-spacing:.06em;line-height:1.9}
.houjin{display:flex;justify-content:space-between;align-items:center}
.houjin-tx{width:40%}.houjin-ph{width:52%}
.houjin-tx .lead{margin-bottom:24px}
@media (max-width:767px){.dk{display:block;padding-bottom:88px}.dk-l,.dk-r{width:auto}.dk-r{margin-top:40px}.musubi{font-size:16px}
 .houjin{display:block}.houjin-tx,.houjin-ph{width:auto}.houjin-ph{margin-top:32px}}
'''
DEKIRU_ITEMS = [
    ('作る', '', 'お店の雰囲気に合わせてデザインします。スマホで見やすく、電話や予約にすぐつながる作りにします。'),
    ('見つけてもらう準備', '', '独自ドメイン、Googleの検索に登録する設定、お店の地図をサイトに載せるなど、公開時の基本の設定はひととおり行います。'),
    ('問い合わせを受ける', '', 'お問い合わせフォームやネット予約の受付をつけられます。予約は RESERVA かGoogleカレンダーで受け付けます。電話・LINEの予約ボタンは、ページの上・中ほど・いちばん下に置きます。'),
    ('ネットで予約を受ける', '予約カレンダー', 'お客さまはスマホで空いている時間を選んで予約。お店は営業日をスマホで入れるだけ。予約が入ると、お客さまとお店にメールが届きます（ご契約のお店 初期 {¥yoyaku_shoki}〜＋月 {¥yoyaku_getsu}・税込）。<a href="' + DEMO + '" target="_blank" rel="noopener">デモを試す（架空のお店）</a>'),
    ('直す・更新する', '公開したあとも', '営業日やメニュー、写真の入れ替えは、ひと言いただければこちらで。依頼には原則3営業日以内に対応します。定休日や臨時のお休みを入れた「○月の営業日」の表も、A4の印刷用データでお作りします（<a href="{R}ryokin/#tsuika">料金</a>）。'),
    ('Googleマップを整える・任せる', '', 'お店の説明・写真・営業時間・予約のリンクなど、最初の整備をします。そのあとは「地図をまかせる」（月{¥map_getsu}）か、まるごとプランで、投稿・口コミへの返事の下書き・数字のお知らせまで任せられます（<a href="{R}ryokin/">料金</a>）。'),
    ('ネットで売る', '商品ページ', 'お店の商品を5点まで載せて、「購入する」ボタンからSquare でお支払いいただけます。特定商取引法の表示もこちらで用意します（<a href="{RR}samples/shop/index.html">見本を見る</a>）。'),
    ('ロゴ・名刺・チラシ・メニュー表', '', 'ホームページと同じ色・言葉でそろえて作れます。印刷用のデータでお渡しします（<a href="{R}ryokin/#option">料金</a>）。'),
]


def make_dekiru():
    r = '../'
    items = ''.join('<li><span class="no">%02d</span><h2>%s%s</h2><p class="bun">%s</p></li>' % (
        i + 1, t, ('<span class="tsuki">%s</span>' % s) if s else '', p) for i, (t, s, p) in enumerate(DEKIRU_ITEMS))
    body = '''<main id="main">
 <div class="wrap">
 <section class="atama"><span class="soe">できること</span><h1>ネットまわりを、<br>まとめて引き受けます。</h1>
 <p class="lead">ホームページ係の担当者を一人雇うかわりに、外から手伝う形です。お店の仕事に集中していただけるよう、ネットまわりをまとめて引き受けます。</p></section>
 <div class="dk"><div class="dk-l"><ul class="ichiran">%s</ul><p class="musubi">作って終わりではなく、お店が続くかぎり、直す・更新するをくり返します。</p></div>
 <div class="dk-r">%s</div></div>
 </div>
 <section class="obi usu" id="houjin">
  <div class="wrap houjin">
   <div class="houjin-tx"><span class="soe">法人のみなさまへ</span><h2 class="h2">会社のホームページも<br>作れます</h2><p class="lead">会社案内・事業・実績・採用など、ページの多い会社のホームページも作れます。お知らせや実績は、管理画面から社内で書き足せます。料金はお問い合わせください。</p><a class="yaji" href="%s" target="_blank" rel="noopener">会社の見本を見る（架空の会社）</a></div>
   <div class="houjin-ph">%s</div>
  </div>
 </section>
</main>
''' % (items, kumi(r, 'houjin-pc-works.jpg', 'mihon/izakaya-sp.jpg', '見本の画面', 'パソコン：会社の実績のページ（架空）／スマホ：お店の見本（架空の居酒屋）'),
       HOUJIN, kumi(r, 'houjin-pc.jpg', 'houjin-sp.jpg', '会社の見本の画面', '会社の見本（架空の周防設備工業）'))
    page('dekiru', 'できること｜Lift-Off ホームページ制作', 'ホームページを作るところから、毎月の更新、Googleマップ、ネット予約、商品ページ、会社のホームページまで。',
         DEKIRU_CSS, body)


# ───────── 4. 料金 ─────────
RYOKIN_CSS = '''
.pl{display:flex;flex-wrap:wrap;justify-content:space-between;border-top:1px solid #18222E}
.pl>li{width:31%;padding-top:28px}
.pl>#price-houjin{width:100%;margin-top:40px;border-top:1px solid #D8D1C3}
.pl .na{font-size:12px;letter-spacing:.2em;color:#846A3C}
.pl h2{font-size:24px;margin:4px 0 6px}
.pl .muki{font-size:14px;color:#6B7380;margin-bottom:12px}
.pl .gaku{font-family:"Shippori Mincho",serif;font-size:34px;letter-spacing:.04em;line-height:1.4}
.pl .gaku small{font-family:"Noto Sans JP",sans-serif;font-size:13px;letter-spacing:.06em;margin-right:6px}
.pl .sho{font-size:14px;color:#6B7380;margin:4px 0 16px}
.pl dl{border-top:1px solid #D8D1C3;font-size:15px;line-height:1.8}
.pl dt{color:#6B7380;font-size:12px;letter-spacing:.12em;margin-top:14px}
.erabu{margin:40px 0 0;font-size:15px}
.erabu li{padding:4px 0}
.erabu li:before{content:"— ";color:#846A3C}
.bu{padding-top:96px}
.bu .h2{margin-bottom:16px}
.bu .lead{margin-bottom:32px}
.futari{display:flex;justify-content:space-between}
.futari>div{width:47%}
.chu li{font-size:13px;color:#6B7380;line-height:1.9;padding:6px 0;border-bottom:1px solid #D8D1C3}
.fukumu li{padding:10px 0;border-bottom:1px solid #D8D1C3;font-size:15px}
.ryokin-end{padding-bottom:120px}
.quiz{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;background:#FFFFFF;border:1px solid #D8D1C3;padding:28px 32px 22px;margin:0 0 56px}
.quiz-tx{width:34%}.quiz-tx .soe{margin-bottom:10px}.quiz-tx p{font-size:14px;line-height:1.9}
.quiz-q{width:60%}
.quiz-q li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;border-bottom:1px solid #D8D1C3;padding:8px 0}
.quiz-q .toi{font-family:"Shippori Mincho",serif;font-size:17px;letter-spacing:.06em;margin:6px 16px 6px 0}
.quiz-q .ch label{margin:4px 0 4px 8px}
.quiz-out{width:100%;font-size:15px;margin-top:12px;min-height:1.8em;text-align:right}
.quiz-out b{font-weight:500;color:#846A3C;margin-right:10px}
.ch label{display:inline-block;position:relative;cursor:pointer}
.ch input{position:absolute;left:0;top:0;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}
.ch span{display:block;border:1px solid #D8D1C3;background:#FFFFFF;padding:10px 16px;font-size:14px;line-height:22px;min-height:44px}
.ch input:checked+span{background:#18222E;border-color:#18222E;color:#F4F0E8}
.ch input:focus+span{outline:2px solid #A88A55;outline-offset:2px}
.pl .au{display:none;font-size:12px;letter-spacing:.14em;color:#846A3C;border:1px solid #A88A55;padding:0 8px;margin-left:10px;line-height:20px;vertical-align:1px}
.pl li.au-on .au{display:inline-block}
.pl li.au-on{box-shadow:inset 0 2px 0 #A88A55}
@media (max-width:767px){.pl{display:block}.pl>li{width:auto;padding:28px 0 8px}.pl>li+li{border-top:1px solid #D8D1C3;margin-top:28px}
 .pl .gaku{font-size:29px}.bu{padding-top:72px}.futari{display:block}.futari>div{width:auto}.futari>div+div{margin-top:40px}
 .hyo{font-size:14px}.ryokin-end{padding-bottom:96px}
 .quiz{display:block;padding:22px 18px 16px;margin-bottom:40px}.quiz-tx,.quiz-q{width:auto}.quiz-q{margin-top:8px}
 .quiz-q .toi{width:100%;margin-right:0}.quiz-q .ch label{margin:4px 8px 4px 0}.quiz-out{text-align:left}}
'''


RYOKIN_JS = '''<script>
// どのプランが合う？(12/23 3段):Googleマップも任せたい か 差しかえが月3回以上 → まるごと/月2回くらい → そだてる/ほとんどない → まもる。2つそろったら、その列に「合いそう」の印
(function(){
  var q = document.getElementById('quiz'), out = document.getElementById('quiz-out'); if (!q) return;
  var NAME = { mamoru: 'まもる', sodateru: 'そだてる', marugoto: 'まるごと' };
  function val(n){ var el = q.querySelector('input[name=' + n + ']:checked'); return el ? el.value : null; }
  function mark(k){
    var ids = ['price-mamoru', 'price-sodateru', 'price-marugoto'], i, li;
    for (i = 0; i < ids.length; i++) { li = document.getElementById(ids[i]); if (li) li.className = (k && ids[i] === 'price-' + k) ? 'au-on' : ''; }
  }
  q.addEventListener('change', function(){
    var a = val('q1'), b = val('q2'), n = (a ? 1 : 0) + (b ? 1 : 0);
    if (n < 2) { out.textContent = 'あと' + (2 - n) + 'つ'; mark(null); return; }
    var k = (a === '4' || b === 'yes') ? 'marugoto' : (a === '2' ? 'sodateru' : 'mamoru');
    mark(k);
    out.innerHTML = '<b>目安</b>' + NAME[k] + 'が合いそうです。相談で一緒に決めます。';
  });
})();
</script>'''


def make_ryokin():
    body = '''<main id="main" class="wrap">
 <section class="atama"><span class="soe">料金</span><h1>料金プラン</h1>
 <p class="lead">すべて税込です。お問い合わせフォームは、付けるお店だけ「フォームの管理」月{¥form_kanri}が月額に加わります。ドメイン（ホームページの住所）の代金は、お店からドメインの会社へ直接お支払いいただきます（年{¥domain_nen}前後〜）。</p></section>
 <div class="quiz" id="quiz"><div class="quiz-tx"><span class="soe">どのプランが合う？</span><p class="nezu">2つ答えると、合いそうなプランに印が付きます。目安です。相談で一緒に決めます。</p></div>
  <ol class="quiz-q">
   <li><span class="toi">写真や文の差しかえは月に何回くらい？</span><span class="ch"><label><input type="radio" name="q1" value="0"><span>ほとんどない</span></label><label><input type="radio" name="q1" value="2"><span>月2回くらい</span></label><label><input type="radio" name="q1" value="4"><span>月3回以上</span></label></span></li>
   <li><span class="toi">Googleマップの投稿も任せたい？</span><span class="ch"><label><input type="radio" name="q2" value="yes"><span>はい</span></label><label><input type="radio" name="q2" value="no"><span>いいえ</span></label></span></li>
  </ol>
  <p class="quiz-out" id="quiz-out" aria-live="polite"></p></div>
 <ul class="pl">
  <li id="price-mamoru"><span class="na">お店</span><span class="au">合いそう</span><h2>まもる</h2><p class="muki">作ったサイトを、きちんと動かし続ける</p><p class="gaku"><small>月額</small>{¥mamoru_getsu}</p><p class="sho">初期 {¥shoki}</p>
   <dl><dt>サイト</dt><dd>スマホで見やすい縦長の1ページ（お知らせ・ブログ、仕事の例のページ込み）</dd><dt>差しかえ</dt><dd>その都度 1回{¥koushin_tsuika}</dd><dt>検索の言葉と回数の確認</dt><dd>なし</dd><dt>Googleマップ</dt><dd>追加で任せられます（地図をまかせる 月{¥map_getsu}）</dd><dt>契約期間</dt><dd>縛りなし</dd></dl></li>
  <li id="price-sodateru"><span class="na">お店・おすすめ</span><span class="au">合いそう</span><h2>そだてる</h2><p class="muki">ときどき直して、見つけてもらいやすく</p><p class="gaku"><small>月額</small>{¥sodateru_getsu}</p><p class="sho">初期 {¥shoki}</p>
   <dl><dt>サイト</dt><dd>まもると同じ</dd><dt>差しかえ</dt><dd>月2回まで込み</dd><dt>検索の言葉と回数の確認</dt><dd>月1回（どんな言葉で何回見つけてもらえたか）</dd><dt>Googleマップ</dt><dd>追加で任せられます（地図をまかせる 月{¥map_getsu}）</dd><dt>契約期間</dt><dd>縛りなし</dd></dl></li>
  <li id="price-marugoto"><span class="na">お店</span><span class="au">合いそう</span><h2>まるごと</h2><p class="muki">ネットのことは、まるごと任せたい方に</p><p class="gaku"><small>月額</small>{¥marugoto_getsu}</p><p class="sho">初期 {¥shoki}</p>
   <dl><dt>サイト</dt><dd>まもると同じ</dd><dt>差しかえ</dt><dd>月4回まで込み</dd><dt>検索の言葉と回数の確認</dt><dd>月1回</dd><dt>Googleマップ</dt><dd>込み（お知らせの投稿 月4回、口コミへの返事の下書き、数字のお知らせ）</dd><dt>報告</dt><dd>月1回、まとめてお知らせ</dd><dt>契約期間</dt><dd>縛りなし</dd></dl></li>
  <li id="price-houjin"><span class="na">会社</span><h2>会社のホームページ</h2><p class="muki">ページの多い会社のホームページ</p><p class="gaku" style="font-size:24px">お問い合わせ</p><p class="sho">料金はお問い合わせください</p>
   <dl><dt>中身</dt><dd>会社案内・事業・実績・採用など</dd><dt>更新</dt><dd>お知らせや実績は、管理画面から社内で書き足せます</dd></dl></li>
 </ul>
 <ul class="erabu"><li>直すことが少ないなら、まもる</li><li>月に1〜2回は直したい・見つけてもらえているか知りたいなら、そだてる</li><li>Googleマップも一緒に任せたいなら、まるごと（そだてる＋地図をまかせるより、差しかえと報告が多くなります）</li><li>どのプランも、検索や地図での順位・お客さまの数はお約束できません。見つけてもらいやすくする手入れをします。</li></ul>

 <section class="bu" id="incl"><div class="futari">
  <div><span class="soe">初期費用</span><h2 class="h2">初期費用（{¥shoki}）に<br>含まれるもの</h2>
   <ul class="fukumu"><li>デザイン・文章の整え・ページづくり</li><li>スマホ・パソコンの両方で見やすく</li><li>お問い合わせフォームの設置（付けるお店だけ。管理は月{¥form_kanri}）</li><li>独自ドメインの取得と設定</li><li>Googleの検索に登録する設定</li><li>お店の地図をサイトに載せる</li><li>お知らせ・ブログと、仕事の例を載せる場所</li></ul>
   <p class="chiisa" style="margin-top:16px">公開したあとに作りや仕様を変えるときは、別にお見積もりします。</p>
   <p class="chiisa" style="margin-top:16px">ネット予約（RESERVA など）のつなぎこみもご相談ください。Googleマップのお店情報（説明文・写真・営業時間など）の最初の整備は別料金です（下の「ロゴ・名刺・チラシなどもお作りします」）。</p></div>
  <div id="total"><span class="soe">合計の目安</span><h2 class="h2">お支払いの合計の目安<br>（税込）</h2><p class="lead">初期費用と、公開してからの月額を足した金額です。</p>
   <table class="hyo"><thead><tr><th>プラン</th><th class="kin">1年使うと</th><th class="kin">2年使うと</th></tr></thead>
   <tbody><tr><td>まもる</td><td class="kin">{¥mamoru_1nen}</td><td class="kin">{¥mamoru_2nen}</td></tr><tr><td>そだてる</td><td class="kin">{¥sodateru_1nen}</td><td class="kin">{¥sodateru_2nen}</td></tr><tr><td>まるごと</td><td class="kin">{¥marugoto_1nen}</td><td class="kin">{¥marugoto_2nen}</td></tr></tbody></table></div>
 </div></section>

 <section class="bu" id="tsuika"><div class="futari">
  <div><span class="soe">追加</span><h2 class="h2">追加でお願いする場合</h2>
   <table class="hyo"><tbody><tr><td>差しかえ（まもる・回数をこえた分）</td><td class="kin">1回 {¥koushin_tsuika}</td></tr><tr><td>地図をまかせる（まもる・そだてるに足す）</td><td class="kin">月 {¥map_getsu}<br>1か月だけなら {¥map_ikkagetsu}</td></tr><tr><td>ページの追加</td><td class="kin">1ページ {¥page_tsuika}</td></tr><tr><td>毎月の営業日の表</td><td class="kin">最初の作成 {¥eigyoubi_hyo}<br>以後は月ごとに更新1回（{¥koushin_tsuika}）</td></tr></tbody></table>
   <p class="chiisa" style="margin-top:16px">差しかえ（更新）は、1回のご依頼（LINEなら1通分）でまとめていただいた変更を「1回」と数えます。地図をまかせるは、お知らせの投稿・口コミへの返事の下書き・数字のお知らせです（まるごとには込み）。ページの作り直しや新しい項目の追加など大きな変更は、別にご相談させてください。</p></div>
  <div id="pay"><span class="soe">お支払い</span><h2 class="h2">お支払い方法</h2>
   <table class="hyo"><tbody><tr><td>方法</td><td>お振込み（振込手数料はお店のご負担です）</td></tr><tr><td>初期費用</td><td>公開のときにご請求します</td></tr><tr><td>月額</td><td>公開の翌月分から、毎月末までにお振込みください</td></tr><tr><td>請求書</td><td>インボイス（適格請求書）に対応しています</td></tr></tbody></table>
   <p class="chiisa" style="margin-top:16px">紹介料などの仕組みはありません。</p></div>
 </div></section>

 <section class="bu ryokin-end" id="option"><span class="soe">あわせて作れるもの</span><h2 class="h2">ロゴ・名刺・チラシなどもお作りします（税込）</h2>
  <p class="lead">ホームページと同じロゴ・色・言葉でそろえて作ります。ホームページをご契約のお店は割引になります（右の列の金額）。</p>
  <table class="hyo"><thead><tr><th>内容</th><th class="kin">通常</th><th class="kin">ご契約のお店</th></tr></thead><tbody>
   <tr><td>ロゴ</td><td class="kin">{¥logo_tsujo}〜</td><td class="kin">{¥logo_keiyaku}〜</td></tr>
   <tr><td>名刺</td><td class="kin">{¥meishi_tsujo}〜</td><td class="kin">{¥meishi_keiyaku}〜</td></tr>
   <tr><td>チラシ（A4片面）</td><td class="kin">{¥chirashi_tsujo}〜</td><td class="kin">{¥chirashi_keiyaku}〜</td></tr>
   <tr><td>メニュー表（A4片面・アレルギー一覧つき）</td><td class="kin">{¥menu_tsujo}〜</td><td class="kin">{¥menu_keiyaku}〜</td></tr>
   <tr><td>Googleマップの最初の整備（口コミQRカード込み）</td><td class="kin">{¥gmap_tsujo}〜</td><td class="kin">{¥gmap_keiyaku}〜</td></tr>
   <tr><td>ホームページの動きの演出（1か所）</td><td class="kin">—</td><td class="kin">{¥ugoki_keiyaku}〜</td></tr>
   <tr><td>商品ページの追加（1ページ・商品5点まで）</td><td class="kin">—</td><td class="kin">{¥shohin_keiyaku}〜</td></tr>
   <tr><td>ネット予約（予約カレンダー）</td><td class="kin">—</td><td class="kin">初期 {¥yoyaku_shoki}〜<br>＋月 {¥yoyaku_getsu}</td></tr>
   <tr><td>お問い合わせフォームの管理（ご希望のお店）</td><td class="kin">—</td><td class="kin">月{¥form_kanri}</td></tr>
  </tbody></table>
  <ul class="chu" style="margin-top:24px">
   <li>どれも直しは2回まで含みます。</li>
   <li>ロゴは「メインのロゴ」と「小さい場所用」の2つで1組です。看板や印刷にも使えるデータでお渡しします。</li>
   <li>名刺・チラシ・メニュー表は印刷用のデータでお渡しします。印刷代は実費でお店のご負担です。</li>
   <li>メニュー表には、卵・乳・小麦など、表示が義務になっているアレルギーの一覧をつけます。中身はお店に確かめていただいてから仕上げます。料理や値段の入れかえは、更新1回（{¥koushin_tsuika}）でお受けします。</li>
   <li>Googleマップの整備は、口コミをお願いするQRカードのデータ込みです。カードだけのご依頼はお受けしていません。</li>
   <li>動きの演出は、お店のロゴや絵に合わせたオリジナルの動き（例：♡が光る）です。ホームページをご契約のお店だけのメニューです。ふつうの動き（ふわっと表示されるなど）は初期費用に含みます。</li>
   <li>商品ページは、「購入する」ボタンと特定商取引法の表示のページ込みです。ホームページをご契約のお店だけのメニューです。商品の追加・入れかえは更新1回です。6点以上や、配送・在庫の管理が要るときは、作る前に金額をお伝えします。</li>
   <li>ネット予約は、お客さまが空いている時間を選んで予約できるページです。予約が入ると、お客さまとお店にメールが届きます（お店のGmail から送ります）。ホームページをご契約のお店だけのメニューです。</li>
   <li>両面にするときや、載せるものが多いとき、写真の撮影がいるときは、作る前に金額をお伝えします。</li>
   <li>フォームの管理は、お問い合わせフォームを付けるお店だけの月額です。毎月の月額と一緒にご請求します。</li>
  </ul>
 </section>
</main>
'''
    page('ryokin', '料金｜Lift-Off ホームページ制作', '料金はすべて税込。まもる 月{¥mamoru_getsu}・そだてる 月{¥sodateru_getsu}・まるごと 月{¥marugoto_getsu}、初期費用 {¥shoki}。契約の縛りなし。',
         RYOKIN_CSS, body, js=RYOKIN_JS)


# ───────── 5. 流れと質問 ─────────
NAGARE_CSS = '''
.st{display:flex;flex-wrap:wrap;border-top:1px solid #D8D1C3}
.st li{width:33.333%;border-bottom:1px solid #D8D1C3;padding:24px 28px 24px 0}
.st .no{display:block;font-size:12px;letter-spacing:.2em;color:#846A3C}
.st h2{font-size:19px;margin:2px 0 4px}
.st h2 small{font-family:"Noto Sans JP",sans-serif;font-size:12px;letter-spacing:.1em;color:#6B7380;margin-left:10px}
.st p{font-size:14px;color:#6B7380;line-height:1.9}
.qa-wrap{display:flex;justify-content:space-between;align-items:flex-start}
.qa-h{width:30%}.qa-b{width:64%}
.qa h3{font-size:15px;font-family:"Noto Sans JP",sans-serif;letter-spacing:.16em;color:#846A3C;border-bottom:1px solid #18222E;padding:28px 0 10px}
.qa h3:first-child{padding-top:0}
.anshin{display:flex;flex-wrap:wrap;justify-content:space-between}
.anshin>div{width:47%;margin-bottom:56px}
.anshin h3{font-size:21px;margin-bottom:12px}
.anshin p,.anshin li{font-size:15px;color:#6B7380;line-height:1.95}
.anshin li{border-bottom:1px solid #D8D1C3;padding:10px 0}
.anshin li b{color:#18222E;margin-right:8px}
.anshin .kotoba{font-family:"Shippori Mincho",serif;color:#18222E;font-size:17px;line-height:2.1}
.onaji li{border-top:1px solid #D8D1C3;padding:20px 0}
.onaji h3{font-size:18px;margin-bottom:4px}
.onaji p{font-size:14px;color:#6B7380}
.onaji .tame{font-size:12px;color:#846A3C;letter-spacing:.06em}
@media (max-width:767px){.st li{width:100%;padding-right:0}.qa-wrap{display:block}.qa-h,.qa-b{width:auto}.qa-b{margin-top:24px}
 .anshin{display:block}.anshin>div{width:auto;margin-bottom:48px}}
'''
FAQ = [
    ('はじめる前に', [
        ('パソコンが使えなくても大丈夫ですか？', '大丈夫です。更新のご依頼はLINEや電話でひと言いただくだけで、作業はこちらで行います。'),
        ('どのくらいでできあがりますか？', '写真や載せる内容がそろってから公開まで、目安は2〜3週間です。見本を見ていただいてからの直しの回数などで前後します。'),
        ('写真がありません。撮ってもらえますか？', 'こちらでの撮影はしていませんが、スマホで撮った写真でも使えます。「横向きで多めに」など、撮り方のコツをお伝えします。'),
        ('すでにホームページがあります。作り直しもできますか？', 'できます。今のサイトの状態を見てからご提案しますので、まずはご相談ください。'),
        ('防府市以外でもお願いできますか？', '防府市を中心に、近くの地域もご相談ください。打ち合わせにうかがえる範囲かどうかをお伝えします。'),
    ]),
    ('お金と契約のこと', [
        ('途中でプランを変えられますか？', '変えられます。お申し出の翌月分から切りかわります。変える前に、金額をお伝えします。'),
        ('ドメイン代はいくらですか？', '年{¥domain_nen}前後からです（.com や .jp など、種類で変わります）。お店の名義で取り、ドメインの会社へお店から直接お支払いいただきます。取る手続きは、2回目の打ち合わせで一緒にします。更新の時期が近づいたら、こちらからお知らせします。'),
        ('支払いはどうすればいいですか？', '初期費用は公開のときにご請求します。月額は公開の翌月分から、毎月末までにお振込みください。振込手数料はお店のご負担です。'),
        ('やめるときはどうなりますか？', 'サイトのデータをすべてお渡しします。ドメイン（ホームページの住所）もお店の名義なので、そのまま使い続けられます（ドメイン代は、はじめからお店のお支払いです）。'),
    ]),
    ('あわせて頼めること', [
        ('Googleマップのお店情報も整えてもらえますか？', 'できます。説明文・写真・営業時間などの最初の整備は別料金で、ホームページをご契約のお店は{¥gmap_keiyaku}〜（通常{¥gmap_tsujo}〜・口コミQRカード込み）です。そのあとのお知らせの投稿・口コミへの返信文の下書き・数字のお知らせは「地図をまかせる」（月{¥map_getsu}・1か月だけなら{¥map_ikkagetsu}）で、まるごとプランには込みです（投稿は月4回）。順位はお約束できません。'),
        ('ロゴや名刺、チラシも作ってもらえますか？', 'できます。料金は「料金」の中の「<a href="{R}ryokin/#option">ロゴ・名刺・チラシなどもお作りします</a>」をご覧ください（ホームページをご契約のお店は割引があります）。メニュー表も作れます。ロゴはいくつか案をお見せして、選んでいただいてから仕上げます。ホームページ・Instagram・Googleマップ・名刺のロゴを同じ日にそろえて切りかえると、お店の印象がばらばらになりません。'),
        ('ネットで商品を売れますか？', 'できます。商品ページ1ページ・商品5点までで{¥shohin_keiyaku}〜（ホームページをご契約のお店）です。支払いはSquare のしくみで、手数料はお店からSquare へお支払いいただきます。売る物や点数をうかがって、作る前に金額をお伝えします。'),
        ('ネット予約もつけられますか？', 'つけられます。お客さまがスマホで空いている時間を選んで予約できるページを足します。お店は営業日をスマホで入れるだけです。料金は「料金」の中の<a href="{R}ryokin/#option">表</a>をご覧ください。<a href="' + DEMO + '" target="_blank" rel="noopener">架空のお店のデモ</a>で試せます。'),
    ]),
]
STEPS = [
    ('お問い合わせ', 'フォーム・電話・メール', 'フォーム・電話・メールから。選んで送るだけでも大丈夫です。'),
    ('1回目の打ち合わせ', 'お会いして', 'ご都合のよい場所で、載せたい内容やお好みのデザインをお聞きします。写真はお店で撮っていただきます（撮り方はお伝えします）。'),
    ('見本を作って確認', 'スマホで見られます', 'スマホで見られる見本をお送りします。気になるところをお伝えください。'),
    ('2回目の打ち合わせ', 'お会いして', 'ドメインやGoogleマップ、ネット予約など、お店の名義で作るものを一緒に作ります。'),
    ('公開', '', 'Googleへの登録などの設定をして、ネットに公開します。'),
    ('毎月の更新', 'ずっと続きます', '公開後も、変えたいことはひと言いただければこちらで直します。'),
]
ONAJI = [
    ('古いスマホでも崩れない', '新しいスマホでしか効かない書き方には、古いスマホ用の予備を付けています。公開の前に、画面の幅を変えて崩れがないか確かめます。', 'お手元のスマホやタブレットで開いてみてください'),
    ('言葉の途中で切れない', 'スマホのせまい画面でも、「ホーム／ページ」のように言葉の途中で改行されないよう、文の区切りを整えています。', 'スマホを横にしてみてください'),
    ('LINEで送るとカードが出る', 'URLをLINEやSNSで送ったときに、画像と説明のカードが出るようにしています。お店の雰囲気がひと目で伝わります。', 'このページのURLを、ご自分あてのLINEに送ってみてください'),
    ('押すとそのまま電話・予約', '電話番号は押すだけで電話がかけられます。ネット予約や地図にも、ボタンひとつで進めます。', 'スマホで、下の電話番号を押すと電話の画面が開きます'),
    ('お問い合わせはお店のメールへ', 'フォームから送られた内容は、お店のメールに直接届きます。こちらで預かることはありません。', 'このサイトのご相談のフォームも、同じしくみです'),
]


def make_nagare():
    steps = ''.join('<li><span class="no">%d</span><h2>%s%s</h2><p>%s</p></li>' % (
        i + 1, t, ('<small>%s</small>' % s) if s else '', p) for i, (t, s, p) in enumerate(STEPS))
    qa = ''
    for h, qs in FAQ:
        qa += '<h3>%s</h3>' % h + ''.join('<details><summary>%s</summary><p class="kotae bun">%s</p></details>' % q for q in qs)
    onaji = ''.join('<li><h3>%s</h3><p>%s</p><p class="tame">%s</p></li>' % o for o in ONAJI)
    body = '''<main id="main">
 <div class="wrap">
 <section class="atama"><span class="soe">作成の流れ</span><h1>お会いするのは2回、<br>公開まで2〜3週間。</h1>
 <p class="lead">お会いする打ち合わせは2回です。あいだはLINEや電話でのやりとりで進めます。写真や載せる内容がそろってから公開まで、目安は2〜3週間です。</p></section>
 <ol class="st" id="flow">%s</ol>
 </div>
 <section class="obi" id="faq"><div class="wrap qa-wrap">
  <div class="qa-h"><span class="soe">よくある質問</span><h2 class="h2">よくある質問</h2><p class="lead">質問を押すと答えが開きます。ここにない質問は、「こんなことできる？」だけでも大丈夫です。<a href="{R}soudan/" style="color:#18222E">無料相談</a>からどうぞ。</p></div>
  <div class="qa-b qa">%s</div>
 </div></section>
 <section class="obi usu" id="trust"><div class="wrap">
  <span class="soe">安心のために</span><h2 class="h2">安心してお任せいただくために</h2><p class="lead" style="margin-bottom:56px">約束していることや、データの扱い、担当する人のことです。</p>
  <div class="anshin">
   <div id="promise"><h3>お約束していること</h3><ul><li>「検索で1位」「必ずお客さんが増える」などの約束はしません。できることを正直にお伝えします。</li><li>お店のサイトに、効果を言い切る表現や大げさな言葉は使いません。</li><li>写真やお名前は、了承をいただいてから載せます。</li></ul></div>
   <div id="person"><h3>担当する人</h3><p>最初のご相談から毎月の更新まで、同じ1人が担当します。防府市を拠点にしている個人の事業者です。会社勤めを25年続けたあと独立し、ホームページの仕事をしています。話したことが担当者のあいだで伝わらない、ということはありません。</p>
    <ul style="margin-top:12px"><li>窓口は最後まで同じ人</li><li>打ち合わせはお会いして2回</li><li>インボイス登録済み</li></ul></div>
   <div id="data"><h3>データの管理</h3><p>ホームページはお店の大事な財産です。やめるときに困らないよう、最初からお店のものとして持っていただきます。</p>
    <p style="margin-top:16px;color:#18222E">お店の名義で作るもの<span class="chiisa">（最初からお店のものです。やめてもそのまま使えます）</span></p>
    <ul><li><b>ドメイン</b>ホームページの住所（〇〇.jp など）。代金もお店から直接お支払い</li><li><b>Googleマップのお店情報</b></li><li><b>ネット予約</b>RESERVA など</li><li><b>お問い合わせのメール</b>お店のメールに直接届きます</li></ul>
    <p style="margin-top:16px;color:#18222E">こちらで預かって管理するもの<span class="chiisa">（やめるときは一式をお渡しします。ほかの会社にも引き継げます）</span></p>
    <ul><li><b>ホームページのファイル</b>2か所に保管。変更の記録もすべて残すので、前の状態にも戻せます</li><li><b>いただいた写真</b>やめるときにお返しして、こちらの分は消します</li></ul>
    <p style="margin-top:12px">お店のお客さんの個人情報（お問い合わせ・予約）は、こちらでは持ちません。</p></div>
   <div id="name"><h3>Lift-Off という名前について</h3><p class="kotoba">飛行機は、飛び立つときに<br>いちばん大きな力を使います。<br>お店も同じで、始めるとき・<br>新しいことに踏み出すときに、<br>いちばん力がいります。<br>その「飛び立つとき」の<br>チカラになりたい。<br>そんな思いで名づけました。</p></div>
  </div>
  <div id="same" style="margin-top:24px"><h3 class="h3">このサイトも、同じ作りです</h3><p class="lead" style="margin-bottom:24px">見えにくいところですが、お店のホームページには、はじめから次のことを入れています。このサイトでそのまま試せます。</p>
   <ul class="onaji">%s</ul><p class="chiisa" style="margin-top:16px">ほかにも、画像は見るところまで来てから読み込むなど、表示が重くならないようにしています。</p></div>
 </div></section>
</main>
''' % (steps, qa, onaji)
    page('nagare', '作成の流れとよくある質問｜Lift-Off ホームページ制作', 'お会いする打ち合わせは2回、公開まで目安2〜3週間。よくある質問と、安心してお任せいただくための約束。',
         NAGARE_CSS, body)


# ───────── 6. ご相談 ─────────
SOUDAN_CSS = '''
.sd{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:120px}
.sd-l{width:58%}.sd-r{width:34%}
.fm{border-top:1px solid #18222E}
.fm .row{border-bottom:1px solid #D8D1C3;padding:20px 0;border-left:0;border-right:0;border-top:0;min-width:0}
.fm .row legend,.fm .row>label{display:block;font-size:14px;letter-spacing:.1em;margin-bottom:10px;padding:0}
.fm .row legend{float:left;width:100%}
.fm .row legend+*{clear:left}
.fm small{color:#846A3C;margin-left:8px;font-size:12px}
.fm input[type=text],.fm input[type=tel],.fm input[type=email],.fm textarea{display:block;width:100%;height:52px;background:#FFFFFF;border:1px solid #D8D1C3;border-radius:2px;padding:12px 14px;font-family:inherit;font-size:16px;color:#18222E}
.fm textarea{height:120px;line-height:1.8}
.ch label{display:inline-block;position:relative;margin:0 8px 8px 0;cursor:pointer}
.ch input{position:absolute;left:0;top:0;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}
.ch span{display:block;border:1px solid #D8D1C3;background:#FFFFFF;padding:10px 16px;font-size:14px;line-height:22px;min-height:44px}
.ch input:checked+span{background:#18222E;border-color:#18222E;color:#F4F0E8}
.ch input:focus+span{outline:2px solid #A88A55;outline-offset:2px}
.fm .tsuki{font-size:13px;color:#6B7380;margin-top:6px}
.fm .okuru{margin-top:28px}
.fm .okuru .btn{min-width:240px}
.fm .note{font-size:13px;color:#9A3B2E;margin-top:12px;min-height:1em}
.fm .chiisa{margin-top:10px}
.meet{border-left:1px solid #A88A55;padding-left:18px;margin:4px 0}
.sent{display:none;border-top:1px solid #18222E;padding:40px 0}
.sent.on{display:block}
.sent h2{font-size:24px;margin-bottom:8px}
.sd-r h2{font-size:18px;margin-bottom:6px}
.sd-r .tel{font-family:"Shippori Mincho",serif;font-size:30px;letter-spacing:.06em;text-decoration:none}
.sd-r p{font-size:14px;color:#6B7380}
.sd-r ul{border-top:1px solid #D8D1C3;margin-top:24px;padding-top:14px;font-size:14px}
.sd-r li{padding:4px 0}
.sd-r li:before{content:"— ";color:#846A3C}
.sd-r dl{border-top:1px solid #D8D1C3;margin-top:24px;font-size:14px}
.sd-r dt{font-size:12px;letter-spacing:.12em;color:#6B7380;margin-top:12px}
.sd-r .ato{margin-top:24px;font-size:14px;color:#6B7380}
.irai{border-top:1px solid #D8D1C3}
.irai-in{display:flex;justify-content:space-between;align-items:flex-start}
.irai-l{width:40%}.irai-r{width:52%}
.irai .mail-ko{font-size:13px;color:#6B7380;margin-top:16px}
.atarashii li{border-top:1px solid #D8D1C3;padding:14px 0;font-size:14px;color:#6B7380}
.atarashii b{display:block;color:#18222E;font-size:15px}
@media (max-width:767px){.sd{display:block;padding-bottom:96px}.sd-l,.sd-r{width:auto}.sd-r{margin-top:48px}
 .fm .okuru .btn{display:block;width:100%}
 .irai-in{display:block}.irai-l,.irai-r{width:auto}.irai-r{margin-top:32px}}
'''


def chips(name, items, kind='checkbox'):
    return ''.join('<label><input type="%s" name="%s" value="%s"><span>%s</span></label>' % (
        kind, name, html.escape(v), html.escape(v)) for v in items)


def make_soudan():
    body = '''<main id="main">
 <div class="wrap">
 <section class="atama" id="form-top"><span class="soe">ご相談</span><h1>無料相談のお申し込み</h1>
 <p class="lead">ご相談・お見積もりは無料です。「こんなことできる？」だけでもお気軽にどうぞ。下の項目を選ぶだけ・1分ほど。文を考えなくても大丈夫です。送るページの中で送信が終わります。メールの画面は開きません。</p></section>
 <div class="sd">
  <div class="sd-l">
  <form id="form" class="fm" action="" method="POST" novalidate>
   <div class="row"><label for="f-name">お名前<small>必須</small></label><input type="text" id="f-name" name="name" autocomplete="name"></div>
   <div class="row"><label for="f-shop">お店・会社の名前<small>なくても可</small></label><input type="text" id="f-shop" name="shop" autocomplete="organization"></div>
   <div class="row"><label for="f-tel">お電話番号<small>どちらか必須</small></label><input type="tel" id="f-tel" name="tel" autocomplete="tel"></div>
   <div class="row"><label for="f-email">メールアドレス<small>電話がなければ</small></label><input type="email" id="f-email" name="email" autocomplete="email"></div>
   <fieldset class="row ch"><legend>ご相談のしかた<small>必須</small></legend>%(how)s</fieldset>
   <div class="meet" id="meet" hidden>
    <fieldset class="row ch"><legend>いつごろがよいですか<small>いくつでも</small></legend>%(when)s</fieldset>
    <fieldset class="row ch"><legend>曜日<small>いくつでも</small></legend>%(day)s</fieldset>
    <fieldset class="row ch"><legend>時間<small>いくつでも</small></legend>%(time)s</fieldset>
    <fieldset class="row ch"><legend>会う場所</legend>%(place)s<p class="tsuki">日にちと場所は、こちらから折り返して決めます。うかがえるのは、防府市とその周辺の平日 10:00〜16:00 です。</p></fieldset>
   </div>
   <fieldset class="row ch"><legend>気になること<small>必須・いくつでも</small></legend>%(about)s</fieldset>
   <div class="row"><label for="f-msg">ほかに伝えたいこと<small>なくても可</small></label><textarea id="f-msg" name="message"></textarea></div>
   <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
   <div class="okuru"><button type="submit" class="btn btn-shu">この内容で送る</button><p class="note" id="formnote" role="alert"></p>
   <p class="chiisa">送ると、このページに「送りました」と出ます。メールの画面は開きません。いただいた内容は、ご相談への返事のためだけに使います。</p></div>
  </form>
  <div class="sent" id="sent" role="status"><h2>送りました。</h2><p class="nezu">こちらから連絡します。ありがとうございます。</p></div>
  </div>
  <div class="sd-r">
   <h2>お電話でも</h2><a class="tel" href="%(telh)s">%(tel)s</a><p>受付時間　平日 10:00〜16:00</p>
   <p style="margin-top:8px">フォーム・メールはいつでも送れます。お電話は作業中で出られないことがあります。その場合は、折り返しお電話します。</p>
   <p style="margin-top:8px">メール：<a href="mailto:%(mail)s">%(mail)s</a></p>
   <p class="ato">こちらから連絡して、会う日と場所を決めます。ご都合のよい場所へうかがいます（お店・カフェなど）。お店のことをうかがって、合いそうなプランと金額をお伝えします。決めるのはそのあとで。ご家族と相談してからでもかまいません。</p>
   <ul><li>その場で決めなくて大丈夫です</li><li>無理におすすめしません</li><li>お断りいただいても、こちらから何度も連絡しません</li></ul>
   <dl><dt>屋号</dt><dd>Lift-Off（リフトオフ）</dd><dt>所在地</dt><dd>山口県防府市</dd><dt>対応地域</dt><dd>防府市とその周辺</dd></dl>
  </div>
 </div>
 </div>
 <section class="obi usu irai" id="irai"><div class="wrap irai-in">
  <div class="irai-l"><span class="soe">ご契約中のお店へ</span><h2 class="h2">修正のご依頼</h2><p class="lead">直したい所を選んで「メールを作る」を押すと、内容の入ったメールの画面が開きます。そのまま送信してください。</p>
   <p class="mail-ko">メールが開かないときは <a href="mailto:%(mail)s">%(mail)s</a> へ。件名は『ホームページの修正のご依頼』、本文の1行目に『お店：〇〇』と書いてください。</p>
   <p class="mail-ko">ご依頼には原則3営業日以内に対応します。回数は月の回数の中で数えます。</p>
   <ul class="atarashii" style="margin-top:32px"><li><b>最近できるようになったこと：商品ページ（ネットで売る）</b>1ページ・商品5点までの商品ページを作れるようになりました。「購入する」ボタン付きで、支払いはSquare のしくみです。</li><li><b>動きの演出</b>お店のロゴや絵に合わせたオリジナルの動きを、1か所から付けられます。</li><li><b>ロゴ・名刺・チラシ</b>ホームページと同じ色・言葉でそろえて作れます。印刷用のデータでお渡しします。<a href="{R}ryokin/#option" style="color:#18222E">料金の表</a></li></ul></div>
  <div class="irai-r"><form id="irai-form" class="fm" action="" method="POST" novalidate>
   <div class="row"><label for="irai-shop">お店の名前<small>必須</small></label><input type="text" id="irai-shop" name="shop"></div>
   <fieldset class="row ch"><legend>直したい所<small>いくつでも</small></legend>%(what)s</fieldset>
   <div class="row"><label for="irai-note-in">ひと言<small>自由に</small></label><textarea id="irai-note-in" name="note"></textarea><p class="tsuki">写真があるときは、次に開くメールに付けて送ってください。</p></div>
   <div class="okuru"><button type="submit" class="btn btn-shu">メールを作る</button><p class="note" id="irai-note" role="alert"></p></div>
  </form></div>
 </div></section>
</main>
''' % dict(how=chips('how', ['会って話したい', 'まずは連絡のやりとりで', '電話で話したい'], 'radio'),
           when=chips('when', ['今週', '来週', '再来週より先', 'いつでも']),
           day=chips('day', ['月', '火', '水', '木', '金']),
           time=chips('time', ['午前（10〜12時）', '午後（13〜16時）']),
           place=chips('place', ['お店に来てほしい', 'お店の近くのカフェなど', 'どこでもよい'], 'radio'),
           about=chips('about', ['ホームページを新しく作りたい', '今のホームページを直したい', '更新をまかせたい', 'ネット予約をつけたい', 'Googleマップを整えたい', 'ロゴ・名刺・チラシ・メニュー表', '料金を知りたい', '伐採・草刈りの相談', 'まだ決めていない・話を聞きたい']),
           what=chips('what', ['お休み・営業時間', 'メニュー・料金', '写真', '文の直し', 'そのほか']),
           tel=TEL, telh=TELH, mail=MAIL)
    js = '''<script>
// 相談フォーム:今のトップと同じ Formspree のフォーム(liftoff.358@gmail.com に届く)にページの中から送る。メールの画面は開かない
var FORMSPREE_ID = "xrpeekdb";
(function(){
  var form = document.getElementById('form'); if (!form) return;
  var note = document.getElementById('formnote'), sent = document.getElementById('sent'), meet = document.getElementById('meet');
  var btn = form.querySelector('button[type=submit]');
  var LABEL = {name:'お名前', shop:'お店・会社', tel:'お電話番号', email:'メールアドレス', how:'ご相談のしかた', when:'いつごろ', day:'曜日', time:'時間', place:'会う場所', about:'気になること', message:'ほかに伝えたいこと'};
  function checked(name){ var els = form.querySelectorAll('input[name=' + name + ']'); for (var i = 0; i < els.length; i++) if (els[i].checked) return true; return false; }
  function remain(){
    var n = 0;
    if (!form.name.value.replace(/\\s/g, '')) n++;
    if (!form.tel.value.replace(/\\s/g, '') && !form.email.value.replace(/\\s/g, '')) n++;
    if (!checked('how')) n++;
    if (!checked('about')) n++;
    return n;
  }
  function showMeet(){ var h = form.querySelector('input[name=how]:checked'); meet.hidden = !h || h.value !== '会って話したい'; }
  form.addEventListener('change', showMeet);
  // 下の帯の「伐採・草刈りのご相談」から来たら、その項目に印を付けておく
  if (/[?&]about=batsu/.test(location.search || '')) { var b = form.querySelector('input[value="伐採・草刈りの相談"]'); if (b) b.checked = true; }
  showMeet();
  function collect(){
    var v = {}, order = [], i, el;
    for (i = 0; i < form.elements.length; i++) {
      el = form.elements[i]; if (!el.name || el.name === '_gotcha' || el.type === 'submit') continue;
      if (!(el.name in v)) { v[el.name] = []; order.push(el.name); }
      if ((el.type === 'checkbox' || el.type === 'radio') && !el.checked) continue;
      if (el.value) v[el.name].push(el.value);
    }
    if (!v.how || v.how.join('') !== '会って話したい') { delete v.when; delete v.day; delete v.time; delete v.place; }
    var fd = new FormData();
    for (var j = 0; j < order.length; j++) { var k = order[j]; if (!(k in v)) continue; fd.append(LABEL[k] || k, v[k].join('、')); }
    fd.append('_gotcha', form._gotcha.value);
    return fd;
  }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    if (remain() > 0) { note.textContent = '必須の項目（お名前・お電話番号かメールアドレス・ご相談のしかた・気になること）を入れてから送ってください。'; return; }
    btn.disabled = true; btn.textContent = '送信中…';
    var xhr = new XMLHttpRequest();
    xhr.open('POST', 'https://formspree.io/f/' + FORMSPREE_ID, true);
    xhr.setRequestHeader('Accept', 'application/json');
    xhr.onreadystatechange = function(){
      if (xhr.readyState !== 4) return;
      if (xhr.status >= 200 && xhr.status < 300) { form.style.display = 'none'; sent.className = 'sent on'; try { sent.scrollIntoView(); } catch (err) {} }
      else { btn.disabled = false; btn.textContent = 'この内容で送る'; note.textContent = 'うまく送れませんでした。お電話（090-1189-6726）か、メール（liftoff.358@gmail.com）でご連絡ください。'; }
    };
    xhr.send(collect());
  });
})();
// 修正のご依頼:選んだ内容とひと言の入ったメールを開く(今のトップと同じ宛先・件名。?shop=〇〇 があれば店名の欄に入れる)
(function(){
  var form = document.getElementById('irai-form'); if (!form) return;
  var MAIL = 'liftoff.358@gmail.com', SUBJECT_HEAD = 'ホームページの修正のご依頼';
  var shop = document.getElementById('irai-shop'), note = document.getElementById('irai-note');
  var m = /[?&]shop=([^&#]+)/.exec(location.search || '');
  if (m) { var k = ''; try { k = decodeURIComponent(m[1].replace(/\\+/g, ' ')); } catch (err) { k = ''; }
    k = k.replace(/[\\x00-\\x1f<>"'`\\\\]/g, '').replace(/^\\s+|\\s+$/g, ''); if (k.length > 40) k = ''; shop.value = k; }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    var name = shop.value.replace(/^\\s+|\\s+$/g, '');
    if (!name) { note.textContent = 'お店の名前を入れてください。'; return; }
    note.textContent = '';
    var what = [], els = form.querySelectorAll('input[name=what]'), i;
    for (i = 0; i < els.length; i++) if (els[i].checked) what.push(els[i].value);
    var t = document.getElementById('irai-note-in').value.replace(/^\\s+|\\s+$/g, '');
    var body = 'お店：' + name + '\\n直したい所：' + (what.length ? what.join('、') : '（未選択）') + '\\nひと言：' + (t || '（なし）') + '\\n\\n写真があるときは、このメールに付けて送ってください。';
    location.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent(SUBJECT_HEAD) + '&body=' + encodeURIComponent(body);
  });
})();
</script>
'''
    page('soudan', '無料相談のお申し込み｜Lift-Off ホームページ制作', 'ご相談・お見積もりは無料です。選ぶだけ・1分ほど。お電話 090-1189-6726(平日 10:00〜16:00)でも。',
         SOUDAN_CSS, body, obi=False, js=js)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if OUT is None:
        sys.exit(__doc__ + '\n→ --out v9 か --honban のどちらかを付けてください')
    make_top(); make_samples(); make_dekiru(); make_ryokin(); make_nagare(); make_soudan()
    # 文の折り返し(BudouX の <wbr>)をかける。v9 は今まで make_v9.py のあとに wbr.py をかけていたのと同じ
    import wbr
    out = {k: wbr.add_wbr(v)[0].encode('utf-8') for k, v in FILES.items()}
    out[OUT + 'kimari.css'] = open(os.path.join(HERE, 'jisha_kimari.css'), 'rb').read()

    # ① 画像がそろっているか(見本は samples_list.json の全部の -pc.jpg・-sp.jpg。ページが使う画像も)
    need = set(USED_IMG) | {'mihon/%s-%s.jpg' % (d['dir'], k) for d in SL for k in ('pc', 'sp')}
    need |= {'logo-liftoff-20261114.png', 'logo-liftoff-white-20261114.png'}
    if HONBAN: need.add(OG_IMG)
    miss = sorted(n for n in need if not os.path.exists(os.path.join(ROOT, OUT, 'img', n)))
    if miss:
        print('⚠️ 画像がありません(何も書かずに止まりました):')
        for n in miss: print('   ', os.path.join(OUT, 'img', n))
        if any(n.startswith('mihon/') for n in miss):
            print('   → 見本の画像は  python3 tools/mihon/shoot_mihon.py %s名前  で撮る(名前を付けないと全部)' % ('' if HONBAN else '--out %s ' % OUT.rstrip('/')))
        sys.exit(1)

    # ② 安全弁(5番):前にこの道具で書いたあとに手で直されたファイルは上書きしない。指紋は jisha_hash.json(根からの道 → sha256)
    rec = json.load(open(HASH_FILE, encoding='utf-8')) if os.path.exists(HASH_FILE) else {}
    rec = {k: v for k, v in rec.items() if not k.startswith('_')}
    naoshi = []
    for rel, body in out.items():
        f = os.path.join(ROOT, rel)
        if not os.path.exists(f): continue
        now = sha(open(f, 'rb').read())
        if now == sha(body) or now == rec.get(rel): continue  # 同じ中身か、前に書いたまま
        naoshi.append(rel + ('' if rel in rec else '(この道具で書いた記録なし)'))
    if naoshi and '--uwagaki' not in sys.argv:
        print('⚠️ 次のファイルが、この道具の作るものと違い、前にこの道具で書いたままでもありません(手で直された・別の道具が作った)。上書きすると消えるので止まりました:')
        for n in naoshi: print('   ', n)
        print('   → 直しを tools/mihon/make_jisha.py(文)・jisha_ryokin.json(料金)・samples_list.json(見本)・jisha_kimari.css(見た目)に写してから、もう一度。')
        print('   → 消えてよいと分かっているときだけ --uwagaki を付けると上書きします(本番への最初の切りかえでは index.html と samples/index.html がこれに当たる)。')
        sys.exit(1)

    # ③ 書く
    n_new = 0
    for rel, body in out.items():
        f = os.path.join(ROOT, rel)
        old = open(f, 'rb').read() if os.path.exists(f) else None
        if old != body:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, 'wb').write(body); n_new += 1
            print('書いた:', rel)
        rec[rel] = sha(body)
    rec = dict([('_説明', 'make_jisha.py が書いたファイルの指紋(根からの道 → sha256)。安全弁(手で直されていたら止まる)と push_small.sh の例外に使う。手で直さない')] + sorted(rec.items()))
    open(HASH_FILE, 'w', encoding='utf-8').write(json.dumps(rec, ensure_ascii=False, indent=1) + '\n')
    print('できた:%s(%d ファイル・変わったのは %d)。見本 %d・料金は jisha_ryokin.json から' % (OUT or '本番(/)', len(out), n_new, len(SL)))


if __name__ == '__main__':
    main()
