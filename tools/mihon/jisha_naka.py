"""自社サイト6ページの文・形・動き  2026/12/29 HP-1229-03「赤ペン」
make_jisha.py が読む(単独では動かさない)。m = make_jisha の部品(kumi・card・page・料金など)。
料金は {¥名前} と書く(jisha_ryokin.json が元)。見本の一覧は samples_list.json が元。
赤い字(.aka)は「お店の人が言いそうなこと」だけに使う。お客さんの声に見える書き方はしない。
動きは古いスマホでも動く書き方(var・function)。
"""
import html

# ───────── 1. トップ ─────────
TOP_CSS = '''
/* 最初の画面(12/30 HP-1230-01 作り直し2:地は白・大きな見出し・横いっぱいの写真) */
.hero{padding:30px 0 0}
.h-ue{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:30px}
.h-ue h1{font-size:56px;font-size:clamp(40px,4.6vw,57px);font-weight:500;line-height:1.32;letter-spacing:.01em;white-space:nowrap}
.h-ue h1 wbr{display:none}
.h-r{flex:none;width:322px;margin-left:36px;padding-top:10px}
.h-r .lead{font-size:16px;line-height:1.85;margin-bottom:12px}
.nedan{margin-bottom:14px;font-size:15px}
.nedan b{font-size:21px}
.h-ph{position:relative;height:480px;height:clamp(300px,37.5vw,720px);overflow:hidden;background:#EDF1F3}
.h-ph img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 64%}
.h-ph p{position:absolute;right:0;top:0;background:#FFFFFF;font-size:14px;line-height:1.5;padding:4px 14px;color:#4A5863}
/* 押すと直る見本(写真のすぐ下の段) */
.tm-obi{padding:64px 0 24px}
.tm-in{display:flex;justify-content:space-between;align-items:flex-start}
.tm-l{width:36%;padding-top:4px}.tm-r{width:60%}
.tm-l .rei{font-size:19px;margin-bottom:18px}
@media (min-width:1024px){.tm-l .hitokoto{-webkit-box-orient:vertical;-webkit-flex-direction:column;flex-direction:column;-webkit-box-align:start;align-items:flex-start}.tm-l .hitokoto button{margin:0 0 12px;min-width:200px;text-align:left}}
.rei{font-weight:500;line-height:1.6;margin-bottom:10px}
.rei small{font-size:15px;font-weight:400;color:#4A5863;display:inline-block}
.hitokoto{display:flex;flex-wrap:wrap;margin-bottom:6px}
.hitokoto button{background:#FFFFFF;border:2px solid #14202B;padding:9px 16px;font-size:17px;font-weight:500;line-height:24px;min-height:46px;margin:0 10px 10px 0}
.hitokoto button:hover{background:#EDF1F3}
.hitokoto button.on{border-color:#C8102E;color:#C8102E}
/* 架空の喫茶店のページ(絵ではなく本物の文字) */
.mise-waku{border:1px solid #14202B;border-top:0;background:#FBF7F0;color:#33241A;position:relative}
.mise-ue{background:#14202B;color:#FFFFFF;font-size:14px;line-height:20px;padding:6px 14px;display:flex;justify-content:space-between;margin:0 -1px}
#mise-st{color:#FFE36B;font-weight:500}
.mise-hd{display:flex;justify-content:space-between;align-items:center;padding:10px 20px;font-weight:500;font-size:17px}
.mise-hd span{font-size:14px;font-weight:400}
.mise-ph{position:relative;height:236px;overflow:hidden;background:#2A1C12}
.mise-ph img{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;-webkit-transition:opacity .5s;transition:opacity .5s}
.mise-ph img.ato{opacity:0}.mise-ph.kae img.ato{opacity:1}
.mise-ph:after{content:"";position:absolute;left:0;top:0;width:100%;height:100%;background:linear-gradient(90deg,rgba(20,12,6,.8) 0%,rgba(20,12,6,.72) 42%,rgba(20,12,6,0) 78%)}
.mise-ph p{position:absolute;left:20px;bottom:18px;z-index:2;color:#FFFFFF;font-size:28px;font-weight:500;line-height:1.5}
.mise-osh{position:relative;background:#FFFFFF;padding:17px 20px;border-bottom:1px solid #E5D9C8;line-height:28px;min-height:62px}
.mise-osh b{color:#8E4420;font-size:15px;margin-right:14px}
.mise-me{display:flex;padding:14px 12px 16px}
.mise-me li{flex:1;margin:0 8px;position:relative;line-height:1.5;font-size:16px}
.mise-me img{width:100%;height:104px;object-fit:cover;margin-bottom:7px}
.mise-me b{font-size:18px;display:inline-block;position:relative}
/* 赤い丸と書きこみ */
.maru{position:relative;display:inline-block}
.maru svg{position:absolute;left:-14px;top:-9px;width:calc(100% + 28px);height:calc(100% + 18px);overflow:visible;opacity:0;pointer-events:none}
.maru svg path{fill:none;stroke:#C8102E;stroke-width:2.5;stroke-linecap:round;vector-effect:non-scaling-stroke}
.kaki svg{opacity:1}
.memo{position:absolute;z-index:6;background:#FFFFFF;border:1px solid #C8102E;padding:3px 12px;font-size:21px;white-space:nowrap;opacity:0;pointer-events:none}
.memo:before{content:"";position:absolute;background:#C8102E}
#memo-0:before{left:-29px;top:50%;width:28px;height:2px}
#memo-1:before{left:50%;top:-13px;width:2px;height:12px}
.on-memo{opacity:1}
#memo-0{left:calc(100% + 42px);top:-5px}
#memo-1{left:-6px;top:47px}
#memo-2{right:18px;top:18px}
.naotta{background:#FFF3B8;-webkit-transition:background 1.2s;transition:background 1.2s}
.joutai{display:flex;justify-content:space-between;align-items:center;min-height:54px;padding-top:10px;font-size:16px;line-height:1.6}
.joutai button{flex:none;background:none;border:0;text-decoration:underline;text-underline-offset:4px;font-size:16px;min-height:44px;padding:8px 0 8px 16px}
/* ひと言のあと */
.ato-in{display:flex;justify-content:space-between;align-items:flex-start}
.ato-l{width:34%}.ato-r{width:58%}
.nagare4 .aka{margin-right:-8px}
.nagare4{border-left:2px solid #14202B}
.nagare4 li{position:relative;padding:0 0 30px 34px}
.nagare4 li:last-child{padding-bottom:0}
.nagare4 li:before{content:"";position:absolute;left:-9px;top:9px;width:16px;height:16px;border-radius:50%;background:#FFFFFF;border:2px solid #14202B}
.nagare4 li:first-child:before{border-color:#C8102E;background:#C8102E}
.nagare4 h3{font-size:22px;margin-bottom:2px}
.nagare4 .aka{font-size:27px;margin-bottom:4px}
/* 見本の切りかえ */
.mk-ue{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:26px}
.mk-ue .h2{margin-bottom:6px}
.mk{position:relative;margin-top:14px}
.mk-pc{width:75%;border:1px solid #14202B;border-top-width:12px;background:#14202B}
.mk-pc img{width:100%}
.mk-sp{position:absolute;right:0;bottom:-26px;width:24%;border:5px solid #14202B;border-radius:18px;overflow:hidden;background:#14202B}
.mk-sita{display:flex;justify-content:space-between;align-items:flex-start;width:69%;padding-top:16px}
.mk-sita p{font-size:16px;line-height:1.7}
.mk-sita p b{font-size:19px;display:block}
.mk-sita .yaji{flex:none;margin-left:20px}
.mihon-obi{padding:88px 0 108px}
/* 作る人 */
.hito{position:relative;overflow:hidden}
.hito-ph{height:600px;height:clamp(480px,48vw,760px);background:#101A26;position:relative;overflow:hidden}
.hito-ph img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 46%}
.hito-ph p{position:absolute;right:16px;top:12px;z-index:2;font-size:15px;line-height:1.5;color:#FFFFFF;background:#101A26;padding:2px 10px}
.hito-ph:after{content:"";position:absolute;left:0;right:0;bottom:0;height:30%;background:linear-gradient(180deg,rgba(16,26,38,0) 0%,rgba(16,26,38,.66) 58%,#101A26 100%)}
.hito-in{position:relative;z-index:2;margin-top:-26px;padding-bottom:112px;display:flex;justify-content:space-between;align-items:flex-start}
.hito-l{width:50%}.hito-r{width:42%;padding-top:18px}
.hito-l .h2{font-size:44px;font-size:clamp(28px,3.7vw,48px);line-height:1.4;margin-bottom:22px}
.hito-l p+p{margin-top:16px}
.kensa{border-top:2px solid #FFFFFF;padding-top:16px}
.kensa h3{font-size:20px;margin-bottom:6px}
.kensa li{border-bottom:1px solid #3A4857;padding:11px 0;line-height:1.6;font-size:16px;color:#C3CDD5}
.kensa li b{display:block;font-weight:500;font-size:18px;color:#FFFFFF}
.kensa p{font-size:16px;color:#C3CDD5;line-height:1.7;padding-top:14px}
/* 料金 */
.r-ue{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:34px}
.r-ue .h2{margin-bottom:8px}
.r3{display:flex;margin:0 -20px}
.r3 li{flex:1;margin:0 20px;border-top:2px solid #14202B;padding:22px 0 0}
.r3 .aka{font-size:26px;margin-bottom:16px}
.r3 h3{font-size:19px}
.r3 .gk{font-size:46px;font-weight:500;line-height:1.3;white-space:nowrap}
.r3 .gk small{font-size:19px;font-weight:400;margin-right:6px}
.r3 li>p:last-child{margin-top:8px}
/* ほかに */
.hoka-obi{padding-top:0}.hoka-obi .h2{margin-bottom:26px}
.hoka{display:flex;justify-content:space-between}
.hoka>div{width:48.2%}
.hoka-e{display:block;height:0;padding-top:56%;position:relative;overflow:hidden;margin-bottom:20px;background:#EDF1F3;border:1px solid #C9D2D8}
.hoka-e img{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:50% 0}
.hoka .h3{margin-bottom:6px}
@media (max-width:1199px){.h-ue h1{font-size:42px;font-size:clamp(36px,4.3vw,52px)}.h-r{width:310px}}
@media (max-width:1023px){.h-ue,.tm-in{display:block}.h-r{width:auto;margin:20px 0 0;padding:0}.h-r .lead{max-width:600px}.tm-l,.tm-r{width:auto}.h-ue h1{font-size:46px;font-size:clamp(34px,5.6vw,46px)}}
@media (max-width:767px){
 .hero{padding:4px 0 0}
 .ato-in,.mk-ue,.hito-in,.r-ue,.r3,.hoka{display:block}
 .ato-l,.ato-r,.hito-l,.hito-r,.hoka>div{width:auto}
 .h-ue h1 wbr{display:inline}
 .h-ue{padding-bottom:22px}.h-ue h1{font-size:31px;line-height:1.42;white-space:normal}
 .h-r{margin-top:12px}.h-r .lead{line-height:1.7;margin-bottom:10px}
 .nedan{margin-bottom:12px;font-size:15px}.nedan b{font-size:18px}
 .h-ph{height:auto}.h-ph img{height:auto}.h-ph p{font-size:13px;padding:2px 10px}
 .tm-obi{padding:40px 0 8px}.tm-l .rei{font-size:16px;margin-bottom:10px}
 .rei{font-size:16px;margin-bottom:8px}
 .hitokoto{flex-wrap:nowrap;margin:0 -8px 2px}.hitokoto button{flex:auto;font-size:15px;padding:8px 2px;min-height:44px;margin:0 6px 8px 0}.hitokoto button:last-child{margin-right:0}
 .nagare4 .aka{font-size:21px}
 .mise-waku{margin:0 -8px}.mise-ue{padding:3px 12px}.mise-hd{padding:7px 14px;font-size:16px}
 .mise-ph{height:118px}.mise-ph p{left:14px;bottom:10px;font-size:19px}
 .mise-osh{padding:11px 14px;min-height:50px;font-size:16px}.mise-osh b{margin-right:14px}
 .mise-me{padding:10px 8px 12px}.mise-me li{margin:0 4px;font-size:15px;letter-spacing:-.02em}.mise-me img{height:58px;margin-bottom:4px}.mise-me b{font-size:16px}
 .memo{font-size:18px;padding:2px 9px}#memo-0{left:auto;right:-62px;top:37px}#memo-0:before{left:20px;top:-12px;width:2px;height:11px}#memo-1{left:-2px;top:-66px}#memo-1:before{display:none}#memo-2{right:10px;top:10px}
 .maru svg{left:-8px;width:calc(100% + 16px);top:-6px;height:calc(100% + 12px)}
 .ato-r{margin-top:30px}
 .mk-ue .yaji{margin-top:8px}.mk-pc{width:100%}.mk{margin:14px 0 0}.mk-sp{position:relative;right:auto;bottom:auto;width:46%;margin:-22% 0 0 auto;border-width:4px;border-radius:14px}
 .mk-sita{display:block;width:49%;padding:0;margin-top:-56vw;min-height:56vw}.mk-sita .yaji{margin:8px 0 0}.mihon-obi{padding-bottom:72px}
 .hito-ph{height:300px;background-position:36% 40%}.hito-in{margin-top:-14px;padding-bottom:72px}.hito-l .h2{font-size:29px}.hito-r{margin-top:40px;padding-top:0}
 .r-ue{margin-bottom:22px}.r3{margin:0}.r3 li{margin:0 0 34px;padding-top:16px}.r3 .aka{font-size:23px;margin-bottom:8px}.r3 .gk{font-size:36px}
 .hoka>div+div{margin-top:34px}
}
@media (max-width:359px){#memo-0{right:-14px}.h-ue h1{font-size:27px}.hitokoto button{font-size:14px}.mise-hd span{display:none}.mise-me li{font-size:13px}}
'''
MARU = '<svg viewBox="0 0 200 50" preserveAspectRatio="none" aria-hidden="true"><path d="M30 6C70 -1 172 1 192 16C210 34 150 48 88 48C34 48 0 40 4 24C8 10 48 2 112 4"/></svg>'
TOP_BODY = '''<main id="main">
<section class="hero">
 <div class="wrap h-ue">
  <h1>お店のホームページ、<br>作ったあとも<br class="sp-only">引き受けます。</h1>
  <div class="h-r">
   <p class="lead">防府市でホームページを作っています。お休みも、値段も、写真も、LINEや電話でひと言もらえれば、こちらで直します。</p>
   <p class="nedan"><span class="nw">最初に{¥shoki}、</span><span class="nw"><b>毎月{¥mamoru_getsu}から</b>（税込）</span></p>
   <a class="btn btn-shu" href="{R}samples/">見本を見る</a>
  </div>
 </div>
 <div class="h-ph"><img src="{RR}img/top/tsukue-20261230-1280.jpg" srcset="{RR}img/top/tsukue-20261230-800.jpg 800w, {RR}img/top/tsukue-20261230-1280.jpg 1280w, {RR}img/top/tsukue-20261229.jpg 1920w" sizes="100vw" alt="机の上のパソコンとスマホに、喫茶店の見本のホームページが開いている" width="1920" height="1131" fetchpriority="high"><p>写真はイメージです</p></div>
</section>

<section class="tm-obi"><div class="wrap tm-in" id="tamesu">
 <div class="tm-l">
   <p class="rei">お店からの連絡の例です。押すと、下が変わります。<small>（どこにも送りません）</small></p>
   <div class="hitokoto"><button type="button" data-k="0">12日は休み</button><button type="button" data-k="1">ランチ900円に</button><button type="button" data-k="2">写真をかえて</button></div>
 </div>
 <div class="tm-r">
  <div class="mise-waku" id="mise">
   <div class="mise-ue"><span>架空のお店の見本</span><span id="mise-st" aria-hidden="true"></span></div>
   <div class="mise-hd">喫茶 こもれび<span>メニュー　お店のこと　地図</span></div>
   <div class="mise-ph" id="m-ph"><img src="{RR}img/top/mise-mado.jpg" alt="喫茶店の窓ぎわの席" width="1200" height="520" loading="lazy"><img class="ato" src="{RR}img/top/mise-akari.jpg" alt="" width="1200" height="520" loading="lazy"><p>朝のコーヒーから、<br>昼のひと休みまで。</p><span class="memo aka" id="memo-2" aria-hidden="true">写真をかえて</span></div>
   <div class="mise-osh"><b>お知らせ</b><span class="maru kaki" id="m-osh">''' + MARU + '''<span class="ji">焼き菓子がならびました</span><span class="memo aka on-memo" id="memo-0" aria-hidden="true">12日は休み</span></span></div>
   <ul class="mise-me"><li><img src="{RR}img/top/menu-morning.jpg" alt="" width="400" height="280" loading="lazy">モーニング<br><b>550円</b></li><li><img src="{RR}img/top/menu-lunch.jpg" alt="" width="400" height="280" loading="lazy">日替わりランチ<br><b class="maru" id="m-ran">''' + MARU + '''<span class="ji">850円</span><span class="memo aka" id="memo-1" aria-hidden="true">900円に</span></b></li><li><img src="{RR}img/top/menu-cake.jpg" alt="" width="400" height="280" loading="lazy">ケーキ<br><b>400円</b></li></ul>
  </div>
  <div class="joutai"><p id="joutai" role="status">赤い字が、お店からのひと言です。</p><button type="button" id="modosu" hidden>もとに戻す</button></div>
 </div>
</div></section>

<section class="obi" style="padding-top:56px"><div class="wrap ato-in">
 <div class="ato-l"><h2 class="h2">ひと言のあとは、<br>こちらの仕事です</h2><p class="lead">直し方を覚えたり、画面を開いたりする必要はありません。パソコンが苦手でも大丈夫です。</p></div>
 <ol class="ato-r nagare4">
  <li><p class="aka">「年末のお休みをのせて。写真も送るね」</p><p>LINE・電話・メールの、どれでも。写真はスマホで撮ったものでかまいません。</p></li>
  <li><h3>直す</h3><p>ご依頼には、原則3営業日以内に対応します。直す回数と料金は、<a href="#nedan">プランで違います</a>。</p></li>
  <li><h3>確かめる</h3><p>スマホとパソコンの両方の幅で見て、崩れていないかを確かめます。</p></li>
  <li><h3>お知らせする</h3><p>直したことを、お知らせします。</p></li>
 </ol>
</div></section>

<section class="obi usu mihon-obi" id="mihon"><div class="wrap">
 <div class="mk-ue"><div><h2 class="h2">デザインの見本</h2><p class="lead">どれも架空のお店です。業種を押すと、画面が変わります。</p></div><a class="yaji" href="{R}samples/">見本（%N_SAMPLES%種）を全部見る</a></div>
 <div id="mk-fuda">%FUDA%</div>
 <div class="mk"><div class="mk-pc"><img id="mk-pc" src="{RR}img/mihon/izakaya-pc-l.jpg" alt="居酒屋の見本（パソコンの画面）" width="1280" height="800"></div>
  <div class="mk-sp"><img id="mk-sp" src="{RR}img/mihon/izakaya-sp-l.jpg" alt="居酒屋の見本（スマホの画面）" width="390" height="780"></div>
  <div class="mk-sita"><p id="mk-tx" aria-live="polite"><b>居酒屋・和食</b>今日の魚と、店の灯りが主役。電話と地図は、押せばすぐ。</p><a class="yaji" id="mk-a" href="{RR}samples/izakaya/index.html">この見本を開く</a></div></div>
</div></section>

<section class="hito ura" id="hito">
 <div class="hito-ph"><img src="{RR}img/top/techo-20261230.jpg" alt="机の上のノートとペン、横にパソコン" width="1600" height="1067" loading="lazy"><p>写真はイメージです</p></div>
 <div class="wrap hito-in">
  <div class="hito-l"><h2 class="h2">工場で25年働いて、<br>この仕事を始めました。</h2>
   <p>新しい人に仕事を教え、日報や点検の記録を手で書いてきました。だから、むずかしい言葉は使いません。出す前には、必ず確かめます。</p>
   <p>最初のご相談から毎月の更新まで、同じ1人が担当します。確かめるための道具も、自分で作りました。</p>
   <a class="yaji" href="{R}nagare/#trust" style="margin-top:16px">任せる前に知っておいてほしいこと</a></div>
  <div class="hito-r"><div class="kensa"><h3>お店のサイトも、出す前にここを確かめます</h3>
   <ul><li><b>画面からはみ出さないか</b>スマホ・タブレット・パソコンの幅で</li><li><b>押した先が、ちゃんと開くか</b>ボタンもリンクも、1本ずつ</li><li><b>写真が抜けていないか</b>全部の写真を読みこんで</li><li><b>電話番号と料金が合っているか</b>元の表と見くらべて</li></ul>
   <p>このサイトでは、リンク%K_LINK%本と写真・絵%K_IMG%枚を確かめました（<span class="nw">%K_HI%</span>）。</p></div></div>
 </div>
</section>

<section class="obi" id="nedan"><div class="wrap">
 <div class="r-ue"><div><h2 class="h2">最初に{¥shoki}。あとは、毎月の分だけ</h2><p class="lead">毎月の分は、3つから選びます。どれも税込で、契約の縛りはありません。</p></div><a class="yaji" href="{R}ryokin/">料金をくわしく見る</a></div>
 <ul class="r3">
  <li><p class="aka">「たまに直せればいい」</p><h3>まもる</h3><p class="gk"><small>月</small>{¥mamoru_getsu}</p><p>差しかえは、その都度1回{¥koushin_tsuika}です。</p></li>
  <li><p class="aka">「月に2回は変えたい」</p><h3>そだてる</h3><p class="gk"><small>月</small>{¥sodateru_getsu}</p><p>差しかえは月2回まで込み。どんな言葉で何回見つけてもらえたかも、月1回見ます。</p></li>
  <li><p class="aka">「地図もまとめてお願い」</p><h3>まるごと</h3><p class="gk"><small>月</small>{¥marugoto_getsu}</p><p>差しかえは月4回まで込み。Googleマップの手入れと、月1回の報告もします。</p></li>
 </ul>
</div></section>

<section class="obi hoka-obi"><div class="wrap"><h2 class="h2">ほかに、頼めること</h2><div class="hoka">
 <div><a class="hoka-e" href="{R}dekiru/"><img src="{RR}img/top/logo-meishi.jpg" alt="名刺とロゴの見本（架空のお店）" width="1080" height="640" loading="lazy"></a><h3 class="h3">ロゴや名刺、ネット予約</h3><p>Googleマップの整備、チラシ・メニュー表、商品の販売も、あわせて頼めます。</p><a class="yaji" href="{R}dekiru/">できることを見る</a></div>
 <div><a class="hoka-e" href="{R}dekiru/#houjin"><img src="{RR}img/houjin-pc.jpg" alt="会社のホームページの見本（架空の会社）" width="1280" height="800" loading="lazy"></a><h3 class="h3">会社のホームページ</h3><p>事業・実績・採用など、ページの多いサイトも作ります。お知らせや実績は、社内で書き足せます。</p><a class="yaji" href="{R}dekiru/#houjin">会社の方はこちら</a></div>
</div></div></section>
</main>
'''
MK = [  # トップで切りかえる見本(名前, 札, 題, ひと言)。会社だけ別の画像と住所
    ('izakaya', '居酒屋', '居酒屋・和食', '今日の魚と、店の灯りが主役。電話と地図は、押せばすぐ。'),
    ('cafe', '喫茶店', '喫茶・カフェ', 'メニューと値段が、最初の画面からすぐ見つかる。'),
    ('reform', '工務店', '工務店・リフォーム', '頼める仕事と料金の目安を、写真といっしょに。'),
    ('hair', '美容室', '美容室', '店の空気が伝わる写真を大きく。予約の入口は迷わない所に。'),
]
TOP_JS = '''<script>
// 最初の画面:お店のひと言 → 赤い丸と書きこみ → その場所が直る。どこにも送らない。動きを減らす設定の人には、すぐ直った形を見せる
(function(){
  var box = document.getElementById('tamesu'); if (!box) return;
  var bs = box.querySelectorAll('.hitokoto button'), st = document.getElementById('joutai'), mod = document.getElementById('modosu');
  var ph = document.getElementById('m-ph'), osh = document.getElementById('m-osh'), ran = document.getElementById('m-ran');
  var memo = [document.getElementById('memo-0'), document.getElementById('memo-1'), document.getElementById('memo-2')];
  var MOTO = ['焼き菓子がならびました', '850円'], ATO = ['12日はお休みします', '900円'];
  var ITTA = ['お知らせを直しました。', 'ランチの値段を直しました。', '写真をかえました。'];
  var sizuka = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches, t1 = 0, t2 = 0, raf = 0;
  var saku = [osh, ran, null];
  function kami(t){ document.getElementById('mise-st').innerHTML = t; }  // 見本の画面の上の帯にも出す(スマホで下の知らせが見えないとき用)
  function ji(el, s){ el.querySelector('.ji').innerHTML = s; }
  function kesu(){ for (var i = 0; i < 3; i++) { memo[i].className = 'memo aka'; if (saku[i]) saku[i].className = 'maru'; bs[i].className = ''; } }
  function egaku(el){ // 丸を、ペンで書くように引く
    var p = el.querySelector('path'), n = 640, t0 = 0;
    if (window.cancelAnimationFrame) cancelAnimationFrame(raf);
    if (sizuka || !window.requestAnimationFrame) { p.style.strokeDasharray = 'none'; return; }
    p.style.strokeDasharray = n; p.style.strokeDashoffset = n;
    raf = requestAnimationFrame(function f(t){ if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 520); p.style.strokeDashoffset = n * (1 - k); if (k < 1) raf = requestAnimationFrame(f); else p.style.strokeDasharray = 'none'; });
  }
  function naosu(k){
    if (k === 2) ph.className = 'mise-ph kae';
    else { var j = saku[k].querySelector('.ji'); j.innerHTML = ATO[k]; j.className = 'ji naotta'; setTimeout(function(){ j.className = 'ji'; }, 1500); }
    memo[k].className = 'memo aka'; if (saku[k]) saku[k].className = 'maru';
    st.innerHTML = '<b>' + ITTA[k] + '</b> 本当のご依頼には、原則3営業日以内に対応します。'; mod.hidden = false; kami('直しました');
  }
  function osu(k){
    clearTimeout(t1); clearTimeout(t2); kesu(); bs[k].className = 'on';
    if (k === 2) ph.className = 'mise-ph'; else ji(saku[k], MOTO[k]);
    memo[k].className = 'memo aka on-memo'; if (saku[k]) { saku[k].className = 'maru kaki'; egaku(saku[k]); }
    st.innerHTML = 'ひと言が届きました。'; kami('ひと言が届きました');
    t1 = setTimeout(function(){ st.innerHTML = '直しています…'; kami('直しています…'); }, sizuka ? 0 : 800);
    t2 = setTimeout(function(){ naosu(k); }, sizuka ? 700 : 1700);
  }
  for (var i = 0; i < bs.length; i++) bs[i].onclick = (function(k){ return function(){ osu(k); }; })(i);
  mod.onclick = function(){ clearTimeout(t1); clearTimeout(t2); kesu(); ji(osh, MOTO[0]); ji(ran, MOTO[1]); ph.className = 'mise-ph'; osh.className = 'maru kaki'; memo[0].className = 'memo aka on-memo'; kami(''); st.innerHTML = '赤い字が、お店からのひと言です。'; mod.hidden = true; try { bs[0].focus({preventScroll: true}); } catch (e) {} };
})();
// 見本の切りかえ
(function(){
  var D = %MK%, box = document.getElementById('mk-fuda'); if (!box) return;
  var bs = box.getElementsByTagName('button'), pc = document.getElementById('mk-pc'), sp = document.getElementById('mk-sp'), tx = document.getElementById('mk-tx'), a = document.getElementById('mk-a');
  function f(k){ return function(){
    for (var i = 0; i < bs.length; i++) { bs[i].className = i === k ? 'fuda on' : 'fuda'; bs[i].setAttribute('aria-pressed', i === k ? 'true' : 'false'); }
    var d = D[k]; pc.src = d[0]; sp.src = d[1]; pc.alt = d[2] + 'の見本（パソコンの画面）'; sp.alt = d[2] + 'の見本（スマホの画面）';
    tx.innerHTML = '<b>' + d[2] + '</b>' + d[3]; a.href = d[4];
  }; }
  for (var i = 0; i < bs.length; i++) bs[i].onclick = f(i);
})();
</script>
'''


