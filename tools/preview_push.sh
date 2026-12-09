#!/bin/bash
# 今のコミット（HEAD）を、確認用の preview ブランチに出す  2026/10/10 作成（決定 2026/10/10。同日、どのサイトでも使えるように）
#
# 流れ：直す → commit → bash ~/src/liftoff-hp/tools/preview_push.sh → 確認用URLで見る → OK なら main へ push（main は許可をもらってから）
# どのサイトでも：作業しているサイトのフォルダ（git のリポジトリ）で動かす。そのフォルダの wrangler.jsonc の "name" から
#   確認用URL https://preview-<name>.liftoff-358.workers.dev/ を決める（Cloudflare の Workers Builds が preview ブランチから作る）
#   例）~/src/liftoff-hp     → https://preview-liftoff-hp.liftoff-358.workers.dev/
#       ~/src/colore-website → https://preview-colore-website.liftoff-358.workers.dev/
#   住所の後ろ（liftoff-358.workers.dev）は、サイトのフォルダに .okiba（1行：例 omise-site.workers.dev）があればそれに変わる
#   （ココナラのお店は別の Cloudflare アカウント omise-site に置く。2026/11/7 決定・11/9 作成）。.okiba がなければ今までどおり liftoff-358
#
# 使い方:  cd サイトのフォルダ && bash ~/src/liftoff-hp/tools/preview_push.sh [出ているか確かめる文字]
#   例:    bash ~/src/liftoff-hp/tools/preview_push.sh                 → 出して、トップが 200 で HEAD の index.html と同じ中身になるのを待つ
#          bash ~/src/liftoff-hp/tools/preview_push.sh 'id="irai-band"' → さらに、その文字がトップに何か所あるかも表示
#          bash ~/src/liftoff-hp/tools/preview_push.sh --close           → 納品後に確認用を閉じる（「確認用の公開は終わりました」の1枚にする。--dry を足すと出さずに中身だけ見る。2026/11/14）
#
# 決まり：--force は、この道具の中で preview ブランチに出すときだけ使う（main には絶対に出さない。下の PREVIEW_BRANCH は変えない）
set -u
PREVIEW_BRANCH='preview'
DEFAULT_DOMAIN='liftoff-358.workers.dev'
WAIT_SEC=300

# 公開先の住所の後ろを決める（push_small.sh と同じ読み方）：サイトのフォルダの .okiba があればその1行、なければ DEFAULT_DOMAIN
#   .okiba の書き方：住所だけを1行（例 omise-site.workers.dev）。# で始まる行と空行は飛ばす。https:// や最後の / は付けても消す
#   中身が空・英数字と . - 以外の文字がある・. がない、のときは 1 を返す（道具は止まる。だまって liftoff-358 にはしない）
read_okiba() {
  if [ ! -f "$1/.okiba" ]; then echo "$DEFAULT_DOMAIN"; return 0; fi
  d="$(grep -v '^[[:space:]]*#' "$1/.okiba" | grep -v '^[[:space:]]*$' | head -n 1 | sed 's/^[[:space:]]*//; s/[[:space:]]*$//; s#^https\{0,1\}://##; s#/*$##')"
  case "$d" in
    ''|*[!A-Za-z0-9.-]*) return 1 ;;
    *.*) echo "$d"; return 0 ;;
    *) return 1 ;;
  esac
}

# 今いるフォルダのリポジトリで動く（道具の置き場所ではなく）
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "❌ ここは git のフォルダではありません: $(pwd)。サイトのフォルダに cd してから動かしてください"; exit 1; }
cd "$ROOT" || exit 1
DOMAIN="$(read_okiba "$ROOT")" || { echo "❌ .okiba の中身が住所になっていません: $ROOT/.okiba（例のように1行だけ：omise-site.workers.dev）"; exit 1; }
if [ "$PREVIEW_BRANCH" = "main" ] || [ "$PREVIEW_BRANCH" = "master" ]; then
  echo "❌ 出す先が $PREVIEW_BRANCH になっています。この道具は preview 以外に出しません"; exit 1
