#!/usr/bin/env python3
"""想永の通し（2026/11/30 本物のフォーム・本人6/10）で見つかった直しの検査
使い方: python3 tools/test_inshoku_talk.py
  1. 飲食（v2）：メニューのカードに「〜で相談」を出さない／フォームは「ご予約・貸し切りのお問い合わせ」（ご用件・人数）／入口がフォームだけなら見出しは「ご予約・お問い合わせ」
  2. 飲食（v2）：電話か LINE があればフォームを出さない（"food_form": true で出す）
  3. classic の飲食・v2 の飲食でないお店は今までどおり（カードの相談・フォームの題）
  4. 素材一覧.md で「使わない」とした写真は選ばない（カフェの cafe_hero.jpg）
  5. form_to_site：電話も LINE も無いと分かる言葉で止まる（終わりの番号 1）・店名の前に (案) を付けない・種類の言葉で schema_type
  6. form_a5：仲間「美容室」「ネイル・まつげ」はサロンとして読む
  7. talk_to_csv：トークの答え → A5 の CSV → form_to_site で、フォームの答えと同じ site.json
合格：全部 OK"""
import json, os, re, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import make_site as ms, form_to_site as fts, form_a5

ok = True
def check(cond, msg):
    global ok
    print(('OK ' if cond else 'NG ') + msg); ok = ok and cond

def build(c):
    d = tempfile.mkdtemp(prefix='inshoku_')
    p = os.path.join(d, 'site.json'); json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(here, 'make_site.py'), p, d], capture_output=True, text=True)
    if r.returncode: print(r.stdout[-600:], r.stderr[-600:])
    return open(os.path.join(d, 'index.html'), encoding='utf-8').read(), r.stdout

M = [{'id': f'm{i}', 'name': n, 'price': '500円〜'} for i, n in enumerate(['コーヒー', 'ランチ', 'ケーキ'], 1)]
base = {'slug': 'shiken', 'name': '試験カフェ', 'address': '山口県防府市', 'area': '山口県防府市', 'kind': 'カフェ｜防府市', '業種': 'カフェ',
        'menus': M, 'catch': '試験', 'lead': 'ためし', 'reserve_title': 'ご予約', 'parts': {'form': {'endpoint': ''}}, 'entry_order': ['form']}
cards = lambda s: re.findall(r'<article class="card".*?</article>', s, re.S)