def make_top(m):
    import json
    rr = m.UP
    m.USED_IMG.update(['top/mise-mado.jpg', 'top/mise-akari.jpg', 'top/menu-morning.jpg', 'top/menu-lunch.jpg', 'top/menu-cake.jpg', 'top/tsukue-20261229.jpg', 'top/tsukue-20261230-800.jpg', 'top/tsukue-20261230-1280.jpg', 'top/techo-20261230.jpg', 'top/logo-meishi.jpg', 'houjin-pc.jpg', 'houjin-sp.jpg'])
    d, fuda = [], ''
    for i, (n, f, t, x) in enumerate(MK + [('', '会社', '会社のホームページ', '事業・実績・採用まで。お知らせと実績は、社内で書き足せる。')]):
        pc, sp = ('mihon/%s-pc-l.jpg' % n, 'mihon/%s-sp-l.jpg' % n) if n else ('houjin-pc.jpg', 'houjin-sp.jpg')
        m.USED_IMG.update((pc, sp))
        d.append([rr + 'img/' + pc, rr + 'img/' + sp, t, x, rr + 'samples/%s/index.html' % n if n else m.HOUJIN])
        fuda += '<button type="button" class="fuda%s" aria-pressed="%s">%s</button>' % (' on' if i == 0 else '', 'true' if i == 0 else 'false', f)
    m.page('top', 'お店のホームページ制作と更新｜Lift-Off（山口県防府市）', '山口県防府市で、お店のホームページを作り、作ったあとの更新まで引き受けます。お休みも値段も写真も、LINEや電話でひと言。最初に{¥shoki}、月{¥mamoru_getsu}から（税込）。',
           TOP_CSS, TOP_BODY.replace('%N_SAMPLES%', str(len(m.SL))).replace('%FUDA%', fuda), r='', obi='うちの店だと、どうなる？',
           js=TOP_JS.replace('%MK%', json.dumps(d, ensure_ascii=False)))


