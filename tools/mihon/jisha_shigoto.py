"""自社サイトの会社向けの1ページ「仕事改善のお手伝い」(shigoto/)の文・見た目・動き  2026/12/29 HP-1229-02
make_jisha.py が読む(単独では動かさない)。見本の会社・人・金額は全部架空。
見本2の絵(img/shigoto/wire-*.svg)は「伝わる1枚手順の見本(12月24日)」のワイヤの絵から。
動きは古いスマホでも動く書き方(var・function)。文の中の | は折り返してよい所(<wbr>)。
"""
IMGS = ['shigoto/wire-ng1.svg', 'shigoto/wire-ng2.svg', 'shigoto/wire-ng3.svg', 'shigoto/wire-ok.svg']
TITLE = '仕事改善のお手伝い（手順書づくり）｜防府市のLift-Off'
DESC = '「それは、あの人に聞いて。」が多い会社へ。その人しか分からない仕事を、ほかの人が見てもできる形に作ってお渡しします。山口県防府市。'

CSS = '''
.sg-top{display:flex;justify-content:space-between;align-items:center;padding-top:72px;padding-bottom:120px}
.sg-tx{width:54%}
.sg-tx h1 .aka{font-size:1.02em}
.sg-tx h1{font-size:48px;font-size:clamp(29px,3.9vw,50px);line-height:1.5;margin-bottom:28px}
.sg-tx .lead{font-size:17px;color:#14202B;max-width:29em;margin-bottom:32px}
.sg-tx .yaji{margin-left:32px}
.sg-osu{text-align:center;font-size:16px;margin-bottom:8px}
.sg-dare{font-size:16px;border-top:1px solid #C9D2D8;margin-top:36px;padding-top:16px;max-width:36em}
.sg-ph{width:320px;flex:none;margin-right:40px}
.sg-ph .kumi-cap{text-align:center}
/* スマホの枠と、中の見本の画面 */
.tel-waku{background:#14202B;border-radius:34px;padding:12px}
.gamen{background:#FFFFFF;color:#17181A;border-radius:23px;overflow:hidden;min-height:540px;line-height:1.6;display:flex;flex-direction:column}
.gamen button{font-family:inherit;font-weight:500;border:0;cursor:pointer;color:#17181A;}
.gamen button:focus-visible,.okuri button:focus-visible{outline:3px solid #1B6EF3;outline-offset:2px}
.g-atama{background:#FFD21F;padding:14px 16px 12px}
.g-atama .g-mei{font-size:15px;font-weight:500}
.g-bar{display:flex;margin:8px -2px 0}
.g-bar i{flex:1;height:6px;border-radius:3px;background:rgba(0,0,0,.18);margin:0 2px}
.g-bar i.on{background:#17181A}
.g-kotoba{display:flex;margin:-4px -6px 6px}
.g-kotoba button{flex:1;background:none;border-radius:8px;font-size:14px;min-height:44px;padding:0 4px}
.g-kotoba button[aria-pressed=true]{background:#17181A;color:#FFFFFF}
.g-naka{padding:14px 16px 16px;flex:1;display:flex;flex-direction:column}
.g-naka h3{font-family:inherit;font-size:20px;line-height:1.4;outline:none}
.g-naka p{font-size:14px;margin-top:4px}
.g-e{margin:12px 0 0}
.g-e li{position:relative;border-radius:10px;overflow:hidden;background:#E9EDF0;margin-bottom:8px}
.g-e img{width:100%}
.g-e .shirushi{position:absolute;left:8px;top:8px;background:#FFFFFF;border-radius:6px;font-size:14px;line-height:1;padding:6px 8px;font-weight:500}
.g-e .ng .shirushi{background:#C8102E;color:#FFFFFF}
.g-kami{padding:38px 14px 12px;font-size:14px}
.g-kami span{display:flex;justify-content:space-between;background:#FFFFFF;padding:6px 10px;margin-top:2px}
.g-kami em{font-style:normal;background:#FFE98A;padding:0 4px}
.g-kami .ng-ji{background:#F9D5DA}
.g-naka .g-hito{background:#F1F0EA;border-radius:10px;padding:8px 12px;font-size:14px;margin-top:4px}
.g-hito b{display:block;font-size:14px}
.g-oshi{margin-top:auto;padding-top:14px}
.g-oshi button{display:block;width:100%;border-radius:12px;min-height:50px;font-size:16px;margin-top:8px;padding:8px}
.g-ok{background:#FFD21F}
.gamen .g-ng{background:#C8102E;color:#FFFFFF}
.g-moto{background:#F1F0EA}
.g-kekka{border-radius:14px;padding:26px 18px;background:#FFD21F;margin-top:8px}
.g-kekka.tome{background:#C8102E;color:#FFFFFF}
.g-kekka h3{font-size:26px}.g-kekka p{font-size:18px}
/* 場面 */
.bamen li{display:flex;align-items:baseline;border-top:1px solid #C9D2D8;padding:30px 0}
.bamen li:last-child{border-bottom:1px solid #C9D2D8}
.bamen .itsu{width:22%;font-size:16px;color:#4A5863;flex:none}
.bamen .koto{flex:1;font-size:23px;line-height:1.75;padding-right:32px}
.bamen .yaji{flex:none}
/* 見本 */
.mh{display:flex;justify-content:space-between;align-items:center}
.mh-tx{width:50%}.mh-tx .h2{margin-bottom:16px}
.mh-tx .lead{margin-bottom:24px}
.mh-tx .ichiran li{padding:14px 0;font-size:16px}
.mh-ph{width:320px;flex:none;margin-right:40px}
.mh-ue{margin-bottom:56px}
.ikkai{display:flex;justify-content:space-between;align-items:stretch}
.ik-l{width:320px;flex:none}.ik-r{flex:1;margin-left:56px}
.ik-l .gamen{min-height:0}.ik-l .g-oshi p{font-size:15px;margin-top:8px;text-align:center}
#mihon-3 .chiisa{margin:20px 0 12px}#mihon-3 .mh-ue .chiisa{margin:24px 0 0}
.ik-r td small{font-size:14px;color:#4A5863}.ik-r td,.ik-r th,.kirazu{white-space:nowrap}
.ik-r{background:#FFFFFF;border:1px solid #C9D2D8;padding:26px 28px}
.ik-mei{font-size:15px;color:#4A5863;margin-bottom:10px}
.ik-l fieldset{border:0;margin-bottom:16px}
.ik-l legend{font-size:16px;margin-bottom:4px}
.era label{display:inline-block;position:relative;cursor:pointer;margin:4px 8px 4px 0}
.era input{position:absolute;left:0;top:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
.era span{display:block;border:1px solid #C9D2D8;background:#FFFFFF;padding:10px 16px;font-size:16px;line-height:22px;min-height:44px}
.era input:checked+span{background:#14202B;border-color:#14202B;color:#FFFFFF}
.era input:focus+span{outline:2px solid #1B6EF3;outline-offset:2px}
.ik-kazu{font-size:24px;margin-bottom:12px}
.ik-r .hyo td,.ik-r .hyo th{padding:11px 10px 11px 0}
.ik-r tr.ima-no td{background:#FFF3BF}
.ik-r tr.ima-no td:first-child{box-shadow:inset 3px 0 0 #1B6EF3;padding-left:10px}
/* 進め方と、作る人 */
.susumu{display:flex;justify-content:space-between}
.su-l{width:54%}.su-r{width:38%}
.su-l .ichiran li{display:flex}
.su-l .ichiran .dare{width:7em;flex:none;font-size:15px;color:#4A5863;padding-top:4px}
.su-l .ichiran h3{margin-top:0}
.su-r{padding-top:42px}
/* 作る人 */
.hito-obi{padding:104px 0}
.hito{display:flex;justify-content:space-between;align-items:center}
.hi-l{width:50%}.hi-r{width:42%}
.hi-dai{font-weight:500;font-size:40px;font-size:clamp(28px,3.6vw,46px);line-height:1.6}
.hi-r p+p{margin-top:18px}
.kotowari{font-size:16px;line-height:1.8;margin-top:8px}
.kaisu{font-size:16px}.kaisu .tate{display:none}
.kaisu b{font-size:56px;line-height:1.2;margin:0 6px 0 12px}
.kaisu i{font-style:normal;font-size:15px;color:#4A5863;margin-left:12px}
.kaisu .ya{margin:0 24px;color:#4A5863;font-size:24px}
.yakusoku{margin-top:12px}
.yakusoku li{font-size:16px;padding:8px 0;border-bottom:1px solid #C9D2D8}
/* 送る所 */
.okuru-obi{padding:104px 0}
.ok-in{display:flex;justify-content:space-between}
.ok-l{width:38%}.ok-r{width:54%}
.ok-l .tel{display:inline-block;font-size:26px;text-decoration:none;margin-top:28px;padding:6px 0}
.ok-l .chiisa{color:#C3CDD5}
.ok-r form,.ok-r .sumi-ta{background:#FFFFFF;color:#14202B;padding:32px 34px}
.ok-r .row{border:0;margin-bottom:20px}
.ok-r div.row>label,.ok-r legend{display:block;font-size:16px;margin-bottom:6px}
.ok-r small{font-size:15px;color:#4A5863;margin-left:10px}.ok-r small.hissu{color:#14202B;font-weight:500}
.ok-r input[type=text],.ok-r textarea{width:100%;font-family:inherit;font-size:16px;line-height:1.8;color:#14202B;background:#FFFFFF;border:1px solid #6A7985;border-radius:0;padding:10px 12px;min-height:48px}
.ok-r textarea{height:112px;display:block}
.ok-r .chiisa{color:#4A5863!important;margin-top:10px}
.ok-r .btn{background:#14202B;color:#FFFFFF;width:100%}
.ok-r .btn[disabled]{opacity:.6}
.ok-r .note{color:#C8102E;font-size:16px;min-height:1.6em;margin-top:8px}
.ok-r .sumi-ta{display:none}.ok-r .sumi-ta.on{display:block}
@media (max-width:1000px){.sg-ph,.mh-ph{margin-right:0}}
@media (max-width:767px){
 .sg-top{display:block;padding-top:44px;padding-bottom:80px}
 .sg-tx,.mh-tx,.ik-l,.ik-r,.su-l,.su-r,.ok-l,.ok-r{width:auto}
 .sg-tx h1 .aka{font-size:1.02em}
.sg-tx h1{font-size:29px;margin-bottom:20px}
 .sg-tx .lead{font-size:16px;margin-bottom:24px}
 .sg-tx .btn{display:block;padding-left:12px;padding-right:12px}.sg-tx .yaji{margin:12px 0 0}
 .sg-ph,.mh-ph{width:auto;max-width:320px;margin:44px auto 0}
 .bamen li{display:block;padding:22px 0}.bamen .itsu{width:auto;display:block;margin-bottom:4px}
 .bamen .koto{font-size:19px;padding:0;display:block;margin-bottom:6px}
 .mh,.ikkai,.susumu,.ok-in{display:block}
 .ik-l{max-width:320px;margin:0 auto}.ik-r{padding:22px 18px;margin:24px 0 0}
 .hito-obi{padding:88px 0}.hito{display:block}.hi-l,.hi-r{width:auto}.hi-r{margin-top:28px}
 .kaisu i{display:inline-block}.kaisu .ya{display:block;margin:0 0 0 50px;line-height:1.2}.kaisu .yoko{display:none}.kaisu .tate{display:inline}
 .ik-r .hyo{font-size:16px}.ik-r td small{display:block;margin-left:-6px}
 .su-l .ichiran li{display:block}.su-r{margin-top:48px;padding-top:0}
 .okuru-obi{padding:88px 0}.ok-r{margin-top:36px}
 .ok-r form,.ok-r .sumi-ta{padding:26px 18px;margin:0 -6px}
}
'''

