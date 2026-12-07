#!/usr/bin/env python3
"""フォームの答え → site.json の下書き（Lift-Off）  2026/10/31 作成（設計書 04「入力フォームと設定の対応表」のとおり）

Google フォーム「Lift-Off ホームページ作りのための入力フォーム」の答え（スプレッドシートを CSV で書き出したもの）から、
make_site.py の設定（site.json）の下書きと、打ち合わせで聞く「確かめたい所.md」を作り、最後に make_site.py を動かして試作まで作る。
文は作らない（「文を作る」項目は答えをそのまま入れて、頭に「(案)」を付ける。文を作るのはチャットの Claude、確かめるのは担当者）。
外部のライブラリは使わない（Python 3 だけ）。

使い方:
  python3 tools/form_to_site.py <答え.csv> <作るフォルダ> [--row 行番号]
    ・答え.csv … 1行目が質問（質問の頭に 01〜30 の番号。14b もある）。Google スプレッドシートの「ダウンロード → CSV」
               聞き取りフォーム（問いの形 A5。番号がなく「お店はどの仲間ですか？」がある）の答えも、そのまま読む（form_a5.py。2026/11/30）
    ・行番号   … スプレッドシートで見える行の番号（1 行目は質問なので、最初の答えは 2）。省くと最後の行
  できるもの: <作るフォルダ>/site.json（下書き）・確かめたい所.md・index.html・404.html ほか（make_site.py が作る）

決まり:
  ・空の答え・「わからない・あとで」は、その項目を出さない（確かめたい所.md の一覧に出す）
  ・11（Lift-Off との連絡先）は site.json にも確かめたい所.md にも入れない
  ・パスワードらしい文字（「パスワード」「pass」など）がある答えは使わず、確かめたい所.md に「パスワードが書かれていたので使っていません」とだけ書く
  ・見た目の型は "style": "v2"（新しく作るお店の標準。2026/11/26 本人）。前の見た目にするなら site.json の "style" を "classic" に
  ・雰囲気 → theme_base：やわらか=salon・和=wa・さわやか=fresh・シンプル=simple・上品=jouhin・元気=genki
  ・好きな色は、primary・primary_deep・pale の3色をひと組で上書きする（1色だけ変えるとボタンや印が背景に溶けるため）。
    雰囲気の dark・白い文字と見分けにくい色なら上書きせず、確かめたい所.md に書く
  ・選択肢にない答えは黙って読みかえず、確かめたい所.md に答えのまま出す（2026/11/28 聞き取りの道具の直し B1・B3）：雰囲気（17）・ロゴ（15）・写真の掲載（16。「良い」「OK」は載せてよい）・
    予約と問い合わせ（23。「フォームから」→ 問い合わせがメインと読んで書く）。「なし」と書いた答え（05 など）は空と同じ
  ・決め文句（19）も答えのままは「(案)」を付ける。「(いい感じに考えてほしい)」のような頼みのかっこ書きは文から外し、確かめたい所.md に出す（B2。check_site 19 番でも止める）
  ・お店の種類（02）から素材写真の "業種"（~/src/_素材写真/ のフォルダ名）を選ぶ。合うフォルダが無ければ make_site を動かさずに終え、確かめたい所.md に出す（B4）
  ・予約の受け方（24）・23 の答えに出てきた入口の順に "entry_order" を書く（最初のボタン・メニューのボタンの並び。B6）
  ・電話も LINE も（ほかの入口も）無いときは make_site を動かさず「電話番号か LINE のどちらかを聞く」と出して止まる（終わりの番号 1。2026/11/30 想永の通し）
  ・決め文句が無いときは店名をそのまま入れる（店名の前に「(案)」は付けない）。お店の種類の言葉（カフェ・美容室・ネイルサロンなど）から schema_type を選ぶ
  ・ココナラのトークルームの答えは talk_to_csv.py で CSV にしてから読む
  ・2026/12/01 整備の箱64〜72（HP制作 j20261130-hp-seido の架空3店）：
    飲食の「その他」（定食屋など）は素材写真を居酒屋（和の料理）かカフェ（甘いもの・喫茶）に寄せる（64）／トップに写真2枚（"hero_sub": "narabi"＝並ぶ／"slide"＝切り替わる。65）／
    聞き取り A5 で店主が選んだ答え（ひとこと・選ばれる理由・来てほしいお客さん）には「(案)」を付けず、来てほしいお客さんは一言の文に（67）／
    A5 の入口は答えの順（「先に選んだものを先に出します」。68）／「第3火曜」の休みを営業時間の表に出す（69）／
    最後に仕上がりの形（しさくんの katachi.py。"_形" が無ければ 2＝ずらし重ね）を当てる（72。--形なし で当てない）
"""
import sys, os, re, csv, json, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = 'わからない・あとで'
THEME_OF = {'やわらか': 'salon', '和': 'wa', 'さわやか': 'fresh', 'シンプル': 'simple', '上品': 'jouhin', '元気': 'genki'}
FONT_OF = {'salon': 'mincho', 'wa': 'mincho', 'jouhin': 'mincho', 'fresh': 'gothic', 'simple': 'gothic', 'genki': 'gothic'}
MARK_OF = {'salon': 'heart', 'wa': 'leaf', 'fresh': 'leaf', 'simple': 'dot', 'jouhin': 'heart', 'genki': 'dot'}
SCHEMA_OF = {'美容室・理容室': 'HairSalon', 'エステ・サロン': 'BeautySalon', '整体・整骨院': 'HealthAndBeautyBusiness', '飲食店・カフェ': 'Restaurant',
             '教室・習いごと': 'LocalBusiness', '工務店・リフォーム': 'HomeAndConstructionBusiness', '造園・植木': 'HomeAndConstructionBusiness', '小売店': 'Store'}
COLORS = {  # 好きな色 → (primary, primary_deep, pale)。3色ひと組
    'ピンク': ('#e2738f', '#c85473', '#fbeaef'), '赤': ('#b8322f', '#962623', '#f8e6e5'), 'オレンジ': ('#c9571c', '#a3430f', '#fff0e4'),
    '黄色': ('#b8860b', '#946b06', '#fbf3dc'), '緑': ('#2f7f4f', '#245f3c', '#e6f2ea'), '水色': ('#2c7fa6', '#1f6485', '#e4f1f7'),
    '青・紺': ('#2f4f8f', '#223c70', '#e6ebf5'), '紫': ('#6f4a8e', '#563871', '#efe8f4'), '茶色': ('#7a5230', '#5e3e22', '#f3ebe3'),
}
# お店の種類の言葉 → schema_type（SCHEMA_OF に無い答えのとき。聞き取り A5 の「カフェ」「美容室」「ネイルサロン」など。2026/11/30 想永の通し⑥）。先に当たったもの
SCHEMA_WORDS = [(('美容室', '理容', 'ヘアサロン', 'バーバー'), 'HairSalon'), (('ネイル', 'まつげ', 'エステ', 'よもぎ'), 'BeautySalon'),
                (('整体', '整骨', 'もみほぐし', 'マッサージ'), 'HealthAndBeautyBusiness'),
                (('カフェ', '居酒屋', 'パン屋', 'バー', '食堂', 'レストラン', '飲食', '料理', '定食', '和食', '寿司', 'そば', 'うどん', 'ラーメン', '弁当', '喫茶', '洋食', '中華', '焼肉', 'お好み焼き'), 'Restaurant'),
                (('工務店', 'リフォーム', '造園', '植木', '修繕', '便利屋', '伐採', '草刈り', '電気', '水道', '整備'), 'HomeAndConstructionBusiness'),
                (('雑貨', '小売', 'おもちゃ', '花', 'ドライフラワー', 'スポーツ用品', '直売'), 'Store')]


