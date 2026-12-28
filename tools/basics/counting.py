#!/usr/bin/env python3
"""重算 docs/Combinatorics.md 與 docs/Generating-Functions.md 的數字。

用法： python3 tools/basics/counting.py [--json 檔案]
只用標準函式庫。有任何一項不符就以非 0 結束。
大多是小規模的窮舉，不是一般性證明。
"""
import json
import math
import sys
from fractions import Fraction as Fr
from itertools import combinations, permutations, product

bad = 0
out = {}


def ck(name, got, want, tol=0):
    global bad
    if isinstance(want, (list, tuple)):
        ok = len(got) == len(want) and all(abs(a - b) <= tol for a, b in zip(got, want))
    else:
        ok = abs(got - want) <= tol
    bad += not ok
    t = str(got)
    print("相符" if ok else "不符", name, t if len(t) < 110 else t[:107] + "...")


def mul(a, b, n):
    r = [0] * (n + 1)
    for i, x in enumerate(a[:n + 1]):
        if x:
            for j, y in enumerate(b[:n + 1 - i]):
                r[i + j] += x * y
    return r


def repeat(a, k, n):
    """乘上 1/(1−x^k)：加一種可以重複用、大小為 k 的東西。"""
    a = a + [0] * (n + 1 - len(a))
    for i in range(k, n + 1):
        a[i] += a[i - k]
    return a


C, F = math.comb, math.factorial

# ---------- 基本計數 ----------
ck("5 個元素的排列", len(set(permutations(range(5)))), F(5))
ck("10!", F(10), 3628800)
ck("6 取 3 的窮舉", len(list(combinations(range(6), 3))), 20)
ck("52 取 5", C(52, 5), 2598960)
ck("52 取 5、看順序", math.perm(52, 5), 311875200)
ck("10 個元素的子集", sum(1 for _ in product((0, 1), repeat=10)), 1024)
ck("x1+x2+x3 = 10 的解", sum(1 for a in range(11) for b in range(11) if a + b <= 10), C(12, 2))
ck("BANANA 的排列", len(set(permutations("BANANA"))), 60)
ck("Pascal 恆等式不成立的次數（n ≤ 20）", sum(C(n, k) != C(n - 1, k - 1) + C(n - 1, k) for n in range(2, 21) for k in range(1, n)), 0)
ck("二項式定理 3^n", [sum(C(n, k) * 2 ** k for k in range(n + 1)) for n in range(15)], [3 ** n for n in range(15)])
ck("Vandermonde", sum(C(7, k) * C(9, 8 - k) for k in range(9)), C(16, 8))
st = [F(n) / (math.sqrt(2 * math.pi * n) * (n / math.e) ** n) for n in (5, 10, 20, 50)]
ck("Stirling 比值", st, [1.0168, 1.0084, 1.0042, 1.0017], 5e-5)

# ---------- 錯排 ----------
D = [sum((-1) ** k * C(n, k) * F(n - k) for k in range(n + 1)) for n in range(9)]
ck("錯排數（窮舉）", [sum(all(p[i] != i for i in range(n)) for p in permutations(range(n))) for n in range(9)], D)
ck("錯排數", D, [1, 0, 1, 2, 9, 44, 265, 1854, 14833])
ck("錯排的遞迴", [(n - 1) * (D[n - 1] + D[n - 2]) for n in range(2, 9)], D[2:])
ck("D_n / n!", [D[n] / F(n) for n in range(2, 9)], [.5, .3333, .375, .3667, .3681, .3679, .3679], 5e-5)
egf = mul([Fr((-1) ** k, F(k)) for k in range(9)], [1] * 9, 8)
ck("n! 乘 e^(−x)/(1−x) 的係數", [int(egf[n] * F(n)) for n in range(9)], D)

# ---------- Catalan ----------
cat = [1]
for n in range(100):
    cat.append(sum(cat[i] * cat[n - i] for i in range(n + 1)))
