#!/usr/bin/env python3
"""公開前チェック（Lift-Off）  2026/10/8 作成

使い方:
  python3 check_site.py <サイトのフォルダ>            … 全部（ブラウザでのはみ出しチェックは Playwright があるときだけ）
  python3 check_site.py <サイトのフォルダ> --no-browser
  python3 check_site.py <サイトのフォルダ> --all          … 見比べ用の別ページ（v1/ など）も全部調べる（ふつうはトップだけ）
  python3 check_site.py ~/src/liftoff-hp --jisha        … 自社サイトの7ページ（トップ・見本帳・できること・料金・流れと質問・ご相談）だけを調べる（v9 は ~/src/liftoff-hp/v9 --jisha）
                                                    ページの一覧・古い住所の表は tools/mihon/make_jisha.py から読む。下の 20 も調べる（2026/12/7）

調べること:
  1. 古いスマホで崩れる書き方（マニュアル16）
  2. 電話番号がページ内でそろっているか
  3. 使ってはいけない言葉（効果を言い切る・一番だと言い切る）
  4. 画像・リンク先のファイルがあるか／ページ内リンク（#〜）の行き先があるか
  4b. 土台の 3 行（<!doctype html>・<meta charset="utf-8">・viewport）があるか（2026/10/26。無いと iPhone で文字化け・縮小表示）
  5. 画像の説明（alt）・外部リンクの rel・noindex・シェア用画像・文の折り返し
  6. 横にはみ出していないか（幅 320・360・390・768・1280）
  7. LINE のカードの番号（?v=）が、アドレスバーに足す JS・canonical・og:url の3か所でそろっているか（2026/10/10 追加。欠け・ちがい → ❌、しくみ無し → ⚠️）
     og:image の画像が同じ名前のまま中身だけ変わっていたら ⚠️（LINE が古い画像を覚えるので、名前も変える）
  10. Cloudflare Web Analytics：設定（site.json）に analytics_token があるのに一文がなければ ❌。一文があれば ✅（2026/10/22）
  9. 商品ページの「特定商取引法に基づく表示」に「お問い合わせください」が残っていたら ❌（見本は ⚠️）。2026/10/22
  8. 公開URL（canonical が独自ドメインのとき）：外に貼るリンク用の転送があるか（決定事項 08「外に貼るリンクには # を使わない」2026/10/21 colore）
     ①「ドメイン/menu」と「/menu/」が転送で「/#menu」に着く ②「ドメイン/%23menu」が 404 でない（転送で /#menu へ）→ だめなら ❌。ネットが使えないときは ⚠️
     canonical が workers.dev・github.io のサイト（まだ本公開前）は調べない。--url=https://ドメイン を付けると、そのURLで調べる
  11. 色の差（2026/10/31）：:root の --primary・--dark・--bg などから、ボタンの白い文字とボタン／ボタンと周りの背景（トップの dark・ページの bg）／
     地図の印（primary）と dark／小見出し（accent_soft）と dark／札の文字（primary_deep）と pale／本文（ink）と bg の差（WCAG のコントラスト比）を計算し、
     小さすぎたら ⚠️（10/31 に色を一部だけ上書きして「ご相談」ボタンと地図の印が背景に溶けたのを二度と起こさない）。make_site.py で作ったページだけ
  13. CSS の背景画像（2026/11/12 道具7件の7）：<style>・読み込んだ .css・style="…" の url(…) が指す画像などのファイルが無ければ ❌
     （11/11 自社トップ案Bで Unsplash の写真が取れないまま、check_site が通ってしまった。http(s)・data: は調べない）
  12. 置き場所（2026/11/11）：サイトのフォルダに .okiba（ココナラのお客さんのサイト。公開先は別アカウント omise-site）があるのに、調べるページや site.json に
     Lift-Off 自社の住所 liftoff-358 の文字があれば ❌（site.json の url_base などを .okiba の住所に直して make_site.py で作り直す）。.okiba の中身が読めなければ ❌。
     .okiba のないサイト（Lift-Off 自社）は調べない（今までと同じ結果）
  15. 地図の埋め込み（2026/11/22）：Googleマップの iframe が 1 ページに 2 つ以上あれば ❌（本人「Googleマップ 2回でてくる ×」。1 か所だけ）
  14. 仮の文・仮の絵（2026/11/21 ⑥-1）：「〇〇の写真が入ります」だけの短い文・ページの中の <svg> にその文・img が指す .svg がその仮の絵 → ❌（本物の文「お店で撮った写真が入ります。」は数えない）。
     最初の画面（hero）に写真が無い（poster plain）なら ⚠️。前の道具の見本の設定で作ったページが「写真がない」と採点された（11/21）のを二度と出さない
  21. 3ページの型（make_site の "layout":"a1trace3"。2026/12/28 SD-1226-60）：トップの <body> に data-pages があれば、--all を付けなくても、そこに書いた
     全部のページ（index・menu・access）を調べる（push_small.sh・preview_push.sh からも3ページとも見る）。data-pages の無いサイトは今までどおりトップだけ
  16. 配置の型（make_site の "layout":"a1trace"。ページに data-layout="a1trace" があるときだけ。2026/11/24）：
     ①釣り合い＝隣り合う写真（data-pair の組）の幅の比が 1：2 を超える／全幅の写真の下の正方形（data-under-wide）が幅 390 で 50％ 未満 → ⚠️
     ②重なり＝縦書きの文（.vt）が 1 列 12 字を超える（ブラウザなしでも）／縦書きが写真の主役の帯（真ん中 60％）に重なる（ブラウザで測る）→ ⚠️
     どちらも ⚠️（push_small.sh は止めない。本人の決め 11/24）。決まりは tools/templates/配置の型.md
  17. 薄い字（2026/11/24 通し試験）：ブラウザで、文字の色と後ろの地の色の差（コントラスト比）が 3.0 未満の文字があれば ⚠️（背景が写真・半透明の所は見ない。幅 390・1280）
  20. 自社サイト（--jisha のときだけ。2026/12/7 v9 を本番にする道具。最初の 1 週間＝12/14 までは ⚠️）：
     ①見た目の決まり：真鍮の字の色は #846A3C（明るい #A88A55 を字に使うのは暗い地 .ura の中だけ）・太字なし（font-weight 600 以上）・gap なし（古い iPhone）
     ②古い住所の表（make_jisha.py の UTSURI）の行き先のページと名札が本当にあるか
     ③samples_list.json の見本の数とトップの「（N種）」・見本帳のリンクがそろうか、見本の画像（img/mihon/〇〇-pc.jpg・-sp.jpg）がそろうか
  18. 入口の順・電話の欄の文・かっこの折り返し（2026/11/25 選ぶ形の3軒 B1・B3・B6）：
     ①site.json に entry_order があるのに、最初の画面の 1 つめのボタン・下の帯の 1 つめ・メニューのカードのボタンが、その最初の入口でない → ❌
       site.json に entry_order があるのに、最初の画面のボタンが 3 つ以上（"hero_entries": 1 なら 2 つ以上）→ ❌（2026/11/25 夜 整備の箱 34。サロンで 4 つ並んで「ごちゃごちゃ」）
     ②電話の欄が tel_note なしで、業種の既定の文（make_site.TEL_NOTES）でなく前の「作業中は…」のまま → ⚠️（前の道具で作ったお店があるので止めない。作り直すと直る）
     ③閉じかっこの直前に <wbr>（「)」だけで折り返せる印）→ ❌。ブラウザで、幅 320・390 で「)」「）」が 1 字だけ次の行に落ちている → ❌
     ④松（page_plan matsu）で予約カレンダーがあるのに、トップの最初の画面のボタン・下の帯の 1 つめがカレンダー（…#form）でない（飲食は電話が先なので、下の帯のどこかにカレンダー）／トップに小さなカレンダー（.mcal）が無い → ❌（2026/12/4 23:05 本人「カレンダー入れたいお店はカレンダーで予約して欲しい」）
  19. 頼みの文（2026/11/28 聞き取りの道具の直し B2）：「(いい感じに言葉を考えてほしい)」「〇〇参照」のような、作る人への頼みの文が公開の文に出ていたら
     2026/12/05 までは ⚠️、そのあとは ❌（フォームの答えをそのまま入れた文を本番に出さない）
結果: ✅ 問題なし ／ ⚠️ 確かめる ／ ❌ 直す
"""
import sys, os, re, glob, html, datetime
from html.parser import HTMLParser

# ---- 設定 -------------------------------------------------------------
NG_WORDS = {  # 言葉: 理由
    'デトックス': '効果をうたう言葉', '痩せる': '効果の断定', '痩せます': '効果の断定', '治る': '効果の断定',
    '治ります': '効果の断定', '解消': '効果の断定になりやすい', '改善します': '効果の断定',
    '必ず': '断定（文脈を確認）', '確実': '断定', '絶対': '断定', '効果抜群': '効果の断定',
    '極上': '一番だと言い切る', 'No.1': '一番だと言い切る', 'NO.1': '一番だと言い切る', 'ナンバーワン': '一番だと言い切る',
    '日本一': '一番だと言い切る', '地域一': '一番だと言い切る', '最高級': '一番だと言い切る',
    '一番人気': '根拠のない表現（「おすすめ」にする）', 'いちばん人気': '根拠のない表現（「おすすめ」にする）',
    '人気No': '根拠のない表現', '永久': '「永久脱毛」などは使わない',
}
OLD_CSS = [  # (正規表現, 名前, 予備の書き方)
    (r'aspect-ratio\s*:', 'aspect-ratio（縦横比）', '画像そのものの縦横比で高さを決める（img を height:auto）'),
    (r'\b\d*\.?\d+(cqw|cqh|cqi|cqb)\b', 'cqw（枠の幅に合わせた大きさ）', '先に vw で同じくらいの大きさを書く'),
    (r'\b\d*\.?\d+(svh|dvh|lvh|svw|dvw)\b', 'svh / dvh（スマホの画面の高さ）', '先に vh で書く'),
    (r'(?<![-\w])inset\s*:', 'inset（上下左右まとめて）', '先に top / left / right / bottom を書く'),
    (r'margin-inline\s*:|margin-block\s*:|padding-inline\s*:|padding-block\s*:', 'margin-inline など（まとめ書き）', '先に margin-left / margin-right などを書く'),
    (r':has\(', ':has()（新しい選び方）', '使わない（JavaScript かクラスで代わりに）'),
    (r'text-wrap\s*:', 'text-wrap', '効かなくても崩れないか確かめる'),
    (r'mix-blend-mode\s*:', 'mix-blend-mode（重ねて色を混ぜる）', '使わない。iPhone の Safari で動きが止まって見えた（2026/10/8 colore の♡）。半透明の色で重ねる'),
]
FALLBACK = {  # 同じ { } の中にこれがあれば「予備あり」とみなす
    'inset': r'\btop\s*:', 'margin-inline': r'margin-left\s*:', 'padding-inline': r'padding-left\s*:',
    'margin-block': r'margin-top\s*:', 'padding-block': r'padding-top\s*:',
}
WIDTHS = [320, 360, 390, 768, 1280]
DEFAULT_DOMAIN = 'liftoff-358.workers.dev'  # 公開先の住所の後ろ（Lift-Off 自社）。.okiba があればそちら

