#!/usr/bin/env python3
"""さわる最初の画面（tools/sawaru.py・2026/12/9）の検査
使い方: python3 tools/test_sawaru.py
  1. 欄（aki・kokuban・maeato）が無い site.json では出ない。"sawaru": false でも出ない（欄なしと 1 字も同じ。版の印だけ除く）
  2. 美容室＋aki の時間 → 「今日の空き」の札と時間のボタン（書いた時間だけ）。時間も予約のページも無ければ札を出さない
  3. 飲食＋kokuban → 黒板（名前と値段のそろったものだけ）。"kokuban": true で menus に値段が無ければ出さない
  4. 工務店＋maeato → 前後の見比べ。写真のファイルが無ければ出さない
  5. "sample": true で「見本」の札。JS は var・function だけ（const・let・=> を使わない）
合格：全部 OK"""
import json, os, re, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import sawaru
from PIL import Image

ok = True
def check(cond, msg):
    global ok
    print(('OK ' if cond else 'NG ') + msg)
    ok = ok and cond

def build(c, imgs=('images/hero.jpg', 'images/m1.jpg')):
    d = tempfile.mkdtemp(prefix='sawaru_')
    os.makedirs(os.path.join(d, 'images'))
    for i in imgs: Image.new('RGB', (400, 300), (120, 110, 100)).save(os.path.join(d, i))
    p = os.path.join(d, 'site.json'); json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(here, 'make_site.py'), p, d], capture_output=True, text=True)
    if r.returncode: print(r.stdout[-800:], r.stderr[-800:])
    build.last = d
    return open(os.path.join(d, 'index.html'), encoding='utf-8').read().replace('<wbr>', ''), r.stdout  # 折り返しの印は除いて調べる

strip = lambda s: re.sub(r'道具の版 [^）\s]+', '道具の版 X', s)
base = {"slug": "t", "style": "v2", "name": "テストの店", "kind": "美容室｜どこか", "業種": "美容室", "catch": "一言", "lead": "文",
        "tel": "0000-00-0000", "line_url": "https://line.me/R/ti/p/@example", "sec_photos": False,
        "hero": {"image": "images/hero.jpg", "alt": "席"},
        "menus": [{"id": "cut", "name": "カット", "text": "文", "image": "images/m1.jpg"}]}
cp = lambda **k: dict(json.loads(json.dumps(base)), **k)

