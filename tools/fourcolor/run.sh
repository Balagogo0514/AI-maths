#!/usr/bin/env bash
# 重現圖論 §5.1 到 §5.5、§8.8、§8.9、§8.12 到 §8.14 的數字：可約構形的獨立核對、放電規則、五色定理、5 色清單定理、平面圖 3 著色、Grötzsch 定理、Kostochka–Yancey 定理、曲面著色、Brooks 定理、Vizing 定理、Tait 等價、Kőnig 定理、Galvin 定理與 Birkhoff–von Neumann 定理的實測。
# 需要 Coq 8.18、MathComp 2.1、g++、python3、git
#   Ubuntu 24.04：apt-get install coq libcoq-mathcomp-ssreflect libcoq-mathcomp
# 中間檔放在 $WORK（預設在系統暫存目錄），不寫進 repo。
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
WORK=${WORK:-${TMPDIR:-/tmp}/ai-maths-fourcolor}
SHA=43719c0fb5fb6cb0c8fc1c2db09efc632c23df90   # math-comp/fourcolor v1.3.1（CeCILL-B）
mkdir -p "$WORK"; cd "$WORK"

echo "[1/5] 三個小構形、五色定理、清單著色、3 著色、Grötzsch 定理、位能法、曲面著色、Brooks 定理、Vizing 定理、Tait 等價、Kőnig 定理、Galvin 定理、Birkhoff–von Neumann 定理（不需要 Coq）"
python3 "$HERE/small.py"
python3 "$HERE/five.py"
python3 "$HERE/listcolor.py"
python3 "$HERE/threecolor.py"
python3 "$HERE/grotzsch.py"
python3 "$HERE/potential.py"
python3 "$HERE/surface.py"
python3 "$HERE/brooks.py"
python3 "$HERE/vizing.py"
python3 "$HERE/tait.py"
python3 "$HERE/konig.py"
python3 "$HERE/galvin.py"
python3 "$HERE/birkhoff.py"

echo "[2/5] 取得並編譯需要的 Coq 檔（不是整份證明）"
[ -d src ] || git -c advice.detachedHead=false clone -q --depth 1 -b v1.3.1 https://github.com/math-comp/fourcolor src
[ "$(git -C src rev-parse HEAD)" = "$SHA" ] || { echo "原始碼版本不符"; exit 1; }
( cd src && coq_makefile -f _CoqProject -o Makefile.coq >/dev/null &&
  make -f Makefile.coq -j3 theories/{discharge,cfquiz,cfcontract,configurations}.vo ) >build.log 2>&1 ||
  { tail -20 build.log; exit 1; }

echo "[3/5] 印出規則與構形，還原成圖"
cp "$HERE/extract.v" . && coqc -R src/theories fourcolor extract.v >extract.log 2>&1 || { tail extract.log; exit 1; }
python3 "$HERE/decode.py"

echo "[4/5] 633 種構形與對照組（3 個程序，約 1–2 分鐘）"
g++ -O2 -o reduce "$HERE/reduce.cpp"
pids=()
for p in 0 1 2; do
  ( for n in 6 7 8 9 10 11 12 13 14; do ./reduce cfg.txt $p 3 $n; done >red$p.txt ) & pids+=($!)
done
for x in "${pids[@]}"; do wait "$x"; done
cat red[012].txt >red.txt
python3 "$HERE/report.py" controls cfg.txt red.txt ctl.txt
for n in 5 8 9 10 11 12; do ./reduce ctl.txt 0 1 $n; done >ctlred.txt

echo "[5/5] 放電規則：863 張隨機三角剖分（3 個程序，約 1–2 分鐘）"
pids=()
i=0; for c in 286 273 304; do i=$((i+1)); python3 "$HERE/discharge.py" $i $c >dis$i.txt & pids+=($!); done
for x in "${pids[@]}"; do wait "$x"; done
cat dis[123].txt >dis.txt

python3 "$HERE/report.py" check red.txt ctlred.txt dis.txt