# ───────── 2. 見本 ─────────
SAMPLES_CSS = '''
.shibori{border-top:2px solid #14202B;padding:20px 0 12px;margin-bottom:28px}
.shibori .fuda{margin-bottom:10px}
.kensu{color:#4A5863;font-size:16px;margin-top:2px}
.betsu{border-top:2px solid #14202B;padding:44px 0 28px;margin-top:20px}
.betsu .lead{margin-bottom:30px}
.mihon.chiisai{margin:0 -12px}.mihon.chiisai li{width:25%;padding:0 12px 34px}
.mihon.iro li{width:16.666%}
.mihon.chiisai .mei{font-size:17px;margin-top:12px}
.mihon.iro .kumi{padding:0}.mihon.iro .sp{display:none}
.logo-meishi{border-top:2px solid #14202B;padding:28px 0 90px}
.logo-meishi .yaji{margin-right:36px}
@media (max-width:1023px){.mihon li{width:50%}.mihon.iro li{width:33.333%}}
@media (max-width:767px){
 .mihon,.mihon.chiisai{margin:0 -8px}.mihon li,.mihon.chiisai li,.mihon.iro li{width:50%;padding:0 8px 28px}
 .mihon:not(.iro) .kumi{padding:0}.mihon:not(.iro) .kumi .pc{display:none}.mihon:not(.iro) .kumi .sp{display:block;position:relative;width:100%;border-width:3px;border-radius:10px}
 .mihon .mei,.mihon.chiisai .mei{font-size:16px;margin-top:10px}
 .shibori{padding:16px 0 8px;margin-bottom:18px}.shibori .fuda{padding:9px 12px}
 .logo-meishi{padding-bottom:64px}.logo-meishi .yaji{display:block}
}
'''
SAMPLES_JS = '''<script>
(function(){
  var list = document.getElementById('mihon-list'), kensu = document.getElementById('kensu'), box = document.getElementById('shibori'); if (!list || !box) return;
  var bs = box.getElementsByTagName('button');
  function f(k){ return function(){
    var v = bs[k].getAttribute('data-v'), lis = list.getElementsByTagName('li'), n = 0, i, ok;
    for (i = 0; i < bs.length; i++) { bs[i].className = i === k ? 'fuda on' : 'fuda'; bs[i].setAttribute('aria-pressed', i === k ? 'true' : 'false'); }
    for (i = 0; i < lis.length; i++) { ok = !v || (' ' + lis[i].getAttribute('data-cat') + ' ').indexOf(' ' + v + ' ') >= 0; lis[i].className = ok ? '' : 'kakusu'; if (ok) n++; }
    kensu.innerHTML = (v ? bs[k].innerHTML + 'の見本 ' : '業種の見本 ') + n + '件';
    document.getElementById('kensu-2').style.display = v ? 'none' : '';
    for (i = 0; i < ato.length; i++) ato[i].style.display = v ? 'none' : '';
    try { sessionStorage.setItem('mihon', k); } catch (e) {}
  }; }
  var ato = document.querySelectorAll('.betsu'), mae = null;
  for (var i = 0; i < bs.length; i++) bs[i].onclick = f(i);
  // 見本を開いて戻ってきたら、選んだ業種のまま出す
  try { mae = sessionStorage.getItem('mihon'); } catch (e) {}
  if (mae && +mae > 0 && bs[+mae]) f(+mae)();
})();
</script>
'''


