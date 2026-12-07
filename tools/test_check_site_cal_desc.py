#!/usr/bin/env python3
"""check_site.py のテスト：予約カレンダーとつないだ松（店舗情報に class="cal-hrs"）の説明文に時間があれば ⚠️（2026/12/7 本人決定 5番）
使い方: python3 tools/test_check_site_cal_desc.py
  合格：つないだ松で説明文に「19時」→ ⚠️ [説明文の時間]／時間なし → 出ない／つないでいないお店で「19時」→ 出ない"""
import importlib.util, os, sys
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('check_site', os.path.join(here, 'check_site.py'))
cs = importlib.util.module_from_spec(spec); sys.argv = ['check_site.py']; spec.loader.exec_module(cs)
def run(desc, live):
    cs.results.clear()
    src = f'<head><meta name="description" content="{desc}"><meta property="og:description" content="{desc}"></head><dl><dd>' + \
          (f'<span class="cal-hrs" data-k="hours" data-api="https://u.test/api/cal/x">月〜金 10:00〜19:00</span>' if live else '月〜金 10:00〜19:00') + '</dd></dl>'
    cs.check_cal_desc(src, 'index.html')
    return [r for r in cs.results if r[1] == '説明文の時間']
ng = 0
for name, ok in [('つないだ松で「平日は19時まで」→ ⚠️', len(run('防府市の整体院。平日は19時まで。', True)) == 1 and run('平日は19時まで。', True)[0][0] == '⚠️'),
                 ('つないだ松で時間なし → 出ない', run('防府市の整体院。ネットで空いている時間を選べます。', True) == []),
                 ('つないでいないお店で「19時」→ 出ない', run('平日は19時まで。', False) == []),
                 ('「10:00」の形も見る', len(run('10:00から営業', True)) == 1)]:
    print(('OK ' if ok else 'NG ') + name); ng += 0 if ok else 1
cs.results.clear(); cs.check_cal_desc('<span class="cal-hrs" data-k="hours" data-api="x">a</span><section id="hours" class="sec hrs-sec">', 'access.html')
ok = any('営業時間の部品' in r[2] for r in cs.results); print(('OK ' if ok else 'NG ') + 'つないだ松に営業時間の部品(決まった時間の表)があれば ⚠️'); ng += 0 if ok else 1
print('合格' if not ng else f'不合格 {ng}')
sys.exit(1 if ng else 0)