def read_okiba(folder):
    """サイトのフォルダの .okiba から、公開先の住所の後ろを読む（2026/11/11。preview_push.sh・push_small.sh の read_okiba と同じ読み方）。
    .okiba がなければ (DEFAULT_DOMAIN, '')。あれば # で始まる行と空行を飛ばした最初の1行（https:// と最後の / は消す）を返す。
    中身が空・英数字と . - 以外の文字がある・. がない → (None, 理由)。呼んだ側は住所を出さない（だまって liftoff-358 にはしない）"""
    p = os.path.join(folder, '.okiba')
    if not os.path.exists(p): return DEFAULT_DOMAIN, ''
    lines = [l.strip() for l in open(p, encoding='utf-8', errors='ignore').read().splitlines()]
    lines = [l for l in lines if l and not l.startswith('#')]
    d = re.sub(r'^https?://', '', lines[0]).rstrip('/') if lines else ''
    if not d: return None, f'{p} の中身が空です（公開先の住所を1行書く。例 omise-site.workers.dev）'
    if not re.fullmatch(r'[A-Za-z0-9.-]+', d) or '.' not in d:
        return None, f'{p} の「{d[:40]}」が住所の形ではありません（英数字と . - だけ・. が要る。例 omise-site.workers.dev）'
    return d, ''

# ---- 下ごしらえ -------------------------------------------------------
class TextAndTags(HTMLParser):
    def __init__(s):
        super().__init__(); s.text=[]; s.skip=0; s.tags=[]; s.ids=set()
    def handle_starttag(s, t, a):
        d=dict(a); s.tags.append((t, d, s.getpos()[0]))
        if d.get('id'): s.ids.add(d['id'])
        if t in ('script','style','svg','title','noscript'): s.skip+=1
    def handle_endtag(s, t):
        if t in ('script','style','svg','title','noscript') and s.skip: s.skip-=1
    def handle_data(s, d):
        if not s.skip: s.text.append((d, s.getpos()[0]))

def norm_tel(t): return re.sub(r'\D', '', t.replace('+81', '0'))

# ---- 色の差（2026/10/31）-------------------------------------------------
COLOR_PAIRS = [  # (説明, 色A, 色B, 最低の比)。色は :root の変数名か、固定の色。hero＝上の部分の背景（dark か、明るいときは pale）
    ('ボタンの白い文字とボタン（primary）', '#ffffff', 'primary', 3.0),  # 大きな文字の見やすさの目安（WCAG）。2026/10/31 ユーザー決定
    ('ボタン（primary）と上の部分の背景', 'primary', 'hero', 1.5),
    ('ボタン（primary）とページの背景（bg）', 'primary', 'bg', 1.5),
    ('ボタン（primary）と相談の背景（dark）', 'primary', 'dark', 1.5),
    ('道順の印（primary）と背景（dark）', 'primary', 'dark', 1.5),
    ('上の部分の文字と背景', 'hero_ink', 'hero', 4.5),
    ('小見出しの文字と上の部分の背景', 'hero_sub', 'hero', 2.0),
    ('札の文字（primary_deep）と札の背景（pale）', 'primary_deep', 'pale', 2.0),
    ('本文の文字（ink）とページの背景（bg）', 'ink', 'bg', 4.5),
]

def _lum(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b):
    """WCAG のコントラスト比（1〜21。大きいほど見分けやすい）"""
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

def check_colors(src, rel):
    """make_site.py で作ったページの :root の色（--primary など）を読み、見分けにくい組み合わせがあれば ⚠️。変数がないページ（手で作ったサイト）は調べない"""
    m = re.search(r':root\s*{([^}]*)}', src)
    if not m: return
    v = dict((k, c.lower()) for k, c in re.findall(r'--([a-z0-9_-]+)\s*:\s*(#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?)\b', m.group(1)))
    v = {k.replace('-', '_'): c for k, c in v.items()}
    if 'primary' not in v or 'dark' not in v or 'bg' not in v: return
    # 上の部分（トップ）：明るい（--hero-style:light）なら背景 pale・文字 ink・小見出し primary_deep。濃いなら dark・#f3efe6・accent_soft
    if re.search(r'--hero-style\s*:\s*light', src):
        v['hero'], v['hero_ink'], v['hero_sub'] = v.get('pale', '#ffffff'), v.get('ink', '#000000'), v.get('primary_deep', v['primary'])
    else:
        v['hero'], v['hero_ink'], v['hero_sub'] = v['dark'], '#f3efe6', v.get('accent_soft', '#ffffff')
    bad = []
    for label, a, b, need in COLOR_PAIRS:
        ca, cb = v.get(a, a), v.get(b, b)
        if not (str(ca).startswith('#') and str(cb).startswith('#')): continue  # 変数が無い・hex でない → 調べない
        r = contrast(ca, cb)
        if r < need: bad.append(f'{label}：{r:.2f}（{need} 以上にする。{ca}／{cb}）')
    if bad:
        for b in bad: add('⚠️', '色', f'{rel}：色の差が小さい → {b}。theme の色を見直す（ボタンや印が背景に溶ける）')
    else:
        add('✅', '色', f'{rel}：ボタン・印・文字の色が背景と見分けられます（コントラスト比 OK）')

results = []  # (mark, area, message)
OLD_HITS = {}  # (file, name, fallback) -> [lines]
ROOT = '.'
def add(mark, area, msg): results.append((mark, area, msg))

# 19. 頼みの文（2026/11/28 聞き取りの道具の直し B2）：フォームの答えの「(いい感じに言葉を考えてほしい)」のような、作る人への頼みの文が
#     そのまま公開の文に出ていないか。最初の 1 週間（REQ_WARN_UNTIL まで）は ⚠️、そのあとは ❌（一度起きた失敗を二度起こさない。~/src/CLAUDE.md）
REQ_WARN_UNTIL = '2026-12-05'
REQ_PATTERNS = [
    # 「(楽器はご持参ください)」「(ツヤがほしい方に)」「(デザインおまかせ)」のようなお客さんへの案内・メニュー名は数えない（別の目 11/28）
    (r'[（(][^（）()]{0,40}(考えて|作って|書いて|整えて|まとめて)(ほしい|欲しい|ください|下さい)[^（）()]{0,4}[）)]', 'かっこの中の頼み'),
    (r'(言葉|文章|文句|コピー|キャッチ|ロゴ)を?(考えて|作って)(ほしい|欲しい)', '作る人への頼み'),
    (r'(いい|良い|イイ)(感じ|かんじ)に(考えて|作って|まとめて|して)(ほしい|欲しい|ください)', '作る人への頼み'),
    (r'(HP|ＨＰ|ホームページ|サイト|インスタ|URL)\s*(を)?\s*参照', '「〇〇参照」（中身が入っていない）'),
]
def check_request_text(text, rel):
    import datetime
    hits, spans = [], []
    for rx, why in REQ_PATTERNS:
        for m in re.finditer(rx, text):
            if any(m.start() < y and x < m.end() for x, y in spans): continue  # 同じ所を 2 回数えない
            spans.append((m.start(), m.end()))
            a, b = max(0, m.start() - 8), min(len(text), m.end() + 8)
            hits.append(f'「{text[a:b].strip()}」（{why}）')
    if not hits: return
    mark = '⚠️' if datetime.date.today().isoformat() <= REQ_WARN_UNTIL else '❌'
    add(mark, '頼みの文', f'{rel}：作る人への頼みの文がそのまま出ています → ' + '／'.join(hits[:5]) + '（フォームの答えを文に直す。form_to_site は (案) を付けて入れる）')

def check_css(path, css, base_line=0):
    found = False
    for rx, name, fb in OLD_CSS:
        for m in re.finditer(rx, css):
            line = css.count('\n', 0, m.start()) + 1 + base_line
            a = css.rfind('{', 0, m.start()); b = css.find('}', m.start())
            block = css[a+1:b] if a != -1 and b != -1 else ''
            before = css[a+1:m.start()] if a != -1 else ''
            key = name.split('（')[0].strip()
            ok = False
            for k, frx in FALLBACK.items():
                if key.startswith(k) and re.search(frx, before): ok = True
            if key.startswith('svh') or key.startswith('cqw'):
                prop = re.search(r'([\w-]+)\s*:[^;{}]*$', css[a+1:m.end()])
                if prop and re.search(re.escape(prop.group(1)) + r'\s*:[^;]*\b\d*\.?\d+(vh|vw|px|rem|em|%)', before): ok = True
            # @supports not (aspect-ratio…) で古いスマホ用の書き方を別に用意してあれば OK
            if key.startswith('aspect-ratio') and re.search(r'@supports\s+not\s*\(\s*aspect-ratio', css): ok = True
            if ok: continue
            found = True
            OLD_HITS.setdefault((path, name, fb), []).append(line)
    return found

