#!/usr/bin/env python3
"""自社サイト(7ページ+見本帳)を作る道具  2026/12/7 システム開発・2026/12/29 作り直し(HP-1229-03「赤ペン」。前の版は v10/)
この道具は仕組み(頭・メニュー・下の帯・カード・安全弁)だけ。文(見出し・説明)は jisha_naka.py(6ページ)と jisha_shigoto.py(仕事改善)。料金は jisha_ryokin.json、見本の一覧は samples_list.json が元(どちらも同じフォルダ)。
見た目の決まりは jisha_kimari.css(書き出し先の kimari.css に写す)。

使い方(どちらか1つを必ず付ける):
  python3 tools/mihon/make_jisha.py --out v9     … 見比べ用 v9/ に書く(今までどおり)
  python3 tools/mihon/make_jisha.py --honban     … 本番の住所(/・/samples/・/dekiru/・/ryokin/・/nagare/・/soudan/・/shigoto/)に書く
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
from urllib.parse import urljoin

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
CARD_V = 10
OG_IMG = 'og-20261231.jpg' if HONBAN else 'og-20261114.jpg'  # 2026/12/29 の作り直しで新しい画像に(shoot_jisha_og.py)。--out は前の画像のまま
CF_ANALYTICS = """<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "b06c475a618149c5a4266a7eeb4775e7"}'></script><!-- End Cloudflare Web Analytics -->"""

PAGES = [  # (キー, 住所, メニューの名前)
    ('top', '', 'ホーム'), ('samples', 'samples/', '見本'), ('dekiru', 'dekiru/', 'できること'),
    ('ryokin', 'ryokin/', '料金'), ('nagare', 'nagare/', '流れと質問'), ('soudan', 'soudan/', 'ご相談'),
    ('shigoto', 'shigoto/', '仕事改善のお手伝い')]
NAV = PAGES[:6]  # メニューに出すページ。会社向けの shigoto は出さない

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
    RYOKIN['_%s_map' % _k] = RYOKIN[_k + '_getsu'] + RYOKIN['map_getsu']
    RYOKIN['_%s_map_1nen' % _k] = RYOKIN['shoki'] + RYOKIN['_%s_map' % _k] * 12
    RYOKIN['_%s_map_3kai' % _k] = RYOKIN['_%s_map' % _k] + RYOKIN['koushin_tsuika']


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


KENSAKU = ('top', 'dekiru', 'ryokin', 'nagare', 'soudan', 'shigoto')  # 検索に出すページ(2027/1/1 本人「b」=今の住所のまま検索に出す)。足したら sitemap.xml にも足す

GOOGLE_KAKUNIN = 'Zw5mMQFAO6UiX3_KfZESjPco7e34kwwHQ6Bf-gaVjqw'  # Google Search Console の持ち主の確認(トップだけ。消すと登録が外れる。2027/1/1)


def robots_tag(key):
    """本番の6ページだけ検索に出す。見本帳(架空のお店)・見比べ用 v9 は検索に出さない"""
    kaku = '<meta name="google-site-verification" content="%s">\n' % GOOGLE_KAKUNIN if HONBAN and key == 'top' else ''
    return kaku if HONBAN and key in KENSAKU else '<meta name="robots" content="noindex">\n'


def head(key, r, title, desc, css):
    url = SITE + OUT + dict((k, p) for k, p, _ in PAGES)[key]
    return '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(utsuri)s<title>%(title)s</title>