def make_samples(m):
    r = '../'
    main = ''.join(m.card(r, *x) for x in m.GYOSHU) + m.houjin_card(r)
    funiki = ''.join(m.card(r, *x) for x in m.FUNIKI)
    kinou = ''.join(m.card(r, *x) for x in m.KINOU)
    iro = ''.join(m.card(r, n, t.replace('色の組み合わせ：', ''), f) for n, t, f in m.IRO)
    fuda = ''.join('<button type="button" class="fuda%s" data-v="%s" aria-pressed="%s">%s</button>' % (' on' if not v else '', v, 'false' if v else 'true', t) for v, t in (
        ('', 'すべて'), ('food', '食べもの'), ('salon', '美容・サロン'), ('craft', '工事・車・住まい'), ('school', '教室・からだ'), ('kaisha', '会社')))
    body = '''<main id="main" class="wrap">
 <section class="atama"><p class="toi aka">うちみたいな店の見本、ある？</p><h1>業種から選べます。</h1>
 <p class="lead">押すと、その見本が開きます。スマホでもパソコンでも触れます。どれも架空のお店で、色・文字・写真はお店に合わせて変えられます。</p></section>
 <div class="shibori" id="shibori">%s<p class="kensu"><span id="kensu" aria-live="polite">業種の見本 %d件</span><span id="kensu-2">（この下の雰囲気や色の見本と合わせて32種と、会社の見本が1つ）</span></p></div>
 <ul class="mihon" id="mihon-list">%s</ul>
 <section class="betsu"><h2 class="h2">雰囲気の見本</h2><p class="lead">やわらかい・上品・元気など、雰囲気のちがいを見比べられます。</p><ul class="mihon">%s</ul></section>
 <section class="betsu"><h2 class="h2">動きや、商品ページの見本</h2><p class="lead">動きのある部品や、ネットで売るページを入れた見本です。</p><ul class="mihon chiisai">%s</ul></section>
 <section class="betsu"><h2 class="h2">色の見本</h2><p class="lead">同じ架空の造園屋さんを、6つの色で見比べられます。</p><ul class="mihon chiisai iro">%s</ul></section>
 <section class="logo-meishi"><a class="yaji" href="{RR}samples/logo/index.html">ロゴの見本（6つ）</a><a class="yaji" href="{RR}samples/card/index.html">名刺の見本（2つ）</a></section>
</main>
''' % (fuda, 1 + len(m.GYOSHU), main, funiki, kinou, iro)
    m.page('samples', '見本｜Lift-Off', '喫茶店・居酒屋・美容室・工務店など、業種ごとのホームページの見本です。どれも架空のお店です。',
           SAMPLES_CSS, body, obi='これの、ここだけ変えたい', js=SAMPLES_JS)


# ───────── 3. できること ─────────
DEKIRU_CSS = '''
.omo{border-top:2px solid #14202B}
.omo>li{display:flex;justify-content:space-between;align-items:center;padding:56px 0;border-bottom:1px solid #C9D2D8}
.omo>li:nth-child(even){flex-direction:row-reverse}
.omo-tx{width:42%}.omo-ph{width:52%}
.omo h2{font-size:29px;font-size:clamp(23px,2.6vw,32px);margin-bottom:10px}
.kensaku{border:1px solid #14202B;padding:30px 32px;background:#FFFFFF}
.kensaku .mado{border:1px solid #6A7985;border-radius:26px;padding:11px 22px;font-size:18px;margin-bottom:22px}
.kensaku .kk{border-top:1px solid #C9D2D8;padding:14px 0 0}
.kensaku .kk b{display:block;font-size:20px;color:#1A3E8C}
.kensaku .kk+.kk{margin-top:16px}
.maeato{border:1px solid #14202B;background:#FBF7F0;padding:26px 30px;font-size:20px;line-height:1.7;position:relative}
.maeato p{border-bottom:1px solid #E5D9C8;padding:14px 0;display:flex;justify-content:space-between;flex-wrap:wrap}
.maeato p:last-child{border:0}
.maeato s{text-decoration-color:#C8102E;text-decoration-thickness:2px;color:#5C4A3C;margin-right:12px}
.maeato .aka{font-size:25px}
.tasu{padding-top:88px}.tasu .hyo{margin-top:20px}
.tasu .hyo td:first-child{font-weight:500;font-size:19px;width:27%}
.tasu .hyo td:last-child{width:21%;text-align:right;padding-right:0}
.houjin{display:flex;justify-content:space-between;align-items:center}
.houjin-tx{width:40%}.houjin-ph{width:54%}
@media (max-width:767px){.omo>li{display:block;padding:36px 0}.omo-tx,.omo-ph{width:auto}.omo-ph{margin-top:22px}.kensaku{padding:20px 18px}.maeato{padding:12px 18px;font-size:18px}
 .tasu{padding-top:56px}.tasu .hyo tr{display:block;border-bottom:1px solid #C9D2D8;padding:16px 0}.tasu .hyo td,.tasu .hyo td:first-child,.tasu .hyo td:last-child{display:block;width:auto;border:0;padding:0;text-align:left}
 .houjin{display:block}.houjin-tx,.houjin-ph{width:auto}.houjin-ph{margin-top:28px}}
'''
TASU = [
    ('問い合わせフォーム', 'お客さまが送った内容は、お店のメールに直接届きます。', '月{¥form_kanri}'),
    ('ネット予約', 'お客さまはスマホで空いている時間を選んで予約。お店は営業日をスマホで入れるだけ。予約が入ると、両方にメールが届きます。RESERVA や Googleカレンダーをつなぐこともできます。<a href="%DEMO%" target="_blank" rel="noopener">デモを試す（架空のお店）</a>', '初期 {¥yoyaku_shoki}〜<br>＋月 {¥yoyaku_getsu}'),
    ('Googleマップの整備', 'お店の説明・写真・営業時間・予約のリンクなど、最初の整備をします。', '{¥gmap_keiyaku}〜'),
    ('地図をまかせる', 'お知らせの投稿・口コミへの返事の下書き・数字のお知らせを、毎月続けます。まるごとプランには込みです。', '月 {¥map_getsu}'),
    ('ネットで売る', '商品を5点まで載せて、「購入する」ボタンから Square でお支払いいただけます。特定商取引法の表示もこちらで用意します。<a href="{RR}samples/shop/index.html">見本を見る</a>', '{¥shohin_keiyaku}〜'),
    ('営業日の表', '定休日や臨時のお休みを入れた「○月の営業日」の表を、A4の印刷用データでお作りします。', '最初の作成 {¥eigyoubi_hyo}'),
    ('ロゴ・名刺・チラシ・メニュー表', 'ホームページと同じ色・言葉でそろえて作ります。印刷用のデータでお渡しします。', ''),
]


def make_dekiru(m):
    r = '../'
    tasu = ''.join('<tr><td>%s</td><td class="bun">%s</td><td class="bun">%s</td></tr>' % x for x in TASU).replace('%DEMO%', m.DEMO)
    body = '''<main id="main">
 <div class="wrap">
 <section class="atama"><p class="toi aka">作ったあとは、だれが直すの？</p><h1>作るのも、直すのも、<br>こちらでします。</h1>
 <p class="lead">ホームページ係を一人雇うかわりに、外から手伝う形です。</p></section>
 <ul class="omo">
  <li><div class="omo-tx"><h2>作る</h2><p>お店の雰囲気に合わせてデザインします。スマホで見やすく、電話や予約にすぐつながる作りにします。電話・LINEの予約ボタンは、ページの上・中ほど・いちばん下に置きます。</p><a class="yaji" href="{R}samples/">見本を見る</a></div><div class="omo-ph">%s</div></li>
  <li><div class="omo-tx"><h2>見つけてもらう準備をする</h2><p>独自ドメイン（お店だけの住所）、Googleの検索に登録する設定、お店の地図をサイトに載せるなど、公開時の基本の設定はひととおり行います。検索での順位はお約束できません。</p></div>
   <div class="omo-ph"><div class="kensaku" role="img" aria-label="検索の画面の例。架空のお店の名前で探している"><p class="mado">喫茶 こもれび</p><div class="kk"><b>喫茶 こもれび</b>朝のコーヒーから、昼のひと休みまで。</div><div class="kk"><b>メニューと値段</b>モーニング 550円／日替わりランチ 900円</div></div><span class="kumi-cap">検索の画面の例（架空のお店）</span></div></li>
  <li><div class="omo-tx"><h2>直す・更新する</h2><p>営業日やメニュー、写真の入れ替えは、ひと言もらえればこちらで直します。ご依頼には、原則3営業日以内に対応します。</p><a class="yaji" href="{R}ryokin/">プランごとの回数を見る</a></div>
   <div class="omo-ph"><div class="maeato"><p><span>お知らせ</span><span><s>焼き菓子がならびました</s><span class="aka">12日は休み</span></span></p><p><span>日替わりランチ</span><span><s>850円</s><span class="aka">900円</span></span></p><p><span>ケーキ</span><span><s>400円</s><span class="aka">4月まで</span></span></p></div><span class="kumi-cap">赤い字が、お店からのひと言（架空のお店の例）</span></div></li>
 </ul>
 <section class="tasu" style="padding-bottom:104px"><h2 class="h2">必要なら、足せるもの</h2><p class="lead">ご契約のお店の、税込の料金です。くわしくは<a href="{R}ryokin/#option">料金の表</a>にあります。</p><table class="hyo"><tbody>%s</tbody></table></section>
 </div>
 <section class="obi usu" id="houjin"><div class="wrap houjin">
   <div class="houjin-tx"><h2 class="h2">会社のホームページも<br>作れます</h2><p class="lead">会社案内・事業・実績・採用など、ページの多い会社のホームページも作れます。お知らせや実績は、管理画面から社内で書き足せます。料金はお問い合わせください。</p><a class="yaji" href="%s" target="_blank" rel="noopener">会社の見本を開く（架空の会社）</a></div>
   <div class="houjin-ph">%s</div>
 </div></section>
</main>
''' % (m.kumi(r, 'mihon/bakery-pc.jpg', 'mihon/bakery-sp.jpg', 'パン屋の見本の画面', 'パン屋の見本（架空のお店）'), tasu,
       m.HOUJIN, m.kumi(r, 'houjin-pc.jpg', 'houjin-sp.jpg', '会社の見本の画面', '会社の見本（架空の会社）'))
    m.page('dekiru', 'ホームページ制作でできること｜防府市のLift-Off', 'お店のホームページを作る、見つけてもらう準備をする、作ったあとも直す。ネット予約やGoogleマップの整備も足せます。',
           DEKIRU_CSS, body, obi='こんなことも頼める？')


