# さわる最初の画面（2026/12/9）。make_site.py が業種と site.json の中身から 1 つ選び、トップ（最初の画面）をこの形にする。
# 1つの役目：最初の画面の「さわりたくなる仕掛け」3つだけ。中身（空き時間・黒板・前後の写真）は site.json に書いた値だけを出す（作り話をしない）。
#   aki     … 美容室・サロン：席の写真に「今日の空き」の札。押すと空いている時間が出る。site.json の "aki" があるときだけ（予約の口が要る）
#   kokuban … 飲食：店先の黒板（今日の定食・おすすめ）。めくると次の分。site.json の "kokuban" があるときだけ（名前と値段が要る）
#   maeato  … 工務店・修理：直す前の写真を指で横に引くと直した後。site.json の "maeato" に前と後の写真が 2 枚そろうときだけ
# 欄が無い site.json では何もしない（今までと 1 字も同じ出力）。"sawaru": false で切る。
# 古いスマホ対策：JS は var・function だけ。動きは requestAnimationFrame。JS が無ければ動かない形（札は開いたまま・黒板は全部並ぶ・前後は真ん中で止まる）で見える。
# 動きを減らす設定（prefers-reduced-motion）の人には揺れ・めくり・引くお知らせの動きを止める。ボタンとキーボードでも動かせる。
import html, re, datetime, os

def e(t): return html.escape(str(t or ''), quote=True)

KOUJI_WORDS = ('工務店', 'リフォーム', '修理', '修繕', '工事', '塗装', '屋根', '外壁', '水道', '電気水道', '設備', '大工', '内装', '外構')
WEEK = '月火水木金土日'
POS = {'左下': 'lb', '右下': 'rb', '左上': 'lt', '右上': 'rt', '下の左': 'sl', '下の右': 'sr', 'lb': 'lb', 'rb': 'rb', 'lt': 'lt', 'rt': 'rt', 'sl': 'sl', 'sr': 'sr'}
FOCUS_RX = re.compile(r'^\d{1,3}% \d{1,3}%$')
TIME_RX = re.compile(r'^\d{1,2}:\d{2}(〜\d{1,2}:\d{2})?$')

def _gyoushu(c):
    v = c.get('業種')
    if isinstance(v, (list, tuple)): v = v[0] if v else ''
    return str(v or '')

def is_kouji(c):
    """工務店・修理のお店か（"業種" の主 → なければ kind）"""
    g = _gyoushu(c)
    if g: return any(w in g for w in KOUJI_WORDS)
    return any(w in str(c.get('kind') or '') for w in KOUJI_WORDS)

def _aki(c):
    """"aki": {"date": "2026-12-10", "times": ["10:00", "13:30"], "sample": true} か "aki": true（reserve_url の予約のページへ）"""
    a = c.get('aki')
    if not a: return None
    a = {} if a is True else dict(a)
    times = [str(t).strip() for t in (a.get('times') or []) if str(t).strip()]
    bad = [t for t in times if not TIME_RX.match(t)]
    if bad: print('⚠️ aki：時間は「10:00」「10:00〜11:00」の形で書きます → ' + '・'.join(bad) + '（この時間は出しません）'); times = [t for t in times if t not in bad]
    if len(times) > 8: print('⚠️ aki：空き時間は 8 つまで出します'); times = times[:8]
    # 12/10 本人「本物らしく」:埋まっている時間（taken）も書けば、予約表の形で ×（埋まり）を並べる。書いていなければ空きだけ
    taken = [str(t).strip() for t in (a.get('taken') or []) if str(t).strip()]
    tb = [t for t in taken if not TIME_RX.match(t)]
    if tb: print('⚠️ aki：埋まり（taken）の時間の形が違います → ' + '・'.join(tb) + '（出しません）'); taken = [t for t in taken if t not in tb]
    taken = [t for t in taken if t not in times][:12 - len(times)] if times else []
    a['taken'] = taken
    url = a.get('url') or c.get('reserve_url') or ''
    if times:
        d = str(a.get('date') or '')
        try: day = datetime.date.fromisoformat(d)
        except ValueError: day = None
        if not day and not a.get('sample'):
            print('⚠️ aki：空き時間の日にち "date"（例 "2026-12-10"）が無いので、札を出しません（いつの空きか分からない時間は出さない）'); return None
        a['day'] = day
    elif not url:
        print('⚠️ aki：空き時間（times）も予約のページ（reserve_url）も無いので、「今日の空き」の札を出しません'); return None
    a['times'], a['url'] = times, url
    if a.get('kata') in AKI_KATA_OLD: print('⚠️ aki：kata の ' + a['kata'] + ' は外しました（12/11 本人が A1 に決めた）→ obi で出します'); a['kata'] = 'obi'
    if a.get('kata') and a['kata'] not in AKI_KATA: print('⚠️ aki：kata は obi です → ' + str(a['kata']) + '（前の札の形にします）'); a['kata'] = ''
    if a.get('kata') and not times: a['kata'] = ''  # 時間が無いとき（予約のページへ）は前の札の形
    return a

def _kokuban(c):
    """"kokuban": {"title": "店先の黒板", "items": [{"label": "お昼", "name": "日替わり定食", "price": "900円", "text": "…"}], "sample": true}
    か "kokuban": true（menus の price のあるものから）"""
    k = c.get('kokuban')
    if not k: return None
    k = {} if k is True else dict(k)
    src = k.get('items')
    if src is None: src = [m for m in (c.get('menus') or []) if m.get('price')]
    items = [it for it in src if str(it.get('name') or '').strip() and str(it.get('price') or '').strip()]
    if len(items) < len(src): print('⚠️ kokuban：名前（name）と値段（price）の両方が無いものは黒板に出しません')
    if not items: print('⚠️ kokuban：名前と値段のそろったメニューが無いので、黒板を出しません'); return None
    if len(items) > 6: print('⚠️ kokuban：黒板は 6 枚までです'); items = items[:6]
    # 12/11 本人 K1 採用：品ごとの写真（item の image → 同じ名前のメニューの写真 → 最初の写真）。黒板を押すと写真もその品に変わる
    menus = {str(m.get('name') or ''): m for m in (c.get('menus') or [])}
    hero = c.get('hero') or {}
    out = []
    for it in items:
        it = dict(it); m = menus.get(str(it.get('name'))) or {}
        if not it.get('image'):
            src_o = m if m.get('image') else hero
            for f in ('image', 'alt', 'source'):
                if src_o.get(f) and not it.get(f): it[f] = src_o[f]
        out.append(it)
    k['items'] = out
    # 黒板の置き場所（お店ごとに料理の写真にかからない所へ）："pos" は 左下・右下・左上・右上（写真の上）、下の左・下の右（写真の下の手前の台。写真に料理がいっぱいでかけられないとき）。写真の見せる所 "focus"（例 "50% 40%"）は品ごとにも書ける
    pos = POS.get(str(k.get('pos') or '左下'))
    if not pos: print('⚠️ kokuban：pos は「左下・右下・左上・右上・下の左・下の右」のどれかです → ' + str(k.get('pos')) + '（左下にします）'); pos = 'lb'
    k['pos'] = pos
    return k

def _maeato(c, outdir=None):
    """"maeato": {"before": {"image": "images/mae.jpg", "alt": "…", "source": "stock"}, "after": {…}, "label_before": "直す前", "label_after": "直した後", "caption": "…", "sample": true}"""
    m = c.get('maeato')
    if not m: return None
    b, a = (m.get('before') or {}), (m.get('after') or {})
    if not (b.get('image') and a.get('image')):
        print('⚠️ maeato：直す前と直した後の写真（before・after の image）が 2 枚そろわないので、見比べを出しません'); return None
    if outdir:
        lack = [o['image'] for o in (b, a) if not os.path.exists(os.path.join(outdir, o['image']))]
        if lack: print('⚠️ maeato：写真がありません → ' + '・'.join(lack) + '（見比べを出しません）'); return None
    return dict(m)

def pick(c, outdir=None, salon=False, food=False):
    """使う仕掛けを 1 つ選ぶ：(名前, 中身) か None。業種に合うものが先。欄が無ければ None（今までと同じ）"""
    if c.get('sawaru') is False or c.get('layout') == 'a1trace': return None
    if not any(c.get(k) for k in ('aki', 'kokuban', 'maeato')): return None
    first = 'aki' if salon else 'kokuban' if food else 'maeato' if is_kouji(c) else None
    order = ([first] if first else []) + [k for k in ('aki', 'kokuban', 'maeato') if k != first]
    for k in order:
        if not c.get(k): continue
        v = _aki(c) if k == 'aki' else _kokuban(c) if k == 'kokuban' else _maeato(c, outdir)
        if v: return (k, v)
    return None

def _info(c):
    """一言の下の 1 行：営業時間・休み・駐車場・料金のあるメニュー（site.json にあるものだけ）と、メニューへのリンク。お客さんが最初の画面で迷わないように"""
    it = []
    if c.get('hours'): it.append('営業 ' + e(c['hours']))
    if c.get('holiday'): it.append('休み ' + e(c['holiday']))
    if c.get('parking'): it.append('駐車場 ' + e(c['parking']))
    if not c.get('hours') and c.get('area_served'): it.append('対応地域 ' + e(c['area_served']))  # 営業時間の無いお店（出張の仕事）は、どこまで来てくれるかを
    pm = next((m for m in (c.get('menus') or []) if m.get('price')), None)
    if pm: it.append(e(pm.get('price_note') or pm['name']) + ' ' + e(pm['price']))
    link = f'<a href="#menu">{e(c.get("menu_title") or "メニュー・料金")}を見る ›</a>' if (c.get('menus') or c.get('price_table')) else ''
    if not it and not link: return ''
    return '<p class="st-info">' + ''.join(f'<span>{t}</span>' for t in it) + link + '</p>'

