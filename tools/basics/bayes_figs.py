"""重算 docs/Bayes.md 新增圖表中的數字（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/bayes_figs.py
數字不符時以非 0 結束。機率與人數是說明用的假設，不是真實資料。
"""
import sys
from itertools import product

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.5g}") for v in g], "" if ok else f"筆記寫 {want}")


def post(p, a, b):
    """先驗 p、似然 a（假設成立）與 b（不成立）的後驗。"""
    return p * a / (p * a + (1 - p) * b)


# §2 垃圾郵件：面積
b = (0.25 - 0.2 * 0.7) / 0.8
check("正常郵件出現 free 的比例與兩塊面積", [b, 0.2 * 0.7, 0.8 * b], [0.1375, 0.14, 0.11])
check("後驗", post(0.2, 0.7, b), 0.56)

# §4 三類：先驗最大的不一定贏
pri, lik = (0.5, 0.3, 0.2), (0.1, 0.4, 0.3)
sc = [x * y for x, y in zip(pri, lik)]
check("分數", sc, [0.05, 0.12, 0.06])
check("總和與後驗", [sum(sc)] + [x / sum(sc) for x in sc], [0.23, 0.217, 0.522, 0.261])

# §5.3 罕見疾病
n = 100000
check("10 萬人：有病、有病陽性、健康陽性、陽性總數", [n * 0.001, n * 0.001 * 0.99, n * 0.999 * 0.01, n * 0.001 * 0.99 + n * 0.999 * 0.01], [100, 99, 999, 1098])
p, seq = 0.001, [0.001]
for _ in range(3):
    p = post(p, 0.99, 0.01)
    seq.append(p)
check("連續 0 到 3 次獨立陽性", seq, [0.001, 0.0902, 0.9075, 0.99897])
prev = (0.0001, 0.001, 0.01, 0.1, 0.5)
check("盛行率 0.01%、0.1%、1%、10%、50% 的一次陽性", [post(q, 0.99, 0.01) for q in prev], [0.0098, 0.0902, 0.5, 0.9167, 0.99])

# §5.4 下雨、灑水器、地濕（任一個發生地就濕）
J = [(r, s, (0.2 if r else 0.8) * (0.1 if s else 0.9)) for r, s in product((0, 1), repeat=2)]
wet = sum(q for r, s, q in J if r or s)
check("地濕、看到地濕後下雨、又知道灑水器開著", [wet, sum(q for r, s, q in J if r) / wet, sum(q for r, s, q in J if r and s) / sum(q for r, s, q in J if s)], [0.28, 0.714, 0.2])

# §5.5 走廊機器人：10 格繞一圈，門在 1、2、6，感測九成準
door = {1, 2, 6}
B = [0.1] * 10


def sense(B):
    w = [v * (0.9 if i in door else 0.1) for i, v in enumerate(B)]
    return [v / sum(w) for v in w]


B1 = sense(B)
B2 = B1[-1:] + B1[:-1]
B3 = sense(B2)
check("第一次看到門後：門格、非門格", [B1[1], B1[0]], [0.2647, 0.0294])
check("往右一格再看到門：第 2 格、只對一半的格、都不對的格", [B3[2], B3[1], B3[0]], [0.664, 0.0738, 0.0082])

# §7.1 先驗的影響：成功 7 成的資料，10 次與 1000 次
mean = lambda a, c, k, n: (a + k) / (a + c + n)
check("沒有偏好 Beta(1,1)、偏低 Beta(2,8)：10 次", [mean(1, 1, 7, 10), mean(2, 8, 7, 10)], [0.667, 0.45])
check("同上：1000 次", [mean(1, 1, 700, 1000), mean(2, 8, 700, 1000)], [0.6996, 0.695])

# §7.3 同一個特徵重複算
check("free 算 1 到 4 次", [post(0.2, 0.7**k, b**k) for k in (1, 2, 3, 4)], [0.56, 0.866, 0.971, 0.994])

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
