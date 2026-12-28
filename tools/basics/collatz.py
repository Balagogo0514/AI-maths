#!/usr/bin/env python3
"""重算冰雹猜想主筆記（docs/Collatz.md）表格與圖上的數字。

用法： python3 tools/basics/collatz.py [--json 檔案]
需要 numpy。有任何一項不符就以非 0 結束。都是有限範圍的計算，不是證明。
"""
import json
import math
import sys
from collections import Counter

import numpy as np

bad = 0
out = {}


def ck(name, got, want, tol=0):
    global bad
    if tol:
        ok = np.shape(got) == np.shape(want) and bool(np.all(np.abs(np.subtract(got, want, dtype=float)) <= tol))
    else:
        ok = got == want
    bad += not ok
    print("相符" if ok else "不符", name, got)


def f(n): return n // 2 if n % 2 == 0 else 3 * n + 1


def orbit(n):
    o = [n]
    while n != 1:
        n = f(n)
        o.append(n)
    return o


def records():
    N = 10 ** 6
    # 每一步同時處理所有還沒到 1 的數
    n = np.arange(N + 1, dtype=np.int64)
    st, live = np.zeros(N + 1, np.int32), np.arange(2, N + 1)
    v = n[live]
    k = 0
    while len(live):
        k += 1
        v = np.where(v % 2 == 0, v // 2, 3 * v + 1)
        done = v == 1
        st[live[done]] = k
        live, v = live[~done], v[~done]
    rec = []
    for e in range(1, 7):
        i = int(st[:10 ** e + 1].argmax())
        rec.append((i, int(st[i]), max(orbit(i))))
    ck("步數紀錄（起點、步數、峰值）", rec, [(9, 19, 52), (97, 118, 9232), (871, 178, 190996), (6171, 261, 975400), (77031, 350, 21933016), (837799, 524, 2974984576)])
    m = np.arange(2, 10 ** 5 + 1)
    ck("n ≤ 1e5：步數 ÷ ln n 的平均", float((st[m] / np.log(m)).mean()), 10.2, .06)
    ck("3 / ln(4/3)", 3 / math.log(4 / 3), 10.43, .005)
    o = orbit(27)
    ck("27：步數、峰值、第幾步", (len(o) - 1, max(o), o.index(max(o))), (111, 9232, 77))
    ck("25 到 31 的步數", st[25:32].tolist(), [23, 10, 111, 18, 18, 18, 106])
    out["o27"], out["steps"] = o, st[:1001].tolist()


def tree():
    lev = [[1]]
    seen = {1}
    for _ in range(9):
        nx = []
        for n in lev[-1]:
            for m in ([2 * n] + ([(n - 1) // 3] if n % 6 == 4 else [])):
                if m not in seen:
                    seen.add(m)
                    nx.append(m)
        lev.append(nx)
    ck("反向樹每層節點數", [len(x) for x in lev], [1, 1, 1, 1, 1, 2, 2, 4, 4, 6])
    ck("第 9 層", sorted(lev[9]), [12, 13, 80, 84, 85, 512])
    m = 3 * np.arange(1, 2 ** 17, 2) + 1
    c = Counter(np.log2(m & -m).astype(int).tolist())
    ck("v = 1..5 的比例", [c[k] / 2 ** 16 for k in range(1, 6)], [.5, .25, .125, .0625, .03125], 1e-4)
    ck("每個奇數步 ln n 的平均變化", math.log(3 / 4), -.288, 5e-4)


def variants():
    def cycle(a, r, n):
        seen, k = set(), 0
        while n not in seen:
            if n > 10 ** 60 or k > 20000:
                return None
            seen.add(n)
            n, k = (n // 2 if n % 2 == 0 else a * n + r), k + 1
        s, x = n, n
        while True:
            x = x // 2 if x % 2 == 0 else a * x + r
            s = min(s, x)
            if x == n:
                return s
    want = {(3, 1): ([1], 0), (3, -1): ([1, 5, 17], 0), (3, 5): ([1, 5, 19, 23, 187, 347], 0),
            (5, 1): ([1, 13, 17], 87), (5, -1): ([1], 81), (7, 1): ([1], 98)}
    for (a, r), (mins, pct) in want.items():
        res = [cycle(a, r, n) for n in range(1, 2001)]
        ck(f"{a}n{r:+d}：循環最小元", sorted({x for x in res if x}), mins)
        ck(f"{a}n{r:+d}：超過上限的百分比", 100 * res.count(None) / 2000, pct, .6) if pct else ck(f"{a}n{r:+d}：超過上限", res.count(None), 0)
    ck("漂移 ln(q/4)", [math.log(q / 4) for q in (3, 5, 7)], [-.288, .223, .560], 5e-4)
    neg = {min(cycle_neg(-n)) for n in range(1, 2001)}
    ck("負整數的循環最小元", sorted(neg), [-272, -20, -2])

    def longest(D, step, stop):
        v = np.arange(2 ** D, dtype=np.int64)
        s, live, k = np.zeros(2 ** D, int), np.arange(2, 2 ** D), 0
        v = v[live]
        while len(live):
            k += 1
            v = step(v)
            d = stop(v)
            s[live[d]] = k
            live, v = live[~d], v[~d]
        return [int(s[:2 ** d].max()) for d in range(2, D + 1)]
    poly = longest(18, lambda v: np.where(v & 1, ((v << 1) ^ v) ^ 1, v >> 1), lambda v: v <= 1)
    integ = longest(17, lambda v: np.where(v & 1, 3 * v + 1, v >> 1), lambda v: v == 1)
    ck("次數 < 17 的多項式最多幾步", poly[15], 86)
    ck("n < 2^17 的整數最多幾步", integ[15], 353)
    out["poly"], out["integ"] = poly[:16], integ

    def jug(a):
        o = [a]
        while a != 1:
            a = math.isqrt(a if a % 2 == 0 else a ** 3)
            o.append(a)
        return o
    J = {n: jug(n) for n in range(2, 301)}
    dg = {n: len(str(max(o))) for n, o in J.items()}
    ck("Juggler：步數、峰值位數（9、19、37、77）", [(len(J[n]) - 1, dg[n]) for n in (9, 19, 37, 77)], [(7, 3), (9, 3), (17, 14), (19, 7)])
    ck("Juggler 2–300 峰值最大", max((d, n) for n, d in dg.items()), (271, 193))
    out["j37"] = [len(str(x)) for x in J[37]]


def cycle_neg(n):
    seen = {}
    o = []
    while n not in seen:
        seen[n] = len(o)
        o.append(n)
        n = f(n)
    return o[seen[n]:]


def F(z): return z + (1 - (2 * z + 1) * np.cos(np.pi * z)) / 4


def grid(x0, x1, y0, y1, w, h, it=60):
    z = (np.linspace(x0, x1, w)[None] + 1j * np.linspace(y1, y0, h)[:, None]).ravel()
    k, live = np.full(z.size, it), np.arange(z.size)
    for i in range(it):
        z = F(z)
        esc = np.abs(z.imag) > 12
        k[live[esc]] = i + 1
        live, z = live[~esc], z[~esc]
    return k.reshape(h, w)


def complex_plane():
    n = np.arange(1, 40)
    T = np.where(n % 2, (3 * n + 1) // 2, n // 2)
    ck("延拓在 n = 1..39 等於 T(n)：最大誤差 < 1e-9", bool(np.abs(F(n.astype(float)) - T).max() < 1e-9), True)
    z = np.random.default_rng(0).uniform(-3, 3, (2, 2000))
    z = z[0] + 1j * z[1]
    a = z / 2 * np.cos(np.pi * z / 2) ** 2 + (3 * z + 1) / 2 * np.sin(np.pi * z / 2) ** 2
    ck("兩種寫法相同：相對誤差 < 1e-11", bool(np.max(np.abs(a - F(z)) / (1 + np.abs(a))) < 1e-11), True)
    k = grid(-2.5, 4.5, -1.5, 1.5, 520, 223)
    ck("60 次仍不逃逸的百分比", float(100 * (k == 60).mean()), 12.0, .3)
    ck("0 不動、1 與 2 互換", [float(F(np.float64(v))) for v in (0, 1, 2)], [0, 2, 1], 1e-12)


if __name__ == "__main__":
    for part in (records, tree, variants, complex_plane):
        part()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("\n全部相符" if not bad else f"\n{bad} 項不符")
    sys.exit(bool(bad))