def _text(c, x):
    """最初の画面の文字（小見出し・一言・ボタン 1 つ）。写真の上に重ねず、写真の下の白い面に置く"""
    return (f'<div class="st-text"><p class="eyebrow">{e(c.get("kind",""))}</p>'
            f'<h1>{c.get("catch_html") or e(c.get("catch",""))}</h1>{_info(c)}'
            f'<div class="hero-btns">{"".join(x["first_btns"])}</div></div>')

def _under(c, x):
    return f'''
    <div class="hero-under"><div class="hu">
      <p class="lead">{e(c.get("lead",""))}</p>
      {x["addr_html"]}
      <ul class="toc" aria-label="このページの案内">{x["toc"]}</ul>
    </div></div>'''

def _img(o, alt, cls='', pri=False):
    return (f'<img{(" class=" + chr(34) + cls + chr(34)) if cls else ""} src="{e(o["image"])}" alt="{e(o.get("alt") or alt)}" '
            f'width="{o.get("w",1600)}" height="{o.get("h",1000)}"{" fetchpriority=" + chr(34) + "high" + chr(34) if pri else ""}>')

def _day_label(a):
    if a.get('sample') or not a.get('day'): return '今日の空き'
    d = a['day']; return f'{d.month}月{d.day}日（{WEEK[d.weekday()]}）の空き'

def hero_aki(c, a, x):
    hero = c.get('hero') or {}
    photo = a.get('image') and {'image': a['image'], 'alt': a.get('alt', '')} or hero
    times, url = a['times'], a['url']
    mihon = '<p class="st-mihon">見本の空き時間です</p>' if a.get('sample') else ''
    if not times:  # 空き時間を書いていない：札は予約のページ（空きが見られる所）へ
        fuda = (f'<a class="st-fuda-btn" href="{e(url)}" target="_blank" rel="noopener"><small>今日の空き</small>'
                f'<b class="st-see">予約の<wbr>ページで<wbr>見る</b><i>押すと予約のページが開きます</i></a>')
        panel = ''
    else:
        # 時間を選んだあとの入口：ネット予約 ＞ LINE ＞ 電話（site.json にあるものだけ）
        if url: go = f'<a class="btn btn-main st-go" href="{e(url)}" target="_blank" rel="noopener"><span class="st-pick"></span>ネットで予約する</a>'
        elif c.get('line_url'):
            lid = c.get('line_id') or ''
            base = ('https://line.me/R/oaMessage/' + re.sub(r'[^@\w.-]', '', lid) + '/?') if lid else ''
            go = (f'<a class="btn btn-line st-go" href="{e(x["line_url"](c))}" target="_blank" rel="noopener" data-line="{e(base)}" data-name="{e(c.get("name",""))}">'
                  f'{x["LINE_ICON"]}<span class="st-pick"></span>LINEで予約する</a>')
        elif c.get('tel'): go = f'<a class="btn btn-main st-go" href="tel:{x["tel_d"]}"><span class="st-pick"></span>電話で予約する</a>'
        else: go = f'<a class="btn btn-main st-go" href="#reserve"><span class="st-pick"></span>ご予約へ</a>'
        hint = '' if c.get('line_id') or url else '<p class="st-aki-hint">送るときに、選んだ時間をお書きください</p>'
        # 予約表の形：時間の順に、空き（○・押せる）と埋まり（×・押せない）を並べる
        key = lambda t: tuple(int(x) for x in re.findall(r'\d+', t)[:2])
        rows = sorted([(t, True) for t in times] + [(t, False) for t in a.get('taken') or []], key=lambda r: key(r[0]))
        slots = ''.join((f'<li><button type="button" class="st-slot" aria-pressed="false" data-t="{e(t)}"><span class="st-t">{e(t)}</span><span class="st-mk">○ 空き</span></button></li>' if op
                         else f'<li class="st-full" aria-label="{e(t)} 埋まり"><span class="st-t">{e(t)}</span><span class="st-mk">× 埋まり</span></li>') for t, op in rows)
        dots = ''.join(f'<span class="{"o" if op else "x"}">{"○" if op else "×"}</span>' for t, op in rows) if a.get('taken') else ''
        fuda = (f'<button type="button" class="st-fuda-btn" id="st-fuda-btn" aria-expanded="true" aria-controls="st-aki-panel">'
                f'<small id="st-day">{_day_label(a)}</small><b><u class="st-nk">残り</u><span class="st-n">{len(times)}</span>枠</b>'
                f'{("<span class=" + chr(34) + "st-dots" + chr(34) + " aria-hidden=" + chr(34) + "true" + chr(34) + ">" + dots + "</span><span class=" + chr(34) + "st-dots-lb" + chr(34) + "><b class=" + chr(34) + "o" + chr(34) + ">○</b>空き <b class=" + chr(34) + "x" + chr(34) + ">×</b>埋まり</span>") if dots else ""}<i>空き時間を見る ›</i>'
                f'{"<em class=" + chr(34) + "st-fuda-mihon" + chr(34) + ">見本</em>" if a.get("sample") else ""}</button>')
        d0 = a.get('day')
        cal = (f'<span class="st-cal" id="st-cal"><small>{d0.month}月</small><b>{d0.day}</b><small>{WEEK[d0.weekday()]}曜</small></span>' if d0
               else '<span class="st-cal" id="st-cal" data-today="1"><small>今日</small><b>&nbsp;</b><small>&nbsp;</small></span>')
        panel = f'''
      <div class="st-aki-panel" id="st-aki-panel" role="region" aria-label="空いている時間">
        <p class="st-aki-h">{cal}<span id="st-day2">{_day_label(a)}</span><button type="button" class="st-close" id="st-close" aria-label="空き時間を閉じる">閉じる</button></p>
        <ul class="st-slots">{slots}</ul>
        <p class="st-past-msg">この日の空きは終わりました。新しい空きは、下のボタンからおたずねください。</p>
        <p class="st-aki-act">{go}</p>{hint}{mihon}
      </div>'''
    d = a.get('day')
    return f'''
  <section class="hero st st-aki" id="st-aki" data-date="{d.isoformat() if d else ''}" data-sample="{'1' if a.get('sample') else ''}">
    <div class="st-photo">
      {_img(photo, '店内の席', pri=True)}
      <div class="st-fuda" id="st-fuda"><span class="st-himo" aria-hidden="true"></span>{fuda}</div>{panel}
    </div>
    {_text(c, x)}{_under(c, x)}
  </section>'''

def _focus(o, k):
    f = str(o.get('focus') or k.get('focus') or '').strip()
    if f and not FOCUS_RX.match(f): print('⚠️ kokuban：focus は「50% 40%」の形で書きます → ' + f); f = ''
    return f' style="-o-object-position:{f};object-position:{f}"' if f else ''

def hero_kokuban(c, k, x):
    """12/11 本人採用 K1：料理の写真が最初の画面の主役。隅に木の脚の小さな卓上の黒板。押すと次の品になり、写真もその品に変わる"""
    items = k['items']; n = len(items); title = k.get('title') or '店先の黒板'
    photos = ''.join(
        f'<img class="k1-ph{" on" if i == 0 else ""}" src="{e(it.get("image",""))}" alt="{e(it.get("alt") or it["name"])}{"（イメージ）" if it.get("source") == "stock" and "イメージ" not in str(it.get("alt","")) else ""}" '
        f'width="{it.get("w",1600)}" height="{it.get("h",1000)}"{_focus(it, k)}{" fetchpriority=" + chr(34) + "high" + chr(34) if i == 0 else ""}>'
        for i, it in enumerate(items) if it.get('image'))
    one_photo = len(set(it.get('image') for it in items)) < 2  # 品ごとの写真が無いときは写真は変えない
    pages = ''.join(
        f'<span class="k1-pg{" on" if i == 0 else ""}" data-i="{i}"{"" if i == 0 else " aria-hidden=" + chr(34) + "true" + chr(34)}>'
        f'<span class="k1-lb">{e(it.get("label") or title)}</span><b>{e(it["name"])}</b><em>{e(it["price"])}</em></span>' for i, it in enumerate(items))
    dots = ''.join(f'<i{" class=" + chr(34) + "on" + chr(34) if i == 0 else ""}></i>' for i in range(n)) if n > 1 else ''
    foot = (f'<span class="k1-foot"><span class="k1-dots" aria-hidden="true">{dots}</span><span class="k1-next">めくる ›</span></span>') if n > 1 else ''
    stock = any(it.get('source') == 'stock' for it in items)
    mihon = '<span class="st-mihon k1-mihon">見本の値段</span>' if k.get('sample') else ''
    return f'''
  <section class="hero st st-kokuban k1-p-{k['pos']}{' k1-shita' if k['pos'] in ('sl', 'sr') else ''}{' k1-one' if one_photo else ''}">
    <div class="st-photo k1-photo">{photos}{'<span class="k1-fore" aria-hidden="true"></span>' if k['pos'] in ('sl', 'sr') else ''}{'<span class="img-note" aria-hidden="true">写真は<wbr>イメージです</span>' if stock else ''}
      <div class="k1-easel">
        <button type="button" class="k1-board" id="k1-board" aria-label="{e(title)}（全{n}枚{'・押すと次の品' if n > 1 else ''}）"><span class="k1-pages">{pages}</span>{foot}</button>
        <span class="k1-leg l" aria-hidden="true"></span><span class="k1-leg r" aria-hidden="true"></span>{mihon}
      </div>
    </div>
    {_text(c, x)}{_under(c, x)}
  </section>'''