# 1
s0, _ = build(cp())
check('st-' not in re.sub(r'<style>.*?</style>', '', s0, flags=re.S) and 'さわる最初の画面' not in s0, '1 欄が無ければ出ない')
s1, _ = build(cp(aki={"times": ["10:00"], "date": "2026-12-10"}, sawaru=False))
check(strip(s1) == strip(s0), '1 "sawaru": false なら欄なしと同じ')
# 2
s, _ = build(cp(aki={"times": ["10:00", "13:30"], "date": "2026-12-10"}))
check('class="hero st st-aki"' in s and s.count('class="st-slot"') == 2 and '12月10日（木）の空き' in s, '2 美容室：札と書いた時間 2 つ・日にちの札')
check('見本' not in re.sub(r'<style>.*?</style>|<script>.*?</script>', '', s, flags=re.S).replace('st-fuda-mihon', ''), '2 sample が無ければ「見本」を出さない')
s, out = build(cp(aki={"times": []}))
check('st-aki' not in re.sub(r'<style>.*?</style>', '', s, flags=re.S) and '⚠️ aki' in out, '2 時間も予約のページも無ければ札を出さない（⚠️）')
s, _ = build(cp(aki=True, reserve_url='https://example.com/r'))
check('class="st-fuda-btn" href="https://example.com/r"' in s, '2 "aki": true は予約のページへ')
# 2-2 埋まり（taken）を書けば予約表の形（12/10 本人「本物らしく」）
s, _ = build(cp(aki={"times": ["10:00", "13:30"], "taken": ["11:00", "12:00", "10:00", "9時"], "date": "2026-12-10"}))
body = re.sub(r'<style>.*?</style>|<script>.*?</script>', '', s, flags=re.S)
check(s.count('class="st-slot"') == 2 and body.count('class="st-full"') == 2 and body.index('>10:00<') < body.index('>11:00<') < body.index('>13:30<'), '2-2 予約表：空き2・埋まり2（空きと同じ時間・形の違う時間は出さない）を時間の順に')
check('class="st-dots"' in body and '<b>10</b>' in body and '残り</u><span class="st-n">2</span>枠' in body, '2-2 札に空きの点・暦の日にち・残り枠')
s, _ = build(cp(aki={"times": ["10:00"], "date": "2026-12-10"}))
check('st-full' not in re.sub(r'<style>.*?</style>', '', s, flags=re.S) and 'class="st-dots"' not in s, '2-2 埋まりを書かなければ空きだけ（点も出さない）')
# 2-3 12/11 今日の空き A1（本人が触って決めた）：写真に重ねない帯・吹き出し・取り消し・申し込みの言い方
s, out = build(cp(aki={"times": ["10:00", "13:30"], "taken": ["11:00"], "date": "2026-12-10", "kata": "obi"}, line_id="@example"))
body = re.sub(r'<style>.*?</style>|<script>.*?</script>', '', s, flags=re.S)
check('st-aki2 ak-k-obi' in body and 'ak-band' in body and 'id="ak-name"' in body and 'st-fuda-btn' not in body and 'id="ak-log"' in body and 'id="ak-redo"' in body, '2-3 A1：帯・吹き出しの欄・名前の欄・選びなおす')
band = body[body.index('class="ak-band"'):body.index('id="ak-redo"')]
check('LINEで予約を申し込む' in band and '空きは目安です' in band and 'LINEで予約する<' not in band, '2-3 A1：「LINEで予約を申し込む」「空きは目安です」')
check('予約のお申し込みです' in s and 'お返事が届いたら予約完了です' in s and '空いています。' not in s, '2-3 A1：送る文の頭・送ったあとのお店の吹き出し・「空いています」と言い切らない')
check("aria-pressed') === 'true'" in s and 'unchoose' in s, '2-3 A1：もう一度押すと取り消し')
# 2-4 12/11 いたずら対策（竹）：ページから何も送らない（○×は site.json の手の書きかえだけ）・同じ端末は1日1回・名前の形
s, out = build(cp(aki={"times": ["10:00", "13:30"], "taken": ["11:00"], "date": "2026-12-10", "kata": "obi"}, line_id="@example"))
check(not re.search(r'fetch\(|XMLHttpRequest|sendBeacon|\.submit\(|WebSocket', sawaru.AKI2_JS) and '<form' not in s[s.index('id="ak"'):s.index('id="ak-redo"')], '2-4 ページから何も送らない（申し込みは LINE からだけ・×は自動で変わらない）')
body = re.sub(r'<style>.*?</style>|<script>.*?</script>', '', s, flags=re.S)
check(body.count('class="ak-slot"') == 2 and body.count('class="ak-full"') == 1, '2-4 ○×は site.json に書いたとおり（空き2・埋まり1）')
check('id="ak-sumi"' in s and "'ak-sumi:'" in s and 'localStorage.setItem' in s and '!sample' in s and 'if (locked) return' in s, '2-4 同じ端末は「申し込み済み」で時間を選べない（見本はその場だけ）')
check("window.open(u, '_blank')" in s and 'go.href =' not in s and 'maxlength="40"' in s, '2-4 名前が通るまで LINE の下書きにしない（長押しで飛ばせない）・長い貼りつけも注意を出す')
check(s.count('try {') >= 2 and 'catch (er) {}' in s, '2-4 端末の記録は try で包む（使えない端末でも止まらない）')
import shutil
if shutil.which('node'):
    js = sawaru.AKI2_JS; i = js.index('function half('); j = js.index('function noName')
    cases = {'山田': '', 'やまだ はなこ': '', 'Yamada': '', 'ﾔﾏﾀﾞ': '', '': 'お名前を入れてください', '   ': 'お名前を入れてください', '!!!???': 'お名前を文字で入れてください',
             '１２３': 'お名前を文字で入れてください', 'あ' * 21: 'お名前は20文字までで入れてください', 'http://x.jp': 'お名前にURLやメールアドレスは入れられません',
             'www.example': 'お名前にURLやメールアドレスは入れられません', 'a@b': 'お名前にURLやメールアドレスは入れられません', 'yamada.com': 'お名前にURLやメールアドレスは入れられません', '佐々木': '', 'ｈｔｔｐｓ：／／ｅｖｉｌ．ｃｏｍ': 'お名前にURLやメールアドレスは入れられません', 'ａ＠ｂｃ': 'お名前にURLやメールアドレスは入れられません', 'evil。com': 'お名前にURLやメールアドレスは入れられません', 'evil . com': 'お名前にURLやメールアドレスは入れられません', 'yamada.shop': 'お名前にURLやメールアドレスは入れられません', 't.co/abc': 'お名前にURLやメールアドレスは入れられません', '!!!!!!!あ': 'お名前を文字で入れてください', '😀😀a': 'お名前を文字で入れてください', '김민준': '', 'Иван': '', '𠮷田': '', 'José': '', 'ＹＡＭＡＤＡ': '', '山田 花子': '', 'ｶ・ｲ': '', 'ーーーー': 'お名前を文字で入れてください', '.....あ': 'お名前を文字で入れてください', '---あ': 'お名前を文字で入れてください', "O'Brien": '', 'Jean-Luc': '', 'T.Yamada': '', 'スズキ ユーコ': ''}
    prog = js[i:j] + '\nvar C=' + json.dumps(cases, ensure_ascii=False) + ';var bad=[];for(var k in C){if(badName(k)!==C[k])bad.push(k+"=>"+badName(k));}console.log(JSON.stringify(bad));'
    r = subprocess.run(['node', '-e', prog], capture_output=True, text=True)
    check(r.stdout.strip() == '[]', '2-4 名前の形（空・記号だけ・数字だけ・21字・URL・メールを止め、ふつうの名前は通す）' + (' ' + r.stdout + r.stderr if r.stdout.strip() != '[]' else ''))
