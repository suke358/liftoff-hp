#!/usr/bin/env python3
"""ココナラのトークルームの答え（文）→ 聞き取りフォーム（問いの形 A5）と同じ形の CSV（2026/11/30 システム開発・想永の通し⑤）

ココナラでは Google フォームを使わず、トークルームの文（相談 → 購入後①②③）で聞く（HP制作 11/30・本人）。
その答えをこの道具で CSV にすると、今までどおり form_to_site.py → make_site.py で試作まで作れる。
問いの文の元：HP制作の「トークの文を作る.py」（A5 の問い kikitori_A5.json から作る）。番号と選択肢はその文と同じ並びで読む。

使い方:
  python3 tools/talk_to_csv.py <答え.txt> <出す.csv>
  python3 tools/form_to_site.py <出す.csv> <作るフォルダ>        ← そのあと、いつもどおり

答え.txt の書き方（トークルームの返事をそのまま貼る。回ごとに見出しの行を1行入れる）:
  相談
  1. カフェ
  2. みほん喫茶・〇〇市
  3. 2
  ①
  1.（GoogleマップのURL・空でよい）
  2. みほん喫茶 〇〇県〇〇市〇〇町1-2
  3. 0000-00-0000・1
  ...
  ②
  ③
  ・見出しは「相談」「①」「②」「③」（「購入後①」「1回目」でもよい）
  ・答えの行は「1. 〜」「1：〜」の番号つき。番号の無い行は前の答えの続き（メニューの行など）。番号が1つも無い回は、上から順に1問ずつ
  ・「2 / 1,3 / 4」のように1行に並べた答えも読む（番号を上から順に）
  ・よくある質問は「1,3（3は「答えを〇〇に変えて」）」の形。「」の中があればその答え、無ければ1つ目の答えをそのまま

決まり:
  ・答えにない事は作らない。読めなかった所・人が見る所は <出す>_メモ.md と画面に出す（form_to_site の 確かめたい所.md とあわせて見る）
  ・LINE の ID・メールなど外の連絡先は聞かない（ココナラの決まり）→ LINE の欄は空のまま
  ・同意（答えをホームページ作りに使ってよいか）はトークでは聞かないので空（form_to_site が確かめたい所に出す）
外部のライブラリは使わない。お店の情報は入れない（ここにあるのは問いと選択肢だけ）。
"""
import sys, os, re, csv, json, time

HERE = os.path.dirname(os.path.abspath(__file__))
ET, OM = 'その他（一言）', 'おまかせ'
GROUPS = ['サロン', '飲食', '職人・工事', '小売', '教室']
C = json.load(open(os.path.join(HERE, 'kikitori_A5.json'), encoding='utf-8'))
ZEN = str.maketrans('０１２３４５６７８９，．：　／', '0123456789,.: /')


def col(g, stem, page='4 '):
    for c in C:
        if c['g'] == g and c['page'].startswith(page) and stem in c['title']: return c


def common(stem):
    for c in C:
        if c['page'].startswith('5 ') and c['title'].startswith(stem): return c


def opts(c, drop=()):
    """トークの文と同じ番号の選択肢（その他（一言）は番号に入れない）"""
    return [x for x in c['options'] if x not in (ET,) and x not in drop] if c else []


def pick(text, choices, memo, label, most=None):
    """「1,3」「2・4」→ 選択肢。番号でない字は「その他（一言）：字」。範囲外の番号はメモ"""
    out = []
    t = (text or '').translate(ZEN).strip()
    if not t: return out
    for part in re.split(r'[,、・\s]+', t):
        if not part: continue
        if part.isdigit():
            i = int(part)
            if 1 <= i <= len(choices): out.append(choices[i - 1])
            else: memo.append(f'{label}：番号 {i} は選択肢にない（1〜{len(choices)}）→ 確かめる')
        elif part in choices: out.append(part)
        else: out.append(f'{ET}：{part}')
    if most and len(out) > most: memo.append(f'{label}：{len(out)} つ選んである（{most} つまで）→ はじめの {most} つを使う'); out = out[:most]
    return list(dict.fromkeys(out))


HEAD_RX = re.compile(r'^\s*[#＃【\[［]*\s*(?:購入後\s*)?(相談|[①②③]|[123１２３]\s*回目)')
NUM_RX = re.compile(r'^\s*([0-9０-９]{1,2})\s*[\.．、)）:：]\s*(.*)$')