def hero_maeato(c, m, x):
    lb, la = m.get('label_before', '直す前'), m.get('label_after', '直した後')
    mihon = '<span class="st-mihon">見本・別々の写真</span> ' if m.get('sample') else ''
    cap = f'<p class="st-cap">{mihon}{e(m.get("caption") or "")}</p>' if (m.get('caption') or mihon) else ''
    mihon = ''
    return f'''
  <section class="hero st st-maeato">
    <div class="st-cmp" id="st-cmp">
      {_img(m['after'], la, 'st-after', pri=True)}
      <div class="st-over" id="st-over">{_img(m['before'], lb)}</div>
      <span class="st-line" id="st-line" aria-hidden="true"><i></i></span>
      <span class="st-tag l" aria-hidden="true">{e(lb)}</span><span class="st-tag r" aria-hidden="true">{e(la)}</span>
      <p class="st-hint" id="st-hint" aria-hidden="true">← 指で引いて見比べる →</p>
    </div>
    <div class="st-ctl">
      <button type="button" class="st-b" data-v="100">{e(lb)}</button>
      <input type="range" id="st-range" min="0" max="100" value="50" aria-label="{e(lb)}と{e(la)}を見比べる（左が{e(lb)}、右が{e(la)}）">
      <button type="button" class="st-b" data-v="0">{e(la)}</button>
    </div>
    {cap}{mihon}
    {_text(c, x)}{_under(c, x)}
  </section>'''

def hero(st, c, x):
    k, v = st
    if k == 'aki' and v.get('kata'): return hero_aki2(c, v, x)
    return {'aki': hero_aki, 'kokuban': hero_kokuban, 'maeato': hero_maeato}[k](c, v, x)

# ===== 今日の空き A1（12/11 本人が触って決めた・竹の形）。"aki": {"kata": "obi"} =====
#   写真はそのまま。写真のすぐ下に予約の帯（日にち＋残り枠＋○×の時間）。○を押すと、LINE の返事のような吹き出し
#   （自分「13:30でお願いできますか？」→ お店「13:30でお申し込みですね。お名前を教えてください。」）→ 名前 → 「LINEで予約を申し込む」
#   押した時間をもう一度押す・「選びなおす」で取り消せる。送ったあとのお店の吹き出しは「受け付けました。空きを確かめて、LINEでお返事します。お返事が届いたら予約完了です。」
#   予約はお店の返事で決まる（本人 12/11 14:13〜14:15 ア）：「空いています」と言い切らない・空きの近くに「空きは目安です」・送る文の頭は「予約のお申し込みです」
#   いたずら対策（本人 12/11 17:58・竹）：申し込みは LINE（など）からだけ・ページの○×は site.json を手で書きかえたときだけ変わる（ページから何も送らない・自動で×にしない）
#   同じ端末から申し込んだら、その日は「申し込み済み」と出して時間を選べなくする（見本のページはその場だけ）。名前は 20 字まで・文字が要る・URL やメールは弾く
#   A2（下げた札）・A3（吹き出しだけ）は本人が A1 に決めたので外した（12/11 14:11）。"fuda"・"talk" と書いてあれば A1 で出す
AKI_KATA = ('obi',)
AKI_KATA_OLD = ('fuda', 'talk')

def _ak_rows(a):
    key = lambda t: tuple(int(v) for v in re.findall(r'\d+', t)[:2])
    return sorted([(t, True) for t in a['times']] + [(t, False) for t in a.get('taken') or []], key=lambda r: key(r[0]))

def _ak_go(c, a, x):
    """予約の入口（ネット予約 ＞ LINE ＞ 電話）。戻り値:(ボタン, 文を写す欄が要るか, LINE か)。data-line があれば、名前と時間を入れた下書きにする"""
    url = a['url']
    if url: return f'<a class="btn btn-main ak-go" href="{e(url)}" target="_blank" rel="noopener">ネットで予約する</a>', False, False
    if c.get('line_url'):
        lid = c.get('line_id') or ''
        base = ('https://line.me/R/oaMessage/' + re.sub(r'[^@\w.-]', '', lid) + '/?') if lid else ''
        return (f'<a class="btn btn-line ak-go" href="{e(x["line_url"](c))}" target="_blank" rel="noopener" data-line="{e(base)}">'
                f'{x["LINE_ICON"]}LINEで予約を申し込む</a>'), not base, True
    if c.get('tel'): return f'<a class="btn btn-main ak-go" href="tel:{x["tel_d"]}">電話で予約する</a>', True, False
    return '<a class="btn btn-main ak-go" href="#reserve">ご予約へ</a>', True, False

def _ak_form(c, a, x):
    go, copy, line = _ak_go(c, a, x)
    cp = ('<p class="ak-copy-row"><span class="ak-msg" id="ak-msg"></span><button type="button" class="ak-copy" id="ak-copy">この文を写す</button></p>'
          '<p class="ak-note">送るときに、この文を貼りつけてください</p>') if copy else '<p class="ak-copy-row" hidden><span class="ak-msg" id="ak-msg"></span></p>'
    return f'''<div class="ak-form" id="ak-form" data-line="{'1' if line else ''}" hidden>
          <label class="ak-name"><span>お名前</span><input type="text" id="ak-name" name="ak-name" autocomplete="name" placeholder="例）山田" maxlength="40"></label>
          <p class="ak-warn" id="ak-warn" role="alert" hidden>お名前を入れてください</p>
          {cp}<p class="ak-act">{go}</p>
          <p class="ak-redo-row"><button type="button" class="ak-redo" id="ak-redo">選びなおす</button></p>
        </div>'''

def _ak_slots(a, cls='ak-slot'):
    return ''.join((f'<li><button type="button" class="{cls}" aria-pressed="false" data-t="{e(t)}"><span class="ak-t">{e(t)}</span><span class="ak-mk" aria-hidden="true">○</span><span class="sr">空き</span></button></li>' if op
                    else f'<li class="ak-full"><span class="ak-t">{e(t)}</span><span class="ak-mk" aria-hidden="true">×</span><span class="sr">埋まり</span></li>') for t, op in _ak_rows(a))

def _ak_cal(a):
    d0 = a.get('day')
    return (f'<span class="ak-cal"><small>{d0.month}月</small><b>{d0.day}</b><small>{WEEK[d0.weekday()]}</small></span>' if d0
            else '<span class="ak-cal" data-today="1"><small>今日</small><b>&nbsp;</b><small>&nbsp;</small></span>')

def hero_aki2(c, a, x):
    hero = c.get('hero') or {}
    photo = a.get('image') and {'image': a['image'], 'alt': a.get('alt', '')} or hero
    d = a.get('day'); n = len(a['times'])
    note = '<span class="img-note" aria-hidden="true">写真は<wbr>イメージです</span>' if photo.get('source') == 'stock' else ''
    shop = e(c.get('short_name') or c.get('name') or 'お店')
    icon = e((c.get('short_name') or c.get('name') or '店')[:1])
    mihon = '<span class="ak-mihon">見本の空き時間</span>' if a.get('sample') else ''
    past = '<p class="ak-past-msg">この日の空きは終わりました。新しい空きは、お電話・LINE でおたずねください。</p>'
    return f'''
  <section class="hero st st-aki2 ak-k-obi" id="ak" data-date="{d.isoformat() if d else ""}" data-sample="{"1" if a.get("sample") else ""}" data-shop="{shop}">
    <div class="st-photo ak-photo">{_img(photo, '店内の席', pri=True)}{note}</div>
    <div class="ak-band" role="region" aria-label="空いている時間と予約の申し込み">
      <div class="ak-band-h">{_ak_cal(a)}<p><b class="ak-day">{_day_label(a)}</b><span class="ak-left">残り <u>{n}</u> 枠</span></p>{mihon}</div>
      <ul class="ak-slots" id="ak-slots" aria-label="時間（○を押すと申し込み。もう一度押すと取り消し）">{_ak_slots(a)}</ul>
      <p class="ak-meyasu">空きは目安です</p>{past}
      <div class="ak-log" id="ak-log" aria-live="polite" hidden><span class="ak-ic" id="ak-ic" aria-hidden="true">{icon}</span></div>
      <p class="ak-sumi-msg" id="ak-sumi" role="status" hidden></p>
      {_ak_form(c, a, x)}
    </div>
    {_text(c, x)}{_under(c, x)}
  </section>'''