def schema_of(kind):
    """お店の種類 → (schema_type, 読みかえたか)。SCHEMA_OF にあればそれ、無ければ言葉で（無ければ LocalBusiness）"""
    if kind in SCHEMA_OF: return SCHEMA_OF[kind], False
    for words, st in SCHEMA_WORDS:
        if any(w in kind for w in words): return st, True
    return 'LocalBusiness', None


DAY_JP = {'月': 'Mo', '火': 'Tu', '水': 'We', '木': 'Th', '金': 'Fr', '土': 'Sa', '日': 'Su'}
DAY_KEY = {'月': 'mon', '火': 'tue', '水': 'wed', '木': 'thu', '金': 'fri', '土': 'sat', '日': 'sun'}
DAYS = '月火水木金土日'
PASSWORD_RX = re.compile(r'パスワード|ﾊﾟｽﾜｰﾄﾞ|\bpass(word|wd)?\b|パスワ|暗証', re.I)
FEATURES = {'お問い合わせフォーム': 'form', 'ネットで売る': 'shop', 'お知らせ': 'news', 'お客様の声': 'voices', '営業時間の表示': 'hours',
            '対応エリア': 'areas', '動画': 'video', '写真の拡大': 'lightbox'}


def lum(h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = lum(a), lum(b); return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# ---------- CSV を読む ----------
def read_answers(path, row=None):
    """CSV を読み、{番号: 答え} と {番号: 質問} を返す。番号は質問の頭の 01〜30（14b も）。row はスプレッドシートの行番号（2 が最初の答え）"""
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    if len(rows) < 2: sys.exit('❌ 答えの行がありません（1行目は質問、2行目から答え）')
    head = rows[0]
    data = [r for r in rows[1:] if any(c.strip() for c in r)]
    if row is None: rec = data[-1]; row_no = len(rows)
    else:
        if row < 2 or row > len(rows): sys.exit(f'❌ 行番号 {row} はありません（2〜{len(rows)}）')
        rec = rows[row - 1]; row_no = row
    rec = list(rec) + [''] * (len(head) - len(rec))
    if HERE not in sys.path: sys.path.insert(0, HERE)
    import form_a5
    if form_a5.is_a5(head):  # 聞き取りフォーム（問いの形 A5）の答え。番号がないので題から 01〜30 に写す（2026/11/30）
        qs, ans = form_a5.read(head, rec)
        return qs, ans, row_no
    qs, ans = {}, {}
    for h, a in zip(head, rec):
        m = re.match(r'^\s*(\d{2}[a-z]?)\s', h)
        if not m: continue
        qs[m.group(1)] = h.strip(); ans[m.group(1)] = a.strip()
    if not qs: sys.exit('❌ 質問の頭に番号（01〜30）が見つかりません。フォームの質問の番号は消さないでください')
    return qs, ans, row_no


# ---------- 小さな変換 ----------
def split_city(address):
    """住所 → (都道府県＋市区町村, 市区町村)。見つからなければ ('', '')"""
    s = re.sub(r'^〒?\s*\d{3}-?\d{4}\s*', '', address)
    m = re.match(r'((?:東京都|北海道|京都府|大阪府|.{2,3}県)?)(.+?[市区町村])', s)
    if not m: return '', ''
    return m.group(1) + m.group(2), m.group(2)


def norm_time(t):
    """'10時' '10:00' '9:30' → '10:00' '09:30'（検索用・営業時間の部品用）。合わなければ ''"""
    m = re.match(r'^(\d{1,2})(?:[:：時](\d{0,2}))?分?$', t.strip())
    if not m: return ''
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if h > 24 or mi > 59: return ''
    return '%02d:%02d' % (h, mi)


def parse_hours(text):
    """営業時間の段落 → (opening_hours のリスト, 曜日ごとの schedule, 読めなかった行)。
    読める形：「月〜金 10:00〜18:00」「土 10:00-15:00」「月・水・金 9時〜17時」「毎日 10:00〜20:00」「日 休み」。1行に時間帯2つは「,」でつなぐ"""
    opening, sched, bad = [], {}, []
    for raw in re.split(r'[\n/／]', text):
        line = raw.strip()
        if not line: continue
        s = line.replace('~', '〜').replace('～', '〜').replace('−', '-').replace('ー', '-').replace('　', ' ')
        s = re.sub(r'[（(][^）)]*[）)]', '', s).strip()  # 「(L.O.20:30)」のようなかっこ書きは読み取りから外す（site.json の hours の文にはそのまま残る）
        if re.match(r'^\d{1,2}[:：時]', s): s = '毎日 ' + s  # 曜日がなく時間だけの行は毎日とみなす（convert が確かめたい所に出す）
        days = []
        head = re.match(r'^(毎日|年中無休|([月火水木金土日祝][〜\-・、,～]?)+)', s)
        if not head: bad.append(line); continue
        d = head.group(0)
        rest = s[len(d):].strip(' :：')
        if d in ('毎日', '年中無休'): days = list(DAYS)
        else:
            d = d.replace('祝', '')
            for part in re.split(r'[・、,]', d):
                part = part.strip('〜-')
                if not part: continue
                m = re.match(r'^([月火水木金土日])[〜\-]([月火水木金土日])$', part)
                if m:
                    a, b = DAYS.index(m.group(1)), DAYS.index(m.group(2))
                    days += list(DAYS[a:b + 1]) if a <= b else list(DAYS[a:] + DAYS[:b + 1])
                elif len(part) == 1 and part in DAYS: days.append(part)
                elif len(part) > 1 and all(ch in DAYS for ch in part): days += list(part)  # 「土日」
            days = [x for i, x in enumerate(days) if x not in days[:i]]
        if not days: bad.append(line); continue
        if re.search(r'休|定休|閉', rest) or not rest:
            for x in days: sched[DAY_KEY[x]] = ''
            continue
        spans = []
        for seg in re.split(r'[,，]', rest):
            m = re.match(r'^\s*(\S+?)\s*[〜\-]\s*(\S+?)\s*$', seg)
            a, b = (norm_time(m.group(1)), norm_time(m.group(2))) if m else ('', '')
            if not (a and b): spans = []; break
            spans.append(a + '-' + b)
        if not spans: bad.append(line); continue
        for x in days: sched[DAY_KEY[x]] = ','.join(spans)
        # 検索用（schema.org の openingHours）：連続した曜日は Mo-Fr にまとめる
        idx = sorted(DAYS.index(x) for x in days)
        runs, start = [], idx[0]
        for i, v in enumerate(idx):
            if i == len(idx) - 1 or idx[i + 1] != v + 1:
                runs.append((start, v)); start = idx[i + 1] if i + 1 < len(idx) else None
        for a, b in runs:
            dd = DAY_JP[DAYS[a]] if a == b else DAY_JP[DAYS[a]] + '-' + DAY_JP[DAYS[b]]
            for sp in spans: opening.append(dd + ' ' + sp)
    return opening, sched, bad


def build_opening(sched):
    """曜日ごとの schedule（''=休み）→ 検索用 openingHours。連続した曜日は Mo-Fr にまとめる"""
    out, by_span = [], {}
    for x in DAYS:
        sp = sched.get(DAY_KEY[x], '')
        if sp: by_span.setdefault(sp, []).append(DAYS.index(x))
    for sp, idx in by_span.items():
        runs, start = [], idx[0]
        for i, v in enumerate(idx):
            if i == len(idx) - 1 or idx[i + 1] != v + 1:
                runs.append((start, v)); start = idx[i + 1] if i + 1 < len(idx) else None
        for a, b in runs:
            dd = DAY_JP[DAYS[a]] if a == b else DAY_JP[DAYS[a]] + '-' + DAY_JP[DAYS[b]]
            for one in sp.split(','): out.append(dd + ' ' + one)
    return out


def parse_holiday_days(text):
    """定休日の文に出てくる曜日（「日曜・祝日」→ ['日']）"""
    t = re.sub(r'第\s*[0-9０-９一二三四五]\s*[月火水木金土日]曜日?', '', text)  # 「第3月曜日」は毎週の休みではない
    t = re.sub(r'(雨の日|祝日|平日|休日|毎日|定休日|不定休)', '', t).replace('曜日', '曜')  # 「火曜日」の日を日曜と読まない
    return [x for x in DAYS if re.search(x + r'(曜|・|、|$|\s|と|[月火水木金土日])', t)]


def nth_holidays(text):
    """定休日の文の「第3火曜」→ [('3', '火')]（整備の箱69）"""
    t = text.translate(str.maketrans('０１２３４５', '012345')).translate(str.maketrans('一二三四五', '12345'))
    return [(n, d) for n, d in re.findall(r'第\s*([1-5])\s*([月火水木金土日])曜', t)]


def nth_dates(nth, months=13):
    """[('3', '火')] → これから約1年の、その日の日付（"YYYY-MM-DD"）。営業時間の部品の holidays（「いま営業中」が休みと分かる）"""
    import datetime as dt
    today = (dt.datetime.utcnow() + dt.timedelta(hours=9)).date()
    out = []
    y, m = today.year, today.month
    for _ in range(months):
        for n, d in nth:
            first = dt.date(y, m, 1); wd = DAYS.index(d)
            day = first + dt.timedelta(days=(wd - first.weekday()) % 7 + 7 * (int(n) - 1))
            if day.month == m and day >= today: out.append(day.isoformat())
        m += 1
        if m > 12: y, m = y + 1, 1
    return sorted(out)


def parse_menu_line(line):
    """1行 → (名前, 料金, 時間, ひとこと, 分けられたか)。区切りは / ／ ｜ |"""
    parts = [p.strip() for p in re.split(r'[/／｜|]', line)]
    if len(parts) < 2 or not parts[0]: return line.strip(), '', '', '', False
    parts += [''] * (4 - len(parts))
    return parts[0], parts[1], parts[2], parts[3], True


def parse_faq_line(line):
    m = re.split(r'\s*(?:→|->|⇒|＝|=>)\s*', line, maxsplit=1)
    if len(m) == 2 and m[0].strip() and m[1].strip(): return m[0].strip(), m[1].strip()
    m = re.match(r'^(.+?[？?])\s*(.+)$', line)
    if m: return m.group(1).strip(), m.group(2).strip()
    return line.strip(), ''


SNS_URL = {'instagram': ('Instagram', 'https://www.instagram.com/%s/'), 'インスタ': ('Instagram', 'https://www.instagram.com/%s/'),
           'x': ('X', 'https://x.com/%s'), 'twitter': ('X', 'https://x.com/%s'), 'ツイッター': ('X', 'https://x.com/%s'),
           'facebook': ('Facebook', 'https://www.facebook.com/%s'), 'フェイスブック': ('Facebook', 'https://www.facebook.com/%s'),
           'tiktok': ('TikTok', 'https://www.tiktok.com/@%s'), 'ティックトック': ('TikTok', 'https://www.tiktok.com/@%s')}


def sns_from_handle(line):
    """「Instagram @name」「X: name」→ {'name','url'}。読めなければ None"""
    m = re.match(r'^\s*([A-Za-zぁ-んァ-ヶ]+)\s*[:：]?\s*@?([A-Za-z0-9_.]+)\s*$', line)
    if not m: return None
    k = SNS_URL.get(m.group(1).lower())
    return {'name': k[0], 'url': k[1] % m.group(2)} if k else None


def sns_name(url):
    for k, n in (('instagram', 'Instagram'), ('facebook', 'Facebook'), ('twitter', 'X'), ('x.com', 'X'), ('tiktok', 'TikTok'),
                 ('youtube', 'YouTube'), ('youtu.be', 'YouTube'), ('line.me', 'LINE'), ('lin.ee', 'LINE'), ('threads', 'Threads')):
        if k in url.lower(): return n
    return 'SNS'


# ---------- 答えの読み分け（2026/11/28 聞き取りの道具の直し B1〜B4・B6） ----------
NONE_RX = re.compile(r'^(なし|無し|ない|無い|ありません|持っていない|使っていない|-|ー|―|×)$')  # 「なし」と書いた答え（05 公式LINE など）。空と同じに扱う
YES_RX = re.compile(r'^(はい|良い|よい|いい|OK|ok|ＯＫ|大丈夫|かまわない|構わない|載せてよい|載せていい|問題ない)[。!！]?$')  # 答え全体で見る（「いいえ」「良いけど顔はNG」を載せてよいと読まない。別の目 11/28）
REQ_RX = re.compile(r'[（(]([^（）()]*(?:ほしい|欲しい|ください|下さい|お願い|いい感じ|良い感じ|おまかせ|お任せ)[^（）()]*)[）)]')


def split_request(v):
    """答えから、作る人への頼み（「(いい感じに言葉を考えてほしい)」のようなかっこ書き）を外す → (残りの文, [頼み])。公開の文に頼みを出さない（B2）"""
    reqs = [m.group(1).strip() for m in REQ_RX.finditer(v)]
    return REQ_RX.sub('', v).strip(), reqs


def guess_gyoushu(kind):
    """お店の種類 → 素材写真のフォルダ名（~/src/_素材写真/<業種>/）。フォルダ名が種類の言葉に入っていれば、いちばん長いものを選ぶ
    （「飲食店・カフェ」→ カフェ、「web制作会社」→ WEB制作）。合うものが無ければ ''（B4）"""
    try:
        sys.path.insert(0, HERE)
        from make_site import stock_folders
        folders = stock_folders()
    except Exception:
        return ''
    k = kind.lower()
    hit = [f for f in folders if f.lower() in k]
    if not hit:  # 「伐採・草刈り」のようなフォルダは、その一部（2字以上）でも見る
        hit = [f for f in folders if any(len(x) >= 2 and x.lower() in k for x in f.split('・'))]
    if hit: return max(hit, key=len)
    for words, gy in FOOD_NEAR:  # 飲食の「その他」（定食屋など）：合うフォルダが無ければ近い素材に寄せる（2026/12/01 整備の箱64。前は試作を作らずに止まった）
        if any(w in kind for w in words) and gy in folders: return gy
    return ''


# 飲食の「その他」→ 近い素材のフォルダ（先に当たったもの）。和の料理は居酒屋（刺身・おでん・座敷）、甘いもの・喫茶はカフェ。寄せたことは確かめたい所.md に出す
FOOD_NEAR = [(('喫茶', 'スイーツ', 'ケーキ', '甘味', 'ジェラート', 'クレープ'), 'カフェ'),
             (('定食', '食堂', '和食', '料理', '寿司', 'そば', 'うどん', 'ラーメン', '弁当', '洋食', '中華', '焼肉', 'お好み焼き', 'レストラン', '飲食'), '居酒屋')]


ENTRY_WORDS = [('form', r'(?<!予約)フォーム'), ('tel', r'電話'), ('line', r'LINE|(?<!オン)ライン|ﾗｲﾝ'), ('reserve', r'ネット|オンライン|予約サービス|予約フォーム|今使って|web予約|WEB予約'), ('dm', r'DM|インスタ')]  # 「オンライン予約」は LINE でない・「予約フォーム」はネット予約（別の目 11/28）


def entry_keys(text, as_answered=False):
    """予約の受け方の答え → 入口の名前（make_site の entry_order）を、答えに出てきた順に（B6）。
    as_answered：聞き取り A5（「先に選んだものを先に出します」）は答えの順のまま（2026/12/01 整備の箱68。前は電話をいつも後ろにしていた）"""
    pos = []
    for k, rx in ENTRY_WORDS:
        m = re.search(rx, text, re.I)
        if m: pos.append((m.start(), k))
    keys = [k for _, k in sorted(pos)]
    if as_answered: return keys
    # ネットで 24 時間受けられる入口（ネット予約・フォーム）を電話より先に（11/25 の試し：フォーム・ネット予約を選んだのに「電話」が先、が 2 回）。同じ組の中は答えの順
    return sorted(keys, key=lambda k: {'reserve': 0, 'form': 0, 'line': 1, 'dm': 1, 'tel': 2}[k])


def tel_hyphen(t):
    """ハイフンのない電話番号に区切りを入れる。携帯・IP（070/080/090/050 の 11 けた）と 0120・0800 だけ。ほかは市外局番の長さが決まらないので ''"""
    d = re.sub(r'\D', '', t)
    if len(d) == 11 and d[:3] in ('070', '080', '090', '050'): return f'{d[:3]}-{d[3:7]}-{d[7:]}'
    if len(d) == 10 and d[:4] == '0120': return f'{d[:4]}-{d[4:7]}-{d[7:]}'
    if len(d) == 11 and d[:4] == '0800': return f'{d[:4]}-{d[4:7]}-{d[7:]}'
    return ''


# 店の場所に来てもらう店ではない業種（会社・事務所）。見出しを「店舗情報」でなく「会社概要」にする（2026/11/30 聞き取りの通し：web制作で「店舗情報」）
COMPANY_RX = re.compile(r'会社|事務所|制作|代行|コンサル|[Ww][Ee][Bb]')  # 「ヘアデザイン」「FITNESS」に当たらないように（11/30 別の目）


# ---------- 本体 ----------
def convert(qs, ans):
    """答え → (site.json の辞書, 確かめたい所の辞書)"""
    note = {'blank': [], 'conflict': [], 'menu': [], 'skip': [], 'photo': [], 'text': [], 'other': [], 'password': []}

    def A(k):
        """答え（空・SKIP は ''。パスワードらしければ使わない）"""
        v = (ans.get(k) or '').strip()
        if not v: return ''
        if v == SKIP or v.startswith(SKIP): note['skip'].append(k); return ''
        if PASSWORD_RX.search(v):
            note['password'].append(k); return ''
        return v

    def label(k): return qs.get(k, k)
    def q_blank(k):
        if not A(k) and k not in note['password']: note['blank'].append(k)

    c = {}
    a5 = any('A5 の答えから' in str(v) for v in qs.values())  # 聞き取り A5 の答え（店主が選んだ答え。整備の箱67・68）
    # 1. お店の基本
    for k in ('01', '02', '03', '06', '17', '23', '30'): q_blank(k)
    name = A('01') or '（お店の名前）'
    c['slug'] = 'site'; c['name'] = name; c['short_name'] = name
    if len(name) > 10: note['other'].append(f'お店の名前が長い（{len(name)}文字）→ 短い呼び名（short_name）を聞く')
    addr = A('03'); area, city = split_city(addr) if addr else ('', '')
    if addr:
        c['address'] = addr
        if area: c['area'] = area
        else: note['other'].append('住所から市町が読み取れなかった → area（市町）を確かめる')
        c['map_query'] = name + ' ' + addr
    kind = A('02')
    if kind:
        c['kind'] = kind + ('｜' + city if city else '')
        c['schema_type'], yomi = schema_of(kind)
        if yomi is None: note['other'].append(f'業種が「その他」（{kind}）→ 見本の業種に近いものを選ぶ')
    gy = guess_gyoushu(kind) if kind else ''
    if gy == '居酒屋' and '居酒屋' not in kind and not re.search(r'酒|バー|飲み', kind):  # 定食屋などを居酒屋の素材に寄せたとき、お酒の写真は使わない（整備の箱64）
        c['stock_avoid'] = ['sake', 'drink', 'beer', 'lantern', 'tsukune', 'yakitori_egg', 'izakaya_course', 'izakaya_sashimi', 'kushi_table', 'in_lamps', 'yakitori_steam']  # course・kushi_table はジョッキ、in_lamps は提灯の字、izakaya_sashimi・yakitori_steam は wa_sashimi・wa_yakiba と同じ写真（別の目 12/01）  # つくね（＝yakitori_egg と同じ写真）はジョッキが写る・提灯の外観は看板の字（別の目 12/01）
    if gy and gy not in kind:
        note['photo'].insert(0, f'素材写真：「{kind}」の素材フォルダが無いので、近い「{gy}」の写真に寄せた（整備の箱64）→ 写真が料理・お店に合っているか見る（お酒など合わない写真は差しかえ）')
    if gy:
        c['業種'] = gy  # 素材写真のフォルダ。make_site がトップとメニューのカードに写真を入れ、電話の欄の文も業種で選ぶ（B4・B6）
        note['photo'].append(f'素材写真：業種「{gy}」の写真を仮に入れる（_素材写真/{gy}/）→ 合っているか見る。お店の写真が届いたら差しかえ')
        note['photo'].append('お店の写真 3 枚（外観・店内・いちばん人気のメニューや仕事の様子）をもらう → 届くまでは素材写真（「写真はイメージです」）。'
                             '素材一覧.md で「使わない」とした写真（実在の看板・外国の文字など）は make_site が使わない（2026/11/30 想永の通し④）')
    else:
        note['other'].insert(0, f'業種「{kind or "（答えなし）"}」に合う素材写真のフォルダがない → 試作はまだ作っていません。site.json に "業種": "〇〇" を1行書いてから make_site.py を動かす'
                             '（今あるフォルダは ~/src/_素材写真/ を見る）')
    tel = A('04')
    if tel:
        if re.match(r'^[\d\-‐－() 　]{9,15}$', tel):
            c['tel'] = tel.replace('－', '-').replace('‐', '-').replace(' ', '').replace('　', '')
            if '-' not in c['tel']:  # ハイフンなし（2026/11/30 聞き取りの通し：携帯の 090… がつながって読みにくい）。区切りが決まる番号だけ入れる
                t2 = tel_hyphen(c['tel'])
                if t2: c['tel'] = t2
                else: note['other'].append(f'電話番号にハイフンがない（{tel}）→ 市外局番の区切りを確かめて site.json の tel を直す')
        else: note['other'].append(f'電話番号の形が読めない（{tel}）→ 確かめる')
    ln = A('05')
    if NONE_RX.match(ln): ln = ''  # 「なし」は空と同じ（B3。前は「ID でも URL でもない」と出ていた）
    if ln:
        if ln.startswith('@'): c['line_id'] = ln; c['line_url'] = 'https://line.me/R/ti/p/' + ln
        elif ln.startswith('http'): c['line_url'] = ln
        else: note['other'].append(f'公式LINE の書き方が ID（@〜）でも URL でもない（{ln}）→ 確かめる')
    hours = A('06'); opening, sched, bad_hours = [], {}, []; nth = []
    if hours:
        c['hours'] = ' / '.join(l.strip() for l in hours.splitlines() if l.strip())
        opening, sched, bad_hours = parse_hours(hours)
        if opening: c['opening_hours'] = opening
        if any(re.match(r'^\s*\d{1,2}[:：時]', l) for l in hours.splitlines()): note['other'].append('営業時間：曜日がない行は「毎日」と読みました → 合っているか確かめる')
        if bad_hours: note['other'].append('営業時間で読めなかった行（検索用の形にできない）：' + '／'.join(bad_hours))
    hol = A('07')
    if hol:
        c['holiday'] = hol
        for d in parse_holiday_days(hol): sched[DAY_KEY[d]] = ''  # 定休日は休み（営業時間の行と食い違うときも定休日を優先）
        nth = nth_holidays(hol)  # 「第3火曜」（整備の箱69）：営業時間の表のその曜日に書き、「いま営業中」の休みの日にも入れる
        if c.get('opening_hours'): c['opening_hours'] = build_opening(sched) or c['opening_hours']
    if A('08'): c['parking'] = A('08')
    pay = [p.strip() for p in A('09').split(',') if p.strip() and p.strip() != SKIP]
    if pay: c['payment'] = '・'.join(pay)
    sns = []
    for l in A('10').splitlines():
        l = l.strip()
        if not l: continue
        if l.startswith('http'): sns.append({'name': sns_name(l), 'url': l})
        else:
            u = sns_from_handle(l)  # 「Instagram @name」のようなユーザー名だけの行
            if u: sns.append(u); note['other'].append(f'SNS「{l}」→ {u["url"]} と読みました。合っているか確かめる')
            else: note['other'].append(f'SNS の行が URL ではない（{l}）→ URL を聞く')
    if sns: c['sns'] = sns
    # 11 は使わない（Lift-Off との連絡先。site.json にも確かめたい所にも書かない）

    # 2. メニューと料金
    if not A('12') and not A('12b'): note['blank'].append('12')  # 12 は書くか、12b「別に送る」にチェックのどちらか
    menus, rows = [], []
    menu_lines = [l for l in A('12').splitlines() if l.strip()]
    if A('12b') and not menu_lines:
        note['other'].append('12 メニュー：「メニュー表の写真・データを別に送る」にチェック → 受け取ってから menus と料金を作る（今は menus なし）')
    ref = [l.strip() for l in menu_lines if re.search(r'(HP|ＨＰ|ホームページ|サイト|インスタ|URL|チラシ|メニュー表).{0,4}(参照|を見て|見てください)', l, re.I)]  # 「Lift-offHP参照」のような答え（B3。前はそのままメニューの名前になった）
    if ref:
        note['other'].append('12 メニュー：「' + '／'.join(ref) + '」→ 中身が書かれていない。見る先（URL・写真）を受け取ってから menus と料金を作る（今はその行を入れていない）')
        menu_lines = [l for l in menu_lines if l.strip() not in ref]
    if any(re.match(r'^\s*(別送|あとで送る|写真で送る|データで送る)', l) for l in menu_lines):
        note['other'].append('12 メニュー：「別送」→ メニューの写真・データを受け取ってから menus と料金を作る（今は menus なし）')
        menu_lines = [l for l in menu_lines if not re.match(r'^\s*(別送|あとで送る|写真で送る|データで送る)', l)]
    for i, l in enumerate(menu_lines, 1):
        nm, price, tm, text, ok = parse_menu_line(l)
        if not ok: note['menu'].append(l.strip())
        mid = 'm%d' % i
        m = {'id': mid, 'name': nm, 'image': f'images/menu-{mid}.svg', 'w': 1000, 'h': 750, 'alt': nm + 'の写真'}
        if text: m['text'] = text
        if price: m['price'] = price
        if tm: m['price_note'] = tm
        menus.append(m); rows.append({'label': nm, 'text': (tm + ('　' if tm and text else '') + text).strip(), 'price': price or 'お問い合わせください'})
    if menus:
        c['menus'] = menus[:6]
        if len(menus) > 6: c['price_table'] = {'title': '料金表', 'rows': rows}; note['other'].append(f'メニューが {len(menus)} 行 → 写真つきは先頭の 6 つ、全部は料金表に入れた。並びを確かめる')
    if A('13'): c['menu_note'] = A('13')

    # 3. 写真・ロゴ
    ph = A('14'); link = A('14b')
    if ph.startswith('LINE'): note['photo'].append('写真：LINE で受け取る → photos.py で縮小・位置情報を消してから images/ に入れる（menus の image を差しかえる）')
    elif ph.startswith('Google') or 'リンク' in ph:
        note['photo'].append('写真：リンクから受け取る → photos.py で縮小・位置情報を消してから images/ に入れる' + (f'　リンク：{link}' if link else '　※リンク欄（14b）が空'))
    elif ph.startswith('まだない'): note['photo'].append('写真：まだない → 撮り方を伝える（横向きで多めに）。それまでは仮画像')
    elif '14' in note['skip']: note['photo'].append('写真：「わからない・あとで」→ 打ち合わせで送り方を決める')
    else: note['photo'].append('写真：答えなし → 打ち合わせで送り方を決める')
    lg = A('15'); tb = THEME_OF.get(A('17'), 'salon')
    if A('17') and A('17') not in THEME_OF:  # 選択肢にない雰囲気（「クール」など）。前は黙って「やわらか」にしていた（B1）
        note['other'].append(f'雰囲気：選択肢にない答え「{A("17")}」→ 仮に「やわらか」（salon）で作った。近い雰囲気（' + '・'.join(THEME_OF) + '）を打ち合わせで決める')
    if lg.startswith('ある'):
        note['photo'].append('ロゴ：ある（' + lg + '）→ 受け取ったら images/logo.png に入れ、site.json の logo に書く')
    elif lg and lg != 'ない' and not NONE_RX.match(lg):  # 選択肢にない答え（「〇〇ロゴ」など）。前は「答えなし」と読んでいた（B3）
        c['mark'] = MARK_OF[tb]
        note['photo'].append(f'ロゴ：選択肢にない答え「{lg}」→ ロゴがあるらしい。データを受け取るまで仮に印（mark）を雰囲気から選んだ（{MARK_OF[tb]}）')
    else:
        c['mark'] = MARK_OF[tb]
        if '15' in note['skip']: note['photo'].append('ロゴ：「わからない・あとで」→ 仮に印（mark）を雰囲気から選んだ（' + MARK_OF[tb] + '）。あるかどうかを打ち合わせで聞く')
        elif lg == 'ない' or NONE_RX.match(lg): note['photo'].append('ロゴ：ない → 印（mark）を雰囲気から選んだ（' + MARK_OF[tb] + '）。ロゴを作るなら別料金（料金表）')
        else: note['photo'].append('ロゴ：答えなし → 仮に印（mark）を雰囲気から選んだ（' + MARK_OF[tb] + '）。あるかどうかを打ち合わせで聞く')
    ok16 = A('16')
    if ok16 and YES_RX.match(ok16): pass  # 「はい」「良い」「OK」など＝載せてよい（B3。前は「はい」以外を全部「相談したい」と読んでいた）
    elif ok16.startswith('相談'): note['photo'].append('写真の掲載：「相談したい」→ 了承をもらうまで写真は使わない')
    elif ok16: note['photo'].append(f'写真の掲載：選択肢にない答え「{ok16}」→ 載せてよいか読めない。了承を確かめるまで写真は使わない')
    else: note['photo'].append('写真の掲載：答えなし → 了承を確かめてから使う')

    # 4. 好み・伝えたいこと
    sys.path.insert(0, HERE)
    try:
        from make_site import THEMES
        T = THEMES[tb]
    except Exception:
        T = {'dark': '#23221f', 'pale': '#ffffff', 'hero_style': 'dark'}
    c['theme_base'] = tb; c['font'] = FONT_OF[tb]
    if kind and COMPANY_RX.search(kind): c['info_title'] = '会社概要'; c['info_eyebrow'] = 'company'  # 2026/11/30（上の COMPANY_RX）
    c['tel_note'] = ''  # 電話の欄の文は業種の決まり文を出さない（答えにない約束になるため。2026/11/30 聞き取りの通し）。店主に聞いて書くときは site.json の tel_note に
    c['hero_sub'] = 'narabi'  # トップに写真2枚（整備の箱65・点数表 B3・本人 12/1 16:00）。'narabi'＝横か縦に並ぶ／'slide'＝時間で切り替わる。お店ごとに site.json で選ぶ。make_site が素材から2枚目を入れる。出さないなら false
    c['style'] = 'v2'  # 新しく作るお店の見た目は新しい型（2026/11/26 本人 11:27「新しく作るお店の標準を style v2 に」。今あるお店は書いていないので今までの見た目のまま）
    c['hero_style'] = T.get('hero_style', 'dark')  # 上の部分の明るさは雰囲気から（やわらか・さわやか・シンプル・元気＝light、和・上品＝dark）
    col = re.sub(r'^[^A-Za-z0-9ぁ-んァ-ヶ一-龥]+', '', A('18')).strip()  # 選択肢の頭の色の四角(🟥など)を外す
    if col == '白・黒': note['other'].append('好きな色「白・黒」→ 雰囲気の色のまま（上書きしていない）。白・黒でよいか打ち合わせで聞く')
    if col and col != '白・黒':
        if col in COLORS:
            pr, pd, pl = COLORS[col]
            hero_bg = T['pale'] if c['hero_style'] == 'light' else T['dark']
            if contrast('#ffffff', pr) >= 3.0 and contrast(pr, hero_bg) >= 1.5 and contrast(pr, T['dark']) >= 1.5:
                c['theme'] = {'primary': pr, 'primary_deep': pd, 'pale': pl}
            else:
                note['other'].append(f'好きな色「{col}」は雰囲気「{A("17")}」の色と見分けにくい（上書きしていない）→ 打ち合わせで決める')
        else:
            note['other'].append(f'好きな色「{col}」（その他）→ 色（theme の primary）を打ち合わせで決める')
    catch, req = split_request(A('19'))
    if catch or req:
        c['catch'] = (('' if a5 else '(案)') + catch) if catch else name  # 答えのままは (案) を付ける（B2）。A5 の店主のひとこと（選んだ答え）は付けない（整備の箱67）。店名だけのときは付けない（店名は事実。2026/11/30 想永の通し「(案)が店名の前に出る」）
        note['text'].append(('19 決め文句 → 答えをそのまま (案) で入れた。文を整える' if catch else '19 決め文句：頼みだけだった → 店名をそのまま入れた（(案) は付けない）。文を作る') + ('（頼み：「' + '」「'.join(req) + '」）' if req else ''))
    else: c['catch'] = name; note['text'].append('19 決め文句：答えなし → 文を作る（今は店名をそのまま入れた。店名の前に「(案)」は付けない＝2026/11/30 想永の通し）')
    who, req20 = split_request(A('20'))
    if req20: note['text'].append('20 来てほしいお客さん：頼み「' + '」「'.join(req20) + '」→ 文を作るときに')
    if who:
        pre = '' if a5 else '(案)'  # A5 は店主が選んだ答えを一言の文にしてある（form_a5.who_sentence。整備の箱67）
        c['lead'] = pre + who; c['description'] = pre + who
        note['text'].append('20 来てほしいお客さん → lead・description の文を作る（答えをそのまま (案) で入れた）')
    else: note['text'].append('20 来てほしいお客さん：答えなし → lead・description の文を作る')
    if city and kind: c['title_place'] = ('' if a5 else '(案)') + city + 'の' + kind; note['text'].append('title_place（検索の題名）→ 文を整える')
    d21, req21 = split_request(A('21'))
    if req21: note['text'].append('21 ほかのお店との違い：頼み「' + '」「'.join(req21) + '」→ 文を作るときに')
    diff = [l.strip() for l in re.split(r'[\n／/]', d21) if l.strip()]  # 1行に1つ。／や/で区切ってあっても分ける
    parts = {}
    if diff:
        parts['strengths'] = {'title': '選ばれる理由', 'items': [{'title': ('' if a5 else '(案)') + l} for l in diff[:4]]}  # A5 は店主が選んだ答えなので (案) なし（整備の箱67）
        note['text'].append('21 ほかのお店との違い → 選ばれる理由（strengths）の文を作る（言い切らない）')
    refs = [l.strip() for l in A('22').splitlines() if l.strip()]
    if refs: note['other'].append('参考にしたいホームページ：' + '／'.join(refs) + '（雰囲気・並びの参考に。中身はまねない）')

    # 5. 欲しい機能
    main = A('23'); rsv = A('24')
    if main == '予約がメイン': c['reserve_title'] = 'ご予約'
    elif main == '問い合わせがメイン': c['reserve_title'] = 'お問い合わせ'
    elif main == '両方': c['reserve_title'] = 'ご予約・お問い合わせ'
    elif main.startswith('まだ'): note['other'].append('23 予約と問い合わせ：「まだわからない」→ 打ち合わせで決める')
    elif main:  # 選択肢にない答え（「フォームから」など）。前は全部「まだわからない」と読んでいた（B3）
        r_ = bool(re.search(r'予約', main)); q_ = bool(re.search(r'問い?合わせ|相談|フォーム|見積', main))
        if r_ or q_:
            c['reserve_title'] = 'ご予約・お問い合わせ' if (r_ and q_) else ('ご予約' if r_ else 'お問い合わせ')
            note['other'].append(f'23 予約と問い合わせ：選択肢にない答え「{main}」→「' + ('両方' if (r_ and q_) else ('予約がメイン' if r_ else '問い合わせがメイン')) + '」と読んだ。合っているか確かめる')
        else: note['other'].append(f'23 予約と問い合わせ：選択肢にない答え「{main}」→ 読めない。打ち合わせで決める')
    if main == '予約がメイン' and rsv == '使わない': note['conflict'].append('予約がメインなのに、予約の受け方が「使わない」')
    if main == '予約がメイン' and not (c.get('tel') or c.get('line_url')) and not rsv.startswith('今使'): note['conflict'].append('予約がメインなのに、電話も LINE もない（予約の入口がない）')
    if main == '問い合わせがメイン' and 'お問い合わせフォーム' not in A('26') and not (c.get('tel') or c.get('line_url')): note['conflict'].append('問い合わせがメインなのに、電話・LINE・フォームのどれもない')
    if rsv.startswith('ネットで受けたい(決まった') or rsv.startswith('ネットで受けたい（決まった'): note['other'].append('24 ネット予約（決まった時間を選ぶだけ）→ 予約カレンダー（ご契約のお店 初期 22,000円〜＋月 3,300円。松のプランは込み）の候補。見積もりに入れるか決める')
    elif rsv.startswith('ネットで受けたい'): note['conflict'].append('ネット予約で「複雑」（メニューの組み合わせ・担当者を選ぶ）を選んでいる → 作る前に金額を伝える（料金表の決まり）')
    elif rsv.startswith('今使っている'): note['other'].append('24 今使っている予約サービスがある → その URL を聞いて reserve_url に入れる')
    inc = A('25')
    if inc == 'はい' and 'strengths' not in parts: note['other'].append('25 お客さんを増やすことを一番に → 選ばれる理由（21）が空なので、打ち合わせで 2〜4 個聞く')
    feats = [f.strip() for f in A('26').split(',') if f.strip()]
    for f in feats:
        key = next((v for k, v in FEATURES.items() if f.startswith(k)), None)
        if key == 'form': parts['form'] = {'endpoint': ''}; note['other'].append('26 お問い合わせフォーム → 受け口にお店を足して（uketsuke の 1店ふやす手順）、form に "uketsuke": "お店の印" を入れる。「フォームの管理」月 550円 を見積もりに')
        elif key == 'shop': note['other'].append('26 ネットで売る → 商品ページ（ご契約のお店 22,000円〜・5点まで）。商品の名前・金額・写真・特定商取引法の表示を聞いてから parts.shop に書く')
        elif key == 'news': note['other'].append('26 お知らせ → 最初のお知らせの文（日付つき）を 1〜3 件聞いてから parts.news に書く')
        elif key == 'voices': note['other'].append('26 お客様の声 → 実在のお客様の声と掲載の了承（consent）がないと入れられない。了承の取り方を話す')
        elif key == 'hours':
            if sched and all(k in sched for k in DAY_KEY.values()):
                parts['hours'] = {'title': '営業時間', 'schedule': {k: sched[k] for k in DAY_KEY.values()}}
                if nth:  # 第3火曜など（整備の箱69）
                    parts['hours']['day_notes'] = {DAY_KEY[d]: '第' + '・'.join(n for n, dd in nth if dd == d) + d + '曜は定休日' for _, d in nth}
                    parts['hours']['holidays'] = nth_dates(nth)
                    parts['hours']['note'] = '・'.join(f'第{n}{d}曜' for n, d in nth) + 'はお休みです。'
            else: note['other'].append('26 営業時間の表示 → 曜日ごとの時間が全部そろっていない（06 と 07 から読めた分：' + ('・'.join(k for k in DAY_KEY.values() if k in sched) or 'なし') + '）→ 打ち合わせでそろえる')
        elif key == 'areas':
            if city: parts['areas'] = {'main': [city]}; note['other'].append('26 対応エリア → 近くの市町（also）を聞いて足す')
            else: note['other'].append('26 対応エリア → 市町が読めなかったので、打ち合わせで聞く')
        elif key == 'video': note['other'].append('26 動画 → お店の動画（YouTube の ID か mp4）を受け取ってから parts.video に書く')
        elif key == 'lightbox': parts['lightbox'] = True
        else: note['other'].append(f'26 欲しい機能に知らないものがある（{f}）')
    # 入口の順（B6）：予約の受け方（24）・予約と問い合わせ（23）の答えに出てきた順に、最初の画面・下の帯・メニューのカードのボタンを並べる（make_site の entry_order）
    eo = entry_keys(rsv + ' ' + main, as_answered=a5)
    if 'form' in eo and 'form' not in parts:  # フォームの部品は足さない（欲しい機能 26 で選んだときだけ）。確かめたい所に出す（別の目 11/28）
        note['other'].append('24 予約の受け方に「フォーム」があるのに、欲しい機能（26）にお問い合わせフォームがない → 入れるか打ち合わせで決める（入れるなら受け口のお店の印と「フォームの管理」月 550円）')
    if not eo and main == '問い合わせがメイン' and 'form' in parts: eo = ['form']
    have = {'form': 'form' in parts, 'tel': bool(c.get('tel')), 'line': bool(c.get('line_url')), 'reserve': bool(c.get('reserve_url')), 'dm': bool(c.get('dm_url'))}
    gone = [k for k in eo if not have[k]]  # まだ無い入口は並びに書かない（make_site も出さない。check_site 18 と食い違わないように）
    if gone: note['other'].append('入口：答えにあるが、まだ無い入口 → ' + '・'.join({'form': 'フォーム', 'tel': '電話', 'line': 'LINE', 'reserve': 'ネット予約（予約のURL）', 'dm': 'インスタのDM'}[k] for k in gone) + '（用意できたら entry_order に足す）')
    eo = [k for k in eo if have[k]]
    if len(eo) >= 3:  # 3 つ以上（「全部」）は並びの好みが読めないので書かない（make_site の今までの並び＝ネット予約→LINE→…）
        note['other'].append('入口：' + str(len(eo)) + ' つ選んだ → 並びは道具のまま（ネット予約→LINE→インスタのDM→電話）。いちばん使ってほしい入口があれば entry_order に書く'); eo = []
    if eo:
        c['entry_order'] = eo
        note['other'].append('入口の順：' + '→'.join({'form': 'フォーム', 'tel': '電話', 'line': 'LINE', 'reserve': 'ネット予約', 'dm': 'インスタのDM'}[k] for k in eo) + '（24・23 の答えから。最初のボタンとメニューのボタンがこの順）→ 合っているか確かめる')
    if parts: c['parts'] = parts
    if no_entry(c):  # 連絡の入口が1つも無い（2026/11/30 想永の通し③。前は make_site の「"tel"…を書いてください」で止まっていた）
        note['conflict'].insert(0, '電話番号も LINE もありません（お客さんが連絡する入口が無い）→ 試作はまだ作っていません。お店に「電話番号」か「お店用の LINE」のどちらかを聞いて、'
                                   'site.json の "tel" か "line_url" に書いてから make_site.py を動かす（聞き取りで「電話か LINE のどちらか」を必ず答えてもらう）')

    # 6. ほか
    faq = []
    for l in [l for l in A('27').splitlines() if l.strip()]:
        q, a = parse_faq_line(l)
        if a: faq.append({'q': q, 'a': a})
        else: note['menu'].append('（よくある質問）答えの部分が読めない：' + l.strip())
    if faq: c['faq'] = faq
    else: note['text'].append('27 よくある質問：答えなし → 業種の見本から案を作る')
    flow = []
    for l in [l for l in A('28').splitlines() if l.strip()]:
        t, _, x = l.partition('/')
        flow.append({'title': t.strip(), 'text': x.strip()} if x.strip() else {'title': t.strip()})
    if flow: c['flow'] = flow
    if A('29'): note['other'].append('29 ほかに伝えたいこと：' + A('29').replace('\n', '／'))
    if A('30') != '同意する': note['other'].append('30 同意：「同意する」になっていない → 作る前に同意をもらう')
    return c, note


def no_entry(c):
    """連絡の入口（電話・LINE・フォーム・インスタのDM・ネット予約）が1つも無いか（make_site が止まる形と同じ）"""
    return not (c.get('tel') or c.get('line_url') or c.get('reserve_url') or c.get('dm_url') or c.get('form_url') or 'form' in (c.get('parts') or {}))


def write_notes(path, qs, note, row_no, src):
    L = ['# 確かめたい所（打ち合わせで聞く）', '', f'- 元：{os.path.basename(src)} の {row_no} 行目（{time.strftime("%Y/%m/%d %H:%M")} に作成）', '- site.json の「(案)」が付いた所は、チャットの Claude が文を作り、担当者が確かめる', '']
    def sec(title, items, empty):
        L.append('## ' + title)
        L.extend(['- ' + x for x in items] if items else ['- ' + empty]); L.append('')
    sec('① ★の質問の空欄', [qs.get(k, k) for k in dict.fromkeys(note['blank'])], 'なし')
    sec('② 食い違い（作る前に決める・金額を伝える）', note['conflict'], 'なし')
    sec('③ 分けられなかった行（メニューは「名前/料金/時間/ひとこと」）', note['menu'], 'なし')
    sec('④ 「わからない・あとで」の質問', [qs.get(k, k) for k in dict.fromkeys(note['skip'])], 'なし')
    sec('⑤ 写真・ロゴの送り方', note['photo'], 'なし')
    sec('⑥ 文を作る項目（(案) を付けて入れた）', note['text'], 'なし')
    sec('⑦ そのほか確かめること', note['other'], 'なし')
    if note['password']: L += ['## ⑧ 注意', '- パスワードが書かれていたので使っていません（質問 ' + '・'.join(note['password']) + '）', '']
    open(path, 'w', encoding='utf-8').write('\n'.join(L))


KATACHI = os.path.expanduser(os.environ.get('KATACHI_PY') or os.path.join(HERE, '..', '..', 'sonoba-shisaku', 'tools', 'katachi.py'))  # しさくんの仕上がりの形（~/src/sonoba-shisaku。正本はしさくん。ここでは呼ぶだけ）


def put_katachi(outdir, c):
    """make_site のあと、しさくんの仕上がりの形（katachi.py）を当てる（2026/12/01 整備の箱72。本人 11/30「メニュー料金の写真の斜め」=形2）。
    site.json の "_形"（1〜4）があればその形、無ければ 2（ずらし重ね）。katachi.py が無い・失敗しても試作は残す（形なしのまま。確かめたい所に出す）"""
    n = c.get('_形') or 2
    if not os.path.exists(KATACHI):
        print(f'ℹ️ 仕上がりの形は当てていません（{KATACHI} が無い）'); return
    r = subprocess.run([sys.executable, KATACHI, '当てる', outdir, '--形', str(n)], capture_output=True, text=True)
    if r.returncode == 0: print(f'仕上がりの形 {n} を当てました（しさくんの katachi.py。変えるなら site.json に "_形": 1〜4 を書いて form_to_site をやり直すか、katachi.py 当てる で）')
    else: print(f'⚠️ 仕上がりの形を当てられませんでした（形なしのまま）：' + (r.stderr or r.stdout).strip()[-300:])


def main():
    args = [a for a in sys.argv[1:]]
    row = None
    katachi = '--形なし' not in args  # 仕上がりの形を当てない（整備の箱72）
    args = [a for a in args if a != '--形なし']
    if '--row' in args:
        i = args.index('--row'); row = int(args[i + 1]); del args[i:i + 2]
    if len(args) < 2: sys.exit(__doc__)
    src, outdir = args[0], os.path.expanduser(args[1])
    t0 = time.time()
    qs, ans, row_no = read_answers(src, row)
    c, note = convert(qs, ans)
    os.makedirs(outdir, exist_ok=True)
    sj = os.path.join(outdir, 'site.json')
    json.dump(c, open(sj, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    md = os.path.join(outdir, '確かめたい所.md')
    write_notes(md, qs, note, row_no, src)
    print(f'読んだ答え：{os.path.basename(src)} の {row_no} 行目（{c["name"]}）')
    print('作りました：', sj)
    print('作りました：', md, f'（空欄 {len(note["blank"])}・食い違い {len(note["conflict"])}・分けられない行 {len(note["menu"])}・あとで {len(note["skip"])}）')
    if not c.get('業種'):  # 素材写真の業種が決まらないときは、make_site を止めずに（止まる前に）ここで終える（B4）
        print('⚠️ 業種に合う素材写真のフォルダが無いので、試作はまだ作っていません → 確かめたい所.md の ⑦ の 1 行目。site.json に "業種" を書いてから make_site.py を動かす')
        print(f'\nかかった時間：{time.time() - t0:.1f} 秒'); sys.exit(0)
    if no_entry(c):  # 電話も LINE も無い：make_site を動かさず、分かる言葉で止める（2026/11/30 想永の通し③）
        print('⚠️ 止めました：電話番号も LINE もありません（お客さんが連絡する入口が無い）ので、試作はまだ作っていません。\n'
              '   → お店に「電話番号」か「お店用の LINE」のどちらかを聞いて、site.json の "tel"（例 "0835-00-0000"）か "line_url" に書いてから make_site.py を動かす（確かめたい所.md の ②）')
        print(f'\nかかった時間：{time.time() - t0:.1f} 秒'); sys.exit(1)
    print('→ make_site.py で試作を作ります'); sys.stdout.flush()
    rc = subprocess.call([sys.executable, os.path.join(HERE, 'make_site.py'), sj, outdir])
    if rc == 0 and katachi: put_katachi(outdir, c)
    took = time.time() - t0
    print(f'\nかかった時間：{took:.1f} 秒（CSV を読んでから、試作と確かめたい所.md ができるまで）')
    sys.exit(rc)


if __name__ == '__main__':
    main()
