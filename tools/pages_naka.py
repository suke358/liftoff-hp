#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""お店の型(style v2)の竹・松の中身(2026/12/4 システム開発・j20261204-kata-takematsu。本人 15:01「ページが増えた分、中身を薄くしない」)。

make_site.py の build が "page_plan"("take"＝竹 3ページ・"matsu"＝松 5ページ)のときだけ呼ぶ。梅(書かない)・classic のお店は通らない(1字も変わらない)。
足すもの(どれも site.json に書いた事実だけで作る。書いていない事実は足さない):
  - お店のこだわり "kodawari": {"title", "lead", "items": [{"title", "text", "image", "alt", "source"}]} … 写真と文の段(お店の紹介)
  - メニューの詳しい形:menus の "price"(料金)・"time"(所要時間)・"text"・"detail"(文の配列)・"items"(含まれるもの)・"spec"([項目, 中身] の配列)
  - トップの案内(tz-…):竹＝メニューの一部(写真・料金・時間)／松＝お店の紹介・メニューの一部・よくある質問 3 つ・場所と営業時間。下の段にご予約・ご相談の帯
  - 予約の受け方:竹＝予約フォーム(送り先が無ければ「準備中」)／松＝予約カレンダー。受け口(form の "uketsuke")につないだ松は、お店がスマホで入れた営業日から本物の空き(○△×)を出し、
    選んだ時間でそのまま予約になる(2026/12/7 j20261205-matsu-calendar)。お店がまだ営業日を入れていない・読めないときは、今までどおり「日にちの希望を送る→折り返し」の形
  - 言葉:ページ名・ボタンは業種で「ご予約」(飲食・サロン)／「ご見学・ご相談」(介護)／「ご相談」(それ以外。工務店など。整備の箱88)