AKI2_CSS_COMMON = r'''/* 今日の空き A1（12/11 本人が決めた形：予約の帯＋LINE の返事のような吹き出し） */
.st-aki2 .sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.ak-photo{height:300px;height:40vh;min-height:250px;max-height:440px}
.ak-photo .img-note{top:84px;bottom:auto;z-index:3}
.ak-cal{display:inline-block;width:46px;text-align:center;background:#fff;border:1px solid #d9d3c7;border-top:7px solid var(--primary-deep);border-radius:4px;line-height:1.05;padding:2px 0 3px;-ms-flex-negative:0;flex-shrink:0;box-shadow:0 1px 2px rgba(0,0,0,.08)}
.ak-cal small{display:block;font-size:.6rem;letter-spacing:.05em;color:#6b645a}.ak-cal b{display:block;font-size:1.25rem;font-weight:700;color:var(--ink)}
.ak-slots{list-style:none;margin:0;padding:0}
.ak-slot{font:inherit;cursor:pointer}
.ak-form{padding:4px 0 4px}
.ak-name{display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-align:center;-ms-flex-align:center;align-items:center;gap:10px;margin:0 0 10px}
.ak-name span{font-size:.85rem;white-space:nowrap}
.ak-name input{-webkit-box-flex:1;-ms-flex:1;flex:1;min-width:0;font:inherit;font-size:16px;padding:10px 12px;border:1px solid #b9b2a5;border-radius:6px;background:#fff;color:var(--ink)}
.ak-name input:focus{outline:2px solid var(--primary-deep);outline-offset:1px}
.ak-copy-row{display:-webkit-box;display:-ms-flexbox;display:flex;gap:8px;-webkit-box-align:center;-ms-flex-align:center;align-items:center;margin:0 0 6px;font-size:.8rem;line-height:1.6;color:#4a453e}
.ak-copy-row[hidden]{display:none}
.ak-msg{-webkit-box-flex:1;-ms-flex:1;flex:1;background:#f6f3ec;border-left:3px solid #cfc6b5;padding:6px 9px;min-height:1.6em}
.ak-copy{font:inherit;font-size:.78rem;padding:8px 10px;border:1px solid #8a8173;background:#fff;color:var(--ink);border-radius:4px;cursor:pointer;white-space:nowrap;min-height:40px}
.ak-note{margin:0 0 8px;font-size:.74rem;color:#6b645a}
.ak-act{margin:0}.ak-act .btn{width:100%;min-width:0}
.ak-redo-row{margin:6px 0 0;text-align:center}
.ak-redo{font:inherit;font-size:.82rem;color:#5b554c;background:none;border:0;border-bottom:1px solid #b9b2a5;padding:10px 2px 2px;cursor:pointer;min-height:40px}
.ak-past-msg{display:none;margin:8px 0;font-size:.85rem}
.ak-warn{margin:-4px 0 8px;font-size:.8rem;color:#b3261e}.ak-warn[hidden]{display:none}
.ak-tip{margin:2px 0 8px;text-align:center;font-size:.74rem;color:#4a5048}
.ak-past .ak-past-msg{display:block}.ak-past .ak-slots,.ak-past .ak-meyasu,.ak-past .ak-log,.ak-past .ak-form{display:none !important}
.hero.st-aki2 .btn-line{background:#068a3e}
.ak-sumi-msg b{display:block;color:var(--primary-deep)}.ak-sumi-msg{margin:8px 0 4px;padding:8px 10px;background:#f6f3ec;border-left:3px solid var(--primary-deep);font-size:.84rem;line-height:1.7}.ak-sumi-msg[hidden]{display:none}
.ak-sumi .ak-slot{cursor:default}.ak-sumi .ak-slot:not([aria-pressed="true"]){background:#f7f5f0;color:#9a9184}.ak-sumi .ak-slot:not([aria-pressed="true"]) .ak-mk{color:#b9b2a5}
.ak-sumi .ak-redo-row,.ak-sumi .ak-name,.ak-sumi .ak-warn{display:none !important}
'''

AKI2_CSS = {
'obi': r'''/* A1 予約の帯：写真はそのまま、すぐ下に○×の帯。○を押すと吹き出しのやりとり */
.ak-band{max-width:1180px;margin:0 auto;padding:12px 16px 8px;background:#fff;border-bottom:1px solid #e6e0d4;box-shadow:0 -10px 20px rgba(0,0,0,.12);position:relative;z-index:2}
.ak-band-h{display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-align:center;-ms-flex-align:center;align-items:center;gap:10px;margin-bottom:8px}
.ak-band-h p{margin:0;-webkit-box-flex:1;-ms-flex:1;flex:1;line-height:1.4}
.ak-day{display:block;font-size:.95rem;letter-spacing:.06em}
.ak-left{font-size:.8rem;color:#4a453e}.ak-left u{text-decoration:none;font-size:1.2rem;font-weight:700;color:var(--primary-deep);margin:0 2px}
.ak-mihon{font-size:.66rem;line-height:1;letter-spacing:.06em;color:#fff;background:#b3261e;padding:.45em .6em;white-space:nowrap}
.ak-band .ak-slots{display:-webkit-box;display:-ms-flexbox;display:flex;overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid #ddd6c9;border-radius:6px;scrollbar-width:none}
.ak-band .ak-slots::-webkit-scrollbar{display:none}
.ak-band .ak-slots li{-webkit-box-flex:1;-ms-flex:1 1 0px;flex:1 1 0;min-width:40px;border-right:1px solid #ece6da}
.ak-band .ak-slots li:last-child{border-right:0}
.ak-band .ak-slot,.ak-band .ak-full{display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-orient:vertical;-ms-flex-direction:column;flex-direction:column;-webkit-box-align:center;-ms-flex-align:center;align-items:center;width:100%;padding:8px 2px 6px;border:0;background:#fff;color:var(--ink);min-height:62px}
.ak-band .ak-t{font-size:.74rem;letter-spacing:.02em;font-variant-numeric:tabular-nums}
.ak-band .ak-mk{font-size:1.3rem;line-height:1.2;font-weight:700}
.ak-band .ak-slot .ak-mk{color:#1f7a4d}
.ak-band .ak-full{background:#f3f0ea;color:#9a9184}
.ak-band .ak-slot[aria-pressed="true"]{background:var(--primary-deep);color:#fff}.ak-band .ak-slot[aria-pressed="true"] .ak-mk{color:#fff}
.ak-band .ak-slot:focus-visible{outline:2px solid var(--primary-deep);outline-offset:-3px}
.ak-meyasu{margin:5px 2px 0;font-size:.7rem;color:#857d70;text-align:right}
/* 吹き出し（LINE の返事のような出方） */
.ak-log{margin:10px -16px 10px;padding:10px 14px 4px;background:#e9eeea;background:-webkit-linear-gradient(top,#e6ece7,#f1f3ef);background:linear-gradient(180deg,#e6ece7,#f1f3ef)}
.ak-log[hidden]{display:none}
.ak-log>.ak-ic{display:none}
.ak-say{display:-webkit-box;display:-ms-flexbox;display:flex;gap:8px;margin:0 0 8px;-webkit-box-align:start;-ms-flex-align:start;align-items:flex-start}
.ak-say small{display:block;font-size:.68rem;color:#6b7068;margin:0 0 2px}
.ak-say p{margin:0;background:#fff;border-radius:4px 16px 16px 16px;padding:8px 12px;font-size:.9rem;line-height:1.6;box-shadow:0 1px 1px rgba(0,0,0,.08);max-width:18em}
.ak-say p b{color:var(--primary-deep);white-space:nowrap}
.ak-say .ak-ic{width:32px;height:32px;border-radius:50%;background:var(--primary-deep);color:#fff;display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-align:center;-ms-flex-align:center;align-items:center;-webkit-box-pack:center;-ms-flex-pack:center;justify-content:center;font-size:.86rem;-ms-flex-negative:0;flex-shrink:0}
.ak-say.me{-webkit-box-orient:horizontal;-webkit-box-direction:reverse;-ms-flex-direction:row-reverse;flex-direction:row-reverse}
.ak-say.me p{background:#9be08f;border-radius:16px 4px 16px 16px}
.ak-say.in{-webkit-animation:akin .3s ease-out;animation:akin .3s ease-out}
@-webkit-keyframes akin{from{opacity:0;-webkit-transform:translateY(6px)}to{opacity:1;-webkit-transform:none}}
@keyframes akin{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.ak-say.in{-webkit-animation:none;animation:none}}
@media (min-width:861px){.ak-photo{height:460px;height:52vh}.ak-band{margin-top:-60px;border-radius:8px 8px 0 0;max-width:760px;padding:16px 24px 8px}.ak-log{margin:10px -24px 10px;padding:10px 22px 4px}}
''',
}