fi
if [ ! -f wrangler.jsonc ]; then echo "❌ wrangler.jsonc がありません（Cloudflare の設定）。このフォルダは Cloudflare に出すサイトではないようです: $ROOT"; exit 1; fi

# wrangler.jsonc の "name" を読む（// の注釈は無視）
NAME="$(sed 's#//.*$##' wrangler.jsonc | tr -d '\n' | sed -n 's/.*"name"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')"
if [ -z "$NAME" ]; then echo "❌ wrangler.jsonc に \"name\" が見つかりません"; exit 1; fi
if ! sed 's#//.*$##' wrangler.jsonc | grep -q '"previews"'; then
  echo "❌ wrangler.jsonc に \"previews\": {} がありません。これがないと Cloudflare が preview ブランチの確認用ページを作りません。"
  echo "   wrangler.jsonc に  \"previews\": {}  を足して commit してから、もう一度動かしてください（本番の設定なので、main への push は許可をもらう）"
  exit 1
fi
PREVIEW_URL="https://preview-${NAME}.${DOMAIN}/"

# --close：納品（本番に出した）あとに確認用を閉じる（2026/11/14）。preview ブランチを「確認用の公開は終わりました」の1枚だけにする
#   作業中のフォルダ・main・HEAD は何も変えない（git の中だけで1枚のコミットを作り、preview にだけ --force で出す）。
#   また確認用が要るときは、ふつうに preview_push.sh を動かせば元に戻る
if [ "${1:-}" = "--close" ]; then
  TMPC="$(mktemp -d)"
  cat > "$TMPC/index.html" <<'HTML'