# ───────── 4. 料金 ─────────
RYOKIN_CSS = '''
.tobu{margin-top:12px}.tobu a{margin-right:28px}
.shoki{display:flex;align-items:center;border-top:2px solid #14202B;border-bottom:2px solid #14202B;padding:24px 0;margin-bottom:56px}
.shoki .k{flex:none}.shoki .k small{display:block;font-size:16px}.shoki .k b{font-size:36px;line-height:1.3}
.shoki .tasu-m{flex:none;font-size:34px;margin:0 38px}
.shoki p.s{flex:1;margin-left:44px;font-size:16px;line-height:1.75}
.quiz{background:#EDF1F3;padding:26px 30px 18px;margin-bottom:44px}
.quiz h2{font-size:21px;margin-bottom:10px}
.quiz li{display:flex;align-items:center;flex-wrap:wrap}.quiz li>span:first-child{width:21em}
.quiz .ch label{margin:4px 0 8px 8px}
.quiz-out{min-height:32px;margin-top:6px}
.kurabe{width:100%;border-collapse:collapse;table-layout:fixed;line-height:1.65}
.kurabe th,.kurabe td{text-align:left;vertical-align:top;padding:16px 18px;border-bottom:1px solid #C9D2D8;font-weight:400}
.kurabe tbody th{width:21%;color:#33424E;font-size:16px;padding-left:0}
.kurabe tbody th small{display:block;font-size:15px;line-height:1.5}
.kurabe #total td{font-weight:500}
.kurabe thead td{width:21%}
.kurabe thead th{border-bottom:2px solid #14202B;padding-bottom:20px}
.kurabe thead b{display:block;font-size:25px}
.kurabe thead .osu{display:inline-block;font-size:15px;border:1px solid #14202B;padding:0 8px;margin-left:10px;vertical-align:4px;font-weight:400}
.kurabe thead .gk{display:block;font-size:35px;font-weight:500;line-height:1.35;white-space:nowrap;letter-spacing:0}
.kurabe thead .gk small{font-size:17px;font-weight:400;margin-right:4px}
.kurabe thead .mk{display:block;font-size:16px;color:#4A5863;line-height:1.6;margin-top:4px}
.kurabe .au{background:#FFF9E0;box-shadow:inset 3px 0 0 #C8102E,inset -3px 0 0 #C8102E}
.kurabe thead .au{box-shadow:inset 3px 0 0 #C8102E,inset -3px 0 0 #C8102E,inset 0 3px 0 #C8102E}
.kurabe tr:last-child .au{box-shadow:inset 3px 0 0 #C8102E,inset -3px 0 0 #C8102E,inset 0 -3px 0 #C8102E}
.kaisha-g{display:flex;justify-content:space-between;align-items:center;padding:24px 0;border-bottom:1px solid #C9D2D8}
.kaisha-g .yaji{flex:none;margin-left:24px}
.chuui{margin-top:26px}.chuui li{display:flex;padding:7px 0;line-height:1.7;font-size:16px}.chuui b{flex:none;width:15em;font-weight:500}
@media (max-width:767px){.chuui li{display:block}.chuui b{display:block;width:auto}}
.bu{padding-top:88px}
.futari .h2{font-size:26px}
.futari{display:flex;justify-content:space-between}.futari>div{width:47%}
.fukumu li{padding:11px 0 11px 28px;border-bottom:1px solid #C9D2D8;position:relative}
.fukumu li:before{content:"";position:absolute;left:4px;top:20px;width:13px;height:7px;border-left:2px solid #14202B;border-bottom:2px solid #14202B;-webkit-transform:rotate(-45deg);transform:rotate(-45deg)}
.bu .chiisa{margin-top:14px}
#option .hyo td:first-child{width:56%}
.ryokin-end{padding-bottom:104px}.ko{width:24%;white-space:nowrap}
.yoko-kin thead th{white-space:nowrap}
@media (max-width:767px){
 .shoki{flex-wrap:wrap;padding:18px 0;margin-bottom:36px}.shoki .k b{font-size:26px}.shoki .k small{font-size:15px}.shoki .tasu-m{font-size:24px;margin:14px 14px 0}.shoki p.s{flex:none;width:100%;margin:12px 0 0}
 .quiz{padding:20px 16px 12px;margin:0 0 32px}.quiz li{display:block;margin-bottom:8px}.quiz .ch{display:block}.quiz .ch label{margin:6px 5px 4px 0}.quiz .ch input+span{padding:11px 10px;font-size:15px}
 .kurabe,.kurabe tbody,.kurabe thead,.kurabe tr{display:block}
 .kurabe tr{display:flex;flex-wrap:wrap;border-bottom:1px solid #C9D2D8}
 .kurabe thead td{display:none}.kurabe thead{position:-webkit-sticky;position:sticky;top:0;z-index:3;background:#FFFFFF}
 .kurabe thead tr{border-bottom:2px solid #14202B}
 .kurabe thead th,.kurabe tbody td{width:33.333%;border:0;padding:10px 6px;font-size:15px;line-height:1.55}
 .kurabe tbody th{width:100%;border:0;padding:12px 0 0;font-size:15px}
 .kurabe thead th{position:relative}.kurabe thead tr{padding-top:22px}.kurabe thead b{font-size:18px}.kurabe thead .osu{position:absolute;left:6px;top:-17px;margin:0;font-size:14px;line-height:22px;padding:0 6px}.kurabe thead .gk{font-size:19px}.kurabe thead .gk small{font-size:14px;margin-right:2px}.kurabe thead .mk{display:none}
 .kaisha-g{display:block}.kaisha-g .yaji{margin:6px 0 0}
 .bu{padding-top:60px}.futari{display:block}.futari>div{width:auto}.futari>div+div{margin-top:52px}
 #option .hyo thead{display:none}#option .hyo tr{display:flex;flex-wrap:wrap;border-bottom:1px solid #C9D2D8;padding:14px 0}
 #option .hyo td{border:0;padding:0}#option .hyo td:first-child{width:100%;padding-bottom:4px}
 #option .hyo td.kin{width:50%;text-align:left}#option .hyo td.kin:before{content:attr(data-na);display:block;font-size:15px;color:#4A5863}
 .ryokin-end{padding-bottom:72px}.ko{width:32%}
}
'''
RYOKIN_JS = '''<script>
// どれが合う？:足りる組み合わせを出し、もっと安い組み方があればそれも書く(高い方へ寄せない・2026/12/29 段6で直した)。表の列に印
(function(){
  var q = document.getElementById('quiz'), out = document.getElementById('quiz-out'), hyo = document.getElementById('kurabe'); if (!q || !hyo) return;
  var KOTAE = { // 差しかえの回数 + 地図 → [列, 文]
    '0no': [0, '<b>まもる 月{¥mamoru_getsu}</b>で足ります。直すときだけ、1回{¥koushin_tsuika}です。1年の合計は{¥mamoru_1nen}（最初の分も足して・差しかえは別）。'],
    '0yes': [0, '<b>まもる ＋ 地図をまかせる</b>で足ります。あわせて月{¥_mamoru_map}です。1年の合計は{¥_mamoru_map_1nen}（最初の分も足して・差しかえは別）。'],
    '2no': [1, '<b>そだてる 月{¥sodateru_getsu}</b>で足ります。1年の合計は{¥sodateru_1nen}（最初の分も足して）。'],
    '2yes': [1, '<b>そだてる ＋ 地図をまかせる</b>で足ります。あわせて月{¥_sodateru_map}です。1年の合計は{¥_sodateru_map_1nen}（最初の分も足して）。'],
    '4no': [1, '<b>そだてる 月{¥sodateru_getsu}</b>に、3回目から1回{¥koushin_tsuika}を足す形が合いそうです。'],
    '4yes': [2, '<b>まるごと 月{¥marugoto_getsu}</b>が合いそうです。差しかえ月4回・地図・月1回の報告まで入って、1年の合計は{¥marugoto_1nen}（最初の分も足して）。報告がいらず月3回までなら、そだてる ＋ 地図をまかせる ＋ 1回分で、月{¥_sodateru_map_3kai}の方が安くなります。']
  };
  function val(n){ var el = q.querySelector('input[name=' + n + ']:checked'); return el ? el.value : null; }
  function mark(k){ var rows = hyo.rows, i, j, c; for (i = 0; i < rows.length; i++) { c = rows[i].cells; for (j = 1; j < 4; j++) if (c[j]) c[j].className = j === k + 1 ? 'au' : ''; } }
  q.addEventListener('change', function(){
    var a = val('q1'), b = val('q2');
    if (!a || !b) { out.textContent = 'もう1つ選んでください。'; mark(-1); return; }
    var x = KOTAE[a + b]; mark(x[0]); out.innerHTML = x[1] + ' 目安なので、相談で一緒に決めます。';
  });
})();
</script>'''
OPTION = [  # 内容, 通常, ご契約のお店, 説明
    ('ロゴ', '{¥logo_tsujo}〜', '{¥logo_keiyaku}〜', '「メインのロゴ」と「小さい場所用」の2つで1組。看板や印刷にも使えるデータでお渡しします。'),
    ('名刺', '{¥meishi_tsujo}〜', '{¥meishi_keiyaku}〜', '印刷用のデータでお渡しします。印刷代は実費でお店のご負担です（チラシ・メニュー表も同じ）。'),
    ('チラシ（A4片面）', '{¥chirashi_tsujo}〜', '{¥chirashi_keiyaku}〜', ''),
    ('メニュー表（A4片面・アレルギー一覧つき）', '{¥menu_tsujo}〜', '{¥menu_keiyaku}〜', '卵・乳・小麦など、表示が義務になっているアレルギーの一覧をつけます。中身はお店に確かめていただいてから仕上げます。料理や値段の入れかえは、更新1回（{¥koushin_tsuika}）でお受けします。'),
    ('Googleマップの最初の整備', '{¥gmap_tsujo}〜', '{¥gmap_keiyaku}〜', '口コミをお願いするQRカードのデータ込み。カードだけのご依頼はお受けしていません。'),
    ('ホームページの動きの演出（1か所）', '—', '{¥ugoki_keiyaku}〜', 'お店のロゴや絵に合わせたオリジナルの動き（例：♡が光る）です。ふつうの動き（ふわっと表示されるなど）は初期費用に含みます。'),
    ('商品ページの追加（1ページ・商品5点まで）', '—', '{¥shohin_keiyaku}〜', '「購入する」ボタンと特定商取引法の表示のページ込み。商品の追加・入れかえは更新1回です。6点以上や、配送・在庫の管理が要るときは、作る前に金額をお伝えします。'),
    ('ネット予約（予約カレンダー）', '—', '初期 {¥yoyaku_shoki}〜<br>＋月 {¥yoyaku_getsu}', 'お客さまが空いている時間を選んで予約できるページです。予約が入ると、お客さまとお店にメールが届きます（お店のGmail から送ります）。'),
    ('お問い合わせフォームの管理（ご希望のお店）', '—', '月{¥form_kanri}', 'フォームを付けるお店だけの月額です。毎月の月額と一緒にご請求します。'),
]