AKI2_JS = r'''// 今日の空き A1：○を押す→自分の吹き出し→お店が名前を聞く→名前→「LINEで予約を申し込む」。もう一度押す・選びなおすで取り消し
// 予約はお店の返事で決まる（「空いています」と言い切らない）。line_id があれば名前と時間を入れた LINE の下書きにする
(function(){
  var box = document.getElementById('ak'); if (!box) return;
  var day = box.getAttribute('data-date'), sample = box.getAttribute('data-sample') === '1', shop = box.getAttribute('data-shop') || 'お店';
  var cals = box.querySelectorAll('.ak-cal[data-today]'), n0 = new Date();
  for (var c = 0; c < cals.length; c++) { var sm = cals[c].getElementsByTagName('small'), bb = cals[c].getElementsByTagName('b');
    sm[0].textContent = (n0.getMonth() + 1) + '月'; bb[0].textContent = n0.getDate(); sm[1].textContent = '日月火水木金土'.charAt(n0.getDay()); }
  if (day && !sample) { var p = day.split('-'), d = new Date(+p[0], +p[1] - 1, +p[2]), t = new Date(n0.getFullYear(), n0.getMonth(), n0.getDate());
    if (d.getTime() < t.getTime()) box.className += ' ak-past'; }
  var form = document.getElementById('ak-form'), nm = document.getElementById('ak-name'), msg = document.getElementById('ak-msg'), go = box.querySelector('.ak-go'), cp = document.getElementById('ak-copy');
  var log = document.getElementById('ak-log'), ic = document.getElementById('ak-ic'), redo = document.getElementById('ak-redo');
  var dl = box.querySelector('.ak-day'), tm = '', timer = 0, sent = false, isLine = form && form.getAttribute('data-line') === '1';
  var slow = !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  function dayText(){ return dl ? dl.textContent.replace('の空き', '') : ''; }
  function text(){ var who = nm && nm.value.replace(/^\s+|\s+$/g, ''); return '予約のお申し込みです。ホームページを見ました。' + dayText() + ' ' + tm + 'を希望します。' + (who ? '名前は' + who + 'です。' : ''); }
  function upd(){ if (msg) msg.textContent = text(); }
  function draft(){ var lb = go && go.getAttribute('data-line'); return lb ? lb + encodeURIComponent(text()) : ''; }
  function say(who, html){ var dv = document.createElement('div'); dv.className = 'ak-say in ' + who;
    dv.innerHTML = who === 'shop' ? ic.outerHTML.replace(' id="ak-ic"', '') + '<div><small></small><p>' + html + '</p></div>' : '<div><p>' + html + '</p></div>';
    if (who === 'shop') dv.getElementsByTagName('small')[0].textContent = shop;
    log.appendChild(dv); return dv; }
  function clearLog(){ var old = log.querySelectorAll('.ak-say,.ak-tip'); for (var q = 0; q < old.length; q++) log.removeChild(old[q]); }
  var slots = box.querySelectorAll('.ak-slot');
  function unchoose(){ tm = ''; sent = false; clearTimeout(timer); for (var j = 0; j < slots.length; j++) slots[j].setAttribute('aria-pressed', 'false');
    clearLog(); log.setAttribute('hidden', ''); if (form) form.setAttribute('hidden', ''); }
  function choose(el){
    if (locked) return;
    var t0 = el.getAttribute('data-t');
    if (el.getAttribute('aria-pressed') === 'true') { unchoose(); el.focus(); return; }  // もう一度押すと取り消し
    tm = t0; sent = false; clearTimeout(timer);
    for (var j = 0; j < slots.length; j++) slots[j].setAttribute('aria-pressed', slots[j] === el ? 'true' : 'false');
    clearLog(); log.removeAttribute('hidden'); if (form) form.setAttribute('hidden', '');
    say('me', tm + 'でお願いできますか？');
    timer = setTimeout(function(){ say('shop', tm + 'でお申し込みですね。<br>お名前を教えてください。'); if (form) form.removeAttribute('hidden'); upd(); }, slow ? 450 : 0);
  }
  for (var i = 0; i < slots.length; i++) slots[i].addEventListener('click', function(){ choose(this); });
  if (redo) redo.addEventListener('click', function(){ if (locked) return; unchoose(); if (slots[0]) slots[0].focus(); });
  if (nm) nm.addEventListener('input', upd);
  var sumiEl = document.getElementById('ak-sumi'), locked = false;
  function ymd(){ if (day) return day; var z = function(v){ return (v < 10 ? '0' : '') + v; }; return n0.getFullYear() + '-' + z(n0.getMonth() + 1) + '-' + z(n0.getDate()); }
  var KEY = 'ak-sumi:' + shop + ':' + ymd();
  function lock(t, fromStore){ locked = true; if (box.className.indexOf('ak-sumi') < 0) box.className += ' ak-sumi';
    for (var j = 0; j < slots.length; j++) { slots[j].disabled = true; slots[j].setAttribute('aria-pressed', slots[j].getAttribute('data-t') === t ? 'true' : 'false'); }
    if (sumiEl) { sumiEl.innerHTML = '<b></b><span></span>'; sumiEl.firstChild.textContent = '申し込みの LINE を開きました（この端末から ' + dayText() + ' ' + t + '）';
      sumiEl.lastChild.textContent = 'まだ「送信」していなければ、下の緑のボタンでもう一度開けます。送ったら、お店のお返事をお待ちください。時間を変える・取り消すときは、LINE でお店へ。'; sumiEl.removeAttribute('hidden'); }
    if (fromStore) { log.setAttribute('hidden', ''); if (form) form.removeAttribute('hidden'); upd(); } }
  if (!sample && isLine) { try { var got = window.localStorage && localStorage.getItem(KEY); if (got) { var g = JSON.parse(got); if (g && g.t) { tm = g.t; if (nm && g.n) nm.value = g.n; lock(g.t, true); } } } catch (er) {} }
  function done(){ if (sent || !isLine) return; sent = true;
    if (!sample) { try { localStorage.setItem(KEY, JSON.stringify({t: tm, n: nm ? nm.value.replace(/^\s+|\s+$/g, '') : '', at: new Date().getTime()})); } catch (er) {} }
    lock(tm, false);
    var tip = document.createElement('p'); tip.className = 'ak-tip'; tip.textContent = 'LINEの画面で「送信」を押すと、お申し込みになります'; log.appendChild(tip);
    timer = setTimeout(function(){ say('shop', '受け付けました。空きを確かめて、LINEでお返事します。<br><b>お返事が届いたら予約完了です。</b>'); }, slow ? 600 : 0); }
  function half(v){ var o = ''; for (var k = 0; k < v.length; k++) { var cc = v.charCodeAt(k); o += (cc >= 0xff01 && cc <= 0xff5e) ? String.fromCharCode(cc - 0xfee0) : (cc === 0x3000 ? ' ' : v.charAt(k)); }
    return o.replace(/[\u3002\uff61]/g, '.'); }
  var LET = /[A-Za-z\u00c0-\u024f\u0400-\u04ff\uac00-\ud7a3\u3041-\u3096\u30a1-\u30fa\u3400-\u4dbf\u4e00-\u9fff\u3005\u3006\u30f6\uff66-\uff9f]|[\ud840-\ud87f][\udc00-\udfff]/g;
  function badName(v){ v = half((v || '').replace(/^\s+|\s+$/g, ''));
    if (!v.replace(/\s+/g, '')) return 'お名前を入れてください';
    if (v.length > 20) return 'お名前は20文字までで入れてください';
    if (/[\/:@]|www\.|\.\s*(com|net|org|jp|io|me|info|xyz|ly|shop|co|tokyo|site|app|biz|link|top|online|ne|ac|or|dev)(\W|$)/i.test(v)) return 'お名前にURLやメールアドレスは入れられません';
    var nl = (v.match(LET) || []).length, rest = v.replace(LET, '').replace(/[\s\u30fb\u00b7\u30fc]/g, '').length;
    if (!nl || nl < rest) return 'お名前を文字で入れてください';
    return ''; }
  function noName(ev){ var w = nm ? badName(nm.value) : ''; if (!w) { if (warn) warn.setAttribute('hidden', ''); return false; }
    if (ev) ev.preventDefault(); if (warn) { warn.textContent = w; warn.removeAttribute('hidden'); } nm.focus(); return true; }
  var warn = document.getElementById('ak-warn');
  if (go) go.addEventListener('click', function(ev){ if (noName(ev)) return; upd(); var u = draft();
    if (u) { ev.preventDefault(); var w = window.open(u, '_blank'); if (!w) location.href = u; }  // 名前と時間の入った下書きは押したときだけ作る（行き先は友だち追加のまま）
    done(); });
  if (cp) cp.addEventListener('click', function(){ if (noName()) return; var s = text(), ok = function(){ cp.textContent = '写しました'; done(); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(s).then(ok, function(){});
    else { var ta = document.createElement('textarea'); ta.value = s; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); ok(); } catch (er) {} document.body.removeChild(ta); } });
})();'''


HEAD = {'kokuban': '<link href="https://fonts.googleapis.com/css2?family=Yomogi&display=swap" rel="stylesheet">'}

# 部品の質感の画像（黒板の面・木の縁。12/11 K1）。tools/sawaru_files/ から出来上がりの images/ へ写す
FILES = {'kokuban': [('kokuban-tex.jpg', 'images/st-kokuban.jpg'), ('wood.jpg', 'images/st-wood.jpg'), ('counter.jpg', 'images/st-counter.jpg')]}
def put_files(st, outdir):
    import shutil
    if not st or not outdir: return
    for a, b in FILES.get(st[0], []):
        d = os.path.join(outdir, b); os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sawaru_files', a), d)  # 黒板の字（手書き風・無料・表記不要）

COMMON_CSS = r'''/* ===== さわる最初の画面（2026/12/9・tools/sawaru.py）：写真の上に一言とボタンを重ねず、写真（仕掛け）→ 白い面に一言とボタン ===== */
.hero.st{background:var(--bg);color:var(--ink);padding:0;overflow:hidden}
.st-photo{position:relative;overflow:hidden;background:var(--dark)}
.st-photo > img{position:absolute;top:0;left:0;width:100%;height:100%;-o-object-fit:cover;object-fit:cover;border-radius:0}
.st-photo::before{content:"";position:absolute;top:0;left:0;right:0;height:140px;z-index:1;background:-webkit-linear-gradient(top,rgba(0,0,0,.45),rgba(0,0,0,0));background:linear-gradient(180deg,rgba(0,0,0,.45),rgba(0,0,0,0));pointer-events:none}
.st-text{max-width:1180px;margin:0 auto;padding:22px 6% 6px}
.hero.st .st-text .eyebrow{color:var(--primary-deep);font-size:.84rem;font-weight:500;margin-bottom:8px}
.hero.st .st-text .eyebrow::before{background:var(--primary-deep);width:28px}
.hero.st .st-text h1{color:var(--ink);font-size:1.6rem;font-size:clamp(1.4rem,3vw,2.2rem);line-height:1.6;letter-spacing:.12em;margin:0 0 14px;text-shadow:none}
.hero.st .hero-btns{margin:0 -6px}
.hero.st .hero-btns .btn{min-width:240px}
.hero.st .st-text .btn-ghost{background:var(--ink);border:1px solid var(--ink);color:#fff}
.hero.st .btn-line{background:#068a3e}  /* 白い地の上では LINE の緑（#06c755）だと白い字との差が 2.3。少し濃くして 4.5 に（check_site の薄い字） */
.hero.st .btn-line:hover{background:#077a38}
.st-info{margin:-4px 0 14px;font-size:.8rem;line-height:1.7;letter-spacing:.04em}
.st-info span{display:inline-block;margin-right:1em;white-space:nowrap}
.st-info a{display:inline-block;color:var(--primary-deep);text-underline-offset:.3em;white-space:nowrap}
.st-mihon{display:inline-block;margin:0;font-size:.7rem;line-height:1.5;letter-spacing:.06em;color:#fff;background:#b3261e;padding:.25em .7em}
@media (max-width:860px){
  .st-text{padding:16px 20px 4px}
  .hero.st .hero-btns .btn{-webkit-box-flex:1;-ms-flex:1 1 100%;flex:1 1 100%;min-width:0}
}
@media (prefers-reduced-motion:reduce){.hero.st *{-webkit-transition:none !important;transition:none !important}}
'''