# 1
s, _ = build(dict(base, style='v2'))
check(not any('ask-line' in x for x in cards(s)), '1 飲食 v2：メニューのカードに相談のボタンなし')
check('ご予約・貸し切りのお問い合わせ' in s and '<legend>ご用件' in s and '<legend>人数</legend>' in s, '1 飲食 v2：フォームはご予約・貸し切り（ご用件・人数）')
check('<h2>ご予約・お問い合わせ</h2>' in s and '<h2>ご予約</h2>' not in s, '1 飲食 v2：入口がフォームだけなら見出しは「ご予約・お問い合わせ」')
check(not any(n in s for n in ms.stock_banned_names()), '4 「使わない」写真は選ばない（' + '・'.join(sorted(ms.stock_banned_names() & {'cafe_hero.jpg'})) + '）')
# 2
s, out = build(dict(base, style='v2', tel='0835-00-0000'))
check('id="form"' not in s and 'フォームは出しません' in out, '2 飲食 v2：電話があればフォームを出さない')
s, _ = build(dict(base, style='v2', tel='0835-00-0000', food_form=True))
check('id="form"' in s, '2 "food_form": true なら出す')
# 3
s, _ = build(dict(base, tel='0835-00-0000'))
check(any('ask-line' in x for x in cards(s)) and 'ご相談フォーム' in s, '3 classic の飲食は今までどおり（カードの相談・ご相談フォーム）')
s, _ = build(dict(base, style='v2', kind='ネイルサロン｜防府市', 業種='ネイル', tel='0835-00-0000'))
check(any('ask-line' in x for x in cards(s)) and 'ご予約フォーム' in s and 'ご相談フォーム' not in s, '3 v2 のサロンはカードの入口を残し、フォームは「ご予約フォーム」（2026/12/01 整備の箱66）')
check(not ms.is_inshoku({'kind': 'バーバー｜防府市'}) and ms.is_inshoku({'業種': '居酒屋'}), '3 バーバー（床屋）は飲食にしない')
# 5
d = tempfile.mkdtemp(prefix='fts_')
csvp = os.path.join(d, 'a.csv')
head = ['タイムスタンプ', 'お店はどの仲間ですか？', 'お店の名前', 'お店の住所', '【飲食】お店の種類', '答えをホームページ作りに使ってよいですか？']
open(csvp, 'w', encoding='utf-8').write(','.join(head) + '\n' + ','.join(['x', '飲食', '試験カフェ', '山口県防府市1', 'カフェ', '同意する']) + '\n')
r = subprocess.run([sys.executable, os.path.join(here, 'form_to_site.py'), csvp, d], capture_output=True, text=True)
c = json.load(open(os.path.join(d, 'site.json'), encoding='utf-8'))
check(r.returncode == 1 and '電話番号も LINE もありません' in r.stdout and not os.path.exists(os.path.join(d, 'index.html')), '5 電話も LINE も無い → 分かる言葉で止まる（1）')
check(c['catch'] == '試験カフェ', '5 決め文句なし → 店名に (案) を付けない')
check(c['schema_type'] == 'Restaurant' and fts.schema_of('美容室')[0] == 'HairSalon' and fts.schema_of('ネイルサロン')[0] == 'BeautySalon', '5 種類の言葉で schema_type（カフェ・美容室・ネイル）')
# 6
o, _ = form_a5.convert({'お店はどの仲間ですか？': '美容室', 'お店の種類': ''})
check(o['02'] == '美容室' and 'ご来店' in o['28'], '6 仲間「美容室」→ サロンとして読み、種類は美容室')
o, memo = form_a5.convert({'お店はどの仲間ですか？': 'ネイル・まつげ', 'お店の種類': 'まつげサロン'})
check(o['02'] == 'まつげサロン', '6 仲間「ネイル・まつげ」→ 種類の答えのまま')
# 7
talk = '相談\n1. カフェ\n2. 試験カフェ・防府市\n①\n2. 試験カフェ 山口県防府市1\n3. 0835-00-0000・1\n4. 10時〜20時・月と木が休み\n5. 1,2\n②\n1. ランチ：1200\n2. 2\n3. 1\n4. 1\n5. 1\n③\n1,2 / 2 / 1 / 1,3（3は「はい。」） / 2\n'
tp = os.path.join(d, 'talk.txt'); open(tp, 'w', encoding='utf-8').write(talk)
r = subprocess.run([sys.executable, os.path.join(here, 'talk_to_csv.py'), tp, os.path.join(d, 't.csv')], capture_output=True, text=True)
qs, ans, _ = fts.read_answers(os.path.join(d, 't.csv'), None)
c, _ = fts.convert(qs, ans)
check(r.returncode == 0 and c.get('tel') == '0835-00-0000' and c.get('holiday') == '月・木' and '10:00' in c.get('hours', ''), '7 トーク → CSV：電話・定休日・営業時間')
check([m['name'] for m in c.get('menus', [])] == ['ランチ'] and '1,200円' in c['menus'][0].get('price', ''), '7 トーク → CSV：メニューと料金')
check([f['a'] for f in c.get('faq', [])] == ['はい。混む時間はご予約がおすすめです。', 'はい。'], '7 トーク → CSV：よくある質問（1つ目の答え・「」で変えた答え）')
check(c.get('theme_base') == 'salon', '7 トーク → CSV：雰囲気（やわらか × ピンク）')
print('合格' if ok else '不合格'); sys.exit(0 if ok else 1)
