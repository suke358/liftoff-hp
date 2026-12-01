#!/usr/bin/env python3
"""聞き取りフォーム（問いの形 A5・2026/11/30）の答え → form_to_site.py の 01〜30 の答え（2026/11/30 システム開発）

A5 のフォームは質問に 01〜30 の番号がなく、題が「お店はどの仲間ですか？」「【職人・工事】お店の種類」「【家の修繕】料金の目安：〜」
「【職人・工事】よくある質問：〜」・その他／おまかせのお店の「中身の4問」になっている。
form_to_site.read_answers が「番号のない CSV」を見つけたらここを呼び、30 問の答えの形に写す（11/30 HP制作の試しの変換
『答えA5をCSVに.py』をそのまま道具に入れた）。

決まり（試しの変換と同じ）:
  ・答えにない事は作らない。読みかえた所・人が見る所は 29（ほかに伝えたいこと）に出す（確かめたい所.md の ⑦ に入る）
  ・料金の「その他」に書いた字は、数字（と , 円 〜）だけのときだけ金額にする。0 は「無料」。ほかの字は載せず人が見る
  ・下見の「市内は無料（市外はご相談）」は、料金の行と流れ（下見・お見積もり（市内は無料））の両方に出す（A4 の弱い所1）
  ・「住所はどこまで載せますか？」が「町名まで」なら、番地を外す（A4 の弱い所2）
  ・Google フォームの「その他」は、書いた字だけが入る（「その他（一言）：」が付いていてもいなくても読む）
外部のライブラリは使わない。お店の情報は入れない（ここにあるのはフォームの選択肢だけ）。
"""
import re

OM, ET = 'おまかせ', 'その他（一言）'
G_OM = 'おまかせ（近い仲間をこちらで選ぶ）'
NOKAZU = 'する・金額は載せない'
SHINAI_FREE = '市内は無料（市外はご相談）'
# 仲間 → ご利用の流れ（フォームの元「問いの元.py」の flow の1つ目。空は載せない）
FLOW = {'サロン': 'ご予約/ご来店・ご相談/施術/お会計・次回のご案内', '飲食': '', '職人・工事': 'お問い合わせ/下見・お見積もり（無料）/作業/確認・お支払い',
        '小売': '', '教室': 'お問い合わせ/体験レッスン/ご入会/レッスン開始'}
MOODC = {'やわらか × ピンク': ('やわらか', 'ピンク'), '上品 × 紫': ('上品', '紫'), 'さわやか × 水色': ('さわやか', '水色'),
         '和 × 茶色': ('和', '茶色'), '元気 × オレンジ': ('元気', 'オレンジ'), 'シンプル × 白・黒': ('シンプル', '白・黒')}
# サロンを「美容室」と「ネイル・まつげ」に分けた仲間（2026/11/30 想永の通し⑥。問いの形は HP制作 が直す）→ 読むときはサロンの仲間にそろえる。
# 値：お店の種類が「おまかせ」・空のときに使う種類（None なら仲間の名前のまま＝素材写真のフォルダを打ち合わせで決める）
SALON_SPLIT = {'美容室': '美容室', '美容室・理容室': '美容室', 'ネイル・まつげ': None, 'ネイル・まつげサロン': None}
# その他・おまかせのお店の「中身の4問」（A5 で足した）
S1 = 'している仕事（3つまで・1行に1つ）'
S2 = '料金の目安（仕事ごとに いちばん安い金額・税込）'
S3 = 'ほかのお店との違い（3つまで・1行に1つ）'
S4 = 'よくある質問（載せたいものに印・いくつでも）'
FQ = {'お休みの日はいつですか？（定休日の答えから作る）': ('お休みの日はいつですか？', '定休日'),
      'お支払いの方法は？（お支払いの答えから作る）': ('お支払いの方法は何がありますか？', 'お支払い'),
      '相談はどうすればいいですか？（入口の答えから作る）': ('相談はどうすればいいですか？', '入口'),
      '相談・お見積もりは無料ですか？ →「はい、無料です」と載せる': ('相談・お見積もりは無料ですか？', '無料')}