def make_ryokin(m):
    opt = ''.join('<tr><td>%s%s</td><td class="kin" data-na="通常">%s</td><td class="kin" data-na="ご契約のお店">%s</td></tr>' % (
        a, '<small>%s</small>' % d if d else '', b, c) for a, b, c, d in OPTION)
    body = '''<main id="main" class="wrap">
 <section class="atama"><p class="toi aka">結局、いくらかかるの？</p><h1>最初に1回と、<br class="sp-only">毎月の分です。</h1>
 <p class="lead">お店のホームページの料金です。すべて税込で、契約の縛りはありません。</p><p class="tobu"><a class="yaji" href="#option">ロゴ・チラシ・ネット予約など</a><a class="yaji" href="#price-houjin">会社のホームページ</a></p></section>
 <div class="shoki"><p class="k"><small>最初に1回</small><b>{¥shoki}</b></p><span class="tasu-m" aria-label="足す">＋</span><p class="k"><small>毎月（下の3つから）</small><b>{¥mamoru_getsu}から</b></p>
  <p class="s">ほかに、ドメイン（ホームページの住所）の代金が年{¥domain_nen}前後〜。お店からドメインの会社へ直接お支払いいただきます。お問い合わせフォームを付けるお店だけ、「フォームの管理」月{¥form_kanri}が加わります。</p></div>
 <div class="quiz" id="quiz"><h2>どれが合うか、2つ選ぶと分かります</h2>
  <ul><li><span>写真や文の差しかえは、月に何回くらい？</span><span class="ch"><label><input type="radio" name="q1" value="0"><span>ほとんどない</span></label><label><input type="radio" name="q1" value="2"><span>月2回くらい</span></label><label><input type="radio" name="q1" value="4"><span>月3回以上</span></label></span></li>
   <li><span>Googleマップの投稿も任せたい？</span><span class="ch"><label><input type="radio" name="q2" value="yes"><span>はい</span></label><label><input type="radio" name="q2" value="no"><span>いいえ</span></label></span></li></ul>
  <p class="quiz-out" id="quiz-out" aria-live="polite">2つ選ぶと、ここに出ます。</p></div>
 <table class="kurabe" id="kurabe"><thead><tr><td></td>
   <th scope="col"><b id="price-mamoru">まもる</b><span class="gk"><small>月</small>{¥mamoru_getsu}</span></th>
   <th scope="col"><b id="price-sodateru">そだてる<span class="osu">おすすめ</span></b><span class="gk"><small>月</small>{¥sodateru_getsu}</span></th>
   <th scope="col"><b id="price-marugoto">まるごと</b><span class="gk"><small>月</small>{¥marugoto_getsu}</span></th></tr></thead>
  <tbody>
   <tr><th scope="row">こんなお店に</th><td>直すことが少ない</td><td>ときどき直したい</td><td>地図も報告も、まとめて任せたい</td></tr>
   <tr><th scope="row">差しかえ（写真や文を直す）</th><td>その都度<br>1回 {¥koushin_tsuika}</td><td>月2回まで込み</td><td>月4回まで込み</td></tr>
   <tr><th scope="row">検索の確認<small>どんな言葉で、何回見つけてもらえたか</small></th><td>なし</td><td>月1回</td><td>月1回</td></tr>
   <tr><th scope="row">Googleマップ</th><td>足せます<br>月{¥map_getsu}</td><td>足せます<br>月{¥map_getsu}</td><td>込み</td></tr>
   <tr><th scope="row">報告</th><td>—</td><td>—</td><td>月1回、まとめてお知らせ</td></tr>
   <tr><th scope="row">1年の合計<br class="pc-only">（最初の分も足して）</th><td>{¥mamoru_1nen}</td><td>{¥sodateru_1nen}</td><td>{¥marugoto_1nen}</td></tr>
   <tr id="total"><th scope="row">2年の合計</th><td>{¥mamoru_2nen}</td><td>{¥sodateru_2nen}</td><td>{¥marugoto_2nen}</td></tr>
  </tbody></table>
 <ul class="chuui">
  <li><b>合計に入らないもの</b>ドメインの代金・フォームの管理・回数をこえた差しかえ</li>
  <li><b>サイトの形</b>どのプランも、スマホで見やすい縦長の1ページ（お知らせ・ブログ、仕事の例のページ込み）</li>
  <li><b>まるごとのGoogleマップ</b>投稿が月4回・口コミへの返事の下書き・数字のお知らせまで込み</li>
  <li><b>お約束できないこと</b>検索や地図での順位と、お客さまの数。見つけてもらいやすくする手入れをします</li>
 </ul>
 <div class="kaisha-g" id="price-houjin"><p><b>会社のホームページ</b><br>会社案内・事業・実績・採用など。お知らせや実績は、管理画面から社内で書き足せます。料金はお問い合わせください。</p><a class="yaji" href="{R}dekiru/#houjin">会社の見本を見る</a></div>

 <section class="bu"><div class="futari">
  <div id="incl"><h2 class="h2">最初の{¥shoki}に入っているもの</h2>
   <ul class="fukumu"><li>デザイン・文章の整え・ページづくり</li><li>スマホ・パソコンの両方で見やすく</li><li>お知らせ・ブログと、仕事の例を載せる場所</li><li>独自ドメインの取得と設定</li><li>Googleの検索に登録する設定</li><li>お店の地図をサイトに載せる</li><li>お問い合わせフォームの設置（付けるお店だけ）</li></ul>
   <p class="chiisa">公開したあとに作りや仕様を変えるときは、別にお見積もりします。ネット予約（RESERVA など）のつなぎこみもご相談ください。</p></div>
  <div><div id="tsuika"><h2 class="h2">追加でお願いする場合</h2>
   <table class="hyo"><tbody><tr><td>差しかえ<small>まもる・回数をこえた分。1回のご依頼（LINEなら1通分）でまとめていただいた変更を「1回」と数えます</small></td><td class="kin">1回 {¥koushin_tsuika}</td></tr><tr><td>地図をまかせる<small>お知らせの投稿・口コミへの返事の下書き・数字のお知らせ。まもる・そだてるに足せます</small></td><td class="kin">月 {¥map_getsu}<small>1か月だけ {¥map_ikkagetsu}</small></td></tr><tr><td>ページの追加</td><td class="kin">1ページ {¥page_tsuika}</td></tr><tr><td>毎月の営業日の表<small>以後は月ごとに更新1回（{¥koushin_tsuika}）</small></td><td class="kin">{¥eigyoubi_hyo}<small>最初の作成</small></td></tr></tbody></table>
   <p class="chiisa">ページの作り直しや新しい項目の追加など大きな変更は、別にご相談させてください。</p></div></div>
 </div></section>

 <section class="bu" id="option"><h2 class="h2">ロゴ・名刺・チラシなど</h2>
  <p class="lead">ホームページと同じロゴ・色・言葉でそろえて作ります。「—」は、ホームページをご契約のお店だけのメニューです。</p>
  <table class="hyo yoko-kin" style="margin-top:22px"><thead><tr><th>内容</th><th class="kin">通常</th><th class="kin">ご契約のお店</th></tr></thead><tbody>%s</tbody></table>
  <p class="chiisa">どれも直しは2回まで含みます。両面にするときや、載せるものが多いとき、写真の撮影がいるときは、作る前に金額をお伝えします。</p></section>

 <section class="bu ryokin-end" id="pay"><h2 class="h2">お支払い</h2>
  <table class="hyo"><tbody><tr><td class="ko">最初の費用</td><td>公開のときにご請求します</td></tr><tr><td>毎月の分</td><td>公開の翌月分から、毎月末までにお振込みください</td></tr><tr><td>方法</td><td>お振込み（振込手数料はお店のご負担です）</td></tr><tr><td>請求書</td><td>インボイス（適格請求書）に対応しています</td></tr></tbody></table>
  <p class="chiisa">紹介料などの仕組みはありません。</p></section>
</main>
''' % opt
    m.page('ryokin', 'ホームページ制作の料金｜防府市のLift-Off', '料金はすべて税込。最初に{¥shoki}、毎月は まもる {¥mamoru_getsu}・そだてる {¥sodateru_getsu}・まるごと {¥marugoto_getsu}。契約の縛りなし。',
           RYOKIN_CSS, body, obi='うちだと、どれになる？', js=RYOKIN_JS)


# ───────── 5. 流れと質問 ─────────
NAGARE_CSS = '''
.tobu{margin-top:18px}.tobu a{margin-right:28px}
.st{border-top:2px solid #14202B}
.st li{display:flex;border-bottom:1px solid #C9D2D8;padding:22px 0;align-items:flex-start}
.st .itsu{flex:none;width:21%;padding-right:16px;color:#4A5863;font-size:16px;line-height:1.7;padding-top:4px}
.st h2{flex:none;width:30%;font-size:23px}
.st p{flex:1}
.st li.au{background:#EDF1F3;margin:0 -24px;padding-left:24px;padding-right:24px}
.qa-wrap{display:flex;justify-content:space-between;align-items:flex-start}
.qa-h{width:30%}.qa-b{width:64%}
.qa h3{font-size:16px;font-weight:400;color:#4A5863;border-bottom:2px solid #14202B;padding:36px 0 8px}
.qa h3:first-child{padding-top:0}
.maeni{display:flex;flex-wrap:wrap;justify-content:space-between;margin-top:36px}
.maeni>div{width:47%;border-top:2px solid #14202B;padding:22px 0 48px}
.maeni li{border-bottom:1px solid #C9D2D8;padding:11px 0}
.maeni li b{margin-right:10px}
.maeni h4{font-size:17px;font-weight:500;margin-top:20px}
.maeni .kotoba{font-size:19px;line-height:2}
.onaji{display:flex;margin:24px -18px 0}
.onaji li{flex:1;margin:0 18px;border-top:2px solid #14202B;padding-top:16px}
.onaji h4{font-size:19px;font-weight:500;margin-bottom:4px}
@media (max-width:767px){.tobu a{display:block}.st li{display:block;padding:18px 0}.st li.au{margin:0 -20px;padding-left:20px;padding-right:20px}.st .itsu,.st h2{width:auto}.st .itsu{font-size:15px;padding:0}.st h2{font-size:21px;margin-bottom:2px}
 .qa-wrap,.maeni,.onaji{display:block}.qa-h,.qa-b,.maeni>div{width:auto}.qa-b{margin-top:24px}.maeni>div{padding-bottom:36px}.onaji{margin:20px 0 0}.onaji li{margin:0 0 24px}}
'''
STEPS = [
    ('まず', 'お問い合わせ', 'フォーム・電話・メールから。選んで送るだけでも大丈夫です。', ''),
    ('お会いして 1回目', '内容を決める', 'ご都合のよい場所で、載せたい内容やお好みのデザインをお聞きします。写真はお店で撮っていただきます（撮り方はお伝えします）。', 'au'),
    ('LINEや電話で', '見本を作って確認', 'スマホで見られる見本をお送りします。気になるところをお伝えください。', ''),
    ('お会いして 2回目', '名義の手続き', 'ドメインやGoogleマップ、ネット予約など、お店の名義で作るものを一緒に作ります。', 'au'),
    ('写真と内容がそろって<br>2〜3週間', '公開', 'Googleへの登録などの設定をして、ネットに公開します。', ''),
    ('ずっと続きます', '毎月の更新', '公開後も、変えたいことはひと言もらえれば、こちらで直します。', ''),
]
FAQ = [
    ('はじめる前に', [
        ('パソコンが使えなくても大丈夫ですか？', '大丈夫です。更新のご依頼はLINEや電話でひと言いただくだけで、作業はこちらで行います。'),
        ('どのくらいでできあがりますか？', '写真や載せる内容がそろってから公開まで、目安は2〜3週間です。見本を見ていただいてからの直しの回数などで前後します。'),
        ('写真がありません。撮ってもらえますか？', 'こちらでの撮影はしていませんが、スマホで撮った写真でも使えます。「横向きで多めに」など、撮り方のコツをお伝えします。'),
        ('すでにホームページがあります。作り直しもできますか？', 'できます。今のサイトの状態を見てからご提案しますので、まずはご相談ください。'),
        ('防府市以外でもお願いできますか？', '防府市を中心に、近くの地域もご相談ください。打ち合わせにうかがえる範囲かどうかをお伝えします。'),
        ('作ったお店のホームページを見せてもらえますか？', '実際にお作りしたお店のホームページは、打ち合わせのときにお見せします。'),
    ]),
    ('お金と契約のこと', [
        ('途中でプランを変えられますか？', '変えられます。お申し出の翌月分から切りかわります。変える前に、金額をお伝えします。'),
        ('ドメイン代はいくらですか？', '年{¥domain_nen}前後からです（.com や .jp など、種類で変わります）。お店の名義で取り、ドメインの会社へお店から直接お支払いいただきます。取る手続きは、2回目の打ち合わせで一緒にします。更新の時期が近づいたら、こちらからお知らせします。'),
        ('支払いはどうすればいいですか？', '初期費用は公開のときにご請求します。月額は公開の翌月分から、毎月末までにお振込みください。振込手数料はお店のご負担です。'),
        ('やめるときはどうなりますか？', 'サイトのデータをすべてお渡しします。ドメイン（ホームページの住所）もお店の名義なので、そのまま使い続けられます（ドメイン代は、はじめからお店のお支払いです）。'),
    ]),
    ('あわせて頼めること', [
        ('Googleマップのお店情報も整えてもらえますか？', 'できます。説明文・写真・営業時間などの最初の整備は別料金で、ホームページをご契約のお店は{¥gmap_keiyaku}〜（通常{¥gmap_tsujo}〜・口コミQRカード込み）です。そのあとのお知らせの投稿・口コミへの返信文の下書き・数字のお知らせは「地図をまかせる」（月{¥map_getsu}・1か月だけなら{¥map_ikkagetsu}）で、まるごとプランには込みです（投稿は月4回）。順位はお約束できません。'),
        ('ロゴや名刺、チラシも作ってもらえますか？', 'できます。料金は<a href="{R}ryokin/#option">料金の表</a>をご覧ください（ホームページをご契約のお店は割引があります）。メニュー表も作れます。ロゴはいくつか案をお見せして、選んでいただいてから仕上げます。'),
        ('ネットで商品を売れますか？', 'できます。商品ページ1ページ・商品5点までで{¥shohin_keiyaku}〜（ホームページをご契約のお店）です。支払いはSquare のしくみで、手数料はお店からSquare へお支払いいただきます。売る物や点数をうかがって、作る前に金額をお伝えします。'),
        ('ネット予約もつけられますか？', 'つけられます。お客さまがスマホで空いている時間を選んで予約できるページを足します。お店は営業日をスマホで入れるだけです。料金は<a href="{R}ryokin/#option">料金の表</a>をご覧ください。<a href="%DEMO%" target="_blank" rel="noopener">架空のお店のデモ</a>で試せます。'),
    ]),
]