<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>確認用の公開は終わりました</title>
<style>body{margin:0;font-family:sans-serif;background:#f6f4ef;color:#333;text-align:center;padding:80px 20px;line-height:1.9}h1{font-size:20px;font-weight:700}</style></head>
<body><h1>確認用ページの公開は終わりました</h1><p>このページは、制作中の確認のためのものでした。<br>本番のページをご覧ください。</p></body></html>
HTML
  IDX="$(git hash-object -w "$TMPC/index.html")" || { echo "❌ 閉じるページを作れませんでした"; exit 1; }
  rm -rf "$TMPC"
  WR="$(git rev-parse HEAD:wrangler.jsonc)" || { echo "❌ HEAD に wrangler.jsonc がありません"; exit 1; }
  ENTRIES="$(printf '100644 blob %s\t404.html\n100644 blob %s\tindex.html\n100644 blob %s\twrangler.jsonc\n' "$IDX" "$IDX" "$WR")"
  if AI="$(git rev-parse -q --verify HEAD:.assetsignore)"; then ENTRIES="$ENTRIES$(printf '\n100644 blob %s\t.assetsignore' "$AI")"; fi
  TREE="$(printf '%s\n' "$ENTRIES" | git mktree)" || { echo "❌ 閉じるページの中身を作れませんでした"; exit 1; }
  C="$(git commit-tree "$TREE" -m '確認用を閉じる（納品済み）')" || { echo "❌ 閉じるコミットを作れませんでした"; exit 1; }
  echo "→ 確認用を閉じます: $PREVIEW_URL（preview ブランチだけ。main・作業中のフォルダは変えない）"
  if [ "${2:-}" = "--dry" ]; then echo "（--dry：出さずに終わります。作ったコミット $C）"; git ls-tree "$C"; exit 0; fi
  git push --force origin "$C:refs/heads/$PREVIEW_BRANCH" || { echo "❌ push できませんでした"; exit 1; }
  start=$(date +%s); ok=no
  while :; do
    curl -s "$PREVIEW_URL" | grep -q '確認用ページの公開は終わりました' && { ok=yes; break; }
    [ $(( $(date +%s) - start )) -ge $WAIT_SEC ] && break
    sleep 15
  done
  if [ "$ok" = "yes" ]; then echo "✅ 確認用を閉じました（$(( $(date +%s) - start ))秒後）: $PREVIEW_URL"; else echo "⚠️ まだ前のページが見えます。少し待ってもう一度開いて確かめてください: $PREVIEW_URL"; fi
  [ "$ok" = "yes" ]; exit $?
fi

echo "サイト: ${NAME}（${ROOT}）"
if [ -f .okiba ]; then echo "置き場所: ${DOMAIN}（.okiba から）"; fi
echo "出すコミット: $(git log --oneline -1)"
# 了承の止め役（2026/11/22 本番へ）：しさくんから来たお店は、写真の了承が「未」なら確認用にも出さない（確認用URLも外から見えるため。案件カードが無いお店は通る）
GUARD="$HOME/src/sonoba-shisaku/tools/honban_guard.py"
if [ -f "$GUARD" ]; then
  python3 "$GUARD" "$ROOT" || { echo "❌ 出していません：写真の了承が済んでいません（案件カード）"; exit 1; }
fi
if [ -n "$(git status --short | grep -v 'DS_Store' | grep -v '^??')" ]; then
  echo "⚠️ commit していない直しがあります（下）。出るのは commit した分だけです"
  git status --short | grep -v 'DS_Store' | grep -v '^??'
fi

# --force は preview にだけ（前回の preview を上書きして、いまの HEAD に置きかえる）
echo "→ origin の $PREVIEW_BRANCH ブランチに出します（--force は preview にだけ）"
git push --force origin "HEAD:refs/heads/$PREVIEW_BRANCH" || { echo "❌ push できませんでした"; exit 1; }

# Workers Builds が終わって、確認用URLのトップが HEAD の index.html と同じ中身になるのを待つ
TMP="$(mktemp -d)"
git show HEAD:index.html > "$TMP/head_index.html" 2>/dev/null || { echo "❌ HEAD に index.html がありません"; exit 1; }
echo "→ 確認用URLに出るのを待ちます（最大 ${WAIT_SEC} 秒）: $PREVIEW_URL"
start=$(date +%s); code=000; same=no
while :; do
  code=$(curl -s -o "$TMP/pub_index.html" -w '%{http_code}' "$PREVIEW_URL")
  if [ "$code" = "200" ] && cmp -s "$TMP/pub_index.html" "$TMP/head_index.html"; then same=yes; break; fi
  if [ $(( $(date +%s) - start )) -ge $WAIT_SEC ]; then break; fi
  sleep 15
done
took=$(( $(date +%s) - start ))

echo
echo "確認用URL: $PREVIEW_URL"
echo "  状態コード: ${code}（${took}秒後）"
if [ "$same" = "yes" ]; then
  echo "  トップの中身: ✅ HEAD の index.html と同じ"
elif [ "$code" = "200" ]; then
  echo "  トップの中身: ⚠️ 200 だが HEAD の index.html とまだ違う（Workers Builds が終わっていないかも。少し待ってもう一度）"
else
  echo "  トップの中身: ❌ まだ開けない（初回は Workers Builds が preview ブランチを作るのに数分かかる。少し待ってもう一度）"
  if [ "$code" = "404" ]; then
    # 2026/12/9 整備の箱5：${WAIT_SEC} 秒待っても 404 のときは、Workers Builds が preview の作りを始めていないか止まっていることが多い
    echo "  👉 ${WAIT_SEC}秒待っても 404 のままです。Cloudflare の画面 → Workers & Pages → ${NAME} → Deployments（Builds）で、"
    echo "     preview ブランチの最後の作りを開いて「Retry build」を押してください。押したら、この道具をもう一度動かすと出たか確かめられます"
  fi
fi
if [ $# -ge 1 ] && [ "$code" = "200" ]; then
  n=$(grep -c -- "$1" "$TMP/pub_index.html")
  echo "  「$1」: ${n} か所"
fi
echo
echo "次：確認用URLをチャットか iPhone で見て OK なら、main への push は許可をもらってから（git push origin main）。作業メモに確認用URLを書く"
[ "$same" = "yes" ]