def sections(text):
    """答えの文 → {'相談': [答え1, 答え2, …], '①': […], '②': […], '③': […]}"""
    out, cur = {}, None
    for line in text.splitlines():
        m = HEAD_RX.match(line)
        if m and (len(line.strip()) <= 8 or re.match(r'^\s*[#＃【\[［]', line)):  # 見出しの行は短い（「相談」「①」「【購入後②】」）。「相談したい…」で始まる答えの行は見出しにしない
            k = m.group(1).translate(ZEN).replace(' ', '')
            cur = {'1回目': '①', '2回目': '②', '3回目': '③'}.get(k, k); out[cur] = []; continue
        if cur is not None: out[cur].append(line.rstrip())
    res = {}
    for k, lines in out.items():
        lines = [l for l in lines if l.strip()]
        nums = [NUM_RX.match(l) for l in lines]
        if k == '②' and any(nums):  # ②の1（メニュー）の中の「1. ランチ：1200」は問いの番号でなく続きの行として読む（番号が前の問いより戻る・同じなら続き）
            last = 0
            for j, m in enumerate(nums):
                if m:
                    n = int(m.group(1).translate(ZEN))
                    if n <= last or (last == 1 and re.search(r'[：:]\s*[0-9０-９]', m.group(2))): nums[j] = None; lines[j] = m.group(2)
                    else: last = n
        if any(nums):
            ans = {}; last = None
            for l, m in zip(lines, nums):
                if m: last = int(m.group(1).translate(ZEN)); ans[last] = m.group(2).strip()
                elif last is not None: ans[last] = (ans[last] + '\n' + l.strip()).strip()
            res[k] = [ans.get(i, '') for i in range(1, max(ans) + 1)]
        elif len(lines) == 1 and re.search(r'[/／]', lines[0]) and not re.search(r'https?://', lines[0]):
            res[k] = [x.strip() for x in re.split(r'\s*[/／]\s*', lines[0])]  # 「2 / 1,3 / 4」「2/1,3/4」どちらも
        else: res[k] = [l.strip() for l in lines]
    return res


def nth(lst, i): return lst[i - 1].strip() if lst and len(lst) >= i else ''


def find_kind(word):
    """お店の種類の言葉 → (仲間, A5 の種類)。合わなければ (None, word)"""
    w = (word or '').strip()
    if not w: return None, ''
    for g in GROUPS:
        for o in opts(col(g, 'お店の種類', '2 '), drop=(OM,)):
            if w == o or w in o or o in w or o.replace('サロン', '') in w: return g, o
    if any(x in w for x in ('飲食', '食堂', 'レストラン', '料理', 'ラーメン', 'うどん', '定食')): return '飲食', f'{ET}：{w}'
    if any(x in w for x in ('サロン', 'エステ', 'マッサージ', '理容', 'ヘア')): return 'サロン', f'{ET}：{w}'
    return None, w


PREF_RX = re.compile(r'(北海道|東京都|京都府|大阪府|[^\s　、・,]{2,3}県)')


def name_addr(t):
    t = (t or '').replace('\n', ' ').strip()
    m = PREF_RX.search(t)
    if m and m.start() > 0: return t[:m.start()].strip(' 　、・,／/'), t[m.start():].strip()
    if m: return '', t
    p = re.split(r'[\s　、,]+', t, 1)
    return (p[0], p[1]) if len(p) == 2 else (t, '')


def hm(h, mi): return f'{int(h)}:{(mi or "00").zfill(2)}'


def hours_days(t, memo):
    """「10時〜20時・月と木が休み」→ (開く, 閉まる, [定休日])"""
    t = (t or '').translate(ZEN)
    ho = hc = ''
    m = re.search(r'(\d{1,2})(?:[:時]\s*(\d{2})?分?)?\s*(?:〜|~|～|-|－|から)\s*(\d{1,2})(?:[:時]\s*(\d{2})?分?)?', t)
    if m: ho, hc = hm(m.group(1), m.group(2)), hm(m.group(3), m.group(4))
    elif t.strip(): memo.append(f'営業時間の字が読めない（{t.strip()}）→ 打ち合わせで聞く')
    rest = t[m.end():] if m else t
    days = []
    if re.search(r'年中無休|無休|休みなし|休みはない', rest): days = ['なし（年中無休）']
    else:
        if '不定休' in rest: days.append('不定休')
        seg = rest if ('休' in rest or '定休' in rest) else ''
        for d in '月火水木金土日':
            if re.search(d + r'(?:曜|と|・|、|,|\s|が|は|休|$)', seg): days.append(d)
        if '祝' in seg: days.append('祝日')
    return ho, hc, days


