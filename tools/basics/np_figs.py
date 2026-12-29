"""重算 docs/NP.md 新增圖表中的數字（只用 Python 標準庫，4 核心約 10 秒，單核心約 40 秒）。

用法：python3 tools/basics/np_figs.py [--json 檔名]
數字不符時以非 0 結束。都是小型例子與模擬，不是證明，也不是真實 solver 的實測。
"""
import json
import math
import random
import statistics
import sys
from itertools import combinations, permutations, product
from multiprocessing import Pool

BAD = 0
OUT = {}


def check(name, got, want, tol=1e-9):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


def table():
    F = [(1, 2, -3), (-1, 2, 3), (1, -2, 3)]
    rows = [[any((v[abs(x) - 1] == 1) == (x > 0) for x in c) for c in F] for v in product((0, 1), repeat=3)]
    check("八列中成立的列", [i for i, r in enumerate(rows) if all(r)], [0, 3, 5, 6, 7])
    OUT["rows"] = rows
    check("2^n 的位數級（n=10、20、30、100）", [2**10, 2**20, 2**30, round(math.log10(2**100), 1)], [1024, 1048576, 1073741824, 30.1])


def reduction():
    V = ["x1", "-x1", "x2", "-x2", "c1", "c2", "c-2"]
    E = [("x1", "-x1"), ("x2", "-x2"), ("c1", "c2"), ("c2", "c-2"), ("c1", "c-2"), ("c1", "x1"), ("c2", "x2"), ("c-2", "-x2")]
    cov = lambda C: all(a in C or b in C for a, b in E)
    check("圖中的 4 點覆蓋成立", cov({"x1", "x2", "c2", "c-2"}), 1)
    check("最小覆蓋的大小", min(k for k in range(8) if any(cov(set(C)) for C in combinations(V, k))), 4)


def tsp():
    D = {"AB": 10, "AC": 15, "AD": 20, "BC": 35, "BD": 25, "CD": 30}
    L = lambda t: sum(D["".join(sorted(t[i] + t[(i + 1) % 4]))] for i in range(4))
    check("三條環路", [L("ABCD"), L("ABDC"), L("ACBD")], [95, 80, 95])
    check("最短", min(L(("A",) + p) for p in permutations("BCD")), 80)
    check("環路數 (n-1)!/2（5、10、15、20 個城市）", [math.factorial(n - 1) / 2 for n in (5, 10, 15, 20)], [12, 181440, 43589145600, 60822550204416000])


def subset():
    A, T = [3, 34, 4, 12, 5, 2], 9
    row = [True] + [False] * T
    G = [row[:]]
    for a in A:
        row = [row[t] or (t >= a and row[t - a]) for t in range(T + 1)]
        G.append(row)
    OUT["dp"] = G
    check("動態規劃：目標 9 湊得到", G[-1][9], 1)
    check("第一次湊到 9 是看到第幾個數", next(i for i, r in enumerate(G) if r[9]), 5)
    check("最後湊不到的數（0 到 9）", [t for t in range(T + 1) if not G[-1][t]], [1])
    check("格子數：原本、數字放大 1000 倍", [6 * 10, 6 * 9001], [60, 54006])


def dpll(cl, n):
    """回傳（是否可滿足, 分支次數）。只有單位傳播與選最常出現的變數。"""
    cnt = 0

    def assign(cs, l):
        out = []
        for c in cs:
            if l in c:
                continue
            if -l in c:
                c = c - {-l}
                if not c:
                    return None
            out.append(c)
        return out

    def go(cs):
        nonlocal cnt
        while True:
            u = next((c for c in cs if len(c) == 1), None)
            if u is None:
                break
            cs = assign(cs, next(iter(u)))
            if cs is None:
                return False
        if not cs:
            return True
        f = {}
        for c in cs:
            for l in c:
                f[l] = f.get(l, 0) + 1
        l = max(f, key=lambda t: (f[t] + f.get(-t, 0), f[t], t))
        cnt += 1
        for s in (l, -l):
            d = assign(cs, s)
            if d is not None and go(d):
                return True
        return False

    return go(cl), cnt


def random3(rng, n, m):
    return [frozenset(v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)) for _ in range(m)]


def one_ratio(r, n=80, N=100):
    """n 個變數、每個變數平均 r 個子句：可滿足的百分比、分支次數的中位數與最大值。"""
    rng = random.Random(int(r * 10))
    res = [dpll(random3(rng, n, round(r * n)), n) for _ in range(N)]
    c = [k for _, k in res]
    return r, 100 * sum(s for s, _ in res) / N, statistics.median(c), max(c)


def phase():
    rng = random.Random(0)
    for _ in range(300):  # 先用窮舉核對求解程式
        F = random3(rng, 6, rng.randint(10, 40))
        brute = any(all(any((v[abs(x) - 1] == 1) == (x > 0) for x in c) for c in F) for v in product((0, 1), repeat=6))
        assert dpll(F, 6)[0] == brute
    R = [1, 2, 3, 3.5, 4, 4.3, 4.6, 5, 6, 7, 8]
    with Pool() as pool:
        rows = pool.map(one_ratio, sorted(R, key=lambda r: abs(r - 4.5)), chunksize=1)
    sat, med, mx = [], [], []
    for _, s, d, m in sorted(rows):
        sat.append(s)
        med.append(d)
        mx.append(m)
    OUT["phase"] = {"r": R, "sat": sat, "med": med, "max": mx}
    check("可滿足 %（每變數 1 到 8 個子句）", sat, [100, 100, 100, 100, 87, 54, 15, 0, 0, 0, 0])
    check("分支次數的中位數", med, [32, 36, 29, 24.5, 48, 174, 221.5, 171.5, 85.5, 50, 34])
    check("分支次數的最大值", mx, [36, 44, 69, 240, 739, 811, 588, 451, 175, 123, 83])


def best_of():
    check("單次成功率 1%，試 1、10、100、500 次至少對一次 %", [100 * (1 - 0.99**k) for k in (1, 10, 100, 500)], [1, 9.6, 63.4, 99.3], 0.05)


if __name__ == "__main__":
    for fn in (table, reduction, tsp, subset, phase, best_of):
        print("==", fn.__name__)
        fn()
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as fh:
            json.dump(OUT, fh)
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