<meta name="description" content="%(desc)s">
%(robots)s<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
%(card)s
<meta property="og:image" content="%(site)simg/%(og)s">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="%(rr)simg/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="%(rr)simg/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+JP:wght@400;500&amp;family=Klee+One&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="%(r)skimari.css">
<style>
body{word-break:keep-all;overflow-wrap:anywhere;line-break:strict}
%(css)s
</style>
</head>
<body>
<a class="skip" href="#main">本文へ</a>
''' % dict(title=title, desc=desc, robots=robots_tag(key), card=card_tags(key, url), site=SITE, og=OG_IMG, r=r, rr=r + UP, css=css.strip(),
           utsuri=utsuri_js() if HONBAN and key == 'top' else '')


def header(key, r):
    img = '<img src="%simg/logo-liftoff-20261114.png" alt="Lift-Off ホームページ制作" width="243" height="168">' % (r + UP)
    if key == 'shigoto':  # 会社向けの1ページ:お店向けのメニューは出さない。ロゴも押せない
        return '<header class="hd"><div class="wrap hd-in"><span class="logo">%s</span><a class="hd-tel" href="%s">%s</a></div></header>\n' % (img.replace(' ホームページ制作', ''), TELH, TEL)
    ima = lambda k: ' class="ima" aria-current="page"' if k == key else ''
    links = ''.join('<a href="%s%s"%s>%s</a>' % (r, p, ima(k), n) for k, p, n in NAV[1:])
    sp = ''.join('<a href="%s%s"%s>%s</a>' % (r, p or ('' if r else './'), ima(k), n) for k, p, n in NAV)
    return ('<header class="hd"><div class="wrap hd-in"><a class="logo" href="%s">%s</a>'
            '<nav class="gnav" aria-label="ページの一覧">%s</nav><button class="menu" id="menu-btn" type="button" aria-expanded="false" aria-controls="spnav">メニュー</button></div>'
            '<nav class="spnav" id="spnav" aria-label="メニュー">%s</nav></header>\n') % (r or './', img, links, sp)


def soudan_obi(r, hitokoto):
    """ページの終わりの相談。hitokoto=赤い字のひと言(お店の人が言いそうなこと。お客さんの声ではない)"""
    return """<section class="soudan-obi">
 <div class="wrap naka">
  <div><p class="aka">「%s」</p><h2 class="h2">その一言から、どうぞ。</h2>
  <p class="lead">ご相談・お見積もりは無料です。その場で決めなくて大丈夫です。</p></div>
  <div class="r"><a class="btn btn-shu" href="%ssoudan/">ご相談のページへ</a><p class="tel">お電話でも　<a href="%s">%s</a><br><span class="chiisa">平日 10:00〜16:00</span></p></div>
 </div>
</section>
""" % (hitokoto, r, TELH, TEL)


def footer(key, r):
    kaisha = key == 'shigoto'
    nav = '' if kaisha else '<nav class="ft-nav" aria-label="ページの一覧（下）">%s</nav>' % ''.join('<a href="%s%s">%s</a>' % (r, p or ('' if r else './'), n) for k, p, n in NAV)
    logo = '<img src="%simg/logo-liftoff-white-20261114.png" alt="Lift-Off" width="243" height="168" loading="lazy">' % (r + UP)
    s = """<footer class="ft">
 <div class="wrap">
  <div class="ft-in">
   <div class="ft-l">%s<p>%s</p>%s</div>
   <div class="ft-r">
    <p><a class="tel" href="%s">%s</a><br>受付　平日 10:00〜16:00<br><a href="mailto:%s">%s</a></p>%s
   </div>
  </div>
  <p class="shita">© Lift-Off　山口県防府市<a href="%sprivacy/">プライバシーポリシー</a>%s</p>
 </div>
</footer>
""" % ('<span class="logo">%s</span>' % logo if kaisha else '<a class="logo" href="%s">%s</a>' % (r or './', logo),
       '仕事改善のお手伝い' if kaisha else 'お店のホームページ制作と更新', nav, TELH, TEL, MAIL, MAIL,
       '' if kaisha else '\n    <a class="irai" href="%ssoudan/#irai">ご契約中のお店：修正のご依頼</a>' % r, r + UP,
       '' if kaisha else '<a href="%sshigoto/">会社の仕事改善のお手伝い</a>' % r)  # 12/30 HP-1230-01:会社向けのページへの入口を下の欄に1行(秘書の仮決め)
    if not kaisha:
        s += """<script>
(function(){
  var b = document.getElementById('menu-btn'), n = document.getElementById('spnav');
  if (!b || !n) return;
  function f(o){ n.className = o ? 'spnav on' : 'spnav'; b.setAttribute('aria-expanded', o ? 'true' : 'false'); b.innerHTML = o ? '閉じる' : 'メニュー'; }
  b.onclick = function(){ f(n.className.indexOf('on') < 0); };
  document.addEventListener('keydown', function(e){ if ((e.key === 'Escape' || e.keyCode === 27) && n.className.indexOf('on') >= 0) { f(false); b.focus(); } });
})();
</script>
"""
    return s


def page(key, title, desc, css, body, r='../', obi='', js=''):
    """obi=ページの終わりの相談に出す赤い字のひと言。空なら相談の帯を出さない"""
    s = head(key, r, title, desc, css) + header(key, r) + body.replace('{RR}', r + UP).replace('{R}', r)
    if obi:
        s += soudan_obi(r, obi)
    s += footer(key, r) + js + (CF_ANALYTICS + '\n' if HONBAN else '') + '</body>\n</html>\n'
    FILES[OUT + dict((k, p) for k, p, _ in PAGES)[key] + 'index.html'] = yen(s)


# ───────── 見本の一覧(samples_list.json から。組ごとに (住所, 名前, 雰囲気, 業種の分け方)) ─────────
GYOSHU = kumi_of('gyoshu')
FUNIKI = kumi_of('funiki')
KINOU = [x[:3] for x in kumi_of('kinou')]
IRO = [x[:3] for x in kumi_of('iro')]


def card(r, name, title, funiki, cat=''):
    href = '%ssamples/%s/index.html' % (r + UP, name)
    return ('<li data-cat="%s"><a href="%s">%s<span class="mei">%s</span><span class="gyo">%s</span></a></li>' % (
        cat, href, kumi(r, 'mihon/%s-pc.jpg' % name, 'mihon/%s-sp.jpg' % name, '見本「%s」の画面' % title), title, funiki))


def houjin_card(r):
    return ('<li data-cat="kaisha"><a href="%s" target="_blank" rel="noopener">%s<span class="mei">会社のホームページ</span><span class="gyo">事業・実績・採用・お知らせ</span></a></li>' % (
        HOUJIN, kumi(r, 'houjin-pc.jpg', 'houjin-sp.jpg', '会社の見本「株式会社周防設備工業」の画面')))


# ───────── 7ページの中身(文・形・動き)は jisha_naka.py と jisha_shigoto.py ─────────
def make_shigoto():
    # 会社向けの1ページ(2026/12/29 HP-1229-02・03)。お店向けのメニュー・料金は出さない。ほかのページからは下の欄の1行だけでつなぐ(12/30 HP-1230-01)
    import jisha_shigoto as g
    USED_IMG.update(g.IMGS)
    page('shigoto', g.TITLE, g.DESC, g.CSS, g.BODY.replace('%TELH%', TELH).replace('%TEL%', TEL), obi='', js=g.JS)


KENSA_HI = '2026年12月30日'  # トップの「確かめたこと」の日付。ページを直して検査(リンク・幅・写真・電話)を全部やり直したら、この日付も直す


def kazoeru():
    """トップの「確かめたこと」の数を、できたページから数えて入れる(行き先・写真は重ねて数えない)"""
    link, img, tel = set(), set(), 0
    for rel, s in FILES.items():
        base = 'http://x/' + rel
        s = re.sub(r'<script.*?</script>', '', s, flags=re.S)  # プログラムの中の書きかけの住所は数えない
        for h in re.findall(r'<a [^>]*?href="([^"]+)"', s):
            if not re.match(r'mailto:|tel:', h): link.add(urljoin(base, h).replace('index.html', ''))
        img |= {urljoin(base, x) for x in re.findall(r'<img [^>]*?src="([^"]+)"', s) + re.findall(r'url\("([^"]+)"\)', s)}
        tel += len(re.findall('href="' + TELH, s))
    top = OUT + 'index.html'
    for k, v in (('HI', KENSA_HI), ('PAGE', len(FILES)), ('LINK', len(link)), ('IMG', len(img)), ('TEL', tel)): FILES[top] = FILES[top].replace('%K_' + k + '%', str(v))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if OUT is None:
        sys.exit(__doc__ + '\n→ --out v9 か --honban のどちらかを付けてください')
    import jisha_naka as n
    m = sys.modules[__name__]
    for f in (n.make_top, n.make_samples, n.make_dekiru, n.make_ryokin, n.make_nagare, n.make_soudan): f(m)
    make_shigoto(); kazoeru()
    # 文の折り返し(BudouX の <wbr>)をかける。v9 は今まで make_v9.py のあとに wbr.py をかけていたのと同じ
    import wbr
    out = {k: wbr.add_wbr(v)[0].replace('ひと<wbr>言', 'ひと言').encode('utf-8') for k, v in FILES.items()}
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
        print('   → 直しを tools/mihon/jisha_naka.py・jisha_shigoto.py(文)・jisha_ryokin.json(料金)・samples_list.json(見本)・jisha_kimari.css(見た目)に写してから、もう一度。')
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