# 題の後ろの（いくつでも）などを外して読む題
STEM = ['来てほしいお客さん', '選ばれる理由', '経験と資格・保険', '店主のひとこと', '定休日', 'お客さんに使ってほしい入口', 'お支払い', 'LINEで送るもの']
LABEL = {'01': 'お店の名前', '02': 'お店の種類', '03': 'お店の住所', '04': 'お店の電話番号', '05': 'LINE の ID か URL', '06': '開く時刻・閉まる時刻',
         '07': '定休日', '08': '駐車場', '09': 'お支払い', '12': '料金の目安', '13': '料金のひとこと', '14': 'LINEで送るもの（写真）', '15': 'LINEで送るもの（ロゴ）',
         '16': 'LINEで送るもの（写真の掲載）', '17': 'お店の雰囲気と色（雰囲気）', '18': 'お店の雰囲気と色（色）', '19': '店主のひとこと',
         '20': '来てほしいお客さん', '21': '選ばれる理由・ほかのお店との違い', '23': 'お客さんに使ってほしい入口（いちばん目）', '24': 'お客さんに使ってほしい入口',
         '26': '（入口と答えから選んだ機能）', '27': 'よくある質問', '28': 'ご利用の流れ（仲間から）', '29': '読みかえた所・人が見る所', '30': '答えをホームページ作りに使ってよいですか？'}
CODES = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '23', '24', '26', '27', '28', '29', '30']


def norm_title(h):
    """フォームの題 → 読む題（頭の【〜】と、決まった題の後ろの（〜）を外す）"""
    t = re.sub(r'^\s*【[^】]*】\s*', '', h.strip())
    for s in STEM:
        if t.startswith(s + '（'): return s
    return t


def is_a5(head):
    return any(norm_title(h) == 'お店はどの仲間ですか？' for h in head)


def answers_of(head, rec):
    """1行の答え → {読む題: 答え}。同じ題が仲間ごとに何列もあるので、空でない方を使う"""
    a = {}
    for h, v in zip(head, rec):
        k, v = norm_title(h), (v or '').strip()
        if v or k not in a: a[k] = v
    return a


def other(v):
    if isinstance(v, str) and v.startswith(ET): return v.split('：', 1)[-1].strip() if '：' in v else ''
    return v


def L(v):
    if v in (None, '', OM): return []
    return [x.strip() for x in v.split(', ') if x.strip()] if isinstance(v, str) else list(v)


# 来てほしいお客さん → 一言の文（2026/12/01 整備の箱67。並びをそのまま lead にしない）。選んだ言葉を「〜の方」の形にそろえ、仲間ごとの結びを付ける
WHO_WORD = {'ひとりでふらっと': 'おひとりの方', '友だち同士': 'お友だち同士', '家族連れ': 'ご家族連れ', '会社の宴会・団体': '会社の宴会・団体のお客さま',
            '近所の常連さん': 'ご近所の方', '空き家の持ち主': '空き家をお持ちの方', '大人': '大人の方', '部活の学生と親': '部活の学生さんとご家族'}
WHO_END = {'サロン': 'も、どうぞお気軽にお越しください。', '飲食': 'も、気軽にお立ち寄りください。', '職人・工事': 'も、お気軽にご相談ください。',
           '小売': 'も、お気軽にお立ち寄りください。', '教室': 'も、お気軽に体験にお越しください。'}


def who_sentence(items, g):
    """来てほしいお客さんの並び → 一言の文（例「40〜50代の女性、子育て中の方、年配の方も、どうぞお気軽にお越しください。」）。空なら ''"""
    w = [WHO_WORD.get(x, x) for x in items if x]
    if not w: return ''
    return '、'.join(w) + WHO_END.get(g, 'も、お気軽にどうぞ。')


NTH_RX = re.compile(r'^第\s*[0-9０-９一二三四五]\s*[月火水木金土日]曜?日?$')  # 「第3火曜」：毎週の休みではない（2026/12/01 整備の箱69）


def han(v):
    return v.translate(str.maketrans('０１２３４５６７８９，', '0123456789,')).strip()


def noru_price(v):
    """料金の答え → HP に載る字（載せないなら None。人が見る字は 'お問い合わせください…'）"""
    if not v or v in (NOKAZU, 'する'): return None
    if v == SHINAI_FREE: return '無料（市内）・市外はご相談ください'
    if v == '無料': return v
    t = han(v)
    if not re.fullmatch(r'[\d,]+\s*円?\s*[〜~～]?', t): return 'お問い合わせください（※書いた字を人が見る：%s）' % v
    n = int(re.sub(r'[^\d]', '', t))
    return '無料' if n == 0 else f'{n:,}円〜'