CSS = {
'aki': r'''/* さわる最初の画面：美容室・サロン「今日の空き」の札（席の写真に下げた札。押すと空いている時間） */
.st-aki .st-photo{height:560px;height:66vh;min-height:420px;max-height:760px}
.st-fuda{position:absolute;z-index:4;top:108px;right:7%;width:132px;-webkit-transform-origin:50% -40px;transform-origin:50% -40px}
.st-himo{display:none;position:absolute;top:-22px;left:50%;width:1px;height:28px;background:rgba(255,255,255,.85);box-shadow:0 0 2px rgba(0,0,0,.4)}
.st-fuda-btn{position:relative;display:block;width:100%;margin:0;padding:18px 10px 12px;border:0;background:#fbf8f2;color:var(--ink);font-family:var(--head);text-align:center;text-decoration:none;cursor:pointer;box-shadow:0 10px 24px rgba(0,0,0,.35);border-top:4px solid var(--primary-deep);-webkit-appearance:none;appearance:none}
.st-fuda-btn::before{content:"";position:absolute;top:7px;left:50%;width:8px;height:8px;margin-left:-4px;border-radius:50%;background:var(--dark);box-shadow:inset 0 1px 2px rgba(0,0,0,.5)}
.st-fuda-btn small{display:block;font-size:.78rem;letter-spacing:.12em;line-height:1.5;border-bottom:1px solid var(--line);padding:4px 0 6px}
.st-fuda-btn b{display:block;font-size:2.4rem;font-weight:500;line-height:1.2;color:var(--primary-deep);padding:6px 0 2px}
.st-fuda-btn b span{font-size:2.6rem}
.st-fuda-btn u.st-nk{display:block;text-decoration:none;font-size:.78rem;line-height:1.2;letter-spacing:.12em;color:var(--ink)}
.st-dots{display:block;margin:0 0 2px;font-family:var(--gothic);font-size:.82rem;font-weight:700;line-height:1.3;letter-spacing:.06em}.st-dots .o,.st-dots-lb b.o{color:var(--primary-deep)}.st-dots .x,.st-dots-lb b.x{color:#a9a197}
.st-dots-lb{display:block;font-family:var(--gothic);font-size:.62rem;letter-spacing:0;color:#6d665d;margin:0 0 2px}
.st-fuda-btn .st-dots-lb b{display:inline;font-size:.7rem;padding:0;line-height:1;font-weight:700}
.st-fuda-btn b.st-see{font-size:1.05rem;line-height:1.5;padding:8px 0;color:var(--primary-deep)}
.st-fuda-btn i{display:block;font-style:normal;font-family:var(--gothic);font-size:.72rem;letter-spacing:.04em;color:#fff;background:var(--primary-deep);margin:4px -2px 0;padding:.4em .2em;line-height:1.4}
.st-fuda-mihon{position:absolute;top:-10px;left:-10px;font-style:normal;font-family:var(--gothic);font-size:.68rem;line-height:1;letter-spacing:.08em;color:#fff;background:#b3261e;padding:.45em .6em}
.no-js .st-fuda-btn i{display:none}
.st-fuda-btn:focus-visible{outline:3px solid var(--primary);outline-offset:3px}
.st-aki-panel{position:absolute;z-index:5;left:16px;right:16px;bottom:16px;max-width:520px;background:rgba(251,248,242,.97);color:var(--ink);padding:14px 16px 16px;box-shadow:0 12px 30px rgba(0,0,0,.35)}
.js .st-aki-panel{display:none}
.js .st-aki.st-open .st-aki-panel{display:block}
.js .st-aki.st-open .st-fuda{visibility:hidden}
.st-cal{-webkit-box-flex:0;-ms-flex:none;flex:none;display:block;width:52px;margin-right:10px;text-align:center;border:1px solid var(--line);background:#fff;font-family:var(--gothic);line-height:1.15;letter-spacing:0;padding:0 0 3px}
.st-cal small{display:block;font-size:.62rem;padding:2px 0}.st-cal small:first-child{background:var(--primary-deep);color:#fff}.st-cal b{display:block;font-size:1.35rem;font-weight:600;color:var(--ink)}
.st-aki-h #st-day2{-webkit-box-flex:1;-ms-flex:1 1 auto;flex:1 1 auto}
.st-aki-h{display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-pack:justify;-ms-flex-pack:justify;justify-content:space-between;-webkit-box-align:center;-ms-flex-align:center;align-items:center;margin:0 0 8px;font-family:var(--head);font-size:1rem;letter-spacing:.12em}
.st-close{display:none;border:1px solid var(--line);background:none;color:var(--ink);font:inherit;font-size:.8rem;padding:.3em .9em;cursor:pointer}
.js .st-close{display:block}
.st-slots{list-style:none;margin:0 -4px 8px;padding:0;display:-webkit-box;display:-ms-flexbox;display:flex;-ms-flex-wrap:wrap;flex-wrap:wrap}
.st-slots li{margin:2px 3px;width:-webkit-calc(50% - 6px);width:calc(50% - 6px)}
.st-slot,.st-full{display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-pack:justify;-ms-flex-pack:justify;justify-content:space-between;-webkit-box-align:center;-ms-flex-align:center;align-items:center;width:100%;min-height:44px;box-sizing:border-box;border:1px solid var(--primary-deep);background:#fff;color:var(--primary-deep);font:inherit;font-size:1rem;letter-spacing:.04em;cursor:pointer;padding:.3em .7em;text-align:left}
.st-mk{font-size:.74rem;letter-spacing:.06em}
.st-full{border-color:#ddd6cc;background:#f1ede6;color:#9d968c;cursor:default}.st-full .st-t{text-decoration:line-through}
.st-slot[aria-pressed="true"]{background:var(--primary-deep);color:#fff}
.st-slot[aria-pressed="true"] .st-mk{font-size:0}.st-slot[aria-pressed="true"] .st-mk::after{content:"✓ 選択中";font-size:.74rem}
.js .st-aki.st-open .img-note{display:none}
.st-aki-act{margin:4px 0 0}
.st-aki-act .btn{width:100%}
.st-aki-hint{font-size:.72rem;margin:6px 0 0;line-height:1.6}
.st-past-msg{display:none;font-size:.86rem;margin:0 0 6px}
.st-aki.st-past .st-slots,.st-aki.st-past .st-n{display:none}
.st-aki.st-past .st-past-msg{display:block}
.st-aki .st-mihon{margin-top:6px}
.js .st-aki.st-open .st-photo{min-height:640px}
.st-aki-panel .st-cal{width:46px}.st-aki-panel .st-cal b{font-size:1.15rem}
@media (min-width:861px){.st-fuda{right:12%;width:150px;top:124px}.st-aki-panel{left:auto;right:12%;bottom:24px;width:420px}}
@media (max-width:860px){.st-aki .st-photo{height:440px;height:58vh;min-height:360px}.st-fuda{top:110px;right:18px;width:118px}.st-fuda-btn b{font-size:2rem}.st-fuda-btn b span{font-size:2.2rem}}
''',
'kokuban': r'''/* さわる最初の画面：飲食「卓上の黒板」（12/11 本人採用 K1）。料理の写真が主役・隅に小さな黒板・押すと品と写真が次へ。置き場所は site.json の kokuban.pos */
.k1-photo{height:470px;height:58vh;min-height:400px;max-height:560px}
.k1-photo img.k1-ph{position:absolute;top:0;left:0;width:100%;height:100%;-o-object-fit:cover;object-fit:cover;border-radius:0;opacity:0;-webkit-transition:opacity .6s;transition:opacity .6s}
.k1-photo img.k1-ph.on{opacity:1}
.k1-photo::after{content:"";position:absolute;left:0;right:0;bottom:0;height:40%;background:-webkit-linear-gradient(bottom,rgba(0,0,0,.3),rgba(0,0,0,0));background:linear-gradient(0deg,rgba(0,0,0,.3),rgba(0,0,0,0));z-index:1;pointer-events:none}
.k1-photo .img-note{top:84px;bottom:auto;z-index:3}
.k1-p-rt .k1-photo .img-note,.k1-p-lt .k1-photo .img-note{top:auto;bottom:14px}
.k1-easel{position:absolute;z-index:4;width:184px;-webkit-transform:rotate(-2.2deg);transform:rotate(-2.2deg);-webkit-transform-origin:50% 100%;transform-origin:50% 100%}
.k1-p-lb .k1-easel{left:18px;bottom:24px}
.k1-p-rb .k1-easel{right:18px;bottom:24px;-webkit-transform:rotate(2deg);transform:rotate(2deg)}
.k1-p-lt .k1-easel{left:18px;top:92px}
.k1-p-rt .k1-easel{right:18px;top:92px;-webkit-transform:rotate(2deg);transform:rotate(2deg)}
.k1-board{display:block;width:100%;margin:0;padding:10px 12px 34px;border:6px solid #8a5d33;border-image:url(images/st-wood.jpg) 30 round;background:#28322d url(images/st-kokuban.jpg) center/cover;box-shadow:0 10px 18px rgba(0,0,0,.45),inset 0 0 14px rgba(0,0,0,.5);text-align:left;cursor:pointer;position:relative;-webkit-perspective:600px;perspective:600px;font:inherit;font-family:"Yomogi","Klee One",var(--hand),cursive;color:#f3f1ea;text-shadow:0 0 1px rgba(255,255,255,.55),0 0 6px rgba(255,255,255,.08);border-radius:0}
.k1-one .k1-board{padding-bottom:12px}
.k1-board:focus-visible{outline:3px solid #f2d777;outline-offset:3px}
.k1-pages{display:-ms-grid;display:grid}
.k1-pg{grid-area:1/1;-ms-grid-row:1;-ms-grid-column:1;visibility:hidden;-webkit-transform-origin:50% 0;transform-origin:50% 0;-webkit-backface-visibility:hidden;backface-visibility:hidden}
.k1-pg.on{visibility:visible}
.k1-pg.flip{-webkit-animation:k1f .45s ease-out;animation:k1f .45s ease-out}
@-webkit-keyframes k1f{from{-webkit-transform:rotateX(-80deg);opacity:.2}to{-webkit-transform:none;opacity:1}}
@keyframes k1f{from{transform:rotateX(-80deg);opacity:.2}to{transform:none;opacity:1}}
.k1-lb{display:block;font-size:.72rem;letter-spacing:.18em;opacity:.9;border-bottom:1px dashed rgba(243,241,234,.4);padding-bottom:2px;margin-bottom:4px}
.k1-pg b{display:block;font-weight:400;font-size:1rem;word-break:keep-all;overflow-wrap:anywhere;line-height:1.3;letter-spacing:.04em}
.k1-pg em{display:block;font-style:normal;font-size:1.5rem;line-height:1.2;margin-top:2px;letter-spacing:.04em;color:#f2d777}
.k1-foot{position:absolute;left:12px;right:12px;bottom:6px;display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-pack:justify;-ms-flex-pack:justify;justify-content:space-between;-webkit-box-align:center;-ms-flex-align:center;align-items:center;font-size:.8rem}
.k1-dots i{display:inline-block;width:6px;height:6px;border-radius:50%;background:rgba(243,241,234,.35);margin-right:5px}
.k1-dots i.on{background:#f3f1ea}
.k1-next{border-bottom:1px solid rgba(242,215,119,.7);color:#f2d777;padding:6px 0 1px}
.k1-leg{position:absolute;bottom:-18px;width:7px;height:28px;z-index:-1;background:#9a6a3d url(images/st-wood.jpg) center/cover;box-shadow:0 3px 4px rgba(0,0,0,.4)}
.k1-leg.l{left:24px;-webkit-transform:rotate(8deg);transform:rotate(8deg)}.k1-leg.r{right:24px;-webkit-transform:rotate(-8deg);transform:rotate(-8deg)}
.k1-mihon{position:absolute;top:-12px;right:-6px;margin:0;-webkit-transform:rotate(3deg);transform:rotate(3deg)}
/* 下の左・下の右：写真はそのまま全部見せ、下に写真の手前（ぼかした台）を足して、黒板はそこに立てる。料理に黒板がかからない */
.k1-shita .k1-photo img.k1-ph{height:-webkit-calc(100% - 190px);height:calc(100% - 190px)}
.k1-fore{position:absolute;left:0;right:0;bottom:0;height:190px;z-index:1;overflow:hidden;background:#7a5434 url(images/st-counter.jpg) 0 0/600px auto repeat;box-shadow:inset 0 8px 10px rgba(0,0,0,.4),inset 0 -40px 50px rgba(0,0,0,.25)}
.k1-shita .k1-photo{overflow:hidden}
.k1-shita .k1-photo::after{display:none}
.k1-p-sl .k1-easel{left:18px;bottom:22px}
.k1-p-sr .k1-easel{right:18px;bottom:22px;-webkit-transform:rotate(2deg);transform:rotate(2deg)}
.k1-shita .k1-photo .img-note{top:84px;bottom:auto}
@media (min-width:861px){
  /* パソコン：写真は切らずに全部（右か左に寄せる）、残りはぼかした写真の地。黒板はその地に立てる */
  .k1-shita .k1-photo img.k1-ph{z-index:1;height:100% !important;-o-object-fit:contain;object-fit:contain}
  .k1-p-sl .k1-photo img.k1-ph{-o-object-position:100% 50%;object-position:100% 50%}.k1-p-sr .k1-photo img.k1-ph{-o-object-position:0 50%;object-position:0 50%}
  .k1-fore{z-index:0;height:100% !important;top:0;background:#2e231b;-webkit-filter:none;filter:none;box-shadow:none}
  .k1-shita .k1-photo::after{height:40%;top:auto;background:-webkit-linear-gradient(bottom,rgba(0,0,0,.3),rgba(0,0,0,0));background:linear-gradient(0deg,rgba(0,0,0,.3),rgba(0,0,0,0))}
  .k1-p-sl .k1-easel{left:6%;bottom:40px}.k1-p-sr .k1-easel{right:6%;bottom:40px}}
.no-js .k1-foot{display:none}
@media (max-width:359px){.k1-easel{width:164px}.k1-pg em{font-size:1.3rem}}
@media (min-width:861px){.k1-photo{height:520px;height:62vh;max-height:640px}.k1-easel{width:220px}.k1-p-lb .k1-easel,.k1-p-lt .k1-easel{left:6%}.k1-p-rb .k1-easel,.k1-p-rt .k1-easel{right:6%}.k1-pg b{font-size:1.15rem}.k1-pg em{font-size:1.75rem}}
@media (prefers-reduced-motion:reduce){.k1-pg.flip{-webkit-animation:none;animation:none}.k1-photo img.k1-ph{-webkit-transition:none;transition:none}}
''',
'maeato': r'''/* さわる最初の画面：工務店・修理「直す前 → 直した後」（指で横に引く。つまみ・ボタンでも） */
.st-cmp{position:relative;overflow:hidden;height:520px;height:62vh;min-height:360px;max-height:720px;background:var(--dark);-webkit-user-select:none;-moz-user-select:none;-ms-user-select:none;user-select:none;-webkit-touch-callout:none;cursor:ew-resize;touch-action:pan-y}
.st-cmp img{position:absolute;top:0;left:0;height:100%;-o-object-fit:cover;object-fit:cover;max-width:none;border-radius:0}
.st-cmp > img{width:100%}
.st-over{position:absolute;top:0;left:0;bottom:0;width:50%;overflow:hidden;z-index:1}
.st-over img{width:200%}
.st-over .img-note{display:none}
.st-cmp > .img-note{top:96px;bottom:auto}
.st-cmp::before{content:"";position:absolute;top:0;left:0;right:0;height:140px;z-index:2;background:-webkit-linear-gradient(top,rgba(0,0,0,.45),rgba(0,0,0,0));background:linear-gradient(180deg,rgba(0,0,0,.45),rgba(0,0,0,0));pointer-events:none}
.st-line{position:absolute;z-index:3;top:0;bottom:0;left:50%;width:3px;margin-left:-1px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.2);pointer-events:none}
.st-line i{position:absolute;top:50%;left:50%;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:#fff;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.st-line i::before,.st-line i::after{content:"";position:absolute;top:50%;margin-top:-7px;border:7px solid transparent}
.st-line i::before{left:6px;border-right-color:var(--ink)}
.st-line i::after{right:6px;border-left-color:var(--ink)}
.st-tag{position:absolute;z-index:3;bottom:58px;font-family:var(--head);font-size:.86rem;letter-spacing:.14em;color:#fff;background:rgba(0,0,0,.62);padding:.3em .9em;line-height:1.6}
.st-tag.l{left:12px}
.st-tag.r{right:12px;background:var(--primary-deep)}
.st-hint{position:absolute;z-index:3;left:50%;width:17em;margin:0 0 0 -8.5em;bottom:14px;text-align:center;white-space:nowrap;font-size:.84rem;letter-spacing:.06em;color:#fff;background:rgba(0,0,0,.72);padding:.35em 1em;pointer-events:none}
.st-ctl{display:-webkit-box;display:-ms-flexbox;display:flex;-webkit-box-align:center;-ms-flex-align:center;align-items:center;max-width:640px;margin:0 auto;padding:10px 16px 0}
.st-ctl{-webkit-box-pack:justify;-ms-flex-pack:justify;justify-content:space-between;position:relative;padding-top:8px}
.st-ctl .st-b:first-child{margin-right:auto}
.st-ctl input{position:absolute;left:50%;top:10px;width:1px;height:1px;margin:0;opacity:0;pointer-events:none}
.st-cmp.st-kb{outline:3px solid var(--primary-deep);outline-offset:-3px}
.st-ctl-lb{font-size:.78rem;letter-spacing:.06em;text-align:center;-webkit-box-flex:1;-ms-flex:1 1 auto;flex:1 1 auto;margin:0 8px;line-height:1.5}
.st-b{-webkit-box-flex:0;-ms-flex:none;flex:none;min-height:44px;border:1px solid var(--ink);background:#fff;color:var(--ink);font:inherit;font-size:.82rem;letter-spacing:.08em;padding:0 .8em;cursor:pointer}
.st-b:last-child{background:var(--ink);color:#fff}
.st-cap{max-width:640px;margin:6px auto 0;padding:0 16px;font-size:.8rem;line-height:1.7}
.st-maeato > .st-mihon{display:block;max-width:640px;margin:6px auto 0;width:-webkit-fit-content;width:-moz-fit-content;width:fit-content}
@media (max-width:860px){.st-cmp{height:420px;height:54vh;min-height:320px}.st-maeato > .st-mihon{margin:6px 16px 0}}
''',
}