BODY = '''<main id="main">
<div class="wrap sg-top">
 <div class="sg-tx">
  <h1><span class="aka">「それは、<br>あの人に聞いて。」</span><br>が多い会社へ。</h1>
  <p class="lead">その人しか分からない仕事を、ほかの人が見てもできる形に作って、お渡しします。<br>あの人が、安心して休めるように。</p>
  <a class="btn btn-shu" href="#okuru">困っている仕事を1つ送る</a><a class="yaji" href="#bamen">たとえば、こんな仕事</a>
  <p class="sg-dare">工場で25年働いた人が作ります。お渡しするのは、スマホで開く画面や、1枚の紙です。</p>
 </div>
 <div class="sg-ph" id="mihon-1">
  <p class="sg-osu">見本です。押すと進みます</p>
  <div class="tel-waku"><div class="gamen" id="g-seikyu"><noscript>この見本は、JavaScript を使える画面で動きます。</noscript></div></div>
  <span class="kumi-cap">見本1　請求書の出し方（架空の会社）</span>
 </div>
</div>

<section class="obi usu" id="bamen">
 <div class="wrap">
  <h2 class="h2">こんな日は、ありませんか</h2>
  <ul class="bamen">
   <li><span class="itsu">月末の夕方</span><span class="koto">請求書の出し方を知っている人が、今日は休み。</span><a class="yaji" href="#mihon-1">見本1</a></li>
   <li><span class="itsu">月曜の朝</span><span class="koto">新しい人に、先週と同じことを、もう一度教える。</span><a class="yaji" href="#mihon-2">見本2</a></li>
   <li><span class="itsu">毎日の昼すぎ</span><span class="koto">電話で聞いた休みを紙に書き、ボードに書き、表に打つ。</span><a class="yaji" href="#mihon-3">見本3</a></li>
  </ul>
 </div>
</section>

<section class="hito-obi ura">
 <div class="wrap hito">
  <div class="hi-l"><p class="hi-dai">工場で25年。<br>教える側も、<br>書く側も、<br>してきました。</p></div>
  <div class="hi-r"><p>新しい人に仕事を教え、日報や点検の記録を手で書いてきました。やり方を書いた紙があっても、人によって出来が変わる。それを現場で見てきました。</p>
   <p>だから、長い説明よりも「ここを見る」「こうなっていたら止める」が分かる形で作ります。</p>
   <p>今は独立して、防府市で仕事をしています。</p></div>
 </div>
</section>

<section class="obi" id="mihon-2">
 <div class="wrap mh">
  <div class="mh-tx">
   <span class="soe">見本2　教える</span>
   <h2 class="h2">読むだけの説明書を、<br>見ながらできる画面に</h2>
   <p class="lead">荷物をつるワイヤを、使う前に見る仕事の見本です。良い物と悪い物を絵で並べて、へんな所があれば、赤を押すだけにしました。</p>
   <ul class="ichiran"><li>絵の所には、その会社の道具や手元の写真が入ります。</li><li>「ひとこと」には、長くやっている人の言葉が入ります。</li><li>ことばは切りかえられます。見本の画面の「English」を押してみてください。</li></ul>
  </div>
  <div class="mh-ph">
   <div class="tel-waku"><div class="gamen" id="g-wire"><noscript>この見本は、JavaScript を使える画面で動きます。</noscript></div></div>
   <span class="kumi-cap">見本2　つり具の点検（架空の会社）</span>
   <p class="kotowari">実際の点検には使えません。外国語も見本です。使う前に、その言葉を話す人の確かめが要ります。</p>
  </div>
 </div>
</section>

<section class="obi usu" id="mihon-3">
 <div class="wrap">
  <div class="mh-ue"><span class="soe">見本3　書く・伝える</span>
   <h2 class="h2">書くのは、1回だけに</h2>
   <p class="lead">休みの連絡の見本です。名前とあすの予定を選んで送ると、そのまま会社の表に入ります。</p>
   <p class="chiisa">この見本の場合の数です</p><p class="kaisu"><span>前</span><b>4</b>回<i>電話・メモ・ボード・表</i><span class="ya"><span class="yoko">→</span><span class="tate">↓</span></span><span>あと</span><b>1</b>回<i>スマホ</i></p></div>
  <div class="ikkai">
   <div class="ik-l tel-waku"><form class="gamen okuri" id="yasumi" action="#" novalidate>
    <div class="g-atama"><div class="g-mei">あすの連絡をする</div></div><div class="g-naka">
    <fieldset class="era"><legend>名前</legend><label><input type="radio" name="dare" value="田中" checked><span>田中</span></label><label><input type="radio" name="dare" value="佐藤"><span>佐藤</span></label><label><input type="radio" name="dare" value="グエン"><span>グエン</span></label></fieldset>
    <fieldset class="era"><legend>あすは</legend><label><input type="radio" name="nani" value="休み" checked><span>休み</span></label><label><input type="radio" name="nani" value="遅れる"><span>遅れる</span></label><label><input type="radio" name="nani" value="早く帰る"><span>早く帰る</span></label></fieldset>
    <div class="g-oshi"><button class="g-ok" type="submit">送る</button><p id="y-okutta" role="status">押すと、会社の表に1行入ります。</p></div></div>
   </form></div>
   <div class="ik-r">
    <p class="ik-mei">会社の表</p>
    <p class="ik-kazu" id="y-kazu" aria-live="polite">あすの連絡　1人</p>
    <table class="hyo"><thead><tr><th>名前</th><th>あす</th><th>届いた時刻</th></tr></thead><tbody id="y-hyo"><tr><td>鈴木<small>（先に届いた分）</small></td><td>休み</td><td>15:40</td></tr></tbody></table>
   </div>
  </div>
  <p class="chiisa">見本3　休みの連絡（架空の会社・架空の人）。押した内容は、どこにも送られません。</p>
  <a class="yaji" href="#okuru">うちの仕事なら、と相談する</a>
 </div>
</section>

<section class="obi">
 <div class="wrap susumu">
  <div class="su-l">
   <h2 class="h2">作るのは、<span class="kirazu">Lift-Offです</span></h2>
   <ul class="ichiran">
    <li><span class="dare">お客さま</span><div><h3>困っている仕事を1つ送る</h3><p>「月末の請求書」くらいのひと言で大丈夫です。</p></div></li>
    <li><span class="dare">一緒に</span><div><h3>いつものやり方を見せてもらう</h3><p>今使っている紙や表を見ながら、うかがいます。行けるのは、防府市とその周辺です。</p></div></li>
    <li><span class="dare">Lift-Off</span><div><h3>何を作るかと、金額をお伝えする</h3><p>金額は仕事によって変わるので、見せていただいてからお伝えします。作り始めるのは、決めていただいたあとです。</p></div></li>
    <li><span class="dare">Lift-Off</span><div><h3>作って、使う人に触ってもらう</h3><p>迷った所を直してから、お渡しします。</p></div></li>
   </ul>
  </div>
  <div class="su-r">
   <h3 class="h3">先に、お約束</h3>
   <ul class="yakusoku"><li>ご相談・お見積もりは無料です</li><li>その場で決めなくて大丈夫です</li><li>お断りいただいても、こちらから何度も連絡しません</li></ul>
  </div>
 </div>
</section>

<section class="okuru-obi ura" id="okuru">
 <div class="wrap ok-in">
  <div class="ok-l"><h2 class="h2">困っている仕事を、<br>1つ教えてください</h2>
   <p class="lead">うまく書けなくても大丈夫です。こちらから聞きます。</p>
   <a class="tel" href="%TELH%">%TEL%</a><p class="chiisa">お電話は平日 10:00〜16:00。出られないときは、折り返します。</p></div>
  <div class="ok-r">
   <form id="sg-form" action="" method="POST" novalidate>
    <fieldset class="row era"><legend>どんな仕事ですか<small>いくつでも</small></legend><label><input type="checkbox" name="shigoto" value="書類・請求"><span>書類・請求</span></label><label><input type="checkbox" name="shigoto" value="人に教えること"><span>人に教えること</span></label><label><input type="checkbox" name="shigoto" value="連絡・予定"><span>連絡・予定</span></label><label><input type="checkbox" name="shigoto" value="点検・記録"><span>点検・記録</span></label><label><input type="checkbox" name="shigoto" value="まだはっきりしない"><span>まだはっきりしない</span></label></fieldset>
    <div class="row"><label for="s-msg">ひと言<small>なくても可</small></label><textarea id="s-msg" name="message" placeholder="例：月末の請求書を、1人しか出せない"></textarea></div>
    <div class="row"><label for="s-name">お名前<small class="hissu">必須</small></label><input type="text" id="s-name" name="name" autocomplete="name"></div>
    <div class="row"><label for="s-shop">会社の名前<small>なくても可</small></label><input type="text" id="s-shop" name="shop" autocomplete="organization"></div>
    <div class="row"><label for="s-ren">電話番号かメールアドレス<small class="hissu">必須</small></label><input type="text" id="s-ren" name="renraku"></div>
    <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
    <button type="submit" class="btn">この内容で送る</button><p class="note" id="s-note" role="alert"></p>
    <p class="chiisa">いただいた内容は、ご相談への返事のためだけに使います。</p>
   </form>
   <div class="sumi-ta" id="s-sent" role="status" tabindex="-1"><h2 class="h3">送りました。</h2><p>こちらから連絡します。ありがとうございます。</p></div>
  </div>
 </div>
</section>
</main>
'''

