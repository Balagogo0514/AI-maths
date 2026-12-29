"""重算 docs/Information-Theory.md 新增圖表中的數字（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/info_figs.py
數字不符時以非 0 結束。數值相符不等於證明。
"""
import heapq
import sys
from itertools import count, product
from math import comb, e, exp, log2, pi, prod, sqrt

BAD = 0


def check(name, got, want, tol=6e-4):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


H = lambda p: -sum(v * log2(v) for v in p if v > 0)
hb = lambda p: H([p, 1 - p])


def huffman(p):
    """回傳每個符號的碼長。"""
    k, n = count(), [0] * len(p)
    q = [(v, next(k), [i]) for i, v in enumerate(p)]
    heapq.heapify(q)
    while len(q) > 1:
        a, b = heapq.heappop(q), heapq.heappop(q)
        for i in a[2] + b[2]:
            n[i] += 1
        heapq.heappush(q, (a[0] + b[0], next(k), a[2] + b[2]))
    return n


# §2.2 標準差都是 1 的三種分布：數值積分
def h(f, lo, hi, n=200000):
    d = (hi - lo) / n
    return sum(-v * log2(v) * d for v in (f(lo + (i + 0.5) * d) for i in range(n)) if v > 0)


r3 = sqrt(3)
check("高斯、拉普拉斯、均勻的微分熵", [
    h(lambda x: exp(-x * x / 2) / sqrt(2 * pi), -12, 12),
    h(lambda x: exp(-abs(x) * sqrt(2)) / sqrt(2), -25, 25),
    h(lambda x: 1 / (2 * r3), -r3, r3)], [2.047, 1.943, 1.792])
check("公式", [log2(2 * pi * e) / 2, log2(sqrt(2) * e), log2(2 * r3)], [2.047, 1.943, 1.792])

# §3.2 天氣：八成晴天（下雨 5%），兩成陰天（下雨 50%）
p = 0.8 * 0.05 + 0.2 * 0.5
check("會下雨的機率", p, 0.14)
check("不看天空、晴天、陰天、平均", [hb(p), hb(0.05), hb(0.5), 0.8 * hb(0.05) + 0.2 * hb(0.5)], [0.584, 0.286, 1, 0.429])

# §4.1 X 在 -2..2 等機率，Y = X²
xs = range(-2, 3)
check("共變異數", sum(x**3 for x in xs) / 5 - sum(xs) / 5 * sum(x * x for x in xs) / 5, 0, 1e-12)
check("互資訊 = H(Y)", log2(5) + H([0.2, 0.4, 0.4]) - log2(5), 1.522)

# §4.2 每傳一手，一成機率傳錯
def after(n):
    q = 0
    for _ in range(n):
        q = q * 0.9 + (1 - q) * 0.1
    return 1 - hb(q)


check("傳 1 到 6 手後剩下的資訊", [after(n) for n in range(1, 7)], [0.531, 0.320, 0.198, 0.125, 0.079, 0.050])

# §6 用錯分布編碼
P, Q = [1 / 2, 1 / 4, 1 / 8, 1 / 8], [1 / 8, 1 / 8, 1 / 4, 1 / 2]
check("用對、用錯的平均碼長", [sum(a * b for a, b in zip(P, huffman(v))) for v in (P, Q)], [1.75, 2.625])
check("差距 = KL(P‖Q)", sum(a * log2(a / b) for a, b in zip(P, Q)), 0.875)

# §7 Huffman
check("(1/2,1/4,1/8,1/8) 的碼長", huffman(P), [1, 2, 3, 3])
code = {"0": "A", "10": "B", "110": "C", "111": "D"}
out, buf = "", ""
for b in "0100110111":
    buf += b
    if buf in code:
        out, buf = out + code[buf], ""
check("0100110111 解碼成 ABACD，沒有剩餘", (out == "ABACD") and not buf, True)
per = []
for n in range(1, 9):
    w = [prod(t) for t in product((0.9, 0.1), repeat=n)]
    per.append(sum(a * b for a, b in zip(w, huffman(w))) / n)
check("(0.9,0.1) 每 1 到 8 個一組", per, [1, 0.645, 0.533, 0.493, 0.480, 0.470, 0.474, 0.476])
check("每個都不低於熵 0.469", [hb(0.1), min(per) >= hb(0.1)], [0.469, 1])

# §8 錯一成的通道：重複 n 次、多數決
rep = lambda n: sum(comb(n, k) * 0.1**k * 0.9 ** (n - k) for k in range(n // 2 + 1, n + 1))
check("重複 1、3、5、7、9 次的錯誤率", [rep(n) for n in (1, 3, 5, 7, 9)], [0.1, 0.028, 0.00856, 0.00273, 0.00089], 1e-5)
check("容量", 1 - hb(0.1), 0.531)

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