def convert(S):
    memo = []
    A = {}  # A5 の列の題 → 答え
    s0, s1, s2, s3 = S.get('相談', []), S.get('①', []), S.get('②', []), S.get('③', [])
    for k, v in (('相談', s0), ('①', s1), ('②', s2), ('③', s3)):
        if not v: memo.append(f'{k} の答えがない（見出しの行「{k}」を確かめる）')
    g, kind = find_kind(nth(s0, 1))
    A['お店はどの仲間ですか？'] = g or (f'{ET}：{kind}' if kind else OM)
    if g: A[f'【{g}】お店の種類'] = kind
    elif kind: memo.append(f'お店の種類「{kind}」は仲間に当てはまらない → その他として読む（中身は③の「その他」の5問）')
    nm, ad = name_addr(nth(s1, 2))
    nm0 = re.split(r'[・、,／/\s]+', nth(s0, 2))[0] if nth(s0, 2) else ''
    A['お店の名前'] = nm or nm0
    A['お店の住所'] = ad
    if not ad: memo.append('住所が読めない → ①の2を確かめる')
    if nth(s0, 3):
        want = pick(nth(s0, 3), ['電話・問い合わせ', '予約・来店', 'お店の場所を知ってもらう', OM], memo, '相談の3')
        memo.append('相談の3（いちばん増やしたいこと）：' + ('・'.join(want) or nth(s0, 3)) + '（HP の作りの参考に）')
    if nth(s1, 1): memo.append('Google マップの URL：' + nth(s1, 1) + '（営業時間・住所を見比べる）')
    tl = nth(s1, 3).translate(ZEN)
    tm = re.search(r'0\d{1,4}[\- ()]?\d{1,4}[\- )]?\d{3,4}', tl)  # 後ろの「・1」「 1」（載せるか）まで飲みこまない
    if tm:
        rest = tl[tm.end():]
        if re.search(r'(^|[^\d])2\s*$', rest.strip()) or '載せない' in rest: memo.append(f'電話番号 {tm.group(0)}：HP に「載せない」→ 入れていない')
        else: A['お店の電話番号'] = tm.group(0).strip()
    elif tl.strip(): memo.append(f'電話番号が読めない（{tl.strip()}）→ 確かめる')
    A['LINE の ID か URL（あれば）'] = ''
    ho, hc, days = hours_days(nth(s1, 4), memo)
    gg = g or '飲食'  # 開く時刻・閉まる時刻の列は仲間ごとにあるが、読む題は同じ（form_a5 は【】を外して読む）
    A[f'【{gg}】開く時刻'], A[f'【{gg}】閉まる時刻'] = ho, hc
    A['定休日（いくつでも）'] = ', '.join(days)
    A['お支払い（いくつでも）'] = ', '.join(pick(nth(s1, 5), opts(common('お支払い')), memo, 'お支払い'))
    # ② メニュー・料金と入口
    menu = nth(s2, 1); how = nth(s2, 2).translate(ZEN).strip()[:1]
    lines = [l for l in re.split(r'[\n／/]', menu) if re.search(r'[：:]', l)]
    if not lines and menu: memo.append('メニュー：「名前：金額」の行がない（' + menu.replace('\n', ' ')[:40] + '）→ 届いたメニュー表の写真から入れる')
    for l in lines[:6]:
        w, v = re.split(r'[：:]', l, 1)
        w = re.sub(r'^\s*(?:[0-9０-９]{1,2}\s*[\.．、)）]|[・\-－*])\s*', '', w)  # 行の頭の「1.」「・」は名前に入れない
        v = v.translate(ZEN).strip()
        if how == '3': v = 'する・金額は載せない'
        A[f'【{g or "その他"}】料金の目安：{w.strip()}'] = v
    if how not in ('1', '2', '3', ''): memo.append(f'料金の載せ方の答え「{nth(s2, 2)}」が読めない → 確かめる')
    ent = pick(nth(s2, 3), ['電話', '問い合わせフォーム', 'LINE', 'ネット予約（今使っている予約のURLをあとで送る）', OM], memo, '入口')
    A['お客さんに使ってほしい入口（いくつでも・先に選んだものを先に出します）'] = ', '.join(ent)
    if g == '職人・工事':
        a = pick(nth(s2, 4), opts(col('職人・工事', 'うかがう範囲')), memo, 'うかがう範囲')
        A['【職人・工事】うかがう範囲'] = a[0] if a else ''
    else:
        pk = col(g, '駐車場') or col('飲食', '駐車場')
        a = pick(nth(s2, 4), opts(pk), memo, '駐車場')
        A[f'【{g or "飲食"}】駐車場'] = a[0] if a else ''
    a = pick(nth(s2, 5), opts(col('職人・工事', '住所はどこまで')), memo, '住所はどこまで')
    A['【職人・工事】住所はどこまで載せますか？'] = a[0] if a else ''
    # ③ 中身
    if g:
        A[f'【{g}】来てほしいお客さん（いくつでも）'] = ', '.join(pick(nth(s3, 1), opts(col(g, '来てほしいお客さん')), memo, '来てほしいお客さん'))
        A[f'【{g}】選ばれる理由（3つまで）'] = ', '.join(pick(nth(s3, 2), opts(col(g, '選ばれる理由')), memo, '選ばれる理由', most=3))
        A[f'【{g}】経験と資格・保険（いくつでも）'] = ', '.join(pick(nth(s3, 3), opts(col(g, '経験と資格'), drop=('特になし（載せない）',)), memo, '経験と資格'))
        fq = [c for c in C if c['g'] == g and c['page'].startswith('4 ') and 'よくある質問' in c['title']]
        t4 = nth(s3, 4).translate(ZEN)
        over = {int(n): v.strip() for n, v in re.findall(r'(\d+)\s*は\s*「([^」]*)」', t4)}
        head = re.split(r'[（(]', t4, 1)[0]
        for i in [int(x) for x in re.findall(r'\d+', head)]:
            if not 1 <= i <= len(fq): memo.append(f'よくある質問：番号 {i} は無い（1〜{len(fq)}）'); continue
            c = fq[i - 1]
            ans = over.get(i) or c['options'][0]
            if i in over and over[i] not in c['options']: memo.append(f'よくある質問「{c["title"].split("：", 1)[1]}」の答えを変えた →「{over[i]}」（文を確かめる）')
            A[c['title']] = ans
    else:
        A['している仕事（3つまで・1行に1つ）'] = '\n'.join(l.strip() for l in nth(s3, 1).splitlines() if l.strip())
        A['料金の目安（仕事ごとに いちばん安い金額・税込）'] = '\n'.join(f'{k.split("：", 1)[1]}：{v}' for k, v in A.items() if '料金の目安：' in k)
        for k in [k for k in A if '】料金の目安：' in k]: del A[k]
        A['ほかのお店との違い（3つまで・1行に1つ）'] = '\n'.join(l.strip() for l in nth(s3, 2).splitlines() if l.strip())
        if nth(s3, 3): memo.append('来てほしいお客さん（その他のお店）：' + nth(s3, 3) + '（lead の文を作るときに）')
        A['よくある質問（載せたいものに印・いくつでも）'] = ', '.join(pick(nth(s3, 4), opts(col('その他', 'よくある質問', '2 ')), memo, 'よくある質問'))
    mood = pick(nth(s3, 5), opts(common('お店の雰囲気と色')), memo, '雰囲気と色')
    A['お店の雰囲気と色'] = mood[0] if mood else ''
    A['LINEで送るもの（いくつでも）'] = ''  # 写真はトークルームで受け取る（届いた写真は photos.py で入れる）
    A['答えをホームページ作りに使ってよいですか？'] = ''
    memo.append('写真：トークルームで届いた写真（外観・店内・人気メニュー）は photos.py で縮小してから images/ へ。届くまでは素材写真')
    memo.append('同意：トークでは聞いていない → 答えをホームページに使ってよいか、購入後のやりとりで確かめる')
    return A, memo


def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    S = sections(open(src, encoding='utf-8').read())
    A, memo = convert(S)
    head = ['タイムスタンプ'] + list(A)
    with open(dst, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(head); w.writerow([time.strftime('%Y/%m/%d %H:%M:%S')] + [A[k] for k in A])
    mp = os.path.splitext(dst)[0] + '_メモ.md'
    open(mp, 'w', encoding='utf-8').write('# トークの答えから CSV にしたときのメモ\n\n- 元：' + os.path.basename(src) + '\n' + ''.join('- ' + m + '\n' for m in memo))
    print('作りました：', dst, f'（{A.get("お店の名前") or "名前なし"}・仲間 {A["お店はどの仲間ですか？"]}）')
    print('作りました：', mp, f'（{len(memo)} 行）')
    for m in memo: print('  ・' + m)
    print('→ 次は python3 tools/form_to_site.py', dst, '<作るフォルダ>')


if __name__ == '__main__':
    main()