def check_css_urls(root, base_dir, css, rel, base_line=0):
    """CSS の url(…) が指す画像などのファイルがあるか（2026/11/12 道具7件の7。背景写真が無くても通っていた）。
    base_dir＝相対の道の起点（.css ならその場所、<style>・style="…" ならページの場所）。/ で始まる道はサイトの根から。http(s)・//・data:・blob:・# は調べない。
    返り＝あった数"""
    n_ok = 0
    for m in re.finditer(r'url\(\s*(["\']?)([^"\')\s]+)\1\s*\)', css):
        u = m.group(2)
        if re.match(r'(https?:|data:|blob:|//|#)', u): continue
        path_only = u.split('#')[0].split('?')[0]
        if not path_only: continue
        if path_only.startswith('/'):
            if not os.path.splitext(path_only.rstrip('/'))[1]: continue
            f = os.path.normpath(os.path.join(root, path_only.lstrip('/')))
        else:
            f = os.path.normpath(os.path.join(base_dir, path_only))
        if os.path.isdir(f): continue
        line = css.count('\n', 0, m.start()) + 1 + base_line
        if not os.path.exists(f): add('❌', '画像', f'{rel} {line}行目：CSS の背景などの画像 {u} がありません（url(…)。写真を置くか、url を直す。ネットの写真はダウンロードして images/ に）')
        else: n_ok += 1
    return n_ok

def check_card_v(src, rel):
    """LINE のカードの番号（?v=）が3か所でそろっているか（2026/10/10 自社で再発防止。マニュアル 17）
    iPhone の Safari の共有ボタンはアドレスバーではなく canonical の URL を LINE に送る。LINE はページの URL ごとにカードを覚えるので、
    ①開いたときにアドレスバーに ?v= を足す JS ②canonical ③og:url の3つに同じ番号が要る。欠けている・番号がちがう → ❌。3つとも無い → ⚠️（しくみが入っていない）"""
    def v_of(url): m = re.search(r'[?&]v=(\d+)', url or ''); return m.group(1) if m else None
    js = re.search(r"replaceState\([^<]*?'v=(\d+)'", src)
    can = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', src) or re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', src)
    ogu = re.search(r'property=["\']og:url["\'][^>]+content=["\']([^"\']+)', src)
    # 案A（2026/11/15）：アドレスバーから ?v= を消す JS のときは、JS に番号を持たない。canonical と og:url の2か所がそろっていればよい
    if not js and re.search(r"アドレスバーから \?v= を消す", src) and re.search(r"replaceState\(", src):
        cv, ov = (v_of(can.group(1)) if can else None), (v_of(ogu.group(1)) if ogu else None)
        if not cv or not ov or cv != ov:
            add('❌', 'カード', f'{rel}：LINE のカードの番号（?v=）が canonical・og:url でそろっていません → canonical v={cv}／og:url v={ov}（アドレスバーからは消す形。マニュアル 17）'); return
        add('✅', 'カード', f'{rel}：LINE のカードの番号 ?v={cv}（canonical・og:url でそろっています。アドレスバーからは消す形）'); return
    got = {'アドレスバーの JS': js.group(1) if js else None, 'canonical': v_of(can.group(1)) if can else None, 'og:url': v_of(ogu.group(1)) if ogu else None}
    if not any(got.values()):
        add('⚠️', 'カード', f'{rel}：LINE のカードの番号（?v=）のしくみが入っていません（canonical・og:url・アドレスバーの JS。マニュアル 17）'); return
    miss = [k for k, v in got.items() if v is None]
    if miss: add('❌', 'カード', f'{rel}：LINE のカードの番号（?v=）が {"・".join(miss)} にありません（3か所そろえる。マニュアル 17）'); return
    if len(set(got.values())) > 1:
        add('❌', 'カード', f'{rel}：LINE のカードの番号（?v=）がそろっていません → ' + '／'.join(f'{k} v={v}' for k, v in got.items())); return
    add('✅', 'カード', f'{rel}：LINE のカードの番号 ?v={js.group(1)}（アドレスバーの JS・canonical・og:url でそろっています）')

def check_redirects(src, rel):
    """外に貼るリンク用の転送（決定事項 08。2026/10/21 colore で「Googleマップに /#menu を貼ったら #menu が消えた」の再発防止）。
    /menu・/menu/ → https://ドメイン/#menu（302 など）、/%23menu → 404 でない（同じ転送）。canonical が独自ドメインのときだけ調べる（--url で指定もできる）"""
    import urllib.request, urllib.error
    url = next((a[len('--url='):] for a in sys.argv if a.startswith('--url=')), None)
    if not url:
        can = re.search(r'rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', src)
        if not can: return
        url = can.group(1)
        if re.search(r'workers\.dev|github\.io|localhost|127\.0\.0\.1', url): return   # まだ本公開前（仮のURL）
    m = re.match(r'(https?://[^/]+)', url)
    if not m: return
    origin = m.group(1)
    want = origin + '/#menu'
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    opener = urllib.request.build_opener(NoRedirect)
    bad = []
    for path in ('/menu', '/menu/', '/%23menu'):
        try:
            r = opener.open(urllib.request.Request(origin + path, method='HEAD'), timeout=10)
            code, loc = r.status, r.headers.get('Location', '')
        except urllib.error.HTTPError as e:
            code, loc = e.code, e.headers.get('Location', '')
        except Exception as e:
            add('⚠️', '転送', f'{origin}{path} を調べられませんでした（ネットの状態を確かめる）：{e}'); return
        if code in (301, 302, 307, 308) and loc.rstrip('/') == want: continue
        bad.append(f'{path} → {code}' + (f' {loc}' if loc else ''))
    if bad: add('❌', '転送', f'{origin}：外に貼るリンク用の転送がありません → ' + '／'.join(bad) + f'（Cloudflare の転送「/menu・/menu/・/%23menu → {want}（302）」を作る。決定事項 08）')
    else: add('✅', '転送', f'{origin}：/menu・/menu/・/%23menu が {want} に転送されます（外に貼るリンクは /menu を使う）')

def check_og_image_changed(root, img_path, rel):
    """og:image の画像が、前のコミットから同じ名前のまま中身だけ変わっていたら ⚠️（まだコミットしていない変更も、直前のコミットでの変更も見る）"""
    import subprocess
    def git(*a):
        try: return subprocess.run(['git', '-C', root] + list(a), capture_output=True, text=True)
        except Exception: return None
    r = git('rev-parse', '--is-inside-work-tree')
    if not r or r.returncode != 0: return
    p = os.path.relpath(img_path, root)
    tracked = git('ls-files', '--error-unmatch', p)
    if not tracked or tracked.returncode != 0: return  # 新しい名前の画像（まだ git に無い）→ 名前を変えてある
    r = git('diff', '--quiet', 'HEAD', '--', p)
    if r and r.returncode == 1:
        add('⚠️', 'シェア', f'{rel}：og:image の画像 {p} が、同じ名前のまま中身だけ変わっています（コミット前）。LINE が古い画像を覚えるので、ファイル名も変える（例 og-日付b.jpg）'); return
    r = git('diff', '--quiet', 'HEAD~1', 'HEAD', '--', p)
    if r and r.returncode == 1:
        was = git('cat-file', '-e', f'HEAD~1:{p}')
        if was and was.returncode == 0:
            add('⚠️', 'シェア', f'{rel}：og:image の画像 {p} が、直前のコミットで同じ名前のまま中身だけ変わっています。LINE が古い画像を覚えるので、ファイル名も変える（例 og-日付b.jpg）')

def check_okiba(root, pages):
    """置き場所（2026/11/11）：.okiba があるサイト（ココナラのお客さん。公開先は omise-site 側）に、Lift-Off 自社の住所 liftoff-358 が残っていたら ❌。
    調べるのは run_static が調べるページ（ふつうはトップだけ・--all で全部。index.old.html は公開しないので除く）と site.json。
    .okiba のないサイト（Lift-Off 自社）は何もしない（今までと同じ結果）"""
    if not os.path.exists(os.path.join(root, '.okiba')): return
    dom, err = read_okiba(root)
    if not dom: add('❌', '置き場所', f'{err}。直すまで preview_push.sh・push_small.sh も止まります'); return
    files = [p for p in pages if os.path.basename(p) != 'index.old.html'] + [os.path.join(root, 'site.json')]
    bad = []
    for f in files:
        if not os.path.exists(f): continue
        src = open(f, encoding='utf-8', errors='ignore').read()
        ls = [i + 1 for i, l in enumerate(src.splitlines()) if 'liftoff-358' in l]
        if ls: bad.append(f'{os.path.relpath(f, root)}（{"・".join(map(str, ls[:6]))}{"…" if len(ls) > 6 else ""}行目）')
    name = os.path.basename(os.path.abspath(root))
    if bad:
        add('❌', '置き場所', f'ココナラのお店（.okiba={dom}）なのに、Lift-Off 自社の住所 liftoff-358 が残っています → ' + '／'.join(bad)
            + f'。site.json の url_base・og_image などの住所を https://{name}.{dom}/ に直し、make_site.py で作り直す（お客さんのサイトに自社の住所を出さない）')
    else: add('✅', '置き場所', f'.okiba={dom}：liftoff-358 の住所なし')