def make_nagare(m):
    steps = ''.join('<li%s><span class="itsu">%s</span><h2>%s</h2><p>%s</p></li>' % (' class="au"' if c else '', a, b, p) for a, b, p, c in STEPS)
    qa = ''.join('<h3>%s</h3>' % h + ''.join('<details><summary>%s</summary><p class="kotae bun">%s</p></details>' % q for q in qs) for h, qs in FAQ).replace('%DEMO%', m.DEMO)
    body = '''<main id="main">
 <div class="wrap">
 <section class="atama"><p class="toi aka">頼んだら、どれくらいでできる？</p><h1>お会いするのは2回。<br>写真と内容がそろって、<br class="sp-only">2〜3週間。</h1>
 <p class="lead">2〜3週間は、写真や載せる内容がそろってから公開までの目安です。お会いする日のほかは、LINEや電話で進めます。</p>
 <p class="tobu"><a class="yaji" href="#faq">よくある質問へ</a><a class="yaji" href="#trust">任せる前に</a></p></section>
 <ol class="st" id="flow">%s</ol>
 </div>
 <section class="obi" id="faq"><div class="wrap qa-wrap">
  <div class="qa-h"><h2 class="h2">よくある質問</h2><p>質問を押すと、答えが開きます。</p></div>
  <div class="qa-b qa">%s</div>
 </div></section>
 <section class="obi usu" id="trust" style="padding-bottom:64px"><div class="wrap">
  <h2 class="h2">任せる前に、知っておいてほしいこと</h2>
  <div class="maeni">
   <div id="promise"><h3 class="h3">お約束していること</h3><ul><li>「検索で1位」「必ずお客さんが増える」などの約束はしません。できることを正直にお伝えします。</li><li>お店のサイトに、効果を言い切る表現や大げさな言葉は使いません。</li><li>写真やお名前は、了承をいただいてから載せます。</li></ul></div>
   <div id="person"><h3 class="h3">担当する人</h3><p>工場で25年働いたあと独立し、防府市でホームページの仕事をしている個人の事業者です。最初のご相談から毎月の更新まで、同じ1人が担当します。話したことが担当者のあいだで伝わらない、ということはありません。インボイス登録済みです。</p></div>
   <div id="data"><h3 class="h3">データの持ち主</h3><p>ホームページはお店の大事な財産です。やめるときに困らないよう、最初からお店のものとして持っていただきます。</p>
    <h4>お店の名義で作るもの（やめても、そのまま使えます）</h4>
    <ul><li><b>ドメイン</b>ホームページの住所。代金もお店から直接お支払い</li><li><b>Googleマップのお店情報</b></li><li><b>ネット予約</b>RESERVA など</li><li><b>お問い合わせのメール</b>お店のメールに直接届きます</li></ul>
    <h4>こちらで預かるもの（やめるときに、一式をお渡しします）</h4>
    <ul><li><b>ホームページのファイル</b>2か所に保管。変更の記録も残すので、前の状態にも戻せます。ほかの会社にも引き継げます</li><li><b>いただいた写真</b>やめるときにお返しして、こちらの分は消します</li></ul>
    <p class="chiisa" style="margin-top:12px">お店のお客さんの個人情報（お問い合わせ・予約）は、こちらでは持ちません。</p></div>
   <div id="name"><h3 class="h3">Lift-Off という名前</h3><p class="kotoba">飛行機は、飛び立つときに<br>いちばん大きな力を使います。<br>お店も同じで、始めるとき・<br>新しいことに踏み出すときに、<br>いちばん力がいります。<br>その「飛び立つとき」の<br>チカラになりたい。<br>そんな思いで名づけました。</p></div>
  </div>
  <div id="same"><h3 class="h3">このサイトも、お店のサイトと同じ作りです</h3>
   <ul class="onaji"><li><h4>言葉の途中で切れない</h4><p>「ホーム／ページ」のように、言葉の途中で行が変わらないようにしています。スマホを横にして確かめてみてください。</p></li><li><h4>LINEで送るとカードが出る</h4><p>URLを送ると、画像と説明のカードが出ます。ご自分あてのLINEに送ってみてください。</p></li><li><h4>古いスマホでも崩れにくい</h4><p>新しいスマホでしか効かない書き方には、予備を付けています。お手元の古い端末で開いてみてください。</p></li></ul></div>
 </div></section>
</main>
''' % (steps, qa)
    m.page('nagare', 'ホームページ作成の流れとよくある質問｜防府市のLift-Off', 'お会いする打ち合わせは2回、公開まで目安2〜3週間。よくある質問と、任せる前に知っておいてほしいこと。',
           NAGARE_CSS, body, obi='ここに無いことを聞きたい')


# ───────── 6. ご相談 ─────────
SOUDAN_CSS = '''
.sd{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:104px}
.sd-l{width:60%}.sd-r{width:32%}
.fm{border-top:2px solid #14202B}
.fm .row{border:0;border-bottom:1px solid #C9D2D8;padding:22px 0;min-width:0}
.fm .row legend,.fm .row>label{display:block;font-weight:500;font-size:18px;margin-bottom:8px;padding:0}
.fm .row legend{float:left;width:100%}.fm .row legend+*{clear:left}
.fm small{color:#4A5863;margin-left:10px;font-size:15px;font-weight:400}.fm small.hissu{color:#14202B;font-weight:500;border:1px solid #14202B;padding:0 7px;font-size:15px}
.fm input[type=text],.fm input[type=tel],.fm input[type=email],.fm textarea{display:block;width:100%;height:54px;background:#FFFFFF;border:1px solid #6A7985;border-radius:0;padding:12px 14px;font-family:inherit;font-size:17px;color:#14202B;-webkit-appearance:none}
.fm input:focus,.fm textarea:focus{outline:3px solid #1B6EF3;outline-offset:0}
.fm textarea{height:128px;line-height:1.7}
.fm .tsuki{font-size:15px;color:#4A5863;margin-top:4px;line-height:1.7}
.fm .kara{display:none;color:#C8102E;font-size:16px;font-weight:500;margin-top:6px}
.fm .row.aita .kara{display:block}
.fm .row.sunda .kara{display:block;visibility:hidden}
.fm .row.aita input[type=text],.fm .row.aita input[type=tel]{border:2px solid #C8102E}
.fm .okuru{margin-top:28px}.fm .okuru .btn{min-width:300px}
.fm .note{font-weight:500;color:#C8102E;margin-top:12px;min-height:1em}
.meet{border-left:4px solid #14202B;padding-left:20px}
.sent{display:none;border:2px solid #14202B;padding:40px 34px}
.sent.on{display:block}
.sent h2{font-size:27px;margin-bottom:8px}.saki{font-size:22px;font-weight:500;margin:8px 0}
.sd-r{position:-webkit-sticky;position:sticky;top:24px}
.sd-r h2{font-size:20px}
.sd-r .tel{font-size:31px;font-weight:500;text-decoration:none;line-height:1.5;display:inline-block;padding:4px 0}
.sd-r .hako{border-top:2px solid #14202B;padding:20px 0 28px}
.sd-r li{padding:6px 0 6px 18px;position:relative}
.sd-r li:before{content:"";position:absolute;left:0;top:20px;width:8px;height:2px;background:#14202B}
.irai-in{display:flex;justify-content:space-between;align-items:flex-start}
.irai-l{width:38%}.irai-r{width:54%}
@media (max-width:767px){.sd,.irai-in{display:block}.sd{padding-bottom:64px}.sd-l,.sd-r,.irai-l,.irai-r{width:auto}.sd-r{margin-top:48px;position:static}.irai-r{margin-top:28px}.fm .okuru .btn{width:100%;min-width:0}.meet{padding-left:14px}.sent{padding:28px 20px}}
'''


def chips(name, items, kind='checkbox'):
    return ''.join('<label><input type="%s" name="%s" value="%s"><span>%s</span></label>' % (kind, name, html.escape(v), html.escape(v)) for v in items)


