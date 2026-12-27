"""對偶問題的實測（Optimal-Transport.md §6.1）。只用標準庫，約 1 秒；用到 sinkhorn.py。

一、最好的價格碰到最低成本。二、Sinkhorn 輪流調價與下界。三、下界與運送成本夾住最低成本。
四、兩個倉庫的例子。五、一維時由價格合成的函數 h。
"""
import itertools
import math
import random
import sys
from multiprocessing import Pool

sys.dont_write_bytecode = True
from sinkhorn import cost, logsum, sinkhorn

N, EPS = 6, (1, .3, .1, .03)
R = range(N)


def problem(seed):
    """隨機成本與窮舉的最低成本（每邊平均分配）。"""
    r = random.Random(seed)
    C = [[r.random() for _ in R] for _ in R]
    return r, C, min(sum(C[i][j] for i, j in enumerate(p)) for p in itertools.permutations(R)) / N


def prices(C):
    """匈牙利演算法：回傳價格 f、g 與配對。"""
    n = len(C)
    u, v, owner, way = ([0] * (n + 1) for _ in range(4))
    for i in range(1, n + 1):
        owner[0], j0, low, used = i, 0, [math.inf] * (n + 1), [False] * (n + 1)
        while owner[j0]:
            used[j0], i0, step = True, owner[j0], math.inf
            for j in range(1, n + 1):
                if not used[j]:
                    c = C[i0 - 1][j - 1] - u[i0] - v[j]
                    if c < low[j]:
                        low[j], way[j] = c, j0
                    if low[j] < step:
                        step, j1 = low[j], j
            for j in range(n + 1):
                if used[j]:
                    u[owner[j]] += step
                    v[j] -= step
                else:
                    low[j] -= step
            j0 = j1
        while j0:
            owner[j0], j0 = owner[way[j0]], way[j0]
    return u[1:], v[1:], [(owner[j] - 1, j - 1) for j in range(1, n + 1)]


def strong(seed):
    """價格合法、收入等於最低成本、有運貨的路線價格等於運費；隨機定價都不超過最低成本。"""
    r, C, best = problem(seed)
    f, g, pairs = prices(C)
    ok = abs((sum(f) + sum(g)) / N - best) < 1e-12
    ok &= all(f[i] + g[j] <= C[i][j] + 1e-12 for i in R for j in R)
    ok &= all(abs(f[i] + g[j] - C[i][j]) < 1e-12 for i, j in pairs)
    for _ in range(200):
        f = [r.gauss(0, 1) for _ in R]
        g = [min(C[i][j] - f[i] for i in R) for j in R]
        ok &= (sum(f) + sum(g)) / N <= best + 1e-12
    return ok


def ascent(seed):
    """輪流調價 300 輪：目標只升不降，每輪的下界都成立；回傳最後和最低成本的差距。"""
    _, C, best = problem(seed)
    out = []
    for eps in EPS:
        f, g, last = [0] * N, [0] * N, -math.inf
        goal = lambda: (sum(f) + sum(g)) / N - eps * sum(math.exp((f[i] + g[j] - C[i][j]) / eps) for i in R for j in R)
        for _ in range(300):
            f = [-eps * (math.log(N) + logsum([(g[j] - C[i][j]) / eps for j in R])) for i in R]
            mid = goal()
            g = [-eps * (math.log(N) + logsum([(f[i] - C[i][j]) / eps for i in R])) for j in R]
            now = goal()
            assert last - 1e-12 <= mid <= now + 1e-12
            last = now
            assert all(f[i] + g[j] + eps * math.log(N) <= C[i][j] + 1e-12 for i in R for j in R)
            low = (sum(f) + sum(g)) / N + eps * math.log(N)
            assert low <= best + 1e-12
        out.append(best - low)
    return out


def squeeze(seed):
    """收斂後：下界 <= 最低成本 <= 運送成本，而且兩端相差不超過 eps * log n。"""
    _, C, best = problem(seed)
    good = 0
    for eps in EPS[:3]:
        P, t = sinkhorn(C, [1 / N] * N, [1 / N] * N, eps, 1e-9, 60000)
        up = cost(C, P)
        low = up + eps * sum(x * math.log(x) for r in P for x in r) + eps * math.log(N)
        good += bool(t) and low <= best + 1e-7 and best <= up + 1e-7 and up - low <= eps * math.log(N) + 1e-7
    return good


def slope(seed):
    """一維：坡度不超過 1 的 h，由兩邊累積數量的大小決定往上或往下，剛好達到搬土距離。"""
    r = random.Random(seed)
    x, y = ([r.random() for _ in R] for _ in range(2))
    pts = sorted(x + y)
    h = {pts[0]: 0}
    for a, b in zip(pts, pts[1:]):
        s = sum(t <= a for t in x) - sum(t <= a for t in y)
        h[b] = h[a] - (b - a) * ((s > 0) - (s < 0))
    ok = all(abs(h[a] - h[b]) <= abs(a - b) + 1e-12 for a in pts for b in pts)
    return ok and abs(sum(h[t] for t in x) - sum(h[t] for t in y) - sum(abs(a - b) for a, b in zip(sorted(x), sorted(y)))) < 1e-12


def example():
    """兩個倉庫：列舉唯一的自由變數得到最低成本，和價格 f = (0, -1)、g = (0, 1) 的收入比較。"""
    out = []
    for b2 in (5, 6):  # 單位是 0.1：倉庫 (6, 4)，店 (10 - b2, b2)
        best = min((6 - p) + (10 - b2 - p) for p in range(7) if 0 <= 10 - b2 - p <= 4)
        out.append((best / 10, (4 * -1 + b2 * 1) / 10))
    return out


def main():
    with Pool() as p:
        s, a, q, h = (p.map_async(f, range(100), 5) for f in (strong, ascent, squeeze, slope))
        s, a, q, h = s.get(), a.get(), q.get(), h.get()
    gaps = [(round(sum(c) / 100, 3), round(max(c), 3)) for c in zip(*a)]
    bad = 0
    for name, got, want in (
            ('最佳值相等、有運貨的路線價格 = 運費、隨機定價不超過', sum(s), 100),
            ('300 輪後下界的平均與最大差距，eps = 1, 0.3, 0.1, 0.03', gaps,
             [(1.518, 1.594), (0.324, 0.387), (0.058, 0.091), (0.007, 0.018)]),
            ('下界與運送成本夾住最低成本', sum(q), 300),
            ('兩個倉庫：（最低成本, 價格的收入），需求移動 0.1 前後', example(), [(.1, .1), (.2, .2)]),
            ('一維：h 達到搬土距離', sum(h), 100)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
