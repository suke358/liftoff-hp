#!/usr/bin/env python3
# フォームの送り先(予約フォームの受け口。2026/12/5 j20261204-uketsuke-tsukuru)のテスト。python3 tools/test_uketsuke_form.py
# 竹のフォームと松の予約カレンダーが、site.json の form の "uketsuke" で受け口の /f/お店の印 に送る/受け口の住所が空なら今までどおり「準備中」/endpoint(前の Formspree)が先
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser('~/仕事管理/成果物/2026-12-04/システム開発/お店の型_竹松の中身/見本/松/site.json')
ng = 0
def check(ok, name):
    global ng
    print(('OK ' if ok else 'NG ') + name); ng += 0 if ok else 1
def build(plan, form, url, page='access.html'):
    c = json.load(open(SRC, encoding='utf-8')); c['page_plan'] = plan; c['parts']['form'] = form
    if plan is None: c.pop('page_plan')
    d = tempfile.mkdtemp(prefix='uk_'); shutil.copytree(os.path.join(os.path.dirname(SRC), 'images'), os.path.join(d, 'images')); p = os.path.join(d, 'site.json'); json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ); env.pop('LIFTOFF_UKETSUKE_URL', None)
    if url is not None: env['LIFTOFF_UKETSUKE_URL'] = url  # None=何も渡さない(本番の住所)/''=空(準備中)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'make_site.py'), p, d], capture_output=True, text=True, env=env)
    return open(os.path.join(d, page), encoding='utf-8').read(), r.stdout
U = 'https://uketsuke-test.example.workers.dev'
h, o = build('take', {'uketsuke': 'yururi-test'}, U)
check('action="' + U + '/f/yururi-test"' in h and '<h3>届きました</h3>' in h, '竹:受け口へ送る・送ったら「届きました」')
h, o = build('matsu', {'uketsuke': 'yururi-test'}, U)
check('id="rform"' in h and 'data-endpoint="' + U + '/f/yururi-test"' in h and 'method="POST"' in h and 'name="_gotcha"' in h, '松:予約カレンダーも受け口へ(ふつうの送信の予備・落とし穴の欄つき)')
check('<h3>届きました</h3>' in h and 'cal-err' in h, '松:送ったら「届きました」・名前と連絡先が空なら知らせる')
h, o = build('matsu', {'uketsuke': 'yururi-test'}, '')
check('data-endpoint=""' in h and 'method="POST"' not in h and '準備中' in h and '送り先がまだありません' in o, '松:受け口の住所が空なら今までどおり「準備中」と ⚠️')
h, o = build('take', {'endpoint': 'https://formspree.io/f/xxxx', 'uketsuke': 'yururi-test'}, U)
check('action="https://formspree.io/f/xxxx"' in h, 'endpoint(前の Formspree)を書いたお店はそちらが先')
h, o = build('take', {'uketsuke': 'Yururi_Test'}, U)
check('action=""' in h and '英小文字' in o, 'お店の印の形がちがえば送らず ⚠️')
h, o = build('take', {'uketsuke': 'yururi-test'}, None)
check('action="https://uketsuke.liftoff-uketsuke.workers.dev/f/yururi-test"' in h, '何も渡さなければ本番の受け口へ(竹)')
h, o = build(None, {'uketsuke': 'yururi-test'}, None, 'index.html')
check('/f/yururi-test' not in h and 'id="form"' not in h and '梅（page_plan なし）には予約フォームを付けません' in o, '梅:form が残っていてもフォームは付けず ⚠️(本人 12/4)')
# 松の予約カレンダーを本物の空きにつなぐ(2026/12/7 j20261205-matsu-calendar)
h, o = build('matsu', {'uketsuke': 'yururi-test'}, U)
check('data-api="' + U + '/api/cal/yururi-test"' in h and 'name="_date"' in h and 'name="_time"' in h and 'data-lead-live=' in h, '松:受け口につないだら空きの住所(/api/cal/お店の印)と日にち・時間の欄が付く')
check('ご予約を受け付けました' in h and 'calGet(' in h and 'xhr.status === 409' in h, '松:選んだ時間でご予約・うまっていたらその場で知らせる(409)')
import re as _re
_lead = h.find('class="form-lead"'); _js = h.find('読みこんでいます', _lead)
check(_lead > 0 and 0 < _js - _lead < 600 and '&quot;' not in h[_lead:_js], '松:読みこみ中の字は説明文のすぐあとで出す(古い「折り返し」を一瞬見せない・12/7 本人)')
check('type="text" name="ご連絡先"' in h and "f.querySelectorAll('input')" in h and 'メールアドレスを入れると、ご予約の確認メールが届きます' in h.replace('<wbr>', ''), '松:連絡先の欄でメールを見分けて「確認のメールをお送りします」を出す(type なしの欄で出なかった・12/7 別の目)')
hi, o = build('matsu', {'uketsuke': 'yururi-test'}, U, 'index.html')
# 5番:営業時間・定休日の字を予約カレンダーとつなぐ(2026/12/7 本人決定)
ha, o = build('matsu', {'uketsuke': 'yururi-test'}, U, 'access.html')
check('class="cal-hrs" data-k="hours" data-api="' + U + '/api/cal/yururi-test"' in ha and 'data-k="off"' in ha and 'j.usual.hours' in ha and 'くわしくは予約カレンダーで' in ha, '松:店舗情報の営業時間・定休日に印。受け口の usual で差しかえ(ばらばらなら「くわしくは予約カレンダーで」)')
check("'1回 ' + j.len + '分です。'" in h, '松:予約のページに「1回 ◯分」(5番 ア)')
check("l.getAttribute('data-lead-old')" in h, '松:読みこみ中の字に変わっていても「予約」を元の説明文で見分ける(1回◯分・ご予約を受け付けました が出なかった・12/7 店主役)')
check('class="mcal" data-cal=' in hi and 'data-api="' + U + '/api/cal/yururi-test"' in hi, '松:トップの2週間のカレンダーも空きを読む')
h, o = build('matsu', {'uketsuke': 'yururi-test', 'calendar': False}, U)
check('data-api=""' in h and 'type="hidden" name="_date"' not in h, '松:"calendar": false のお店は今までどおり(希望を送る→折り返し)')
h, o = build('matsu', {'endpoint': 'https://formspree.io/f/xxxx', 'uketsuke': 'yururi-test'}, U)
check('data-api=""' in h, '松:Formspree のお店は空きを読まない')
h, o = build('matsu', {'uketsuke': 'yururi-test'}, '')
check('data-api=""' in h and 'type="hidden" name="_date"' not in h, '松:受け口の住所が空なら空きも読まない')
h, o = build('take', {'uketsuke': 'yururi-test'}, U)
check('data-api' not in h and '_date' not in h and 'calGet' not in h and 'cal-hrs' not in h, '竹:予約カレンダーの空きは付かない(竹はフォームのまま)')
print('合格' if not ng else '不合格 ' + str(ng))
sys.exit(1 if ng else 0)