JS = r'''<script>
// 見本1・2:1枚手順の画面(架空)。押すと進む。文の中の | は折り返してよい所
(function(){
  function w(s){ return s.replace(/\|/g, '<wbr>'); }
  function kami(a, b){ return '<span>' + a + '</span><span>' + b + '</span>'; }
  function e(ng, naka, tx){ return '<li class="' + (ng ? 'ng' : 'ok') + '"><span class="shirushi">' + tx + '</span>' + naka + '</li>'; }
  function k(naka){ return '<div class="g-kami">' + naka + '</div>'; }
  function wire(n){ return '<img src="../img/shigoto/wire-' + n + '.svg" alt="" width="360" height="134">'; }
  var SEIKYU = { ja: { mei: '請求書を出す', hito: '長くやっている人の|ひとこと', ok: 'できた', ng: 'いつもと違う', modoru: 'ひとつ戻る', mou: 'はじめから',
    tomeH: 'ここで|止める', tomeP: '送らずに、|社長に見せる。', owariH: '今月の分、|おわり', owariP: '表に|「送った」と|残りました。', yoi: '○ よい', dame: '× だめ',
    s: [
      ['先に締まる会社から|作る', '取引先の表で、|締め日を見る。', '20日締めの会社を|忘れやすいです。', k(kami('みほん建材<em>20日</em>', 'れいの工業<em>月末</em>')), k(kami('れいの工業<em class="ng-ji">月末</em>', 'みほん建材<em>20日</em>')), '○ 20日の会社が先', '× 月末の会社が先'],
      ['2つの合計は|同じ？', '納品書と|請求書を並べる。', '数字の並びが|入れかわりやすいです。', k(kami('納品書<em>128,000円</em>', '請求書<em>128,000円</em>')), k(kami('納品書<em>128,000円</em>', '請求書<em class="ng-ji">182,000円</em>')), '○ 同じ', '× 違う'],
      ['送ったら、|名前を残す', '表の「送った」に|日と名前を入れる。', 'これで、だれが見ても|続きが分かります。', k(kami('みほん建材<em>12/20 田中</em>', 'れいの工業<em>12/28 佐藤</em>')), k(kami('みほん建材<em>12/20 田中</em>', 'れいの工業<em class="ng-ji">空いたまま</em>')), '○ 名前がある', '× 空いたまま']
    ] } };
  var WIRE = {
    ja: { l: '日本語', mei: 'つり具のワイヤを|見る', hito: '長くやっている人の|ひとこと', ok: 'だいじょうぶ', ng: 'へんな所がある', modoru: 'ひとつ戻る', mou: 'はじめから', tomeH: '使わない', tomeP: '赤い札を付けて、|リーダーに|知らせる。', owariH: 'おわり。|3つとも|だいじょうぶ', owariP: '記録しました。', yoi: '○ よい', dame: '× だめ',
      s: [['切れた線は|ない？', 'ゆっくり回して、|全部見る。', '手でこすらない。|切れた線が刺さります。'], ['ねじれて|曲がっていない？', '平らな所に置いて、|横から見る。', '伸ばして|使わない。'], ['つぶれや|さびはない？', 'つぶれた所と、|さびた所を探す。', 'さびの粉が落ちたら、|リーダーに見せる。']] },
    vi: { l: 'Tiếng Việt', mei: 'Kiểm tra cáp thép', hito: 'Lời khuyên của thợ lâu năm', ok: 'Tốt', ng: 'Có chỗ bất thường', modoru: 'Quay lại một bước', mou: 'Làm lại từ đầu', tomeH: 'KHÔNG DÙNG', tomeP: 'Gắn thẻ đỏ và báo cho trưởng nhóm.', owariH: 'Xong. Cả 3 mục đều tốt', owariP: 'Đã ghi lại.', yoi: '○ Tốt', dame: '× Không đạt',
      s: [['Có sợi nào bị đứt không?', 'Xoay cáp từ từ và xem toàn bộ.', 'Không vuốt cáp bằng tay. Sợi đứt có thể đâm vào tay.'], ['Cáp có bị xoắn gập không?', 'Đặt trên mặt phẳng và nhìn từ bên cạnh.', 'Không kéo thẳng ra để dùng lại.'], ['Có bị bẹp hoặc gỉ không?', 'Tìm chỗ bẹp và chỗ gỉ.', 'Nếu bột gỉ rơi ra, hãy cho trưởng nhóm xem.']] },
    en: { l: 'English', mei: 'Lifting wire check', hito: 'Tip from a veteran', ok: 'Looks good', ng: 'Something is wrong', modoru: 'Back one step', mou: 'Start again', tomeH: 'DO NOT USE', tomeP: 'Put a red tag on it and tell your leader.', owariH: 'Finished. All 3 are good', owariP: 'Saved.', yoi: '○ Good', dame: '× Bad',
      s: [['Any broken wires?', 'Turn the rope slowly and look at all of it.', 'Do not rub it with your hand. Broken wires can stab you.'], ['Is it twisted and bent?', 'Lay it flat and look from the side.', 'Never straighten it and use it again.'], ['Is it crushed or rusty?', 'Look for crushed parts and rust.', 'If rust powder falls off, show your leader.']] }
  };
  function ugokasu(id, T, eF){
    var g = document.getElementById(id); if (!g) return;
    var S = { g: 'ja', i: 0, v: 's' };
    function kaku(ugoita){
      var t = T[S.g], n = t.s.length, q = t.s[S.i], h = '', i, key, kagi = [];
      for (key in T) if (T.hasOwnProperty(key)) kagi.push(key);
      h += '<div class="g-atama">';
      if (kagi.length > 1) { h += '<div class="g-kotoba">'; for (i = 0; i < kagi.length; i++) h += '<button type="button" lang="' + kagi[i] + '" data-g="' + kagi[i] + '" aria-pressed="' + (kagi[i] === S.g) + '">' + T[kagi[i]].l + '</button>'; h += '</div>'; }
      h += '<div class="g-mei">' + w(t.mei) + '</div><div class="g-bar" aria-hidden="true">';
      for (i = 0; i < n; i++) h += '<i class="' + (i <= S.i ? 'on' : '') + '"></i>';
      h += '</div></div><div class="g-naka">';
      if (S.v === 's') {
        h += '<h3 tabindex="-1">' + w(q[0]) + '</h3><p>' + w(q[1]) + '</p><ul class="g-e">' + e(1, eF(S.i, 1, q), q[6] || t.dame) + e(0, eF(S.i, 0, q), q[5] || t.yoi) + '</ul>';
        h += '<p class="g-hito"><b>' + w(t.hito) + '</b>' + w(q[2]) + '</p><div class="g-oshi"><button type="button" class="g-ok" data-a="ok">' + t.ok + '</button><button type="button" class="g-ng" data-a="ng">' + t.ng + '</button></div>';
      } else {
        h += '<div class="g-kekka' + (S.v === 'x' ? ' tome' : '') + '"><h3 tabindex="-1">' + w(S.v === 'x' ? t.tomeH : t.owariH) + '</h3><p>' + w(S.v === 'x' ? t.tomeP : t.owariP) + '</p></div>';
        h += '<div class="g-oshi">' + (S.v === 'x' ? '<button type="button" class="g-moto" data-a="modoru">' + t.modoru + '</button>' : '') + '<button type="button" class="g-moto" data-a="mou">' + t.mou + '</button></div>';
      }
      g.innerHTML = h + '</div>'; g.setAttribute('lang', S.g);
      if (ugoita) { var m = g.querySelector(ugoita === 'g' ? '[data-g="' + S.g + '"]' : 'h3'); if (m) try { m.focus({ preventScroll: true }); } catch (err) {} }
    }
    g.addEventListener('click', function(ev){
      var b = ev.target; while (b && b !== g && b.tagName !== 'BUTTON') b = b.parentNode;
      if (!b || b === g) return;
      var a = b.getAttribute('data-a'), l = b.getAttribute('data-g');
      if (l) { S.g = l; kaku('g'); return; }
      if (a === 'ok') { if (S.i < T[S.g].s.length - 1) S.i++; else S.v = 'o'; }
      if (a === 'ng') S.v = 'x';
      if (a === 'modoru') S.v = 's';
      if (a === 'mou') { S.v = 's'; S.i = 0; }
      kaku('h');
    });
    kaku();
  }
  ugokasu('g-seikyu', SEIKYU, function(i, ng, q){ return ng ? q[4] : q[3]; });
  ugokasu('g-wire', WIRE, function(i, ng){ return wire(ng ? 'ng' + (i + 1) : 'ok'); });
})();
// 見本3:休みの連絡(この画面の中だけ。どこにも送らない)
(function(){
  var f = document.getElementById('yasumi'), h = document.getElementById('y-hyo'), kz = document.getElementById('y-kazu'); if (!f || !h) return;
  f.addEventListener('submit', function(ev){
    ev.preventDefault();
    var d = f.querySelector('input[name=dare]:checked').value, n = f.querySelector('input[name=nani]:checked').value;
    var t = new Date(), m = t.getMinutes(), rows = h.getElementsByTagName('tr'), i, tr = null;
    for (i = 0; i < rows.length; i++) { rows[i].className = ''; if (rows[i].getElementsByTagName('td')[0].innerHTML === d) tr = rows[i]; }
    if (tr) h.removeChild(tr);  // 同じ人は1行だけ(あとから送った方)
    tr = document.createElement('tr'); tr.className = 'ima-no';
    tr.innerHTML = '<td>' + d + '</td><td>' + n + '</td><td>' + t.getHours() + ':' + (m < 10 ? '0' : '') + m + '</td>';
    h.insertBefore(tr, h.firstChild);
    document.getElementById('y-okutta').innerHTML = '送りました。会社の表に入りました。';
    kz.innerHTML = 'あすの連絡　' + h.getElementsByTagName('tr').length + '人';
  });
})();
// 相談:ご相談のページと同じ Formspree のフォーム(liftoff.358@gmail.com に届く)に、ページの中から送る
(function(){
  var f = document.getElementById('sg-form'); if (!f) return;
  var note = document.getElementById('s-note'), sent = document.getElementById('s-sent'), btn = f.querySelector('button[type=submit]');
  function v(n){ return f.elements[n].value.replace(/^\s+|\s+$/g, ''); }
  f.addEventListener('input', function(){ note.textContent = ''; });
  f.addEventListener('submit', function(ev){
    ev.preventDefault();
    var ren = v('renraku');
    if (!v('name') || !ren) { note.textContent = 'お名前と、電話番号かメールアドレスを入れてください。'; (v('name') ? f.elements.renraku : f.elements.name).focus(); return; }
    if (ren.indexOf('@') < 0 ? ren.replace(/[^0-9０-９]/g, '').length < 10 : !/[^@ ]@[^@ ]+[.][^@. ]/.test(ren)) { note.textContent = '電話番号かメールアドレスを、もう一度見てください。'; f.elements.renraku.focus(); return; }
    note.textContent = '';
    var c = f.querySelectorAll('input[name=shigoto]:checked'), s = [], i;
    for (i = 0; i < c.length; i++) s.push(c[i].value);
    var fd = new FormData();
    fd.append('気になること', '仕事改善の相談（会社向けのページから）'); fd.append('どんな仕事', s.join('、'));
    fd.append('ひと言', v('message')); fd.append('お名前', v('name')); fd.append('会社', v('shop')); fd.append('連絡先', ren); fd.append('_gotcha', f.elements._gotcha.value);
    btn.disabled = true; btn.textContent = '送信中…';
    var x = new XMLHttpRequest();
    x.open('POST', 'https://formspree.io/f/xrpeekdb', true); x.setRequestHeader('Accept', 'application/json');
    x.onreadystatechange = function(){
      if (x.readyState !== 4) return;
      if (x.status >= 200 && x.status < 300) { f.style.display = 'none'; sent.className = 'sumi-ta on'; sent.focus(); }
      else { btn.disabled = false; btn.textContent = 'この内容で送る'; note.textContent = 'うまく送れませんでした。入れた内容は残っています。もう一度押すか、お電話（090-1189-6726）か、メール（liftoff.358@gmail.com）でご連絡ください。'; }
    };
    x.send(fd);
  });
})();
</script>
'''