else:
    print('（node が無いので名前の形の動きは見ていない）')
for kt in ('fuda', 'talk'):
    s, out = build(cp(aki={"times": ["10:00"], "date": "2026-12-10", "kata": kt}))
    check('ak-k-obi' in s and '⚠️ aki：kata の ' + kt in out, '2-3 外した kata ' + kt + ' は ⚠️ で A1')
s, out = build(cp(aki={"times": ["10:00"], "date": "2026-12-10", "kata": "hoka"}))
check('⚠️ aki：kata' in out and 'st-fuda-btn' in s, '2-3 kata がおかしければ ⚠️ で前の札')
# 3
food = dict(kind='定食屋｜どこか', 業種='カフェ')
s, _ = build(cp(kokuban={"items": [{"name": "定食", "price": "900円"}, {"name": "珈琲", "price": "500円"}, {"name": "値段なし"}], "sample": True}, **food))
check('st-kokuban' in s and len(re.findall(r'class="k1-pg( on)?"', s)) == 2 and '見本の値段' in s and 'k1-lb' in s, '3 飲食：卓上の黒板（K1）に名前と値段のそろった 2 枚・見本の札・置き場所は左下')
# 3-2 12/11 K1：品ごとの写真（メニューの写真）・置き場所（pos）・写真の見せる所（focus）
mk = [{"id": "a", "name": "定食", "price": "900円", "image": "images/m1.jpg", "text": "文"}, {"id": "b", "name": "珈琲", "price": "500円", "image": "images/m2.jpg", "text": "文"}]
s, out = build(cp(menus=mk, kokuban={"items": [{"name": "定食", "price": "900円"}, {"name": "珈琲", "price": "500円", "focus": "30% 60%"}], "pos": "右上"}, **food), imgs=('images/hero.jpg', 'images/m1.jpg', 'images/m2.jpg'))
check('k1-p-rt' in s and s.count('class="k1-ph') == 2 and 'src="images/m2.jpg"' in s and 'object-position:30% 60%' in s, '3-2 品ごとの写真が黒板と一緒に変わる・置き場所 右上・focus')
s, out = build(cp(kokuban={"items": [{"name": "定食", "price": "900円"}], "pos": "まんなか"}, **food))
check('k1-p-lb' in s and '⚠️ kokuban：pos' in out and 'k1-one' in s, '3-2 pos がおかしければ ⚠️ で左下・写真が1枚なら写真は変えない')
check(os.path.exists(os.path.join(build.last, 'images/st-kokuban.jpg')) and os.path.exists(os.path.join(build.last, 'images/st-wood.jpg')), '3-2 黒板の面・木の縁の画像を images/ へ写す')
s, out = build(cp(kokuban=True, **food))
check('st-kokuban' not in re.sub(r'<style>.*?</style>', '', s, flags=re.S) and '⚠️ kokuban' in out, '3 menus に値段が無ければ黒板を出さない')
# 4
kouji = dict(kind='工務店｜どこか', 業種='工務店')
ma = {"before": {"image": "images/b.jpg"}, "after": {"image": "images/a.jpg"}}
s, _ = build(cp(maeato=ma, **kouji), imgs=('images/hero.jpg', 'images/m1.jpg', 'images/b.jpg', 'images/a.jpg'))
check('st-maeato' in s and 'id="st-range"' in s and '>直す前</button>' in s, '4 工務店：前後の見比べ（つまみとボタン）')
s, out = build(cp(maeato=ma, **kouji))
check('st-maeato' not in re.sub(r'<style>.*?</style>', '', s, flags=re.S) and '⚠️ maeato' in out, '4 写真のファイルが無ければ出さない')
# 5
js = ''.join(sawaru.JS.values()) + sawaru.AKI2_JS
check(not re.search(r'\b(const|let)\s|=>|async\s', js), '5 JS は var・function だけ')
print('合格' if ok else '不合格')
sys.exit(0 if ok else 1)