SOUDAN_JS = '''<script>
// 相談フォーム:前と同じ Formspree のフォーム(liftoff.358@gmail.com に届く)に、ページの中から送る。メールの画面は開かない
var FORMSPREE_ID = "xrpeekdb";
(function(){
  var form = document.getElementById('form'); if (!form) return;
  var note = document.getElementById('formnote'), sent = document.getElementById('sent'), meet = document.getElementById('meet');
  var btn = form.querySelector('button[type=submit]'), mita = false;
  var LABEL = {name:'お名前', shop:'お店・会社', tel:'お電話番号', email:'メールアドレス', how:'ご相談のしかた', when:'いつごろ', day:'曜日', time:'時間', place:'会う場所', about:'気になること', message:'ほかに伝えたいこと'};
  function checked(name){ var els = form.querySelectorAll('input[name=' + name + ']'); for (var i = 0; i < els.length; i++) if (els[i].checked) return true; return false; }
  function ari(n){ return !!form.elements[n].value.replace(/\\s/g, ''); }
  function renraku(){ // 電話は数字が10けたから(全角でも可)、メールは 〇〇@〇〇.〇〇 の形か。入れた方だけ見る
    var t = form.elements.tel.value.replace(/[^0-9０-９]/g, ''), e = form.elements.email.value.replace(/\\s/g, ''), k = document.getElementById('kara-tel');
    if (!t && !e) { k.innerHTML = 'お電話番号か、下のメールアドレスを入れてください'; return false; }
    if (t && (t.length < 10 || t.length > 13)) { k.innerHTML = 'お電話番号の数字が足りないか、多いようです'; return false; }
    if (e && !/^[^@]+@[^@]+[.][^@.]+$/.test(e)) { k.innerHTML = '下のメールアドレスを、もう一度見てください（例：hana@example.com）'; return false; }
    return true;
  }
  function miru(){ // 空いている所に印を付けて、最初の1つを返す
    var L = [['r-name', ari('name')], ['r-tel', renraku()], ['r-how', checked('how')], ['r-about', checked('about')]], hajime = null, i, el, ari0;
    for (i = 0; i < L.length; i++) { el = document.getElementById(L[i][0]); ari0 = / (aita|sunda)/.test(el.className); el.className = el.className.replace(/ (aita|sunda)/g, '') + (L[i][1] ? (ari0 ? ' sunda' : '') : ' aita');  // 直したあとも場所は残す(下がずれて、次の札を押しそこねないように)
      if (!L[i][1] && !hajime) hajime = el; }
    return hajime;
  }
  function showMeet(){ var h = form.querySelector('input[name=how]:checked'); meet.hidden = !h || h.value !== '会って話したい'; }
  function kawatta(){ showMeet(); if (mita && !miru()) note.textContent = ''; }
  form.addEventListener('change', kawatta); form.addEventListener('input', kawatta);  // 打っている間に直ったら、印もすぐ消す
  // 古い住所 ?about=batsu で来た人にだけ、「伐採・草刈りの相談」を出して印を付けておく
  if (/[?&]about=batsu/.test(location.search || '')) { var w = document.getElementById('batsu'); w.hidden = false; w.getElementsByTagName('input')[0].checked = true; }
  showMeet();
  function collect(){
    var v = {}, order = [], i, el;
    for (i = 0; i < form.elements.length; i++) {
      el = form.elements[i]; if (!el.name || el.name === '_gotcha' || el.type === 'submit') continue;
      if (!(el.name in v)) { v[el.name] = []; order.push(el.name); }
      if ((el.type === 'checkbox' || el.type === 'radio') && !el.checked) continue;
      if (el.value) v[el.name].push(el.value);
    }
    if (!v.how || v.how.join('') !== '会って話したい') { delete v.when; delete v.day; delete v.time; delete v.place; }
    var fd = new FormData();
    for (var j = 0; j < order.length; j++) { var k = order[j]; if (!(k in v)) continue; fd.append(LABEL[k] || k, v[k].join('、')); }
    fd.append('_gotcha', form._gotcha.value);
    return fd;
  }
  form.addEventListener('submit', function(e){
    e.preventDefault(); mita = true;
    var aki = miru();
    if (aki) { note.textContent = 'もう一度見てほしい所があります。赤い印の所を直してください。'; var f = aki.getElementsByTagName('input')[0]; try { aki.scrollIntoView({block: 'center'}); f.focus({preventScroll: true}); } catch (err) { f.focus(); } return; }
    note.textContent = ''; btn.disabled = true; btn.textContent = '送信中…';
    var xhr = new XMLHttpRequest();
    xhr.open('POST', 'https://formspree.io/f/' + FORMSPREE_ID, true);
    xhr.setRequestHeader('Accept', 'application/json');
    xhr.onreadystatechange = function(){
      if (xhr.readyState !== 4) return;
      if (xhr.status >= 200 && xhr.status < 300) { form.style.display = 'none'; sent.className = 'sent on'; document.getElementById('form-lead').style.display = 'none'; document.getElementById('sent-saki').textContent = form.elements.tel.value || form.elements.email.value; try { sent.scrollIntoView({block: 'center'}); sent.focus({preventScroll: true}); } catch (err) {} }
      else { btn.disabled = false; btn.textContent = 'この内容で送る'; note.textContent = 'うまく送れませんでした。入れた内容は残っています。もう一度押すか、お電話（090-1189-6726）・メール（liftoff.358@gmail.com）でご連絡ください。'; }
    };
    xhr.send(collect());
  });
})();
// 修正のご依頼:選んだ内容とひと言の入ったメールを開く(前と同じ宛先・件名。?shop=〇〇 があれば店名の欄に入れる)
(function(){
  var form = document.getElementById('irai-form'); if (!form) return;
  var MAIL = 'liftoff.358@gmail.com', SUBJECT_HEAD = 'ホームページの修正のご依頼';
  var shop = document.getElementById('irai-shop'), note = document.getElementById('irai-note');
  var m = /[?&]shop=([^&#]+)/.exec(location.search || '');
  if (m) { var k = ''; try { k = decodeURIComponent(m[1].replace(/\\+/g, ' ')); } catch (err) { k = ''; }
    k = k.replace(/[\\x00-\\x1f<>"'`\\\\]/g, '').replace(/^\\s+|\\s+$/g, ''); if (k.length > 40) k = ''; shop.value = k; }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    var name = shop.value.replace(/^\\s+|\\s+$/g, '');
    if (!name) { note.textContent = 'お店の名前を入れてください。'; shop.focus(); return; }
    note.textContent = '';
    var what = [], els = form.querySelectorAll('input[name=what]'), i;
    for (i = 0; i < els.length; i++) if (els[i].checked) what.push(els[i].value);
    var t = document.getElementById('irai-note-in').value.replace(/^\\s+|\\s+$/g, '');
    var body = 'お店：' + name + '\\n直したい所：' + (what.length ? what.join('、') : '（未選択）') + '\\nひと言：' + (t || '（なし）') + '\\n\\n写真があるときは、このメールに付けて送ってください。';
    location.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent(SUBJECT_HEAD) + '&body=' + encodeURIComponent(body);
  });
})();
</script>
'''


def make_soudan(m):
    body = '''<main id="main">
 <div class="wrap">
 <section class="atama" id="form-top"><p class="toi aka">まだ、頼むか決めてないんだけど…</p><h1>決めていなくても、大丈夫です。</h1>
 <p class="lead" id="form-lead">ご相談・お見積もりは無料です。下から選んで送るだけ、1分ほどで終わります。</p></section>
 <div class="sd">
  <div class="sd-l">
  <form id="form" class="fm" action="" method="POST" novalidate>
   <div class="row" id="r-name"><label for="f-name">お名前<small class="hissu">必須</small></label><input type="text" id="f-name" name="name" autocomplete="name"><p class="kara">お名前を入れてください</p></div>
   <div class="row"><label for="f-shop">お店・会社の名前<small>なくても可</small></label><input type="text" id="f-shop" name="shop" autocomplete="organization"></div>
   <div class="row" id="r-tel"><label for="f-tel">お電話番号<small class="hissu">電話かメールの、どちらか必須</small></label><input type="tel" id="f-tel" name="tel" autocomplete="tel"><p class="kara" id="kara-tel">お電話番号か、下のメールアドレスを入れてください</p></div>
   <div class="row"><label for="f-email">メールアドレス<small>電話がなければ</small></label><input type="email" id="f-email" name="email" autocomplete="email"></div>
   <fieldset class="row ch" id="r-how"><legend>ご相談のしかた<small class="hissu">必須</small></legend><div>%(how)s</div><p class="kara">1つ選んでください</p></fieldset>
   <div class="meet" id="meet" hidden>
    <fieldset class="row ch"><legend>いつごろがよいですか<small>いくつでも</small></legend><div>%(when)s</div></fieldset>
    <fieldset class="row ch"><legend>曜日<small>いくつでも</small></legend><div>%(day)s</div></fieldset>
    <fieldset class="row ch"><legend>時間<small>いくつでも</small></legend><div>%(time)s</div></fieldset>
    <fieldset class="row ch"><legend>会う場所</legend><div>%(place)s</div><p class="tsuki">日にちと場所は、こちらから折り返して決めます。うかがえるのは、防府市とその周辺の平日 10:00〜16:00 です。</p></fieldset>
   </div>
   <fieldset class="row ch" id="r-about"><legend>気になること<small class="hissu">必須・いくつでも</small></legend><div>%(about)s<div id="batsu" hidden>%(batsu)s</div></div><p class="kara">1つ以上選んでください</p></fieldset>
   <div class="row"><label for="f-msg">ほかに伝えたいこと<small>なくても可</small></label><textarea id="f-msg" name="message"></textarea></div>
   <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
   <div class="okuru"><button type="submit" class="btn btn-shu">この内容で送る</button><p class="note" id="formnote" role="alert"></p>
   <p class="chiisa">メールの画面は開きません。送り終わると、このページに「送りました」と出ます。いただいた内容は、ご相談への返事のためだけに使います。</p></div>
  </form>
  <div class="sent" id="sent" role="status" tabindex="-1"><h2>送りました。</h2><p>ありがとうございます。こちらから、この連絡先へご連絡します。</p><p class="saki" id="sent-saki"></p><p class="chiisa">まちがっていたときや、お急ぎのときは、お電話（%(tel)s）でお知らせください。</p></div>
  </div>
  <div class="sd-r">
   <div class="hako"><h2>お電話でも</h2><a class="tel" href="%(telh)s">%(tel)s</a><p>受付　平日 10:00〜16:00</p><p class="chiisa">作業中で出られないことがあります。その場合は、折り返しお電話します。</p><p style="margin-top:10px">メール<br><a href="mailto:%(mail)s">%(mail)s</a></p></div>
   <div class="hako"><h2>送ったあと</h2><p>こちらから連絡して、会う日と場所を決めます。お店のことをうかがって、合いそうなプランと金額をお伝えします。</p>
   <ul style="margin-top:10px"><li>その場で決めなくて大丈夫です</li><li>無理におすすめしません</li><li>お断りいただいても、こちらから何度も連絡しません</li></ul></div>
   <div class="hako"><p>Lift-Off（リフトオフ）<br>山口県防府市<br>対応地域　防府市とその周辺</p></div>
  </div>
 </div>
 </div>
 <section class="obi usu" id="irai"><div class="wrap irai-in">
  <div class="irai-l"><h2 class="h2">ご契約中のお店の、<br>修正のご依頼</h2><p>選んで「メールを作る」を押すと、内容の入ったメールの画面が開きます。そのまま送信してください。</p>
   <p class="chiisa" style="margin-top:14px">ご依頼には原則3営業日以内に対応します。回数は月の回数の中で数えます。</p>
   <p class="chiisa" style="margin-top:10px">メールが開かないときは <a href="mailto:%(mail)s">%(mail)s</a> へ。件名は『ホームページの修正のご依頼』、本文の1行目に『お店：〇〇』と書いてください。</p></div>
  <div class="irai-r"><form id="irai-form" class="fm" action="" method="POST" novalidate>
   <div class="row"><label for="irai-shop">お店の名前<small class="hissu">必須</small></label><input type="text" id="irai-shop" name="shop"></div>
   <fieldset class="row ch"><legend>直したい所<small>いくつでも</small></legend><div>%(what)s</div></fieldset>
   <div class="row"><label for="irai-note-in">ひと言<small>自由に</small></label><textarea id="irai-note-in" name="note"></textarea><p class="tsuki">写真があるときは、次に開くメールに付けて送ってください。</p></div>
   <div class="okuru"><button type="submit" class="btn btn-shu">メールを作る</button><p class="note" id="irai-note" role="alert"></p></div>
  </form></div>
 </div></section>
</main>
''' % dict(how=chips('how', ['会って話したい', 'まずは連絡のやりとりで', '電話で話したい'], 'radio'),
           when=chips('when', ['今週', '来週', '再来週より先', 'いつでも']), day=chips('day', ['月', '火', '水', '木', '金']),
           time=chips('time', ['午前（10〜12時）', '午後（13〜16時）']), place=chips('place', ['お店に来てほしい', 'お店の近くのカフェなど', 'どこでもよい'], 'radio'),
           about=chips('about', ['ホームページを新しく作りたい', '今のホームページを直したい', '更新をまかせたい', 'ネット予約をつけたい', 'Googleマップを整えたい', 'ロゴ・名刺・チラシ・メニュー表', '料金を知りたい', 'まだ決めていない・話を聞きたい']),
           batsu=chips('about', ['伐採・草刈りの相談']), what=chips('what', ['お休み・営業時間', 'メニュー・料金', '写真', '文の直し', 'そのほか']),
           tel=m.TEL, telh=m.TELH, mail=m.MAIL)
    m.page('soudan', 'ホームページのご相談・お見積もり（無料）｜防府市のLift-Off', 'ご相談・お見積もりは無料です。選ぶだけ・1分ほど。お電話 090-1189-6726（平日 10:00〜16:00）でも。', SOUDAN_CSS, body, obi='', js=SOUDAN_JS)