def convert(a):
    """{読む題: 答え} → ({番号: 答え}, 読みかえた所の一覧)"""
    o = {k: '' for k in CODES}; memo = []
    g = a.get('お店はどの仲間ですか？', '')
    if g in SALON_SPLIT:  # 美容室／ネイル・まつげ → サロンとして読む（種類が空・おまかせなら、美容室は「美容室」）
        k0 = a.get('お店の種類', '')
        if (not k0 or k0 == OM) and SALON_SPLIT[g]: a = dict(a, **{'お店の種類': SALON_SPLIT[g]})
        elif not k0 or k0 == OM: memo.append(f'仲間:{g}（種類はおまかせ）→ ネイル・まつげのどちらか打ち合わせで決める')
        g = 'サロン'
    nakama = g in FLOW
    o['01'], o['04'] = a.get('お店の名前', ''), a.get('お店の電話番号', '')
    addr = a.get('お店の住所', '')
    if a.get('住所はどこまで載せますか？') == '町名まで':
        short = re.match(r'^[^0-9０-９]*', addr).group(0).rstrip(' 　-－‐ー')  # 最初の数字（番地・丁目）の前まで（地名の中の町・村・丁で切らない。11/30 別の目）
        if short != addr: memo.append(f'住所:町名まで → 「{short}」(番地は載せない)')
        addr = short
    o['03'] = addr
    o['05'] = a.get('LINE の ID か URL（あれば）', '')
    if nakama:
        k = a.get('お店の種類', ''); o['02'] = other(k) if k and k != OM else g
    else:
        o['02'] = '' if g in ('', G_OM, OM) else other(g)
        if not o['02']: memo.append('業種:おまかせ → 近い仲間を打ち合わせで決める')
    # している仕事と料金
    lines, picked = [], []
    if nakama:
        for kk, v in a.items():
            if not kk.startswith('料金の目安：') or not v: continue
            w = kk[6:]; s = noru_price(v)
            name = w if s and '円' in s else w.split('（')[0]
            if s and s.startswith('お問い合わせ'): memo.append(f'料金:{w} の「その他」の字を人が見る({v})'); s = ''
            lines.append(f'{name}/{(s + "（目安）") if s and "円" in s else (s or "")}')
            if s: picked.append(f'{w} {s}')
    else:
        works = [l.strip() for l in a.get(S1, '').splitlines() if l.strip()][:3]
        pr = {}
        for l in a.get(S2, '').splitlines():
            if '：' in l or ':' in l:
                w, v = re.split(r'[：:]', l, 1); pr[w.strip()] = v.strip()
        base = lambda x: x.split('（')[0]
        for w in works + [w for w in pr if w not in works and not any(w.startswith(base(x)) for x in works)]:
            v = pr.get(w) or next((pv for pw, pv in pr.items() if base(pw) == base(w)), '')
            label = next((pw for pw in pr if base(pw) == base(w)), w)
            t = han(v)
            if re.fullmatch(r'[\d,]+\s*円?\s*[〜~～]?', t or 'x'):
                n = int(re.sub(r'[^\d]', '', t)); s = '無料' if n == 0 else f'{n:,}円〜（目安）'; picked.append(f'{label} {s}')
            else:
                s = ''
                if v and v != '載せない': memo.append(f'料金:{w} の字を人が見る({v})')
            lines.append(f'{label if s else w}/{s}')
        if not works: memo.append('している仕事:空 → 打ち合わせで聞く')
    o['12'] = '\n'.join(lines)
    if picked: o['13'] = '料金は目安です。くわしくはお問い合わせください。'; memo.append('料金の目安(店主の答え・料金表が届いたら差しかえ):' + '、'.join(picked))
    # 選ばれる理由・ほかとの違い
    if nakama:
        reasons = [other(x) for x in L(a.get('選ばれる理由'))][:3]
        k = L(a.get('経験と資格・保険'))
        lic = [other(x) for x in k if not x.startswith(('特になし', '経験'))]
        lic = [x for x in lic if x]
        y = next((x[2:] for x in k if x.startswith('経験')), None)
        # 経験と資格を、答えの言葉だけで1行に（2026/12/01 整備の箱71。本人 11/30「資格保険 入るかな?」→ 前置き「資格・保険：」を出さない・経験の年数も使う）
        # 「美容師免許」があれば「美容師歴10年以上・美容師免許」、なければ「経験10年以上・二級建築士」
        job = next((x[:-2] for x in lic if x.endswith('免許') and x[:-2].endswith('師')), '')
        exp = ((job + '歴' + y) if job else ('経験' + y)) if y in ('5〜10年', '10年以上') else ''
        cred = '・'.join(([exp] if exp else []) + lic)
        if cred: reasons.append(cred)
        o['21'] = '\n'.join(reasons[:4])
        o['20'] = who_sentence([other(x) for x in L(a.get('来てほしいお客さん'))], g)
    else:
        o['21'] = '\n'.join([l.strip() for l in a.get(S3, '').splitlines() if l.strip()][:3])
    days = L(a.get('定休日'))
    o['07'] = '・'.join(days)
    pay = [other(x) for x in L(a.get('お支払い')) if other(x)]
    o['09'] = ', '.join(pay)
    ent = [other(x) for x in L(a.get('お客さんに使ってほしい入口'))]
    pk = a.get('駐車場', '')
    if pk and pk != OM: o['08'] = other(pk)
    # よくある質問
    faq = []
    if nakama:
        for kk, v in a.items():
            if kk.startswith('よくある質問：') and v: faq.append(f'{kk[7:]}→{v}')
    else:
        for m in L(a.get(S4)):
            if m not in FQ: continue
            q, src = FQ[m]
            if src == '定休日' and days: faq.append(f'{q}→{"・".join(days)}はお休みです。')
            elif src == 'お支払い' and pay: faq.append(f'{q}→{"・".join(pay)}がご利用いただけます。')
            elif src == '入口' and ent: faq.append(f'{q}→{"・".join(x.replace("問い合わせフォーム", "このページのお問い合わせフォーム") for x in ent)}からご連絡ください。')
            elif src == '無料': faq.append(f'{q}→はい、無料です。')
            else: memo.append(f'よくある質問「{q}」:元の答えが空 → 載せていない')
    o['27'] = '\n'.join(faq)
    # 流れ（仲間の決まりの流れ。下見が市内だけ無料なら書きかえる）
    fl = FLOW.get(g, '')
    if fl and a.get('料金の目安：出張費・下見（1回）') == SHINAI_FREE: fl = fl.replace('（無料）', '（市内は無料）')
    o['28'] = '\n'.join(s for s in fl.split('/') if s)
    w19 = a.get('店主のひとこと', OM); o['19'] = '' if w19 in (OM, None, '') else other(w19)
    ho, hc = a.get('開く時刻'), a.get('閉まる時刻')
    nth = [d for d in days if NTH_RX.match(d)]  # 「第3火曜」は毎週の休みではないので、曜日の並びはそのまま作り、後ろに書く（整備の箱69）
    odd = [d for d in days if d not in list('月火水木金土日') + ['祝日', 'なし（年中無休）'] and d not in nth]  # 不定休など曜日でない答え
    if ho and hc and ho not in (OM, '予約の時間だけ') and hc != OM and '曜日' not in hc and '中休み' not in hc and odd:
        o['06'] = f'{other(ho)}〜{other(hc)}'; memo.append(f'営業時間:定休日が「{"・".join(odd)}」→ 開いている曜日を打ち合わせで聞く')
    elif ho and hc and ho not in (OM, '予約の時間だけ') and hc != OM and '曜日' not in hc and '中休み' not in hc:
        op = [d for d in '月火水木金土日' if d not in days]
        lab = '毎日' if len(op) == 7 else (op[0] + '〜' + op[-1] if '月火水木金土日'.find(''.join(op)) >= 0 and len(op) > 2 else '・'.join(op))
        o['06'] = f'{lab} {other(ho)}〜{other(hc)}' + (f'（{"・".join(nth)}はお休み）' if nth else '')
    else: memo.append('営業時間:答えなし → 打ち合わせで聞く')
    send = L(a.get('LINEで送るもの'))
    photo = [x for x in send if x.startswith('お店の写真')]
    o['14'] = 'LINEで送る' if photo else ('まだない' if any(x.startswith('どれもまだない') for x in send) else 'まだない（まずは素材写真で）')
    o['16'] = ('相談したい' if any('相談' in x for x in photo) else 'はい') if photo else ''
    o['15'] = 'ある（あとで送る）' if 'ロゴ' in send else 'ない'
    mood = a.get('お店の雰囲気と色', OM)
    if mood in MOODC: o['17'], o['18'] = MOODC[mood]
    elif mood and mood != OM: o['17'] = other(mood)
    first = ent[0] if ent else ''
    o['23'] = '予約がメイン' if first.startswith(('ネット予約', 'LINE')) else ('問い合わせがメイン' if first.startswith(('問い合わせ', '電話')) and (not nakama or g == '職人・工事' or first.startswith('問い')) else '両方')
    o['24'] = ', '.join(ent)
    feats = ['写真の拡大']
    if any('フォーム' in x for x in ent): feats.insert(0, 'お問い合わせフォーム')
    if o['06']: feats.append('営業時間の表示')
    ar = a.get('うかがう範囲')
    if ar and ar != OM: feats.append('対応エリア'); memo.append('範囲:' + other(ar))
    o['26'] = ', '.join(feats)
    o['29'] = '／'.join(memo)
    o['30'] = a.get('答えをホームページ作りに使ってよいですか？', '')
    return o, memo


def read(head, rec):
    """form_to_site.read_answers から呼ぶ:({番号: 質問の名前}, {番号: 答え})"""
    o, _ = convert(answers_of(head, rec))
    qs = {k: f'{k} {LABEL.get(k, k)}（A5 の答えから）' for k in o}
    return qs, {k: (v or '').strip() for k, v in o.items()}