JS = {
'aki': r'''// さわる最初の画面：「今日の空き」の札。押すと空いている時間が出る。時間を選ぶと予約のボタンにその時間が入る（LINE の下書きは line_id があるときだけ）
// 日にちが今日なら「今日の空き」、先の日なら「12月10日（木）の空き」、過ぎた日なら時間を出さない（古い空きを見せない）。見本（data-sample）は日にちを見ない
(function(){
  var box = document.getElementById('st-aki'), btn = document.getElementById('st-fuda-btn'), panel = document.getElementById('st-aki-panel'), fuda = document.getElementById('st-fuda');
  if (!box || !fuda) return;
  var still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var day = box.getAttribute('data-date'), sample = box.getAttribute('data-sample') === '1';
  var l1 = document.getElementById('st-day'), l2 = document.getElementById('st-day2');
  function lab(s){ if (l1) l1.innerHTML = s; if (l2) l2.innerHTML = s; }
  var cal = document.getElementById('st-cal');
  if (cal && cal.getAttribute('data-today')) { var n0 = new Date(), sm = cal.getElementsByTagName('small'), bb = cal.getElementsByTagName('b');
    if (sm.length > 1 && bb.length) { sm[0].textContent = (n0.getMonth() + 1) + '月'; bb[0].textContent = n0.getDate(); sm[1].textContent = '日月火水木金土'.charAt(n0.getDay()) + '曜'; } }
  if (day && !sample) {
    var p = day.split('-'), now = new Date(), d = new Date(+p[0], +p[1] - 1, +p[2]), t = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    if (d.getTime() === t.getTime()) lab('今日の空き');
    else if (d.getTime() < t.getTime()) { box.className += ' st-past'; lab('空きは<br>おたずねください'); }
  }
  // 札の揺れ（下げた札が少し揺れて止まる）。動きを減らす設定の人は揺らさない
  function swing(a0){
    if (still || !window.requestAnimationFrame) return;
    var t0 = null;
    function f(ts){ if (!t0) t0 = ts; var k = (ts - t0) / 1000, a = a0 * Math.exp(-k * 2.2) * Math.cos(k * 7);
      fuda.style.webkitTransform = fuda.style.transform = 'rotate(' + a.toFixed(2) + 'deg)';
      if (k < 2.4) requestAnimationFrame(f); else fuda.style.webkitTransform = fuda.style.transform = ''; }
    requestAnimationFrame(f);
  }
  swing(6);
  if (!btn || !panel) return;
  var open = false;
  function set(o){ open = o; if (o) box.classList.add('st-open'); else box.classList.remove('st-open'); btn.setAttribute('aria-expanded', o ? 'true' : 'false'); }
  set(false);
  btn.addEventListener('click', function(){ set(!open); swing(4); if (open) { var s = panel.querySelector('.st-slot'); if (s && !box.classList.contains('st-past')) s.focus(); } });
  var cl = document.getElementById('st-close');
  if (cl) cl.addEventListener('click', function(){ set(false); btn.focus(); });
  document.addEventListener('keydown', function(ev){ if (open && (ev.key === 'Escape' || ev.keyCode === 27)) { set(false); btn.focus(); } });
  var go = panel.querySelector('.st-go'), pick = panel.querySelector('.st-pick'), slots = panel.querySelectorAll('.st-slot');
  for (var i = 0; i < slots.length; i++) slots[i].addEventListener('click', function(){
    for (var j = 0; j < slots.length; j++) slots[j].setAttribute('aria-pressed', 'false');
    this.setAttribute('aria-pressed', 'true');
    var tm = this.getAttribute('data-t');
    if (pick) pick.textContent = tm + 'を ';
    var lb = go && go.getAttribute('data-line');
    if (lb) go.href = lb + encodeURIComponent('ホームページを見ました。' + ((l2 && l2.textContent) || '') + ' ' + tm + 'の予約について相談したいです。');
  });
})();''',
'kokuban': r'''// さわる最初の画面：卓上の黒板（12/11 K1）。押す・Enter で次の品。写真もその品の写真に変わる（品ごとの写真があるときだけ）。動きを減らす設定の人はめくらずに入れかえる（CSS）
(function(){
  var b = document.getElementById('k1-board'); if (!b) return;
  var pg = b.querySelectorAll('.k1-pg'), dt = b.querySelectorAll('.k1-dots i'), ph = document.querySelectorAll('.k1-photo .k1-ph'), i = 0, n = pg.length;
  var fore = document.querySelector('.k1-fore'), easel = b.parentNode;
  function fit(){ if (!fore) return; if (window.innerWidth > 860) { fore.style.height = ''; var q = fore.parentNode.querySelectorAll('.k1-ph'); for (var z = 0; z < q.length; z++) q[z].style.height = ''; return; } var h = easel.offsetHeight + 40, box = fore.parentNode, k = box.querySelectorAll('.k1-ph');
    fore.style.height = h + 'px'; for (var j = 0; j < k.length; j++) k[j].style.height = (box.offsetHeight - h) + 'px'; }
  fit(); window.addEventListener('resize', fit); window.addEventListener('load', fit);
  if (n < 2) return;
  function cls(el, on, extra){ el.className = el.className.replace(/\s*\b(on|flip)\b/g, '') + (on ? ' on' + (extra || '') : ''); }
  b.addEventListener('click', function(){
    cls(pg[i], false); pg[i].setAttribute('aria-hidden', 'true'); if (dt[i]) cls(dt[i], false); if (ph.length > 1 && ph[i]) cls(ph[i], false);
    i = (i + 1) % n;
    cls(pg[i], true, ' flip'); pg[i].removeAttribute('aria-hidden'); if (dt[i]) cls(dt[i], true); if (ph.length > 1 && ph[i]) cls(ph[i], true);
    fit();
  });
})();''',
'maeato': r'''// さわる最初の画面：直す前（左に重ねた写真）を指・マウスで横に引くと、直した後が見える。つまみ（range）・「直す前」「直した後」のボタン・矢印キーでも動く
// clip-path は使わず「幅＋overflow:hidden」（古いスマホでも動く）。見えたら 1 回だけ左右にちらっと動かして「引ける」と知らせる（動きを減らす設定の人には動かさない）
(function(){
  var frame = document.getElementById('st-cmp'), over = document.getElementById('st-over'), line = document.getElementById('st-line'), r = document.getElementById('st-range');
  if (!frame || !over || !r) return;
  var img = over.querySelector('img'), hint = document.getElementById('st-hint'), still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches), touched = false;
  function fit(){ if (img) img.style.width = frame.clientWidth + 'px'; }
  function set(v){ v = Math.max(0, Math.min(100, v)); over.style.width = v + '%'; if (line) line.style.left = v + '%'; r.value = Math.round(v); }
  function user(){ touched = true; if (hint) hint.style.opacity = '0'; }
  r.addEventListener('input', function(){ user(); set(+r.value); }); r.addEventListener('change', function(){ set(+r.value); });
  r.addEventListener('focus', function(){ frame.classList.add('st-kb'); }); r.addEventListener('blur', function(){ frame.classList.remove('st-kb'); });
  window.addEventListener('resize', fit); window.addEventListener('load', fit); fit(); set(50);
  var bs = document.querySelectorAll('.st-ctl .st-b');
  for (var i = 0; i < bs.length; i++) bs[i].addEventListener('click', function(){ user(); slide(+this.getAttribute('data-v')); });
  function slide(to){ var from = +r.value; if (still || !window.requestAnimationFrame) { set(to); return; } var t0 = null;
    function f(ts){ if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / 420); set(from + (to - from) * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(f); } requestAnimationFrame(f); }
  var down = false;
  function at(ev){ var p = ev.touches ? ev.touches[0] : ev, b = frame.getBoundingClientRect(); set((p.clientX - b.left) / b.width * 100); }
  frame.addEventListener('mousedown', function(ev){ down = true; user(); at(ev); ev.preventDefault(); });
  window.addEventListener('mousemove', function(ev){ if (down) at(ev); });
  window.addEventListener('mouseup', function(){ down = false; });
  frame.addEventListener('touchstart', function(ev){ user(); at(ev); }, {passive:true});
  frame.addEventListener('touchmove', at, {passive:true});
  // 「引ける」のお知らせ：50 → 72 → 28 → 50（1.8 秒）。さわったら止める
  if (still || !window.requestAnimationFrame) return;
  var t0 = null, K = [50, 72, 28, 50];
  function hintf(ts){ if (touched) return; if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / 1800), s = p * 3, i = Math.min(2, Math.floor(s)), q = s - i; q = q < .5 ? 2 * q * q : 1 - Math.pow(-2 * q + 2, 2) / 2;
    set(K[i] + (K[i + 1] - K[i]) * q); if (p < 1) requestAnimationFrame(hintf); }
  setTimeout(function(){ if (!touched) requestAnimationFrame(hintf); }, 700);
})();''',
}

def css(st):
    """st は (名前, 中身) か 名前"""
    if isinstance(st, str): return COMMON_CSS + CSS[st]
    k, v = st
    if k == 'aki' and v.get('kata'): return COMMON_CSS + AKI2_CSS_COMMON + AKI2_CSS[v['kata']]
    return COMMON_CSS + CSS[k]

def js(st):
    k, v = st
    if k == 'aki' and v.get('kata'): return AKI2_JS
    return JS[k]