def jisha_mod():
    """自社サイトの道具 tools/mihon/make_jisha.py（ページの一覧・古い住所の表・見本の一覧の元。同じことを2か所に書かないため読む）"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mihon'))
    import make_jisha
    return make_jisha

def jisha_pages(): return [p for _, p, _ in jisha_mod().PAGES]

JISHA_WEEK1 = lambda: '⚠️' if datetime.date.today() < datetime.date(2026, 12, 14) else '❌'  # 20 は最初の 1 週間 ⚠️

def check_jisha(root, pages):
    """20. 自社サイト（--jisha）：見た目の決まり・古い住所の行き先・見本の数と画像（2026/12/7）"""
    mj = jisha_mod()
    for p in pages:
        if not os.path.exists(p): add('❌', '自社', f'{os.path.relpath(p, root)} がありません（make_jisha.py で作る）')
    # ① 見た目の決まり（kimari.css と各ページの <style>）
    css = []
    kc = os.path.join(root, 'kimari.css')
    if os.path.exists(kc): css.append(('kimari.css', open(kc, encoding='utf-8').read()))
    for p in pages:
        if os.path.exists(p):
            for m in re.finditer(r'<style[^>]*>(.*?)</style>', open(p, encoding='utf-8').read(), re.S): css.append((os.path.relpath(p, root), m.group(1)))
    bad = []
    for name, t in css:
        t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
        for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', t):
            sel, body = m.group(1).strip(), m.group(2)
            if re.search(r'(^|[;\s])color\s*:\s*#a88a55', body, re.I) and not all(x.strip().startswith('.ura') for x in sel.split(',')):
                bad.append(f'{name}「{sel[:30]}」の字が #A88A55（明るい真鍮は暗い地 .ura の中だけ。字は #846A3C）')
            if re.search(r'font-weight\s*:\s*(bold|bolder|[6-9]00)', body, re.I): bad.append(f'{name}「{sel[:30]}」が太字（太字なしの決まり）')
            if re.search(r'(^|[;\s])(row-|column-)?gap\s*:', body): bad.append(f'{name}「{sel[:30]}」に gap（古い iPhone で効かない。margin で）')
    if bad: add(JISHA_WEEK1(), '自社の見た目', '／'.join(bad[:8]) + (f' ほか {len(bad) - 8}' if len(bad) > 8 else ''))
    else: add('✅', '自社の見た目', f'真鍮の字の色・太字なし・gap なし（CSS {len(css)} か所）')
    # ② 古い住所の行き先（トップの JS が送る先のページと名札）
    ng = []
    for old, to in sorted(mj.UTSURI.items()):
        path, _, anc = to.partition('#')
        f = os.path.join(root, path, 'index.html')
        if not os.path.exists(f): ng.append(f'#{old} → {to}（ページなし）'); continue
        if anc and not re.search(r'\bid=["\']%s["\']' % re.escape(anc), open(f, encoding='utf-8').read()): ng.append(f'#{old} → {to}（名札なし）')
    if ng: add(JISHA_WEEK1(), '自社の古い住所', '行き先が見つかりません → ' + '／'.join(ng) + '（make_jisha.py の UTSURI か、行き先のページの id を直す）')
    else: add('✅', '自社の古い住所', f'前のトップの名札 {len(mj.UTSURI)} 個の行き先のページと名札あり')
    top = os.path.join(root, 'index.html')
    if os.path.exists(top) and 'location.replace(T[h])' not in open(top, encoding='utf-8').read() and os.path.basename(os.path.abspath(root)) != 'v9':
        add(JISHA_WEEK1(), '自社の古い住所', 'トップに古い住所を送る JS がありません（make_jisha.py --honban で作る）')
    # ③ 見本の数・リンク・画像
    sl = mj.SL; n = len(sl); msg = []
    if os.path.exists(top):
        got = re.findall(r'見本[^（]{0,8}（(\d+)種）', re.sub(r'<[^>]+>', '', open(top, encoding='utf-8').read()))
        if [g for g in got if int(g) != n] or not got: msg.append(f'トップの見本の数 {"・".join(got) or "なし"}（samples_list.json は {n}）')
    sp = os.path.join(root, 'samples', 'index.html')
    if os.path.exists(sp):
        dirs = set(re.findall(r'href="[^"]*samples/([^/"]+)/index\.html"', open(sp, encoding='utf-8').read()))
        miss = sorted(set(d['dir'] for d in sl) - dirs)
        if miss: msg.append('見本帳に出ていない見本 ' + '・'.join(miss))
    noimg = sorted(f'{d["dir"]}-{k}.jpg' for d in sl for k in ('pc', 'sp') if not os.path.exists(os.path.join(root, 'img', 'mihon', f'{d["dir"]}-{k}.jpg')))
    if noimg: msg.append('見本の画像なし ' + '・'.join(noimg[:6]) + ('…' if len(noimg) > 6 else '') + '（shoot_mihon.py で撮る）')
    if msg: add(JISHA_WEEK1(), '自社の見本', '／'.join(msg))
    else: add('✅', '自社の見本', f'samples_list.json の見本 {n}：トップの数・見本帳のリンク・画像（パソコンとスマホ）がそろっています')

def listed_pages(root):
    """トップの <body data-pages="index.html,menu.html,access.html">（3ページの型 a1trace3 が書く）のページの並び。無ければ []（今までのサイトは今までどおり）"""
    try: src = open(os.path.join(root, 'index.html'), encoding='utf-8', errors='ignore').read()
    except Exception: return []
    m = re.search(r'<body[^>]*\sdata-pages="([^"]+)"', src)
    return [f for f in m.group(1).split(',') if re.match(r'^[\w-]+\.html$', f) and os.path.exists(os.path.join(root, f))] if m else []

def run_static(root):
    pages = sorted(glob.glob(os.path.join(root, '**', '*.html'), recursive=True))
    pages = [p for p in pages if '/tools/' not in p and '/.git/' not in p and '/node_modules/' not in p and '/_tpl/' not in p]  # _tpl＝法人の型の 2b 用ひな形（印入り）は見ない（2026/11/13）
    top = os.path.join(root, 'index.html')
    lp = listed_pages(root)  # 3ページの型（a1trace3。2026/12/28 SD-1226-60）：トップに data-pages があれば、--all が無くても書いてある全部のページを見る
    if '--all' not in sys.argv: pages = [os.path.join(root, f) for f in lp] if lp else [p for p in pages if p == top]
    if '--jisha' in sys.argv: pages = [os.path.join(root, p + 'index.html') for p in jisha_pages()]
    if not os.path.exists(top): add('❌', 'ファイル', 'index.html がありません'); return []
    add('✅', 'ファイル', f'調べたページ：{len(pages)} ページ（{", ".join(os.path.relpath(p, root) for p in pages[:8])}{" ほか" if len(pages)>8 else ""}）')
    check_okiba(root, pages)  # 置き場所（.okiba あり＝ココナラのお店に liftoff-358 が残っていないか。2026/11/11）

    old_found = False
    css_files = set()
    for p in pages:
        src0 = open(p, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'<link[^>]+href=["\']([^"\']+\.css)["\']', src0):
            u = m.group(1)
            if not re.match(r'(https?:|//)', u): css_files.add(os.path.normpath(os.path.join(os.path.dirname(p), u)))
    n_bg = 0  # CSS の背景画像（あった数。2026/11/12）
    for css_path in sorted(css_files):
        if os.path.exists(css_path):
            css_txt = open(css_path, encoding='utf-8', errors='ignore').read()
            old_found |= check_css(css_path, css_txt)
            n_bg += check_css_urls(root, os.path.dirname(css_path), css_txt, os.path.relpath(css_path, root))

    for p in pages:
        rel = os.path.relpath(p, root)
        src = open(p, encoding='utf-8', errors='ignore').read()
        par = TextAndTags(); par.feed(src)
        text = ''.join(t for t, _ in par.text)
        is_top = (p == top)

        # 土台の 3 つ（doctype・文字コード・viewport）。2026/10/26 samples/calendar-trial/ で charset が無く iPhone で文字化けしたが ❌ 0 だったので足した
        head = src[:4000]
        base_miss = []
        if not re.search(r'<!doctype\s+html', head, re.I): base_miss.append('<!doctype html>')
        if not re.search(r'<meta[^>]+charset\s*=\s*["\']?utf-8', head, re.I): base_miss.append('<meta charset="utf-8">')
        if not re.search(r'<meta[^>]+name\s*=\s*["\']viewport["\'][^>]*width=device-width', head, re.I): base_miss.append('viewport（width=device-width）')
        if base_miss: add('❌', '土台', f'{rel}：{"・".join(base_miss)} がありません（先頭の 3 行。無いと iPhone で文字化け・縮小表示になる）')
        elif is_top: add('✅', '土台', f'{rel}：doctype・charset・viewport あり')

        for m in re.finditer(r'<style[^>]*>(.*?)</style>', src, re.S):
            old_found |= check_css(p, m.group(1), src.count('\n', 0, m.start(1)))
            n_bg += check_css_urls(root, os.path.dirname(p), m.group(1), rel, src.count('\n', 0, m.start(1)))  # 2026/11/12 背景画像
        for t, d, line in par.tags:  # style="background:url(…)" も（2026/11/12）
            if d.get('style') and 'url(' in d['style']: n_bg += check_css_urls(root, os.path.dirname(p), d['style'], rel, line - 1)
        if is_top and n_bg: add('✅', '画像', f'CSS の背景などの画像 {n_bg} 枚：ファイルあり')

        if is_top: check_colors(src, rel)  # 色の差（2026/10/31）

        # 仮の文・仮の絵（2026/11/21 ⑥-1）：「写真が入ります」の文がページに残っている、または img が指す .svg がその仮の絵なら ❌（make_site.py はもう作らない。前の道具で作ったページに残る）
        fake = []
        # 仮の文＝「〇〇の写真が入ります」だけの短い文（自社トップの「お店で撮った写真が入ります。」のような本物の文は数えない）。<svg> の中の文字も見る（par.text は svg を飛ばす）
        for tx, line in par.text:
            tx = tx.strip()
            if tx.endswith('写真が入ります') and len(tx) <= 20: fake.append(f'{line}行目 文「{tx}」')
        for m in re.finditer(r'<svg\b.*?</svg>', src, re.S):
            if '写真が入ります' in m.group(0): fake.append(f'{src.count(chr(10), 0, m.start()) + 1}行目 ページの中の <svg> に「写真が入ります」')
        for t, d, line in par.tags:
            u = (d.get('src') or '').split('?')[0]
            if t == 'img' and u.endswith('.svg') and not re.match(r'(https?:|//|data:)', u):
                f = os.path.normpath(os.path.join(os.path.dirname(p), u))
                if os.path.exists(f) and '写真が入ります' in open(f, encoding='utf-8', errors='ignore').read(): fake.append(f'{line}行目 {u}')
        if fake: add('❌', '仮の絵', f'{rel}：仮の文・仮の絵が残っています → ' + '／'.join(fake) + '（設定に "業種" を書いて make_site.py で作り直すか、写真を置く）')
        elif is_top: add('✅', '仮の絵', f'{rel}：仮の文・仮の絵なし')
        if is_top and 'class="poster plain"' in src: add('⚠️', '写真', f'{rel}：最初の画面に写真がありません（設定に hero の写真か "業種" を書いて作り直す）')

        # 電話番号
        tels = set()
        for t, d, _ in par.tags:
            if t == 'a' and d.get('href', '').startswith('tel:'): tels.add(norm_tel(d['href'][4:]))
        for m in re.finditer(r'0\d{1,4}-\d{1,4}-\d{3,4}', text): tels.add(norm_tel(m.group()))
        for m in re.finditer(r'"telephone"\s*:\s*"([^"]+)"', src): tels.add(norm_tel(m.group(1)))
        tels = {t for t in tels if t and not set(t) <= {'0'}}
        if len(tels) > 1: add('❌', '電話番号', f'{rel}：番号が {len(tels)} 種類あります → ' + '／'.join(sorted(tels)))
        # 地図の埋め込みは 1 ページに 1 つだけ（2026/11/22 本人「Googleマップ 2回でてくる ×」＝お客さんに見える壊れ。make_site.py は道順の下だけに出す）
        maps_n = len(re.findall(r'<iframe[^>]+maps\.google\.com/maps\?', src)) + len(re.findall(r'<iframe[^>]+google\.com/maps/embed', src))
        if maps_n > 1: add('❌', '地図', f'{rel}：Googleマップの埋め込みが {maps_n} つあります（1 ページに 1 つだけ。店舗情報の「道順を見る」の下に出す。下の段にも出ているなら make_site.py で作り直す）')
        elif tels and is_top: add('✅', '電話番号', f'{rel}：{next(iter(tels))} でそろっています')

        # 使ってはいけない言葉
        flat = re.sub(r'\s+', '', text)
        for w, why in NG_WORDS.items():
            for m in re.finditer(re.escape(w), flat):
                if promised_not(flat, m.start(), m.end()): continue
                ctx = flat[max(0, m.start()-14): m.end()+14]
                add('⚠️', '言葉', f'{rel}：「{w}」（{why}）… …{ctx}…')

        # パスワードを打つ欄があったら止める（2026/10/12 決定。台本・入力シート・お店のサイトにパスワードの欄は作らない）
        for t, d, line in par.tags:
            if t in ('input', 'textarea') and (d.get('type') == 'password' or 'パスワード' in ''.join(d.get(a, '') for a in ('placeholder', 'name', 'id', 'aria-label', 'data-v'))):
                add('❌', 'パスワード', f'{rel} {line}行目：パスワードを打つ欄があります（作らない決まり。言い方を変えるか欄を消す）')
        for m in re.finditer(r'<label[^>]*>([^<]*パスワード[^<]*)</label>\s*<(?:input|textarea)\b', src):
            add('❌', 'パスワード', f'{rel} {src.count(chr(10), 0, m.start()) + 1}行目：「{m.group(1).strip()[:30]}」の欄があります（パスワードの欄は作らない決まり）')
        # JS で欄を作る道具（進行台本など）：欄の名前の一覧（"vals": [...]）にパスワードがあっても止める
        for m in re.finditer(r'"vals"\s*:\s*\[([^\]]*パスワード[^\]]*)\]', src):
            add('❌', 'パスワード', f'{rel} {src.count(chr(10), 0, m.start()) + 1}行目：入力欄の名前に「パスワード」があります → {m.group(1).strip()[:40]}（言い方を変える）')

        # 画像・リンク
        for t, d, line in par.tags:
            for attr in ('src', 'href'):
                u = d.get(attr, '')
                if not u or t == 'a' and attr == 'src': continue
                if re.match(r'(https?:|mailto:|tel:|data:|#|//|javascript:)', u): continue
                if t == 'link' and d.get('rel') in ('preconnect', 'dns-prefetch'): continue
                path_only = u.split('#')[0].split('?')[0]
                if path_only.startswith('/'):
                    # サイトの根からの道（404.html など、どの深さでも同じ所を指すページで使う。2026/10/21）
                    # 「/」や「/menu」のような拡張子のない道は、トップや転送（Cloudflare）なのでファイルの有無は調べない
                    if not os.path.splitext(path_only.rstrip('/'))[1]: continue
                    f = os.path.normpath(os.path.join(root, path_only.lstrip('/')))
                else:
                    f = os.path.normpath(os.path.join(os.path.dirname(p), path_only))
                if f.endswith(os.sep) or os.path.isdir(f): f = os.path.join(f, 'index.html')
                if not os.path.exists(f): add('❌', 'ファイル', f'{rel} {line}行目：{u} がありません')
            if t == 'a' and d.get('href', '').startswith('#') and len(d['href']) > 1 and d['href'][1:] not in par.ids:
                add('❌', 'リンク', f'{rel} {line}行目：{d["href"]} の行き先がページ内にありません')
            if t == 'a' and re.match(r'https?:', d.get('href', '')) and d.get('target') == '_blank' and 'noopener' not in d.get('rel', ''):
                add('⚠️', 'リンク', f'{rel} {line}行目：外部リンクに rel="noopener" がありません')
            if t == 'img' and 'alt' not in d:
                add('⚠️', '画像', f'{rel} {line}行目：画像の説明（alt）がありません → {d.get("src","")}')
        # 写真の出どころの札（2026/11/24 おしゃれの基準③ 壊し役 4）：data-source="stock"（素材・見本）の写真には「写真はイメージです」の札が要り、"own"（お店の写真）には付いていてはいけない
        # （あとでお店の写真に差しかえても札が残らないように、札は source から自動で付く。source の無い写真は見ない）
        for m in re.finditer(r'<img\b[^>]*\bdata-source="(stock|own)"[^>]*>', src):
            nxt = src[m.end():m.end() + 200].lstrip()
            has = nxt.startswith('<span class="img-note"')
            sm = re.search(r'\bsrc="([^"]+)"', m.group(0)); u = sm.group(1) if sm else ''
            ln = src.count('\n', 0, m.start()) + 1
            if m.group(1) == 'stock' and not has: add('❌', '写真', f'{rel} {ln}行目：素材写真 {u} に「写真はイメージです」の札がありません（source:"stock" → make_site.py が付ける）')
            if m.group(1) == 'own' and has: add('❌', '写真', f'{rel} {ln}行目：お店の写真 {u} に「写真はイメージです」の札が付いています（お店の写真には付けない）')
        # 同じ写真を 2 回使っていないか（2026/11/24 おしゃれの基準③ 1「同じ写真を2回使わない」）。見比べ（compare）は施工例と同じ写真を使うので数えない
        imgs_src = [d.get('src', '') for t, d, line in par.tags if t == 'img' and d.get('src') and not d['src'].endswith('.svg')]
        dup = sorted(set(s for s in imgs_src if imgs_src.count(s) > 1))
        if dup and 'cmp-frame' not in src: add('⚠️', '写真', f'{rel}：同じ写真を 2 回以上使っています → ' + '／'.join(dup[:5]))

        if is_top:
            if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', src):
                add('⚠️', '検索', 'noindex が入っています（試作ならOK。本公開のときに外す）')
            else:
                add('✅', '検索', 'noindex なし（検索に出る状態）')
            og = re.search(r'property=["\']og:image["\'][^>]+content=["\']([^"\']+)', src)
            if not og: add('⚠️', 'シェア', 'シェア用の画像（og:image）がありません')
            else:
                u = og.group(1); local = re.sub(r'^https?://[^/]+/[^/]*?/?', '', u) if u.startswith('http') else u
                cand = [os.path.join(root, u)] + [os.path.join(root, u.split('/', 3)[-1])] + [os.path.join(root, '/'.join(u.split('/')[-2:]))]
                add('✅' if any(os.path.exists(c) for c in cand) else '⚠️', 'シェア', f'og:image：{u}' + ('' if any(os.path.exists(c) for c in cand) else '（ファイルが見つかりません）'))
                if 'github.io' in u: add('⚠️', 'シェア', 'og:image が github.io を指しています（本公開のときに、独自ドメインか Cloudflare 版のURLに直す）')
                # 同じ名前のまま中身だけ変わっていないか（LINE は画像の URL ごとに古い画像を覚えるので、変えるときは名前も変える。2026/10/10 自社で再発防止）
                img_local = next((c for c in cand if os.path.exists(c)), None)
                if img_local: check_og_image_changed(root, img_local, rel)
            check_card_v(src, rel)
            check_redirects(src, rel)
            if 'keep-all' in src and '<wbr>' in src: add('✅', '折り返し', f'言葉の切れ目で折り返す設定あり（<wbr> {src.count("<wbr>")} 個）')
            else: add('⚠️', '折り返し', '文の折り返しの調整（BudouX）がまだです（マニュアル 06）')
            soon = src.count('準備中')
            if '<h3>準備中</h3>' in src: add('❌', '準備中', f'{rel}：ご予約・ご相談の欄が「準備中」のままです（連絡の入口がお客さんに無い）→ 設定に tel・line_url・form のどれかを書いて make_site.py で作り直す（2026/11/21 ⑥-2）')
            elif soon: add('⚠️', '準備中', f'「準備中」が {soon} か所あります（本公開までにURLを入れる）')
            # 「(案)」の消し忘れ（2026/11/24 指示書「おしゃれの基準と採点の物差し」：確かめてから使う文に付けた印が本番に残らないように）
            an = len(re.findall(r'[（(]案[)）]', text))
            if an: add('⚠️', '仮の文', f'{rel}：「(案)」が {an} か所あります（店主に確かめてから本物の文に直す。本公開までに消す）')
            check_request_text(text, rel)  # 頼みの文がそのまま公開の文に出ていないか（2026/11/28 聞き取りの道具の直し B2）
        check_a1_static(src, rel)  # 配置の型（a1trace）の縦書きの字数（2026/11/24）
        # Cloudflare Web Analytics（2026/10/22）：設定（site.json）に analytics_token があるのに、数える一文がないページは ❌
        if is_top:
            tok = ''
            sj = os.path.join(root, 'site.json')
            if os.path.exists(sj):
                try:
                    import json as _json; tok = str(_json.load(open(sj, encoding='utf-8')).get('analytics_token') or '').strip()
                except Exception: tok = ''
            has = 'cloudflareinsights.com/beacon' in src
            if tok and not has: add('❌', '集計', f'{rel}：設定に analytics_token があるのに、Cloudflare Web Analytics の一文がありません（make_site.py で作り直す）')
            elif has: add('✅', '集計', f'{rel}：Cloudflare Web Analytics の一文あり')
        if is_top: check_entries(src, root, rel)  # 入口の順・電話の欄の文・かっこの折り返し（2026/11/25）
        check_info_once(src, rel, root)  # 店舗情報の二重・案内のカードの絵文字（2026/12/4 本人 19:20）
        check_cal_desc(src, rel)  # 予約カレンダーとつないだ松の説明文に時間を書かない（2026/12/7 本人決定 5番）
        # 商品ページの「特定商取引法に基づく表示」に「お問い合わせください」が残っていないか（本物のお店は ❌・見本（sample-note あり）は ⚠️。2026/10/22 マニュアル K）
        tk = re.search(r'<details class="tokushoho".*?</details>', src, re.S)
        if tk:
            n_ask = tk.group(0).count('お問い合わせください')
            if n_ask:
                if 'class="sample-note"' in src: add('⚠️', '特商法', f'{rel}：特定商取引法の表示に「お問い合わせください」が {n_ask} か所（見本なのでOK。本物のお店では設定に書く）')
                else: add('❌', '特商法', f'{rel}：特定商取引法の表示に「お問い合わせください」が {n_ask} か所あります（送料・支払い方法・支払いの時期・お届けの時期・返品 などを設定に書いて作り直す。このまま公開しない）')
            else: add('✅', '特商法', f'{rel}：特定商取引法の表示に空の項目なし')
    if '--jisha' in sys.argv: check_jisha(root, pages)
    for (path, name, fb), lines in OLD_HITS.items():
        ls = sorted(set(lines))
        add('⚠️', '古いスマホ', f'{os.path.relpath(path, root)}：{name} が {len(ls)} か所（{"・".join(map(str, ls[:8]))}{"…" if len(ls)>8 else ""}行目）… 予備：{fb}')
    if not old_found: add('✅', '古いスマホ', '崩れやすい書き方は見つかりませんでした（予備ありのものは除く）')
    return pages

WEEK1 = lambda: '⚠️' if datetime.date.today() < datetime.date(2026, 12, 11) else '❌'  # 2026/12/4 に足した項目：最初の 1 週間は ⚠️（今あるお店を急に止めない）
EMOJI_RE = re.compile('[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]')

def check_info_once(src, rel, root):
    """店舗情報は 1 か所だけ（2026/12/4 本人 19:20：店舗情報の表と下の黒い帯に住所・営業時間・定休日が二重）・ページの案内のカードとすぐ行くボタンに絵文字を使わない（「安っぽい」）。
    下の帯（foot-info）に住所の行があり、同じページに店舗情報の表（section id="access" の dl.info）もあれば知らせる。classic のお店（今までの形）も同じ形なので ⚠️ だけ"""
    if rel.endswith('index.old.html'): return  # 前の版（公開しない）は見ない
    acc = re.search(r'<section id="access".*?</section>', src, re.S)
    foot = re.search(r'<div class="foot-info">(.*?)</div>', src, re.S)
    if acc and foot and 'class="info"' in acc.group(0):
        dup = [k for k in ('住所', '営業時間', '定休日') if f'<span class="flabel">{k}</span>' in foot.group(1) and f'<dt>{k}</dt>' in acc.group(0)]
        if dup:
            v2 = False
            try:
                import json as _json; v2 = (_json.load(open(os.path.join(root, 'site.json'), encoding='utf-8')).get('style') == 'v2')
            except Exception: pass
            add(WEEK1() if v2 else '⚠️', '店舗情報', f'{rel}：店舗情報の表と下の帯に同じ内容（' + '・'.join(dup) + '）が二重に出ています（新しい型は下の帯を店名・電話だけに。make_site.py で作り直す）')
    nav = ''.join(re.findall(r'<ul class="pg-(?:links|jump)">.*?</ul>', src, re.S))
    em = EMOJI_RE.findall(nav)
    if em: add(WEEK1(), '絵文字', f'{rel}：ページの案内のカード・すぐ行くボタンに絵文字があります（' + ''.join(dict.fromkeys(em)) + '。日本語の題と細い線で。pages_shop.py で作り直す）')

DESC_TIME_RE = re.compile(r'(\d{1,2}\s*時|\d{1,2}:\d{2}|\d{1,2}：\d{2})')

def check_cal_desc(src, rel):
    """予約カレンダーとつないだ松（店舗情報に class="cal-hrs"）は、営業時間の字をお店の画面から差しかえる。
    でも説明文（meta description・og:description）は Google・LINE のカードがそのまま読むので、時間を書くと食い違う（2026/12/7 本人決定 5番：説明文に時間を書かない）。⚠️ だけ"""
    if 'class="cal-hrs"' not in src or rel.endswith('index.old.html'): return
    for nm in ('description', 'og:description'):
        m = re.search(r'<meta (?:name|property)="' + nm + r'" content="([^"]*)"', src)
        if m and DESC_TIME_RE.search(m.group(1)):
            add('⚠️', '説明文の時間', f'{rel}：{nm} に時間（「{DESC_TIME_RE.search(m.group(1)).group(0)}」）があります。営業時間は予約カレンダーで変わるので、説明文には書かない（site.json の description を直して作り直す）')
            break
    if 'class="sec hrs-sec"' in src:   # 営業時間の部品（曜日ごとの表・いま営業中）は site.json の決まった時間のまま（店主役 12/7：上の店舗情報と食いちがう）
        add('⚠️', '説明文の時間', f'{rel}：営業時間の部品（parts の "hours"）は site.json の時間のままで、予約カレンダーとつながっていません。予約カレンダーとつないだ松では外すか、時間をそろえる')

def check_entries(src, root, rel):
    """入口の順（entry_order）・電話の欄の文・かっこの折り返し（2026/11/25 選ぶ形の3軒 B1・B3・B6。二度目を止める）"""
    nb = re.findall(r'(.{0,12})<wbr>([)）])', re.sub(r'<(?!wbr>)[^>]+>', '', src))
    if nb: add('❌', '折り返し', f'{rel}：閉じかっこの前で折り返せる印（<wbr>）があります → ' + '／'.join(a + b for a, b in nb[:5]) + '（「)」だけが次の行に落ちる。wbr.py で作り直す）')
    sj = os.path.join(root, 'site.json')
    if not os.path.exists(sj) or is_a1trace(src): return
    try:
        import json as _json; c = _json.load(open(sj, encoding='utf-8'))
    except Exception: return
    if not isinstance(c, dict) or c.get('pages'): return
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import make_site as _ms
        food = _ms.inshoku_mode(c); banned = _ms.stock_banned_names()
    except Exception: food, banned = False, set()
    # ⓪-1 飲食のお店（新しい型）：メニューのカードに「〜で相談」を出さない（2026/11/30 想永の通し①。二度目を止める）
    if food and c.get('menu_ask') is not True:  # make_site と同じ読み方（true のときだけ出す）
        n_ask = sum(1 for card in re.findall(r'<article class="card".*?</article>', src, re.S) if 'class="ask-line' in card)
        if n_ask: add('❌', '飲食', f'{rel}：飲食のお店のメニューのカード {n_ask} 枚に「相談」のボタンがあります（make_site.py で作り直す。出すなら設定に "menu_ask": true）')
        else: add('✅', '飲食', f'{rel}：飲食のお店のメニューのカードに「相談」のボタンなし')
    # ⓪-2 素材一覧.md で「使わない」とした写真（実在の看板・外国の文字など）がページに無いか（2026/11/30 想永の通し③。前は make_site が読んでいなかった）
    used = sorted({os.path.basename(u) for u in re.findall(r'(?:src|href)="(images/[^"?#]+)"', src) + re.findall(r'url\(["\']?(images/[^"\')?#]+)', src)} & banned)
    if used: add('❌', '素材写真', f'{rel}：素材一覧.md で「使わない」とした写真を使っています → ' + '・'.join(used) + '（写真を差しかえる。素材なら make_site.py で作り直すと外れます）')
    # ⓪-3 松の予約カレンダーの入口がトップにあるか（2026/12/4 23:05 本人「カレンダー入れたいお店はカレンダーで予約して欲しい」。二度目を止める）
    cal = c.get('style') == 'v2' and c.get('page_plan') == 'matsu' and not c.get('reserve_url') and os.path.exists(os.path.join(root, 'access.html')) \
        and 'id="rform"' in open(os.path.join(root, 'access.html'), encoding='utf-8').read()
    if cal:
        miss = []
        if food:  # 飲食の松は電話が先（2026/12/4 本人「飲食は電話を先に」）：下の帯のどこかにカレンダー
            bar = re.search(r'<nav class="spbar[^"]*"[^>]*>(.*?)</nav>', src, re.S)
            if not (bar and re.search(r'href="[^"]*#form"', bar.group(1))): miss.append('下の帯')
        else:
            m = re.search(r'<div class="hero-btns">\s*<a [^>]*href="([^"]*)"', src)
            if not (m and m.group(1).endswith('#form')): miss.append('最初の画面のボタン')
            m = re.search(r'<nav class="spbar[^"]*"[^>]*>\s*<a [^>]*href="([^"]*)"', src)
            if not (m and m.group(1).endswith('#form')): miss.append('下の帯の 1 つめ')
        if 'class="mcal"' not in src: miss.append('トップの小さなカレンダー')
        if miss: add('❌', 'カレンダー', f'{rel}：松の予約カレンダーへの入口がトップにありません → ' + '・'.join(miss) + '（make_site.py で作り直す）')
        else: add('✅', 'カレンダー', f'{rel}：松の予約カレンダーへ、' + ('下の帯（電話の次）' if food else '最初の画面のボタン・下の帯') + '・トップの小さなカレンダーから行ける')
    # ① 入口の順
    if c.get('entry_order') or cal:
        P = dict(c.get('parts') or {})
        if food and (c.get('tel') or c.get('line_url')) and c.get('food_form') is not True: P.pop('form', None)  # make_site と同じ（飲食は電話か LINE があればフォームなし）
        if c.get('style') == 'v2' and c.get('page_plan') in ('take', 'matsu') and not c.get('reserve_url'): P.setdefault('form', {})  # 竹・松はフォーム（カレンダー）を必ず置く（pages_naka.prepare と同じ）
        have = {'reserve': c.get('reserve_url'), 'line': c.get('line_url'), 'dm': c.get('dm_url'), 'tel': c.get('tel'), 'form': ('form' in P and P.get('form') is not False) or c.get('form_url')}
        if cal:  # 松の予約カレンダーは最初の入口・飲食は電話が先（pages_naka.cal_entry_order と同じ）
            import pages_naka as _pn; eo = _pn.cal_entry_order(c, food)
        else: eo = c['entry_order']
        first = next((k for k in eo if k in have and have[k]), None)
        if first:
            want = {'reserve': c.get('reserve_url'), 'line': c.get('line_url'), 'dm': c.get('dm_url'), 'tel': 'tel:', 'form': '#form' if 'form' in P else c.get('form_url')}[first]
            def ok(h):  # LINE はメニューごとに下書きの文が付くので、line.me の入口なら同じとみる
                h = h or ''
                if first == 'tel': return h.startswith('tel:')
                if first == 'line': return h.startswith('https://line.me')
                # 複数ページ（竹・松）はフォームが別のページにある：access.html#form も同じとみる（2026/12/4 整備の箱87。前は「#form」と1字同じでないと ❌）
                if str(want).startswith('#') and re.fullmatch(r'[\w.-]+\.html' + re.escape(str(want)), h): return True
                return h.split('?')[0] == str(want).split('?')[0]
            got = []
            m = re.search(r'<div class="hero-btns">\s*<a [^>]*href="([^"]*)"', src)
            if m and not ok(html.unescape(m.group(1))): got.append(f'最初の画面の 1 つめ（{m.group(1)[:40]}）')
            m = re.search(r'<nav class="spbar[^"]*"[^>]*>\s*<a [^>]*href="([^"]*)"', src)
            if m and not ok(html.unescape(m.group(1))): got.append(f'下の帯の 1 つめ（{m.group(1)[:40]}）')
            for card in re.findall(r'<article class="card".*?</article>', src, re.S):
                m = re.search(r'<a class="ask-line[^"]*"[^>]*href="([^"]*)"', card)
                if m and not ok(html.unescape(m.group(1))): got.append(f'メニューのカード（{m.group(1)[:40]}）'); break
            hb = re.search(r'<div class="hero-btns">(.*?)</div>', src, re.S)
            nmax = 1 if c.get('hero_entries') == 1 else 2
            nb_ = len(re.findall(r'<a\b', hb.group(1))) if hb else 0
            if nb_ > nmax: add('❌', '入口の数', f'{rel}：最初の画面のボタンが {nb_} つあります（entry_order のあるお店は {nmax} つまで。残りはご予約の欄と下の帯へ。make_site.py で作り直す）')
            elif hb: add('✅', '入口の数', f'{rel}：最初の画面のボタンは {nb_} つ（{nmax} つまで）')
            if got: add('❌', '入口の順', f'{rel}：' + ('松の予約カレンダー' if cal else 'entry_order') + f' の最初は「{first}」なのに、ボタンがちがいます → ' + '／'.join(got) + '（make_site.py で作り直す）')
            else: add('✅', '入口の順', f'{rel}：最初の画面・下の帯・メニューのカードのボタンが entry_order の最初（{first}）')
    # ② 電話の欄の文
    if c.get('tel') and not c.get('tel_note'):
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import make_site as _ms
            want = None if _ms.is_kaigo(c) else _ms.tel_note_default(c)
        except Exception: want = None
        flat = src.replace('<wbr>', '')
        if want and want not in flat and '作業中は出られないことがあります' in flat:
            gy_label = '・'.join(map(str, c['業種'])) if isinstance(c.get('業種'), list) else (c.get('業種') or c.get('kind'))
            add('⚠️', '電話の文', f'{rel}：電話の欄が前の文「作業中は…」のままです（業種「{gy_label}」の文は「{want[:16]}…」。make_site.py で作り直すか tel_note を書く）')

# ボタンの短い言葉（電話する・予約する など）が 2 行に切れていないか（2026/12/4 幅320で最初の画面のボタンが「電話す/る」。二度目を止める）
CUT_JS = r"""() => { const out=[]; const words=['電話する','予約する','相談する','送る'];
 document.querySelectorAll('a.btn,button.btn,.spbar a').forEach(el=>{ const r0=el.getBoundingClientRect(); if(!r0.width) return;
  const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT); let n; let txt='', nodes=[];
  while((n=w.nextNode())){ nodes.push([n,txt.length]); txt+=n.data; }
  for(const wd of words){ let i=txt.indexOf(wd); if(i<0) continue; const tops=new Set();
   for(let k=i;k<i+wd.length;k++){ const nd=nodes.filter(x=>x[1]<=k).pop(); const r=document.createRange(); r.setStart(nd[0],k-nd[1]); r.setEnd(nd[0],k-nd[1]+1); const a=r.getClientRects()[0]; if(a&&a.width) tops.add(Math.round(a.top)); }
   if(tops.size>1) out.push(el.innerText.replace(/\s+/g,'').slice(0,16)); } });
 return [...new Set(out)].slice(0,5); }"""

# ページの案内のカード（.pg-links）：同じ列の中で高さがそろうか・説明（.ps）が 1 行か（2026/12/4 本人 19:20「よくある質問だけ 2 行に折れて高さがそろわない」）
CARD_JS = r"""() => { const out=[]; document.querySelectorAll('.pg-links').forEach(ul=>{ const as=[...ul.querySelectorAll('a')]; if(!as.length) return;
  const hs=as.map(a=>Math.round(a.getBoundingClientRect().height)); if(Math.max(...hs)-Math.min(...hs)>2) out.push('高さ '+hs.join('/'));
  as.forEach(a=>{ const ps=a.querySelector('.ps'); if(!ps) return; const lh=parseFloat(getComputedStyle(ps).lineHeight)||20; if(ps.scrollWidth>ps.clientWidth+1||ps.getBoundingClientRect().height>lh*1.5) out.push('説明が1行に収まらない：'+ps.textContent); }); });
 return [...new Set(out)].slice(0,5); }"""

PAREN_JS = r"""() => { const out=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let n;
 while((n=w.nextNode())){ const el=n.parentElement; if(!el||!/[)）]/.test(n.data)) continue;
  const t=n.data; for(let i=0;i<t.length;i++){ if(!/[)）]/.test(t[i])) continue;
   const r=document.createRange(); r.setStart(n,i); r.setEnd(n,i+1); const a=r.getClientRects()[0]; if(!a||!a.width) continue;
   // 「)」が行の頭（枠の左の端）にあり、1 行目でなく、そのあとに同じ行の字が無い＝1 字だけ落ちた
   let blk=el; while(blk&&getComputedStyle(blk).display.startsWith('inline')) blk=blk.parentElement; if(!blk) continue;
   const b=blk.getBoundingClientRect(), cs=getComputedStyle(blk), left=b.left+parseFloat(cs.paddingLeft)+parseFloat(cs.borderLeftWidth);
   const top=b.top+parseFloat(cs.paddingTop)+parseFloat(cs.borderTopWidth);
   if(Math.abs(a.left-left)>2||a.top<top+a.height*0.8) continue;
   const rest=t.slice(i+1).trim(); if(rest) continue;
   out.push(blk.innerText.replace(/\s+/g,'').slice(-14)); } }
 return [...new Set(out)].slice(0,5); }"""

def is_a1trace(src): return 'data-layout="a1trace"' in src

def check_a1_static(src, rel):
    """配置の型（a1trace）だけ（2026/11/24 案_配置の型を道具に入れる 4）：縦書きの文（.vt）は 1 列 12 字まで（型の「はみ出さない 3」）。超えたら ⚠️ 重なり（押し通さない＝⚠️ なので push_small は止めない）"""
    if not is_a1trace(src): return
    long = []
    for m in re.finditer(r'<p class="vt[^"]*"[^>]*>(.*?)</p>', src, re.S):
        for col in re.split(r'<br\s*/?>', m.group(1)):
            t = html.unescape(re.sub(r'<[^>]+>', '', col)).strip()
            if len(t) > 12: long.append(t)
    if long: add('⚠️', '重なり', f'{rel}：縦書きの文が 12 字を超えています（1 列 12 字まで。長い一言は横書き 2 行に）→ ' + '／'.join(long[:3]))

# 配置の型（a1trace）の釣り合い・重なり（2026/11/24 案 4。配置の型.md の「写真の大きさの釣り合い」「はみ出さない」）。ブラウザで測る。見つけても ⚠️（push_small は止めない）
A1_JS = r"""(w)=>{
  const out=[]; const R=e=>e.getBoundingClientRect();
  const groups={};
  document.querySelectorAll('[data-pair]').forEach(e=>{const k=e.getAttribute('data-pair');(groups[k]=groups[k]||[]).push(e);});
  for(const k in groups){const ws=groups[k].map(e=>R(e).width).filter(x=>x>0); if(ws.length<2) continue; const mx=Math.max(...ws), mn=Math.min(...ws);
    if(mn>0 && mx/mn>2.05) out.push('釣り合い|隣り合う写真（'+k+'）の幅の比が 1：'+(mx/mn).toFixed(1)+'（1：2 まで）');}
  if(w<760){document.querySelectorAll('[data-under-wide]').forEach(e=>{const r=R(e); if(r.width>0 && r.width<w*0.5) out.push('釣り合い|全幅の写真の下の正方形が幅の '+Math.round(r.width/w*100)+'％（50％ 以上に）');});}
  document.querySelectorAll('.vt').forEach(v=>{const r=R(v); if(r.width===0) return; const cx=(r.left+r.right)/2, cy=(r.top+r.bottom)/2;
    const imgs=v.parentElement?[...v.parentElement.querySelectorAll('img')]:[];
    imgs.forEach(im=>{const q=R(im); if(q.width===0) return; if(cy<q.top||cy>q.bottom) return; const rel=(cx-q.left)/q.width;
      if(rel>0.2 && rel<0.8) out.push('重なり|縦書き「'+(v.textContent||'').trim().slice(0,8)+'」が写真の主役の帯（真ん中 60％）に重なっています（左右どちらかの 25％ に置くか、写真のほうを動かす）');});});
  return [...new Set(out)];
}"""

# 薄い字（2026/11/24 通し試験：最初の画面の下の目次が地の色に薄い緑で読めなかった。本人の決め 4）：文字の色と、その後ろの地の色（背景の写真があれば調べない）の差が 3.0 未満なら ⚠️。ブラウザで測る
THIN_MIN = 3.0
THIN_JS = r"""(need)=>{
  const out=[]; const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&parseFloat(s.opacity)>0.05;};
  const parse=c=>{const m=String(c).match(/rgba?\(([^)]+)\)/); if(!m) return null; const p=m[1].split(',').map(x=>parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};};
  const lum=c=>{const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b);};
  const over=(fg,bg)=>({r:fg.r*fg.a+bg.r*(1-fg.a),g:fg.g*fg.a+bg.g*(1-fg.a),b:fg.b*fg.a+bg.b*(1-fg.a),a:1});
  const bgOf=e=>{let n=e; while(n&&n!==document.documentElement){const s=getComputedStyle(n); if(s.backgroundImage&&s.backgroundImage!=='none') return 'image'; const c=parse(s.backgroundColor); if(c&&c.a>0.9) return c; if(c&&c.a>0) return 'mixed'; if(n.tagName==='IMG'||n.tagName==='VIDEO'||n.tagName==='SVG') return 'image'; n=n.parentElement;} const b=parse(getComputedStyle(document.body).backgroundColor); return (b&&b.a>0.9)?b:{r:255,g:255,b:255,a:1};};
  // 写真・背景の画像の上に乗っている字は見ない（白い字に影など、地の色では測れない）。画面の外でも分かるように、ページ全体の座標で重なりを見る
  const pics=[...document.querySelectorAll('img,video,canvas,svg')].concat([...document.querySelectorAll('*')].filter(x=>(getComputedStyle(x).backgroundImage||'none')!=='none')).map(x=>x.getBoundingClientRect()).filter(q=>q.width>20&&q.height>20);
  // 字の始め・真ん中・終わりの 3 点のどれかが写真の上なら「写真の上の字」（写真と写真のすき間をまたぐ大きな 1 語も含む）
  const hasImgBehind=e=>{const r=e.getBoundingClientRect(); const pts=[[r.left+r.width/2,r.top+r.height/2],[r.left+4,r.top+4],[r.right-4,r.bottom-4]]; return pts.some(([cx,cy])=>pics.some(q=>cx>=q.left&&cx<=q.right&&cy>=q.top&&cy<=q.bottom));};
  const seen=new Set();
  document.querySelectorAll('a,p,li,span,h1,h2,h3,h4,dt,dd,td,th,label,button,small,b,strong,em,i,summary,figcaption').forEach(e=>{
    const t=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join('').trim(); if(t.length<2) return;
    if(!vis(e)) return; const s=getComputedStyle(e); if(parseFloat(s.fontSize)<9) return;
    const fg=parse(s.color); if(!fg) return; const bg=bgOf(e); if(bg==='image'||bg==='mixed') return; if(hasImgBehind(e)) return;
    const f=fg.a<1?over(fg,bg):fg; const l1=lum(f), l2=lum(bg); const ratio=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
    if(ratio<need){const key=t.slice(0,12); if(seen.has(key)) return; seen.add(key); out.push(key+'（'+ratio.toFixed(1)+'・'+e.tagName.toLowerCase()+(e.className?'.'+String(e.className).split(' ')[0]:'')+'）');}
  });
  return out.slice(0,8);
}"""

def run_browser(root):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        add('⚠️', 'はみ出し', 'ブラウザが使えないので、はみ出しは調べていません（Claude の作業場所で調べる）'); return
    top = 'file://' + os.path.abspath(os.path.join(root, 'index.html'))
    a1 = is_a1trace(open(os.path.join(root, 'index.html'), encoding='utf-8', errors='ignore').read())
    # 複数ページ（竹・松。--all のとき）は、同じフォルダの全部のページで、はみ出しとボタンの字の切れを見る（2026/12/4。前はトップだけ）
    subs = []
    if '--jisha' in sys.argv: subs = [p + 'index.html' for p in jisha_pages() if p]  # 自社の 5 ページも（2026/12/7）
    elif '--all' in sys.argv:
        subs = sorted(f for f in os.listdir(root) if f.endswith('.html') and f not in ('index.html', '404.html', 'index.old.html'))
    elif listed_pages(root): subs = [f for f in listed_pages(root) if f != 'index.html']  # 3ページの型（a1trace3）は --all が無くても全部のページ（2026/12/28 SD-1226-60）
    bad = []; a1_bad = {}; thin = {}; paren = {}; cut = {}; cards = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for w in WIDTHS:
          for fn in ['index.html'] + subs:
            pg = b.new_page(viewport={'width': w, 'height': 800}, is_mobile=w < 760, has_touch=w < 760)
            pg.goto('file://' + os.path.abspath(os.path.join(root, fn))); pg.wait_for_timeout(600)
            for line in pg.evaluate(CUT_JS): cut.setdefault(line, []).append(f'{fn}・幅{w}')
            if w in (390, 1280):  # ページの案内のカードの高さがそろうか・説明が 1 行か（2026/12/4 本人 19:20）
                for line in pg.evaluate(CARD_JS): cards.setdefault(line, []).append(f'{fn}・幅{w}')
            if fn != 'index.html':
                sw = pg.evaluate('document.documentElement.scrollWidth')
                if sw > w + 1: bad.append(f'{fn} 幅{w}：{sw}px')
                pg.close(); continue
            sw = pg.evaluate('document.documentElement.scrollWidth')
            if sw > w + 1:
                who = pg.evaluate("""(w)=>[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.right>w+1&&cs.position!=='fixed'&&r.width>0}).slice(0,3).map(e=>e.tagName.toLowerCase()+(e.className?'.'+String(e.className).split(' ')[0]:'')).join(' / ')""", w)
                bad.append(f'幅{w}：{sw}px（{who}）')
            if a1 and w in (390, 1280):  # 配置の型：釣り合い・重なり（スマホ 390 とパソコン 1280 で測る）
                for line in pg.evaluate(A1_JS, w):
                    area, msg = line.split('|', 1); a1_bad.setdefault((area, msg), []).append(str(w))
            if w in (320, 390):  # かっこの「)」が 1 字だけ次の行に落ちていないか（2026/11/25 B6）
                for line in pg.evaluate(PAREN_JS): paren.setdefault(line, []).append(str(w))
            if w in (390, 1280):  # 薄い字（文字と地の色の差 3.0 未満）
                for line in pg.evaluate(THIN_JS, THIN_MIN): thin.setdefault(line, []).append(str(w))
            pg.close()
        b.close()
    if cards: add(WEEK1(), 'ページの案内', 'ページの案内のカードの高さがそろっていません → ' + '／'.join(f'{k}（{"・".join(v[:3])}）' for k, v in cards.items()) + '（説明を 1 行に収まる短さに。pages_shop.py の GUIDE）')
    elif subs: add('✅', 'ページの案内', 'ページの案内のカードは高さがそろい、説明は 1 行（幅 390・1280）')
    # ボタンの字：最初の1週間は ⚠️（今あるお店を急に止めない。12/11 から ❌）
    if cut: add('⚠️' if datetime.date.today() < datetime.date(2026, 12, 11) else '❌', 'ボタンの字', 'ボタンの言葉が途中で切れています → ' + '／'.join(f'{k}（{"・".join(v[:3])}）' for k, v in cut.items()) + '（「電話す/る」など。make_site.py の .nw で包む）')
    else: add('✅', 'ボタンの字', 'ボタンの「電話する」などが途中で切れる所なし（幅 ' + '・'.join(map(str, WIDTHS)) + '）')
    if bad: add('❌', 'はみ出し', '横にはみ出しています → ' + '、'.join(bad))
    else: add('✅', 'はみ出し', '幅 ' + '・'.join(map(str, WIDTHS)) + ' ではみ出しなし')
    if paren: add('❌', 'かっこ', '「)」が 1 字だけ次の行に落ちています → ' + '／'.join(f'{k}（幅{"・".join(v)}）' for k, v in paren.items()) + '（make_site.py で作り直す。wbr.py が閉じかっこを前の字とくっつける）')
    else: add('✅', 'かっこ', '「)」だけが次の行に落ちる所なし（幅 320・390）')
    if thin: add('⚠️', '薄い字', '文字が地の色に溶けて読みにくい（差 %.1f 未満）→ ' % THIN_MIN + '／'.join(f'{k}' for k in list(thin)[:8]) + '（文字の色を濃く。幅 ' + '・'.join(sorted(set(sum(thin.values(), [])))) + '）')
    else: add('✅', '薄い字', '文字と地の色の差は %.1f 以上（背景が写真の所は見ていない。幅 390・1280）' % THIN_MIN)
    if a1:
        for (area, msg), ws in sorted(a1_bad.items()): add('⚠️', area, f'幅{"・".join(ws)}：{msg}')
        if not a1_bad: add('✅', '釣り合い', '配置の型：隣り合う写真の幅の比・全幅の下の正方形・縦書きの重なりは決まりの中（幅 390・1280）')

def promised_not(flat, start, end):
    """言葉が「…」の中にあり、その 」 の直後（「などの」があってもよい）が「約束はしません」なら True
    ＝「必ずお客さんが増える」などの約束はしません、のように約束しない側の文（2026/10/31 決定。このときだけ ⚠️ を出さない）"""
    o = flat.rfind('「', 0, start)
    if o < 0 or '」' in flat[o:start]: return False
    c = flat.find('」', end)
    if c < 0 or '「' in flat[end:c]: return False
    return re.match(r'(などの)?約束はしません', flat[c + 1:]) is not None

def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    root = sys.argv[1].rstrip('/')
    run_static(root)
    if '--no-browser' not in sys.argv: run_browser(root)
    order = {'❌': 0, '⚠️': 1, '✅': 2}
    print(f'【公開前チェック】{os.path.basename(os.path.abspath(root))}')
    n = {k: sum(1 for r in results if r[0] == k) for k in order}
    print(f'❌ 直す {n["❌"]}　⚠️ 確かめる {n["⚠️"]}　✅ 問題なし {n["✅"]}\n')
    for mark, area, msg in sorted(results, key=lambda r: order[r[0]]):
        print(f'{mark} [{area}] {msg}')
    sys.exit(1 if n['❌'] else 0)

if __name__ == '__main__':
    main()
