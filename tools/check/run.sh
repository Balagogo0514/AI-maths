#!/usr/bin/env bash
# 發佈前一次跑完所有檢查。用法：bash tools/check/run.sh        （任何一項失敗就以非 0 結束）
set -u
cd "$(dirname "$0")"
[ -d node_modules ] || npm install --silent --no-audit --no-fund
rc=0
[ -d node_modules/@mathjax/src ] || npm install --silent --no-audit --no-fund
echo "== MathJax 4 公式（GitHub 用的版本）=="; node math4.mjs || rc=1
echo "== MathJax 公式 ==";           node math.js    || rc=1
echo "== 站內連結（錨點）==";         node links.mjs  || rc=1
echo "== 文字參考是否都已轉成連結（乾跑）=="; python3 linkify.py | head -3
echo "== 獨立公式區塊結構（cmark-gfm；需 pip install cmarkgfm，沒裝就略過）=="; python3 blocks.py | tail -2 || rc=1
echo "== 公式在 GitHub 上會不會走樣（離線；只列出，不算失敗。推送後可再跑 ghmath.py --live 對照實際輸出）=="
python3 ghmath.py --summary
echo "== GitHub 渲染陷阱與 SVG 合法性（既有筆記的舊問題只列統計，不算失敗；新筆記請單獨跑 lint.py docs/X.md，應為 0）=="
python3 lint.py --summary
exit $rc