ck("Catalan 遞迴", cat[:10], [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862])
ck("Catalan 封閉式（n ≤ 100）", cat, [C(2 * n, n) // (n + 1) for n in range(101)])


def stay(n):
    """2n 步的 ±1 序列中，全程不低於 0 且回到 0 的個數（也就是合法括號數）。"""
    t = 0
    for s in product((1, -1), repeat=2 * n):
        h = 0
        for v in s:
            h += v
            if h < 0:
                break
        else:
            t += h == 0
    return t


ck("括號窮舉 n = 1..7", [stay(n) for n in range(1, 8)], cat[1:8])
ck("隨機漫步的機率", [cat[n] / 4 ** n for n in (3, 5, 7)], [.078125, .041016, .026184], 5e-7)


def triangulations(m):
    """凸 m 邊形：窮舉 m−3 條互不相交的對角線。"""
    dg = [(a, b) for a, b in combinations(range(m), 2) if 1 < b - a < m - 1]
    cross = lambda p, q: p[0] < q[0] < p[1] < q[1] or q[0] < p[0] < q[1] < p[1]
    return [s for s in combinations(dg, m - 3) if not any(cross(p, q) for p, q in combinations(s, 2))]


ck("3 到 8 邊形的三角剖分", [len(triangulations(m)) for m in range(3, 9)], cat[1:7])
out["pent"] = triangulations(5)


# ---------- 骨牌 ----------
def tilings(n):
    """2×n：每次填最左最上的空格，直放或橫放。"""
    res = []

    def go(full, done):
        free = next(((c, r) for c in range(n) for r in (0, 1) if (c, r) not in full), None)
        if free is None:
            res.append(done)
            return
        c, r = free
        for d in ((c, r + 1), (c + 1, r)):
            if d[1] < 2 and d[0] < n and d not in full:
                go(full | {free, d}, done + [(c, r, "v" if d[0] == c else "h")])
    go(frozenset(), [])
    return res


fib = [0, 1]
while len(fib) < 60:
    fib.append(fib[-1] + fib[-2])
ck("骨牌鋪法 n = 1..8", [len(tilings(n)) for n in range(1, 9)], fib[2:10])
out["til4"] = tilings(4)
ck("(1−x−x²)·ΣF_n x^n", mul([1, -1, -1], fib[:20], 19), [0, 1] + [0] * 18)
ck("(1−x−x²)·Σ鋪法 x^n", mul([1, -1, -1], fib[1:21], 19), [1] + [0] * 19)
phi = (1 + math.sqrt(5)) / 2
ck("Binet（n ≤ 20）", [(phi ** n - (1 - phi) ** n) / math.sqrt(5) for n in range(21)], fib[:21], 1e-9)
ck("F20 / F19", fib[20] / fib[19], phi, 5e-7)

# ---------- 鴿籠、生日、Ramsey ----------
S5, S7 = list(combinations(range(1, 13), 5)), list(combinations(range(1, 13), 7))
ck("5 個數必有差是 4 的倍數", [len(S5), sum(any((b - a) % 4 == 0 for a, b in combinations(s, 2)) for s in S5)], [792, 792])
ck("7 個數必有整除", [len(S7), sum(any(b % a == 0 for a, b in combinations(s, 2)) for s in S7)], [792, 792])
ck("7..12 中的整除對", sum(b % a == 0 for a, b in combinations(range(7, 13), 2)), 0)


def birthday(n): return 1 - math.prod((365 - i) / 365 for i in range(n))


ck("生日：22、23、40 人", [birthday(n) for n in (22, 23, 40)], [.4757, .5073, .8912], 5e-5)
ck("生日：70 人", birthday(70), .99916, 5e-6)


def good(n):
    """K_n 的紅藍染色中，沒有單色三角形的那些。"""
    e = {p: i for i, p in enumerate(combinations(range(n), 2))}
    tr = [sum(1 << e[p] for p in combinations(t, 2)) for t in combinations(range(n), 3)]
    return e, [m for m in range(1 << len(e)) if all(m & t and m & t != t for t in tr)]


e5, g5 = good(5)
ck("K5、K6 的好染法", [len(g5), len(good(6)[1])], [12, 0])
ck("K5 的好染法中，紅藍每點都各 2 條的個數", sum(all(sum(m >> i & 1 for p, i in e5.items() if v in p) == 2 for v in range(5)) for m in g5), 12)
ck("旅行推銷員路線", [F(n - 1) // 2 for n in (5, 10, 15, 20)], [12, 181440, 43589145600, 60822550204416000])
ck("20 個城市、每秒 10 億條要幾年", F(19) / 2 / 1e9 / 86400 / 365.25, 1.93, 5e-3)

# ---------- 生成函數 ----------
row = [1]
for _ in range(10):
    row = mul(row, [1, 1], 10)
ck("(1+x)^10", row, [C(10, k) for k in range(11)])
die = [0] + [1] * 6
d2 = mul(die, die, 12)
d3 = mul(d2, die, 18)
b2, b3 = [0] * 13, [0] * 19
for t in product(range(1, 7), repeat=2):
    b2[sum(t)] += 1
for t in product(range(1, 7), repeat=3):
    b3[sum(t)] += 1
ck("兩顆骰子", d2, b2)
ck("三顆骰子", d3, b3)
ck("三顆的和是 10", d3[10], 27)
mean = sum(k * v for k, v in enumerate(d2)) / 36
ck("兩顆的期望、變異數", [mean, sum(k * k * v for k, v in enumerate(d2)) / 36 - mean ** 2], [7, 35 / 6], 1e-12)
a, coins = [1] + [0] * 100, []
for k in (1, 5, 10, 25, 50):
    a = repeat(a, k, 100)
    coins.append(a[100])
ck("湊 100 分：一種一種加進硬幣", coins, [1, 21, 121, 242, 292])
ck("湊 100 分：迴圈窮舉", sum(1 for f in range(3) for q in range(5) for d in range(11) for n in range(21) if 50 * f + 25 * q + 10 * d + 5 * n <= 100), 292)
p = [1] + [0] * 1000
for k in range(1, 1001):
    p = repeat(p, k, 1000)


def parts(n, m):
    if n == 0:
        yield ()
    for k in range(min(n, m), 0, -1):
        for r in parts(n - k, k):
            yield (k,) + r


ck("分拆數 n = 1..12（窮舉）", [sum(1 for _ in parts(n, n)) for n in range(1, 13)], p[1:13])
ck("分拆數 1..10", p[1:11], [1, 2, 3, 5, 7, 11, 15, 22, 30, 42])
ck("分拆數 30、50、100", [p[30], p[50], p[100]], [5604, 204226, 190569292])
hr = lambda n: p[n] * 4 * n * math.sqrt(3) / math.exp(math.pi * math.sqrt(2 * n / 3))
ck("p(n) ÷ 近似：10、50、100、1000", [hr(n) for n in (10, 50, 100, 1000)], [.8731, .9386, .9563, .9860], 5e-5)
ck("10 的有序分拆", sum(C(9, k - 1) for k in range(1, 11)), 512)
ck("Catalan 的相鄰比", [cat[n + 1] / cat[n] for n in (10, 50)] + [2 * 201 / 102], [3.5, 3.885, 3.941], 5e-4)
ck("p(n+1) / p(n)：10、100、999", [p[n + 1] / p[n] for n in (10, 100, 999)], [1.333, 1.125, 1.040], 5e-4)
out["ratio"] = {"fib": [fib[n + 1] / fib[n] for n in range(1, 41)], "cat": [cat[n + 1] / cat[n] for n in range(1, 41)], "part": [p[n + 1] / p[n] for n in range(1, 41)]}
out["hr"] = [hr(n) for n in range(1, 201)]
out["bday"] = [birthday(n) for n in range(1, 71)]

# ---------- 機率 ----------
fx = [0] * 9
for t in permutations(range(8)):
    fx[sum(t[i] == i for i in range(8))] += 1
ck("不動點分佈 n = 8", [v / 40320 for v in fx[:6]], [.36788, .36786, .18403, .06111, .01562, .00278], 6e-6)
ck("Poisson(1)", [math.exp(-1) / F(k) for k in range(6)], [.36788, .36788, .18394, .06131, .01533, .00307], 6e-6)
ck("不動點期望 ×8!", sum(k * v for k, v in enumerate(fx)), 40320)
out["fix"] = [v / 40320 for v in fx[:6]]

N = 10 ** 6
z2, z4 = math.pi ** 2 / 6, math.pi ** 4 / 90
sq = bytearray([1]) * (N + 1)
for d in range(2, 1001):
    sq[d * d::d * d] = bytes(len(range(d * d, N + 1, d * d)))
tot = o2 = v1 = o23 = d6 = sf = 0.0
for n in range(1, N + 1):
    w = 1 / (n * n)
    tot += w
    sf += w * sq[n]
    if n % 2:
        o2 += w
        o23 += w * (n % 3 > 0)
    else:
        v1 += w * (n % 4 == 2)
        d6 += w * (n % 3 == 0)
ck("zeta 分佈的六個機率", [v / z2 for v in (1, o2, v1, o23, d6, sf)], [.60793, .75, .1875, 2 / 3, 1 / 36, 1 / z4], 5e-6)
ck("機率總和到 10^6", tot / z2, .9999994, 5e-8)
ck("C(n,4)/32 < 1 的最大 n", max(n for n in range(4, 20) if C(n, 4) < 32), 6)
ck("單色三角形的期望：K5、K6", [C(5, 3) / 4, C(6, 3) / 4], [2.5, 5])

if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
print("\n全部相符" if not bad else f"\n{bad} 項不符")
sys.exit(bool(bad))