ページへの振り分けは pages_shop.py。リンクの "#pg-menu" などは pages_shop.py がそのページの住所(menu.html)に書きかえる
"""
import html, json, re


def e(t):
    return html.escape(str(t or ''), quote=True)


DAYS = [('mon', 1), ('tue', 2), ('wed', 3), ('thu', 4), ('fri', 5), ('sat', 6), ('sun', 0)]


def rsv_word(c, food, salon):
    import make_site
    if food or salon: return 'ご予約'
    if make_site.is_kaigo(c): return 'ご見学・ご相談'
    return 'ご相談'


def prepare(c, P, W, plan, food, salon, has_rsv):
    """竹・松の下ごしらえ。c に ページ名の言葉(_page_rsv)とメニューの段の名前を入れ、予約の受け口(フォーム／カレンダー)を P に足す。W(ボタンの言葉)を返す"""
    import make_site
    word = rsv_word(c, food, salon)
    c['_page_rsv'] = word
    if 'menu_title' not in c and not (food or salon):  # 工務店などで「メニュー・料金」にしない(整備の箱88)。書いてあればそのまま
        c['menu_title'] = 'ご利用・料金' if make_site.is_kaigo(c) else 'サービス・料金'
    c['_food'] = bool(food)  # ページの案内の言葉(飲食は「メニューと料金」。pages_shop.py。整備の箱93)
    if food and 'flow_title' not in c: c['flow_title'] = 'ご来店の流れ'  # 飲食も「ご依頼の流れ」でなく(整備の箱93。メモリの中だけ)
    P = dict(P)
    if not has_rsv and 'form' not in P:  # 竹＝予約フォーム・松＝予約カレンダー(決定 12/4)。ネット予約の住所があるお店はそちら
        orig = (c.get('parts') or {}).get('form')  # 電話のある飲食は make_site がフォームを外す → 書いてあった設定(ご用件・見出し)のまま戻す(整備の箱93「貸し切り」が出た)
        P['form'] = dict(orig) if isinstance(orig, dict) else {'endpoint': ''}
    if plan == 'matsu' and 'form' in P and not has_rsv:
        yoyaku = word == 'ご予約'
        W = dict(W, form_btn='日にちを選んで<wbr>' + ('予約する' if yoyaku else '相談する'), form_bar='カレンダーで' + ('予約' if yoyaku else '相談'),
                 ask_form='日にちを選んで' + ('予約' if yoyaku else '相談'))
        # 松の予約カレンダーを前に(2026/12/4 23:05 本人「カレンダー入れたいお店はカレンダーで予約して欲しい」):最初の画面・下の帯・メニューのカードの最初の入口をカレンダーに。
        # 電話は 2 番目(entry_order の残りの順)。メモリの中だけ(site.json は書きかえない)
        c['entry_order'] = cal_entry_order(c, food)
        c['_cal'] = True
    return P, W


def cal_entry_order(c, food):
    """松の予約カレンダーのお店の入口の順(メモリの中だけ)。ふつうはカレンダーが最初。
    飲食は電話が先・カレンダーは 2 番目(2026/12/4 23:5x 本人「飲食は電話を先に」。定食屋は予約しないで行く店に見える＝お客さん役)。check_site も同じ関数を使う"""
    rest = [k for k in (c.get('entry_order') or []) if k != 'form']
    if not food: return ['form'] + rest
    if c.get('tel') and 'tel' not in rest: rest = ['tel'] + rest
    return rest + ['form']


# ---------- お店のこだわり ----------
def kodawari(c, I, plan='matsu'):
    """お店のこだわり。松＝写真と文の段(1ページとして詳しく)／竹＝写真なしの短い形(見出しと最初の1段だけ。お客さん役 12/4:竹と松の差が見えない)"""
    k = c.get('kodawari')
    if not isinstance(k, dict) or not k.get('items'): return ''
    if plan == 'take':
        lis = ''
        for n, it in enumerate(k['items'][:4]):
            t = it.get('text') if isinstance(it.get('text'), list) else [it.get('text')]
            first = next((p for p in t if p), '')
            lis += f'<li><span class="kd-no">{n + 1:02d}</span><h3>{e(it.get("title"))}</h3>{f"<p>{e(first)}</p>" if first else ""}</li>'
        return f'''
  <section id="kodawari" class="sec kodawari kd-short">
    <div class="wrap">
      <div class="sec-head center"><i>{I()}{e(k.get("eyebrow", "concept"))}</i><h2>{e(k.get("title", "お店のこだわり"))}</h2></div>
      <ol class="kd-cards n{min(len(k['items']), 4)}">{lis}</ol>
    </div>
  </section>'''
    rows = []
    for n, it in enumerate(k['items'][:4]):
        img = (f'<figure class="kd-photo"><img src="{e(it["image"])}" alt="{e(it.get("alt") or it.get("title"))}" width="{it.get("w", 1200)}" height="{it.get("h", 900)}"></figure>'
               if it.get('image') else '')
        text = ''.join(f'<p>{e(p)}</p>' for p in (it.get('text') if isinstance(it.get('text'), list) else [it.get('text')]) if p)
        rows.append(f'<li class="kd-row{" rev" if n % 2 else ""}{" noimg" if not img else ""}">{img}<div class="kd-body"><span class="kd-no">{n + 1:02d}</span><h3>{e(it.get("title"))}</h3>{text}</div></li>')
    lead = f'<p class="sec-lead center muted">{e(k["lead"])}</p>' if k.get('lead') else ''
    return f'''
  <section id="kodawari" class="sec kodawari">
    <div class="wrap">
      <div class="sec-head center"><i>{I()}{e(k.get("eyebrow", "concept"))}</i><h2>{e(k.get("title", "お店のこだわり"))}</h2></div>
      {lead}
      <ol class="kd-list">{''.join(rows)}</ol>
    </div>
  </section>'''


# ---------- 松だけ：経歴・資格 ----------
def profile(g):
    """ごあいさつの下の経歴・資格の表(greeting.profile: [[項目, 中身], …]。松だけ)"""
    rows = [(r[0], r[1]) for r in (g.get('profile') or []) if isinstance(r, (list, tuple)) and len(r) == 2 and r[1]]
    if not rows: return ''
    return '<dl class="g-profile">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + '</dl>'


# ---------- よくある質問 ----------
TAKE_FAQ_MAX = 6


def faq_items(c, plan):
    """よくある質問の中身。竹＝はじめの 6 問(トップの一部)／松＝全部。"cat"(種類)があれば種類ごとに見出しを付けて分ける(松)"""
    fs = c.get('faq', [])
    one = lambda f: f'<details><summary><span class="q">Q</span><span>{e(f["q"])}</span></summary><p><span class="a">A</span><span>{e(f["a"])}</span></p></details>'
    if plan == 'take': return ''.join(one(f) for f in fs[:TAKE_FAQ_MAX])
    cats = list(dict.fromkeys(f.get('cat') for f in fs if f.get('cat')))
    if not cats: return ''.join(one(f) for f in fs)
    out = '<ul class="faq-cats">' + ''.join(f'<li><a href="#faq-c{n}">{e(ct)}</a></li>' for n, ct in enumerate(cats, 1)) + '</ul>'
    for n, ct in enumerate(cats, 1):
        out += f'<h3 class="faq-cat" id="faq-c{n}">{e(ct)}</h3>' + ''.join(one(f) for f in fs if f.get('cat') == ct)
    rest = [f for f in fs if not f.get('cat')]
    if rest: out += '<h3 class="faq-cat">そのほか</h3>' + ''.join(one(f) for f in rest)
    return out


# ---------- メニューの詳しい形 ----------
def menu_spec(m, price_html, plan='matsu'):
    """メニューのカードの料金の欄を、料金・所要時間・ほかの項目の表にする(値の無い行は出さない)。どれも無ければ今の欄のまま。
    松だけ:詳しい説明("detail")と「こんな方に」("for": 文の配列)も出す(2026/12/4 お客さん役「松のメニューが竹と同じ」)"""
    rows = [('料金', m.get('price')), ('所要時間', m.get('time'))] + [(r[0], r[1]) for r in (m.get('spec') or []) if isinstance(r, (list, tuple)) and len(r) == 2]
    rows = [(k, v) for k, v in rows if v]
    detail = ''
    if plan == 'matsu':
        detail = ''.join(f'<p class="m-detail">{e(p)}</p>' for p in (m.get('detail') or []) if p)
        fo = [x for x in (m.get('for') or []) if x]
        if fo: detail += '<div class="m-for"><p class="m-for-t">こんな方に</p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in fo) + '</ul></div>'
    if not rows: return detail + price_html
    dl = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows)
    note = f'<p class="m-note">{e(m["price_note"])}</p>' if m.get('price_note') else ''
    return f'{detail}<dl class="mspec">{dl}</dl>{note}'


# ---------- トップの案内・下の帯 ----------
def _btn(href, label, cls='btn btn-main'):
    return f'<a class="{cls}" href="{href}">{label}</a>'


def _cta(cid, c, W, P, tel, tel_d, word):
    """ご予約・ご相談の帯(メニュー・お店の紹介・よくある質問のページの下)"""
    btns = []
    if c.get('reserve_url'): btns.append(f'<a class="btn btn-main" href="{e(c["reserve_url"])}" target="_blank" rel="noopener">{W["rsv_btn"]}</a>')
    elif 'form' in P: btns.append(_btn('#form', W['form_btn']))
    if tel: btns.append(f'<a class="btn btn-ghost" href="tel:{tel_d}"><span class="nw">電話する</span> <span class="nw">{e(tel)}</span></a>')
    if not btns: return ''
    return f'''
  <section id="{cid}" class="sec tz-cta">
    <div class="wrap">
      <p class="tz-cta-t">{e(word)}は、こちらから</p>
      <div class="tz-cta-btns">{''.join(btns)}</div>
    </div>
  </section>'''


def teasers(c, I, plan, W, P, tel, tel_d):
    word = c.get('_page_rsv') or 'ご相談'
    mt = c.get('menu_title', 'メニュー・料金')
    out = []
    # 松：トップの小さな予約カレンダー(2026/12/4 23:05 本人「お客さんも先に予約日がわかる方がいい」)。今日から 2 週間の受け付けている日。押すとその日を選んだ予約カレンダーへ
    if plan == 'matsu' and c.get('_cal'):
        yoyaku = word == 'ご予約'
        data = json.dumps(cal_data(c, P, bool(c.get('_food'))), ensure_ascii=False)
        v = '予約' if yoyaku else '相談'
        out.append(f'''
  <section id="tz-cal" class="sec tz tz-cal">
    <div class="wrap">
      <div class="sec-head center"><i>{I()}calendar</i><h2>日にちを選んで{v}</h2></div>
      <p class="sec-lead center muted">これから 2 週間の、{e(word)}を受け付けている日です。日にちを押すと、その日を選んだ予約カレンダーが開きます。</p>
      <div class="mcal" data-cal="{e(data)}" data-api="{e(cal_api(P.get('form')))}">
        <p class="mcal-range" aria-live="polite"></p>
        <ol class="mcal-days"></ol>
        <p class="mcal-legend"><span class="lg-ok">受け付けている日</span><span class="lg-off">お休み</span></p>
        <p class="mcal-note muted">時間の空きは、折り返しのご連絡でお伝えします。</p>
      </div>
      <div class="tz-cta-btns"><a class="btn btn-main mcal-all" href="#form">予約カレンダーを開く</a></div>
    </div>
  </section>''')
    # 松：お店の紹介(ごあいさつの見出しと 1 段目・選ばれる理由の見出し)
    g = c.get('greeting') or {}
    st = ((c.get('parts') or {}).get('strengths') or {}) if isinstance((c.get('parts') or {}).get('strengths'), dict) else {}
    kd = c.get('kodawari') if isinstance(c.get('kodawari'), dict) else {}
    if plan == 'matsu' and (g or kd.get('items') or st.get('items')):
        pic = g if g.get('image') else next((it for it in kd.get('items', []) if it.get('image')), {})
        img = f'<figure class="tz-photo"><img src="{e(pic["image"])}" alt="{e(pic.get("alt", ""))}" width="{pic.get("w", 1200)}" height="{pic.get("h", 900)}"></figure>' if pic.get('image') else ''
        first = (g.get('text') or [''])[0] if g else ''
        head = g.get('title') or kd.get('title') or 'お店の紹介'
        pts = [it.get('title') for it in (st.get('items') or [])[:4] if it.get('title')] or [it.get('title') for it in (kd.get('items') or [])[:4] if it.get('title')]
        lis = ''.join(f'<li>{e(t)}</li>' for t in pts)
        out.append(f'''
  <section id="tz-about" class="sec tz tz-about">
    <div class="wrap{' has-photo' if img else ''}">
      {img}<div class="tz-body">
        <div class="sec-head"><i>{I()}about</i><h2>お店の紹介</h2></div>
        <h3>{e(head)}</h3>
        {f'<p class="muted">{e(first)}</p>' if first else ''}
        {f'<ul class="tz-points">{lis}</ul>' if lis else ''}
        <p class="tz-more"><a href="#pg-about">お店の紹介を読む<span aria-hidden="true"> ›</span></a></p>
      </div>
    </div>
  </section>''')
    # 竹・松：メニューの一部(写真・料金・時間)。"pickup": true のメニューを先に、3 つまで
    menus = c.get('menus') or []
    pick = ([m for m in menus if m.get('pickup')] + [m for m in menus if not m.get('pickup')])[:3]
    if pick:
        cards = []
        for m in pick:
            img = f'<div class="tz-mimg"><img src="{e(m["image"])}" alt="{e(m.get("alt", m["name"]))}" width="{m.get("w", 1000)}" height="{m.get("h", 750)}"></div>' if m.get('image') else ''
            meta = '・'.join(e(x) for x in (m.get('price'), m.get('time')) if x)
            cards.append(f'<li><a href="#m-{e(m["id"])}">{img}<span class="tz-mname">{e(m["name"])}</span>{f"<span class=tz-mmeta>{meta}</span>" if meta else ""}</a></li>')
        out.append(f'''
  <section id="tz-menu" class="sec tz tz-menu">
    <div class="wrap">
      <div class="sec-head center"><i>{I()}menu</i><h2>{e(mt)}</h2></div>
      <ul class="tz-mlist n{len(cards)}">{''.join(cards)}</ul>
      <p class="tz-more center"><a href="#pg-menu">{e(mt.replace("・", "と"))}をすべて見る<span aria-hidden="true"> ›</span></a></p>
    </div>
  </section>''')
    # 松：よくある質問 3 つ
    faq = c.get('faq') or []
    if plan == 'matsu' and faq:
        qs = ''.join(f'<details><summary><span class="q">Q</span><span>{e(f["q"])}</span></summary><p><span class="a">A</span><span>{e(f["a"])}</span></p></details>' for f in faq[:3])
        more = f'<p class="tz-more center"><a href="#pg-faq">よくある質問をすべて見る（{len(faq)}件）<span aria-hidden="true"> ›</span></a></p>'
        out.append(f'''
  <section id="tz-faq" class="sec faq tz tz-faq">
    <div class="wrap">
      <div class="sec-head center"><i>{I()}q &amp; a</i><h2>よくある<wbr>ご質問</h2></div>
      <div class="faq-list">{qs}</div>
      {more}
    </div>
  </section>''')
    # 松：場所と営業時間
    if plan == 'matsu':
        rows = [('住所', c.get('address')), ('営業時間', c.get('hours')), ('定休日', c.get('holiday')), ('駐車場', c.get('parking'))]
        dl = ''.join(f'<div><dt>{e(k)}</dt><dd>{live_info(k, v, P, plan, e)}</dd></div>' for k, v in rows if v)
        if dl:
            rb = _btn('#form', W['form_btn']) if 'form' in P and not c.get('reserve_url') else ''
            out.append(f'''
  <section id="tz-access" class="sec tz tz-access">
    <div class="wrap">
      <div class="sec-head center"><i>{I()}access</i><h2>場所・営業時間</h2></div>
      <dl class="info tz-info">{dl}</dl>
      <div class="tz-cta-btns">{_btn('#pg-access', '地図と道順を見る', 'btn btn-ghost')}{rb}</div>
    </div>
  </section>''')
    # 下の帯：竹はメニューのページ、松はメニュー・お店の紹介・よくある質問のページ
    for cid in (['tz-cta-menu'] + (['tz-cta-about', 'tz-cta-faq'] if plan == 'matsu' else [])):
        out.append(_cta(cid, c, W, P, tel, tel_d, word))
    return ''.join(out)


# ---------- 予約カレンダー(松) ----------
# 店舗情報の「営業時間」「定休日」を予約カレンダーとつなぐ(2026/12/7 本人決定 5番)。
# 松で受け口につないだお店だけ、字に印を付ける。HP は受け口の空きの口(usual)を読むだけで、読めたら字を差しかえる。読めないときは site.json の字のまま
# (Google・LINE のカード向けの字=JSON-LD・説明文は site.json のまま。check_site が説明文の時間に ⚠️)
HRS_JS = ("<script>(function(){if(window.__calHrs)return;window.__calHrs=1;function go(){var el=document.querySelectorAll('.cal-hrs');"
          "if(!el.length||!window.XMLHttpRequest||!window.JSON)return;var u=el[0].getAttribute('data-api'),x=new XMLHttpRequest();"
          "try{x.open('GET',u,true);x.timeout=8000;}catch(e){return;}x.onreadystatechange=function(){if(x.readyState!==4||x.status!==200)return;"
          "var j=null;try{j=JSON.parse(x.responseText);}catch(e){}if(!j||!j.ok||!j.usual)return;"
          "for(var i=0;i<el.length;i++){var k=el[i].getAttribute('data-k');"
          "if(k==='hours'){el[i].textContent=j.usual.hours;if(j.usual.mixed){var m=document.createElement('span');m.className='nw';m.textContent='（くわしくは予約カレンダーで）';el[i].appendChild(m);}}else if(k==='off')el[i].textContent=j.usual.off;}};"
          "try{x.send();}catch(e){}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go();})();</script>")


def live_info(k, v, P, plan, e):
    """店舗情報の1行の中身(HTML)。松でつないだお店の「営業時間」「定休日」だけ印を付ける。ほかは今までどおり e(v)"""
    api = cal_api((P or {}).get('form')) if plan == 'matsu' and k in ('営業時間', '定休日') else ''
    if not api: return e(v)
    return f'<span class="cal-hrs" data-k="{"hours" if k == "営業時間" else "off"}" data-api="{e(api)}">{e(v)}</span>' + HRS_JS


def cal_api(form):
    """本物の空きを読む住所(受け口の /api/cal/お店の印)。受け口につないでいない(Formspree の endpoint・印なし・受け口の住所が空)か、
    form に "calendar": false と書いたお店は ''(今までどおり、お休みの決まりだけで出して折り返し)。2026/12/7"""
    import make_site
    form = form if isinstance(form, dict) else {}
    shop = str(form.get('uketsuke') or '')
    if form.get('endpoint') or form.get('calendar') is False or not re.fullmatch(r'[a-z0-9-]{1,40}', shop) or not make_site.UKETSUKE_URL: return ''
    return make_site.UKETSUKE_URL.rstrip('/') + '/api/cal/' + shop


def _hm(s):
    m = re.match(r'^\s*(\d{1,2}):(\d{2})\s*$', str(s or ''))
    return (int(m.group(1)), int(m.group(2))) if m else None


# 国民の祝日(予約カレンダーで「祝日」がお休みのお店。振替休日を含む。2026/12〜2028。足りなくなったら足す)
JP_HOLIDAYS = ['2027-01-01', '2027-01-11', '2027-02-11', '2027-02-23', '2027-03-21', '2027-03-22', '2027-04-29', '2027-05-03', '2027-05-04', '2027-05-05',
               '2027-07-19', '2027-08-11', '2027-09-20', '2027-09-23', '2027-10-11', '2027-11-03', '2027-11-23',
               '2028-01-01', '2028-01-10', '2028-02-11', '2028-02-23', '2028-03-20', '2028-04-29', '2028-05-03', '2028-05-04', '2028-05-05',
               '2028-07-17', '2028-08-11', '2028-09-18', '2028-09-22', '2028-10-09', '2028-11-03', '2028-11-23']
WD_JP = {'日': 0, '月': 1, '火': 2, '水': 3, '木': 4, '金': 5, '土': 6}


def closed_rules(c, P):
    """予約カレンダーの「選べない日」(整備の箱92)。曜日(parts.hours.schedule が空・「未定」の曜日、定休日の欄の「水」「月曜」)、
    第N曜日(定休日の欄の「第3火曜」)、日付(parts.hours.holidays・"holidays")、祝日(定休日の欄に「祝」)。
    戻り:(曜日の番号の並び, [[N, 曜日], …], 日付の並び, 曜日ごとの時間)"""
    sch = ((P.get('hours') or {}).get('schedule') or {}) if isinstance(P.get('hours'), dict) else {}
    closed, nth, slots = set(), [], {}
    for k, jsd in DAYS:
        v = str(sch.get(k) or '').strip()
        if sch and (not v or re.search(r'未定|休', v)): closed.add(jsd); continue
        rng = re.match(r'^\s*(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})', v)
        if rng:
            a, b = _hm(rng.group(1)), _hm(rng.group(2))
            h = a[0] + (1 if a[1] else 0)
            ts = []
            while h + 1 <= b[0]:  # 終わりの 1 時間前まで
                ts.append(f'{h}:00'); h += 1
            if ts: slots[str(jsd)] = ts
    hol = re.sub(r'[（(][^）)]*[）)]', '', str(c.get('holiday') or ''))  # かっこの中(「祝日の場合は営業」など)は読まない＝選べない側(安全側)
    use_jp = False
    for t in re.split(r'[・、,，／/\s]+', hol):
        t = t.strip()
        if not t: continue
        m = re.fullmatch(r'第([1-5１-５])([日月火水木金土])(?:曜日?)?(?:定休日?|休み?)?', t)
        if m: nth.append([int(m.group(1).translate(str.maketrans('１２３４５', '12345'))), WD_JP[m.group(2)]]); continue
        m = re.fullmatch(r'(?:毎週)?([日月火水木金土])(?:曜日?)?(?:定休日?|休み?)?', t)
        if m: closed.add(WD_JP[m.group(1)]); continue
        if '祝' in t: use_jp = True
    dates = []
    for src in ((P.get('hours') or {}).get('holidays') if isinstance(P.get('hours'), dict) else None, c.get('holidays')):
        for d in (src or []):
            if re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(d)): dates.append(str(d))
    if use_jp: dates += JP_HOLIDAYS
    return sorted(closed), nth, sorted(set(dates)), slots


def cal_data(c, P, food=False):
    closed, nth, dates, slots = closed_rules(c, P)
    fixed = (P.get('form') or {}).get('slots')
    default = fixed or (['お昼', '夜'] if food else ['午前', '午後', '夕方'])  # 飲食で時刻が書けないお店(閉店時刻が未定)はお昼・夜
    return {'closed': closed, 'nth': nth, 'dates': dates, 'slots': slots, 'default': default}


def calendar(x):
    """松の予約カレンダー(2026/12/4 決定:本物ができるまで見た目だけの仮)。日にちと時間とメニューを選べるが、送ると「準備中」と出て、どこにも送らない。
    空き(○×)は出さない(本当の空きを知らないので)。お休みの曜日(parts.hours.schedule が空の曜日)と過ぎた日は選べない"""
    c, P = x['c'], x['P']
    word = c.get('_page_rsv') or 'ご相談'
    yoyaku = word == 'ご予約'
    food = bool(x.get('food')); salon = bool(x.get('salon')) and not food
    pf = P.get('form') or {}
    # 何を選ぶか(整備の箱92③):飲食＝ご用件と人数／サロン＝メニュー／それ以外＝ご相談の内容(工務店で「メニュー」と出ていた)
    if food:
        lg, vals = (pf.get('topics_title') or 'ご用件'), (pf.get('topics') or ['ご予約', 'そのほか'])
    else:
        lg = pf.get('topics_title') or ('メニュー' if salon else 'ご相談の内容')
        vals = pf.get('topics') or [m['name'] for m in c.get('menus', [])][:8] + ([] if salon else ['そのほか'])
    kind = 'radio' if salon else 'checkbox'
    opt = '' if kind == 'radio' else '<span class="opt-label">いくつでも</span>'
    chip = lambda nm, v, k: f'<label class="chip"><input type="{k}" name="{e(nm)}" value="{e(v)}"><span>{e(v)}</span></label>'
    menu_chips = ''.join(chip(lg, n, kind) for n in vals)
    people = ''.join(chip('人数', n, 'radio') for n in (pf.get('people') or ['1〜2人', '3〜5人', '6〜10人', '11人以上'])) if food else ''
    times = ''.join(chip('連絡がつきやすい時間', n, 'checkbox') for n in (pf.get('times') or ['午前（〜12時）', '午後（12〜17時）', '夕方以降（17時〜）', 'いつでも']))
    tel, tel_d = x.get('tel'), x.get('tel_d')
    tel_txt = f'お電話（<a href="tel:{tel_d}">{e(tel)}</a>）' if tel else 'お電話'
    title = '予約カレンダー' if yoyaku else ('見学の日を選ぶ' if word.startswith('ご見学') else 'ご相談の日を選ぶ')
    lead = ('ご希望の日にちと時間を選んでください。こちらから折り返しご連絡して、' + ('ご予約を決めます。' if yoyaku else '日にちを決めます。'))
    data = json.dumps(cal_data(c, P, food), ensure_ascii=False)
    ep = x.get('form_ep') or ''  # 送り先(予約フォームの受け口。2026/12/5)。空なら今までどおり送ると「準備中」
    api = cal_api(pf) if ep else ''  # 本物の空き(2026/12/7)。読めたら JS が○△×の形に切りかえる
    # 空きを読むあいだの字を、説明文のすぐあとで出す(ページの下の JS を待たない・本人の iPhone の試し 12/7)
    lead_js = ("<script>(function(){var p=document.getElementById('rform');p=p&&p.querySelector('.form-lead');"
               "if(p&&window.XMLHttpRequest)p.textContent='空いている日にちを読みこんでいます…';})();</script>") if api else ''
    live_lead = '空いている日にち(○・△)を押して、時間を選んでください。選んだ時間で' + ('ご予約' if yoyaku else 'ご相談の日にち') + 'が決まります。'
    return f'''
      <div class="formbox calbox" id="form">
        <div class="form-top"><span>{e(title)}</span><span class="form-sub">日にちを選ぶ</span></div>
        <form id="rform" class="cal-form" data-cal="{e(data)}"{f' action="{e(ep)}" method="POST"' if ep else ''} data-endpoint="{e(ep)}" data-api="{e(api)}" data-lead-live="{e(live_lead)}" data-tel="{e(tel or '')}" novalidate>
          <p class="form-lead" data-lead-old="{e(lead)}">{e(lead)}</p>{lead_js}
          <div class="cal" aria-label="カレンダー">
            <div class="cal-head"><button type="button" class="cal-prev" aria-label="前の月">‹</button><p class="cal-month" aria-live="polite"></p><button type="button" class="cal-next" aria-label="次の月">›</button></div>
            <div class="cal-grid" role="grid"></div>
            <p class="cal-legend"><span class="lg-ok">選べる日</span><span class="lg-off">お休み</span></p>
          </div>
          <input type="hidden" name="ご希望の日にち" value="">
          {'<input type="hidden" name="_date" value=""><input type="hidden" name="_time" value="">' if api else ''}
          <noscript><p class="formnote">カレンダーが表示されないときは、{tel_txt}でどうぞ。</p></noscript>
          <fieldset class="cal-times" hidden><legend>ご希望の時間<span class="cal-day"></span></legend><div class="chips"></div></fieldset>
          {f'<fieldset><legend>{e(lg)}{opt}</legend><div class="chips">{menu_chips}</div></fieldset>' if menu_chips else ''}
          {f'<fieldset><legend>人数</legend><div class="chips">{people}</div></fieldset>' if people else ''}
          <p class="formnote cal-err" role="alert" hidden></p>
          <label class="f-row"><span>お名前<span class="req">必須</span></span><input name="お名前" autocomplete="name"></label>
          <label class="f-row"><span>ご連絡先（電話番号かメール）<span class="req">必須</span></span><input type="text" name="ご連絡先" autocomplete="tel" placeholder="{'例：090-0000-0000 か メールアドレス' if api else '例：090-0000-0000'}"></label>{'<p class="formnote">メールアドレスを入れると、ご予約の確認メールが届きます。</p>' if api else ''}
          <fieldset class="cal-cb"><legend>連絡がつきやすい時間<span class="opt-label">いくつでも</span></legend><div class="chips">{times}</div></fieldset>
          <label class="f-row"><span>ほかに伝えたいこと<span class="opt-label">なくても可</span></span><textarea name="ほかに伝えたいこと" placeholder="なければ空のままで大丈夫です"></textarea></label>
          {'<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" class="gotcha">' if ep else ''}
          <button class="btn btn-main" type="submit">この<wbr>内容で<wbr>送る</button>
          <p class="formnote cal-note" role="status">送ったあと、こちらから折り返しご連絡します。</p>
          <p class="formnote cal-wait" hidden>ネットでの{e("ご予約" if yoyaku else "お申し込み")}は、ただいま準備中です。お手数ですが、{tel_txt}でどうぞ。</p>
        </form>
      </div>'''


CSS = r'''/* ===== 竹・松の中身(pages_naka.py 2026/12/4)===== */
.kd-cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.kd-cards.n2,.kd-cards.n4{grid-template-columns:repeat(2,1fr)}
.kd-cards.n1{grid-template-columns:1fr}
.kd-cards li{border-top:1px solid var(--line);padding-top:16px}
.kd-cards h3{font-size:1.1rem;line-height:1.6;margin:0 0 8px}
.kd-cards p{color:var(--muted);line-height:1.9;margin:0}
@media (max-width:860px){.kd-cards,.kd-cards.n2,.kd-cards.n4{grid-template-columns:1fr;gap:20px}}
.g-profile{display:grid;grid-template-columns:auto 1fr;margin:18px 0 0;border-top:1px solid var(--line)}
.g-profile div{display:contents}
.g-profile dt,.g-profile dd{margin:0;padding:10px 0;border-bottom:1px solid var(--line);line-height:1.8}
.g-profile dt{font-size:.86rem;color:var(--muted);padding-right:20px;white-space:nowrap}
.faq-cats{list-style:none;margin:0 auto 24px;padding:0;display:flex;flex-wrap:wrap;gap:8px;max-width:820px}
.faq-cats a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid var(--line);color:var(--ink);text-decoration:none;background:#fff}
.faq-cat{max-width:820px;margin:32px auto 12px;font-size:1.1rem;scroll-margin-top:80px}
.tz-cta .btn-ghost,.tz-access .btn-ghost{color:var(--ink);border:1px solid var(--ink);background:transparent}
.kd-list{list-style:none;margin:0;padding:0;display:grid;gap:56px}
.kd-row{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}
.kd-row.rev .kd-photo{order:2}
.kd-row.noimg{grid-template-columns:1fr}
.kd-photo{margin:0;position:relative}
.kd-photo img{width:100%;height:340px;-o-object-fit:cover;object-fit:cover;display:block}
.kd-no{display:block;font-family:var(--head);font-size:1.6rem;color:var(--primary-deep, var(--primary));letter-spacing:.1em;margin-bottom:6px}
.kd-body h3{font-size:1.3rem;line-height:1.6;margin:0 0 12px}
.kd-body p{color:var(--muted);line-height:2;margin:0 0 10px}
@media (max-width:860px){.kd-list{gap:40px}.kd-row{grid-template-columns:1fr;gap:16px}.kd-row.rev .kd-photo{order:0}.kd-photo img{height:220px}.kd-body h3{font-size:1.12rem}}
.menu-cards.detail{grid-template-columns:1fr;gap:0}
.menu-cards.detail .card{display:grid;grid-template-columns:42% 1fr;gap:36px;padding:32px 0;align-items:start}
.menu-cards.detail .card .photo{height:280px;margin:0}
.menu-cards.detail .card-body{padding:0}
.menu-cards.detail .card h3{font-size:1.3rem}
.menu-cards.detail .m-detail{color:var(--muted);line-height:1.95;margin:0 0 10px;font-size:.95rem}
.mspec{display:grid;grid-template-columns:auto 1fr;margin:14px 0 10px;border-top:1px solid var(--line)}
.mspec div{display:contents}
.mspec dt,.mspec dd{padding:10px 0;border-bottom:1px solid var(--line);margin:0}
.mspec dt{font-size:.86rem;color:var(--muted);padding-right:24px;white-space:nowrap}
.mspec dd{font-weight:700}
.m-note{font-size:.82rem;color:var(--muted);margin:0 0 10px}
.menu-cards.detail .sub-items{margin:6px 0 10px}
@media (min-width:861px){.menu-cards.detail .card:nth-child(n){margin-top:0}}
@media (max-width:860px){.menu-cards.detail .card{grid-template-columns:1fr;gap:14px;padding:24px 0}.menu-cards.detail .card .photo{height:200px;margin:0 -20px}}
.tz-more{margin:20px 0 0}
.tz-more.center{text-align:center}
.tz-faq .tz-more{display:block;padding:0;margin-top:20px;text-align:center}  /* .faq p（質問の答えの並べ方 flex）が効いて左に寄った（お客さん役 3回目） */
.m-for{margin:4px 0 12px;padding:12px 16px;background:var(--pale, #f6f6f4)}
.m-for-t{font-weight:700;font-size:.9rem;margin:0 0 4px}
.m-for ul{margin:0;padding-left:1.2em}
.m-for li{line-height:1.9;font-size:.93rem}
.tz-more a{display:inline-flex;align-items:center;min-height:44px;font-weight:700;color:var(--ink);text-decoration:underline;text-underline-offset:4px}
.tz-about .wrap.has-photo{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}
.tz-photo{margin:0;position:relative}
.tz-photo img{width:100%;height:320px;-o-object-fit:cover;object-fit:cover;display:block}
.tz-about h3{font-size:1.25rem;line-height:1.6;margin:0 0 10px}
.tz-points{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:8px}
.tz-points li{padding-left:1.2em;position:relative}
.tz-points li::before{content:"";position:absolute;left:0;top:.75em;width:.5em;height:2px;background:var(--primary)}
@media (max-width:860px){.tz-about .wrap.has-photo{grid-template-columns:1fr;gap:18px}.tz-photo img{height:220px}}
.tz-mlist{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.tz-mlist.n1{grid-template-columns:minmax(0,420px);justify-content:center}
.tz-mlist.n2{grid-template-columns:repeat(2,1fr)}
.tz-mlist a{display:block;color:var(--ink);text-decoration:none}
.tz-mimg{position:relative;margin-bottom:10px}
.tz-mimg img{width:100%;height:200px;-o-object-fit:cover;object-fit:cover;display:block}
.tz-mname{display:block;font-weight:700;font-size:1.05rem}
.tz-mmeta{display:block;color:var(--muted);font-size:.9rem;margin-top:2px}
@media (max-width:860px){.tz-mlist,.tz-mlist.n2{grid-template-columns:1fr;gap:18px}.tz-mimg img{height:180px}}
.tz-info{max-width:640px;margin:0 auto}
.tz-cta{padding:40px 0;text-align:center;border-top:1px solid var(--line)}
.tz-cta-t{font-family:var(--head);font-size:1.2rem;margin:0 0 14px}
.tz-cta-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;margin-top:20px}
.tz-cta-t + .tz-cta-btns{margin-top:0}
.tz-cta-btns .btn{min-width:240px}
@media (max-width:600px){.tz-cta-btns .btn{flex:1 1 100%;min-width:0}}
.hero-btns .btn .nw{white-space:nowrap}
.calbox .cal{border:1px solid var(--line);padding:14px;margin:0 0 18px;background:#fff;color:var(--ink)}
.calbox .cal .cal-month{color:var(--ink)}
.cal-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px}
.cal-head button{min-width:44px;min-height:44px;border:1px solid var(--line);background:#fff;font-size:1.3rem;cursor:pointer;color:var(--ink)}
.cal-head button:disabled{opacity:.3;cursor:default}
.cal-month{font-weight:700;margin:0}
.cal-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.cal-grid .wd{font-size:.78rem;text-align:center;color:var(--muted);padding:4px 0}
.cal-grid button{min-height:44px;border:1px solid var(--line);background:#fff;color:var(--ink);font-size:.95rem;cursor:pointer;padding:0}
.cal-grid button:disabled{background:#f1f1f1;color:#999;cursor:default;border-color:transparent}
.cal-grid button[aria-pressed="true"]{background:var(--primary);color:#fff;border-color:var(--primary)}
.cal-grid .blank{min-height:44px}
.cal-legend{display:flex;gap:16px;font-size:.8rem;color:var(--muted);margin:10px 0 0}
.cal-legend span::before{content:"";display:inline-block;width:12px;height:12px;margin-right:6px;vertical-align:-1px;border:1px solid var(--line);background:#fff}
.cal-legend .lg-off::before{background:#f1f1f1;border-color:transparent}
.cal-day{margin-left:8px;font-weight:400;color:var(--muted)}
.cal-wait{font-weight:700;color:var(--ink)}
'''

# 松の予約カレンダーのお店だけ(竹の出力は 1 字も変えない)
CAL_CSS = r'''
/* トップの小さな予約カレンダー(松・2026/12/4 23:05) */
.tz-cal{background:var(--pale, #f6f6f4)}
.mcal{max-width:760px;margin:0 auto}
.mcal-range{text-align:center;font-weight:700;margin:0 0 12px;color:var(--ink)}
.mcal-days{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px}
.mcal-days li{display:flex}
.mcal-d{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;min-height:64px;padding:6px 0;border:1px solid var(--primary);background:#fff;color:var(--ink);text-decoration:none;box-sizing:border-box;line-height:1.3}
.mcal-d .w{font-size:.72rem;color:var(--muted)}
.mcal-d .n{font-size:1.15rem;font-weight:700}
.mcal-d .s{font-size:.66rem;color:var(--muted);min-height:1.1em}
a.mcal-d:hover{background:var(--primary);color:#fff}
a.mcal-d:hover .w,a.mcal-d:hover .s{color:#fff}
.mcal-d.off{border-color:transparent;background:#e0e0e0;color:#6f6f6f}
.mcal-d.off .s{color:#6f6f6f}
.mcal-d.wk0 .w{color:#b4473a}
.mcal-d.wk6 .w{color:#3a63b4}
.mcal-legend{display:flex;justify-content:center;gap:18px;font-size:.8rem;color:var(--muted);margin:12px 0 0}
.mcal-legend span::before{content:"";display:inline-block;width:12px;height:12px;margin-right:6px;vertical-align:-1px;border:1px solid var(--primary);background:#fff}
.mcal-legend .lg-off::before{background:#e0e0e0;border-color:#e0e0e0}
.calbox .cal-day{color:inherit;opacity:.9}
.calbox .cal-err{word-break:keep-all;overflow-wrap:anywhere;color:inherit;border:3px solid currentColor;padding:12px 14px;margin:14px 0 0;font-weight:700;font-size:1.05rem}
/* ↑ 名前・連絡先が空のときの知らせ(2026/12/5) */
.calbox .form-sent{color:inherit}
.calbox .cal-wait{color:inherit;border:1px solid currentColor;padding:12px 14px;margin:14px 0 0;line-height:1.8}  /* 送ったあとの「準備中」:暗い地で黒い字になり見えなかった（12/5 お客さん役 うみかぜ松6）。地の字の色に合わせる */
.cal-grid button.past:disabled{background:#fff;color:#c4c4c4}  /* 過ぎた日はお休みと分ける（お客さん役 12/4 23時「1〜3日は休み?」） */  /* 選んだ日（暗い地の上で読めなかった） */
.mcal-note{text-align:center;font-size:.82rem;margin:6px 0 0}
@media (max-width:600px){.mcal-days{gap:3px}.mcal-d{min-height:58px}.mcal-d .n{font-size:1rem}}
/* 本物の空き(受け口につないだ松・2026/12/7):○ 空きあり △ 残りわずか × うまり */
.mcal-d .s b{font-size:.95rem;color:var(--ink)}
a.mcal-d:hover .s b{color:#fff}
.mcal-d.full{border-color:#e0e0e0;background:#f4f4f4;color:#8a8a8a}
.cal-grid button .mk{display:block;text-align:center;font-size:1rem;font-weight:700;line-height:1;margin-top:3px}
.cal-grid button:disabled .mk{font-size:.7rem;font-weight:400}
.cal-times .chip.full{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 12px;border:1px dashed currentColor;opacity:.55;font-size:.95rem}
.cal-times .chip.full small{margin-left:6px;font-size:.75rem}
.cal-times .req{margin-left:6px}
.mcal-legend.live,.cal-legend.live{flex-wrap:wrap;gap:4px 16px}
.mcal-legend.live span,.cal-legend.live span{white-space:nowrap}
.mcal-legend.live span::before,.cal-legend.live span::before{display:none}
.form-sent .nw{white-space:nowrap}
.cal-grid button{line-height:1.2}
'''

JS = r'''// 松の予約カレンダー(pages_naka.py 2026/12/4・2026/12/5 受け口へ送る・2026/12/7 本物の空き)
// 受け口の空き(data-api)が読めたら:お店が入れた営業日だけ選べて、時間ごとに○×。送るとその時間でご予約(枠がうまる)。
// 読めない・お店がまだ営業日を入れていないときは今までどおり:お休みの決まり(曜日・第N曜日・日付・祝日)で選べない日を出し、送ると「折り返し」
// トップの小さなカレンダー(今日から 2 週間)も同じ。押すと ?d=年-月-日 を付けて予約カレンダーへ
function calOff(d, dt, today){
  if (dt < today) return true;
  if ((d.closed || []).indexOf(dt.getDay()) >= 0) return true;
  var nth = d.nth || [];
  for (var i = 0; i < nth.length; i++) if (nth[i][1] === dt.getDay() && Math.ceil(dt.getDate() / 7) === nth[i][0]) return true;
  return (d.dates || []).indexOf(calIso(dt)) >= 0;
}
function calIso(dt){ var mm = dt.getMonth() + 1, dd = dt.getDate(); return dt.getFullYear() + '-' + (mm < 10 ? '0' : '') + mm + '-' + (dd < 10 ? '0' : '') + dd; }
function calDate(iso){ var p = String(iso).split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
// 空きを読む(8 秒で読めなければ今までの形のまま)。読めたら {today, last, paused, map:{年-月-日: {slots, free}}}
function calGet(url, cb, ng){
  if (!url || !window.XMLHttpRequest || !window.JSON) { if (ng) ng(); return; }
  var x = new XMLHttpRequest(), done = false;
  function fin(j){ if (done) return; done = true; if (j && j.ok && j.ready && j.days) { var m = {}; for (var i = 0; i < j.days.length; i++) m[j.days[i].d] = j.days[i]; j.map = m; cb(j); } else if (ng) ng(); }
  try { x.open('GET', url, true); x.timeout = 8000; } catch (e) { if (ng) ng(); return; }
  x.onreadystatechange = function(){ if (x.readyState !== 4) return; var j = null; if (x.status === 200) { try { j = JSON.parse(x.responseText); } catch (e) {} } fin(j); };
  try { x.send(); } catch (e) {}
}
function calMark(day){ if (!day) return ''; var f = day.free, n = day.slots.length; if (!f) return '×'; return f <= Math.max(1, Math.floor(n / 3)) ? '△' : '○'; }
(function(){
  var box = document.querySelector('.mcal'); if (!box) return;
  var d = {}; try { d = JSON.parse(box.getAttribute('data-cal') || '{}'); } catch (er) {}
  var all = document.querySelector('.mcal-all'), base = all ? all.getAttribute('href').split('#')[0].split('?')[0] : '';
  var WD = ['日', '月', '火', '水', '木', '金', '土'];
  function draw(live){
    var now = new Date(), today = live ? calDate(live.today) : new Date(now.getFullYear(), now.getMonth(), now.getDate()), h = '', last = null;
    for (var i = 0; i < 14; i++) {
      var dt = new Date(today.getFullYear(), today.getMonth(), today.getDate() + i), iso = calIso(dt), day = live ? live.map[iso] : null;
      var off = live ? !day : calOff(d, dt, today), mk = live && day ? calMark(day) : '', full = mk === '×';
      var lab = (dt.getMonth() + 1) + '月' + dt.getDate() + '日（' + WD[dt.getDay()] + '）';
      var s = off ? '休み' : (live ? '<b>' + mk + '</b>' + (i === 0 ? '今日' : '') : (i === 0 ? '今日' : ''));
      var inner = '<span class="w">' + WD[dt.getDay()] + '</span><span class="n">' + dt.getDate() + '</span><span class="s">' + s + '</span>';
      var key = dt.getFullYear() + '-' + (dt.getMonth() + 1) + '-' + dt.getDate();
      h += '<li>' + (off ? '<span class="mcal-d off wk' + dt.getDay() + '" aria-label="' + lab + ' お休み">' + inner + '</span>'
                  : full ? '<span class="mcal-d full wk' + dt.getDay() + '" aria-label="' + lab + ' 予約でうまっています">' + inner + '</span>'
                  : '<a class="mcal-d wk' + dt.getDay() + '" href="' + base + '?d=' + key + '#form" aria-label="' + lab + (live ? (mk === '△' ? ' 残りわずか' : ' 空きあり') : '') + 'を選んで予約カレンダーへ">' + inner + '</a>') + '</li>';
      last = dt;
    }
    box.querySelector('.mcal-days').innerHTML = h;
    box.querySelector('.mcal-range').textContent = (today.getMonth() + 1) + '月' + today.getDate() + '日〜' + (last.getMonth() + 1) + '月' + last.getDate() + '日';
  }
  draw(null);
  calGet(box.getAttribute('data-api'), function(live){
    draw(live);
    var lg = box.querySelector('.mcal-legend'); if (lg) { lg.className += ' live'; lg.innerHTML = '<span>○ 空きあり</span><span>△ 残りわずか</span><span>× うまり</span><span>休 お休み</span>'; }
    var nt = box.querySelector('.mcal-note'); if (nt) nt.textContent = live.paused ? 'ただいまネットでのご予約を休んでいます。お電話でどうぞ。' : '日にちを押すと、空いている時間を選んでご予約できます。';
  });
})();
(function(){
  var f = document.getElementById('rform'); if (!f) return;
  var d = {}; try { d = JSON.parse(f.getAttribute('data-cal') || '{}'); } catch (er) {}
  var grid = f.querySelector('.cal-grid'), mon = f.querySelector('.cal-month'), prev = f.querySelector('.cal-prev'), next = f.querySelector('.cal-next');
  var tbox = f.querySelector('.cal-times'), tchips = tbox.querySelector('.chips'), tday = f.querySelector('.cal-day');
  var now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate()), shift = 0, maxShift = 1, picked = null, live = null;
  var WD = ['日', '月', '火', '水', '木', '金', '土'];
  var hd = f.querySelector('input[name="_date"]'), ht = f.querySelector('input[name="_time"]');
  function draw(){
    var y = today.getFullYear(), m = today.getMonth() + shift; var first = new Date(y, m, 1); y = first.getFullYear(); m = first.getMonth();
    mon.textContent = y + '年' + (m + 1) + '月'; prev.disabled = shift <= 0; next.disabled = shift >= maxShift;
    var h = ''; for (var i = 0; i < 7; i++) h += '<span class="wd">' + WD[i] + '</span>';
    for (var b = 0; b < first.getDay(); b++) h += '<span class="blank"></span>';
    var last = new Date(y, m + 1, 0).getDate();
    for (var day = 1; day <= last; day++) {
      var dt = new Date(y, m, day), past = dt < today, key = y + '-' + (m + 1) + '-' + day, on = picked === key;
      var lv = live ? live.map[calIso(dt)] : null, mk = lv ? calMark(lv) : '';
      var off = live ? (past || !lv || mk === '×') : calOff(d, dt, today);
      var why = past ? '過ぎた日' : (live && lv ? 'うまっています' : 'お休み');
      h += '<button type="button" data-k="' + key + '" data-w="' + dt.getDay() + '"' + (off ? ' disabled' + (past ? ' class="past"' : '') + ' aria-label="' + (m + 1) + '月' + day + '日 ' + why + '"' : ' aria-label="' + (m + 1) + '月' + day + '日（' + WD[dt.getDay()] + '）' + (mk === '△' ? ' 残りわずか' : '') + '"') + ' aria-pressed="' + (on ? 'true' : 'false') + '">' + day + (live && !past ? '<span class="mk">' + (lv ? mk : '休') + '</span>' : '') + '</button>';
    }
    grid.innerHTML = h;
  }
  function pick(key, w){
    picked = key; draw();
    var p = picked.split('-'), iso = calIso(new Date(+p[0], +p[1] - 1, +p[2])), h = '';
    tday.textContent = p[1] + '月' + p[2] + '日（' + WD[+w] + '）';
    if (live) {
      var sl = (live.map[iso] || {}).slots || [];
      for (var j = 0; j < sl.length; j++) h += sl[j].ok ? '<label class="chip"><input type="radio" name="時間" value="' + sl[j].t + '"><span>' + sl[j].t + '</span></label>'
                                                       : '<span class="chip full" aria-label="' + sl[j].t + ' うまっています">' + sl[j].t + '<small>うまり</small></span>';
      if (hd) hd.value = iso; if (ht) ht.value = '';
    } else {
      var ts = (d.slots || {})[w] || d.default || [];
      for (var i = 0; i < ts.length; i++) h += '<label class="chip"><input type="radio" name="時間" value="' + ts[i] + '"><span>' + ts[i] + '</span></label>';
    }
    tchips.innerHTML = h; tbox.hidden = false;
    var hid = f.querySelector('input[name="ご希望の日にち"]'); if (hid) hid.value = p[0] + '年' + p[1] + '月' + p[2] + '日（' + WD[+w] + '）';
  }
  grid.addEventListener('click', function(ev){
    var bt = ev.target.closest ? ev.target.closest('button') : ev.target; if (bt && !bt.getAttribute('data-k') && bt.parentNode) bt = bt.parentNode;
    if (!bt || bt.disabled || !bt.getAttribute || !bt.getAttribute('data-k')) return;
    pick(bt.getAttribute('data-k'), bt.getAttribute('data-w'));
  });
  tchips.addEventListener('change', function(ev){ if (ht && ev.target && ev.target.name === '時間') { ht.value = ev.target.value; try { f.dispatchEvent(new Event('input')); } catch (e) {} } });
  prev.addEventListener('click', function(){ if (shift > 0) { shift--; draw(); } });
  next.addEventListener('click', function(){ if (shift < maxShift) { shift++; draw(); } });
  // 送る(2026/12/5):送り先(受け口)があれば、ページを離れずに送って「届きました」。送れなければ、ふつうの送信(受け口の画面)。送り先が無ければ「準備中」
  // 本物の空き(2026/12/7):日にちと時間を選んでいなければ送らない。うまっていたら(409)その場で知らせて空きを読み直す
  var ep = f.getAttribute('data-endpoint'), plain = false, yoyaku = /予約/.test((function(l){ return l ? (l.getAttribute('data-lead-old') || l.textContent || '') : ''; })(f.querySelector('.form-lead')));   // 読みこみ中の字に変わっていても、元の説明文で見分ける(店主役 12/7)
  function show(el){ el.hidden = false; if (el.scrollIntoView) el.scrollIntoView({block: 'center'}); }
  f.addEventListener('input', function(){ var er = f.querySelector('.cal-err'), a = f.querySelector('input[name="お名前"]'), b = f.querySelector('input[name="ご連絡先"]');
    if (er && !er.hidden && a && b && a.value.replace(/\s/g, '') && b.value.replace(/\s/g, '') && (!live || (hd && hd.value && ht && ht.value))) er.textContent = '✓ そろいました。下の「この内容で送る」を押してください。'; });
  f.addEventListener('submit', function(ev){
    if (plain) return;
    ev.preventDefault();
    if (!ep) { var w = f.querySelector('.cal-wait'); if (w) { w.setAttribute('role', 'alert'); show(w); } return; }
    var er = f.querySelector('.cal-err'), miss = [];
    var nm = f.querySelector('input[name="お名前"]'), ct = f.querySelector('input[name="ご連絡先"]');
    if (live && (!hd || !hd.value)) miss.push('日にち');
    else if (live && (!ht || !ht.value)) miss.push('時間');
    if (nm && !nm.value.replace(/\s/g, '')) miss.push('お名前');
    if (ct && !ct.value.replace(/\s/g, '')) miss.push('ご連絡先');
    if (miss.length) {
      er.innerHTML = '！ ' + miss.join('と') + 'を<wbr>' + (live && (miss[0] === '日にち' || miss[0] === '時間') ? '選んで・入れて' : '入れて') + '<wbr>ください。'; show(er);
      if (miss[0] === '日にち') grid.scrollIntoView && grid.scrollIntoView({block: 'center'}); else if (miss[0] === '時間') tbox.scrollIntoView && tbox.scrollIntoView({block: 'center'}); else ((nm && !nm.value.replace(/\s/g, '')) ? nm : ct).focus();
      return;
    }
    er.hidden = true;
    var g = f.querySelector('.gotcha'); if (g && g.value) return;
    if (!window.XMLHttpRequest || !window.FormData) { plain = true; f.submit(); return; }
    var bt = f.querySelector('button[type=submit]'), nt = f.querySelector('.cal-note'), keepNt = nt ? nt.textContent : '';
    if (bt) bt.disabled = true; if (nt) nt.textContent = '送っています…';
    var xhr = new XMLHttpRequest();
    xhr.open('POST', ep, true); xhr.setRequestHeader('Accept', 'application/json');
    xhr.onreadystatechange = function(){
      if (xhr.readyState !== 4) return;
      if (xhr.status >= 200 && xhr.status < 300) {
        var dd = f.querySelector('input[name="ご希望の日にち"]'), tm = f.querySelector('input[name="時間"]:checked'), tel = f.getAttribute('data-tel');
        var mailed = false, ins = f.querySelectorAll('input');   // メールを入れた人には確認メール(受け口が送る。12/7)
        for (var mi = 0; mi < ins.length; mi++) if (!/^(radio|checkbox|hidden)$/.test(ins[mi].type) && /^[^@\s]+[@＠][^@\s]+\.[A-Za-z]{2,}$/.test(String(ins[mi].value || '').trim())) mailed = true;
        var when = dd && dd.value ? '<p class="formnote"><b>' + (live ? 'ご予約：' : 'ご希望：') + dd.value + (tm ? ' ' + tm.value : '') + (live ? '〜' : '') + '</b></p>' : '';
        f.innerHTML = live
          ? '<div class="form-sent" role="status" tabindex="-1"><p class="sent-mark" aria-hidden="true">✓</p><h3>' + (yoyaku ? 'ご予約を受け付けました' : 'お申し込みを受け付けました') + '</h3>' + when +
            (mailed ? '<p class="formnote">ご入力のメールアドレスに、確認のメールをお送りします(数分かかることがあります)。</p>' : '') +
            '<p class="formnote">日にちと時間をお控えください。ご都合が悪くなったときは、' + (tel ? 'お電話（<a class="nw" href="tel:' + tel.replace(/[^0-9+]/g, '') + '">' + tel + '</a>）' : 'お電話') + 'でご連絡ください。</p></div>'
          : '<div class="form-sent" role="status" tabindex="-1"><p class="sent-mark" aria-hidden="true">✓</p><h3>届きました</h3>' +
            '<p class="formnote">お送りいただいた内容は、お店に届きました。</p>' + when +
            '<p class="formnote">このあと、こちらから折り返しご連絡して、' + (yoyaku ? 'ご予約を決めます。' : '日にちを決めます。') + '</p></div>';
        var s = f.querySelector('.form-sent'); if (s && s.scrollIntoView) { s.scrollIntoView({block: 'center'}); if (s.focus) s.focus(); }
      } else if (live && xhr.status === 409) {
        var j = {}; try { j = JSON.parse(xhr.responseText || '{}'); } catch (e) {}
        if (bt) bt.disabled = false; if (nt) nt.textContent = keepNt;
        er.textContent = '！ ' + (j.message || 'その時間は受け付けられませんでした。ほかの時間を選んでください。'); show(er);
        load(function(){ if (picked) { var p = picked.split('-'), dt = new Date(+p[0], +p[1] - 1, +p[2]), lv = live.map[calIso(dt)]; if (lv && lv.free) pick(picked, String(dt.getDay())); else { picked = null; draw(); tbox.hidden = true; if (hd) hd.value = ''; if (ht) ht.value = ''; } } });
      } else { plain = true; if (bt) bt.disabled = false; f.submit(); }
    };
    try { xhr.send(new FormData(f)); } catch (err) { plain = true; if (bt) bt.disabled = false; f.submit(); }
  });
  draw();
  // トップの小さなカレンダーから来たとき(?d=年-月-日)：その日を選んだ形で開く(お休み・過ぎた日・先すぎる日は選ばない)
  var q = /[?&]d=(\d{4})-(\d{1,2})-(\d{1,2})/.exec(location.search || '');
  function fromQuery(){
    if (!q) return;
    var qd = new Date(+q[1], +q[2] - 1, +q[3]), sh = (qd.getFullYear() - today.getFullYear()) * 12 + qd.getMonth() - today.getMonth();
    var ok = live ? (qd >= today && live.map[calIso(qd)] && live.map[calIso(qd)].free > 0) : !calOff(d, qd, today);
    if (qd.getDate() === +q[3] && sh >= 0 && sh <= maxShift && ok) { shift = sh; pick(qd.getFullYear() + '-' + (qd.getMonth() + 1) + '-' + qd.getDate(), String(qd.getDay())); }
  }
  fromQuery();
  // 空きを読むあいだは「読みこんでいます」にして、古い説明文(折り返し)を一瞬見せない(本人の iPhone の試し 12/7)。読めなければ元の文に戻す
  var ld0 = f.querySelector('.form-lead'), oldLead = ld0 ? (ld0.getAttribute('data-lead-old') || ld0.textContent) : '';
  if (ld0 && f.getAttribute('data-api')) ld0.textContent = '空いている日にちを読みこんでいます…';
  function load(after){
    calGet(f.getAttribute('data-api'), function(j){
      var first = !live; live = j; today = calDate(j.today);
      var l = calDate(j.last); maxShift = Math.max(0, (l.getFullYear() - today.getFullYear()) * 12 + l.getMonth() - today.getMonth());
      if (first) {   // 今までの形から、本物の空きの形へ
        var ld = f.querySelector('.form-lead'), lv = f.getAttribute('data-lead-live'); if (ld && lv) ld.textContent = j.paused ? 'ただいまネットでのご予約を休んでいます。お電話でどうぞ。' : lv + (yoyaku && j.len ? '1回 ' + j.len + '分です。' : '');   // 1回の長さ(12/7 本人決定 5番 ア)
        var lg = f.querySelector('.cal-legend'); if (lg) { lg.className += ' live'; lg.innerHTML = '<span>○ 空きあり</span><span>△ 残りわずか</span><span>× うまり</span><span>休 お休み</span>'; }
        var cb = f.querySelector('.cal-cb'); if (cb) cb.hidden = true;
        var tl = tbox.querySelector('legend'); if (tl && !tl.querySelector('.req')) tl.insertAdjacentHTML('beforeend', '<span class="req">必須</span>');
        var nt = f.querySelector('.cal-note'); if (nt) nt.textContent = '送ると、選んだ日にちと時間で' + (yoyaku ? 'ご予約' : 'お申し込み') + 'になります。';
        if (shift > maxShift) shift = maxShift;
        if (picked) { var p = picked.split('-'), dt = new Date(+p[0], +p[1] - 1, +p[2]), x = live.map[calIso(dt)]; if (x && x.free) pick(picked, String(dt.getDay())); else { picked = null; tbox.hidden = true; } }
        draw(); if (!picked) fromQuery();
      } else draw();
      if (after) after();
    }, function(){ if (!live && ld0) ld0.textContent = oldLead; });
  }
  load();
})();'''
