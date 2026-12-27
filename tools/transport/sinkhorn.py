"""Sinkhorn 與最佳傳輸的實測（Optimal-Transport.md）。只用標準庫，約 1 秒。

一、收斂的等式與收縮倍數。二、加熵後多花的成本。三、softmax 是只有列限制的解。
四、很多層混合矩陣相乘：softmax、Sinkhorn 與不處理的比較。五、一維的最佳傳輸。
"""
import itertools
import math
import random
import sys
from multiprocessing import Pool


def logsum(v):
    m = max(v)
    return m + math.log(sum(math.exp(x - m) for x in v))


def sinkhorn(C, a, b, eps, tol, cap):
    """在對數上計算；回傳 (P, 輪數)，沒收斂時輪數是 None。"""
    n, m = len(a), len(b)
    f, g = [0] * n, [0] * m
    for t in range(1, cap + 1):
        f = [math.log(a[i]) - logsum([g[j] - C[i][j] / eps for j in range(m)]) for i in range(n)]
        g = [math.log(b[j]) - logsum([f[i] - C[i][j] / eps for i in range(n)]) for j in range(m)]
        P = [[math.exp(f[i] + g[j] - C[i][j] / eps) for j in range(m)] for i in range(n)]
        if sum(abs(sum(r) - x) for r, x in zip(P, a)) < tol:
            return P, t
    return P, None


def cost(C, P):
    return sum(x * y for r, s in zip(C, P) for x, y in zip(r, s))


def kl(p, q):
    return sum(x * math.log(x / y) - x + y for x, y in zip(p, q))


def flat(M):
    return [x for r in M for x in r]


def tradeoff(seed):
    """6 x 6 的分配問題：各 eps 多花的成本與輪數。"""
    r = random.Random(seed)
    C = [[r.random() for _ in range(6)] for _ in range(6)]
    best = min(sum(C[i][j] for i, j in enumerate(p)) / 6 for p in itertools.permutations(range(6)))
    out = {}
    for eps in (1, .3, .1, .03):
        P, t = sinkhorn(C, [1 / 6] * 6, [1 / 6] * 6, eps, 1e-6, 2000)
        extra = cost(C, P) - best
        assert t is None or -1e-6 <= extra <= eps * math.log(6) + 1e-6
        out[eps] = extra, t
    return out


def identity(seed):
    """修正列前後，離答案的 KL 距離剛好減少 KL(a || r)；每輪收縮不超過理論倍數。"""
    r = random.Random(1000 + seed)
    a, b = ([r.random() + .1 for _ in range(k)] for k in (5, 7))
    a, b = [x / sum(a) for x in a], [x / sum(b) for x in b]
    D = [[r.random() for _ in b] for _ in a]
    star = sinkhorn(D, a, b, .2, 1e-14, 3000)[0]
    A = [[math.exp(-x / .2) for x in q] for q in D]
    spread = max(D[i][l] + D[k][j] - D[i][j] - D[k][l] for i in range(5) for k in range(5) for j in range(7) for l in range(7))
    bound, worst, gap, osc = math.tanh(spread / .2 / 4) ** 2, 0, 0, []
    for t in range(12):
        R = [sum(q) for q in A]
        B = [[x * s / z for x in q] for q, s, z in zip(A, a, R)]
        if t:
            gap = max(gap, abs(kl(flat(star), flat(A)) - kl(flat(star), flat(B)) - kl(a, R)))
            v = [math.log(x / y) for x, y in zip(a, R)]
            osc.append(max(v) - min(v))
        c = [sum(q) for q in zip(*B)]
        A = [[x * s / z for x, s, z in zip(q, b, c)] for q in B]
    worst = max(y / x for x, y in zip(osc, osc[1:]) if x > 1e-9)
    assert worst <= bound
    return gap


def only_rows(seed):
    """max 平均分數 + tau * 熵：softmax 比隨機分布好，差距剛好是 tau * KL。"""
    r = random.Random(seed)
    s, tau = [r.random() for _ in range(5)], .3
    m = logsum([x / tau for x in s])
    p = [math.exp(x / tau - m) for x in s]
    val = lambda q: sum(x * y for x, y in zip(q, s)) - tau * sum(x * math.log(x) for x in q)
    for _ in range(500):
        q = [r.expovariate(1) + 1e-12 for _ in s]
        q = [x / sum(q) for x in q]
        if abs(val(p) - val(q) - tau * kl(q, p)) > 1e-9:
            return False
    return True


def mul(A, B):
    return [[sum(x * y for x, y in zip(r, c)) for c in zip(*B)] for r in A]


def norm(A):
    """最大放大倍數（最大奇異值），用冪次法。"""
    G = mul([list(c) for c in zip(*A)], A)
    v = [1 + .1 * i for i in range(len(A))]
    for _ in range(300):
        w = [sum(x * y for x, y in zip(r, v)) for r in G]
        z = math.sqrt(sum(x * x for x in w))
        v = [x / z for x in w]
    return math.sqrt(z)


def layers(seed):
    """60 層 4 x 4 混合矩陣（單位矩陣加雜訊）的乘積放大幾倍。"""
    r = random.Random(seed)
    I = [[float(i == j) for j in range(4)] for i in range(4)]
    raw, row, ds = I, I, I
    for _ in range(60):
        W = [[I[i][j] + r.gauss(0, .1) for j in range(4)] for i in range(4)]
        raw = mul(W, raw)
        E = [[math.exp(3 * x) for x in q] for q in W]
        row = mul([[x / sum(q) for x in q] for q in E], row)
        for _ in range(20):
            E = [[x / sum(q) for x in q] for q in E]
            c = [sum(q) for q in zip(*E)]
            E = [[x / z for x, z in zip(q, c)] for q in E]
        ds = mul(E, ds)
    return norm(raw), norm(row), norm(ds)


def line(seed):
    """一維、成本是距離：由小到大依序配對就是最佳；也等於累積分布差的面積。"""
    r = random.Random(seed)
    x, y = (sorted(r.random() for _ in range(6)) for _ in range(2))
    best = min(sum(abs(x[i] - y[j]) for i, j in enumerate(p)) for p in itertools.permutations(range(6))) / 6
    pts = sorted(x + y)
    area = sum((v - u) * abs(sum(t <= u for t in x) - sum(t <= u for t in y)) / 6 for u, v in zip(pts, pts[1:]))
    return abs(best - sum(abs(u - v) for u, v in zip(x, y)) / 6) < 1e-12 and abs(best - area) < 1e-12


def main():
    N = range(100)
    with Pool() as p:
        t, i, s, l, o = (p.map_async(f, N, 5) for f in (tradeoff, identity, only_rows, layers, line))
        t, i, s, l, o = t.get(), i.get(), s.get(), l.get(), o.get()
    table = []
    for eps in (1, .3, .1, .03):
        done = [x[eps] for x in t if x[eps][1]]
        turns = sorted(x[eps][1] or math.inf for x in t)
        table.append((round(sum(x for x, _ in done) / len(done), 3), turns[50], len(done)))
    mid = [sorted(x[k] for x in l)[50] for k in range(3)]
    P, _ = sinkhorn([[0, 1], [1, 0]], [.6, .4], [.5, .5], .2, 1e-9, 1000)
    rounds = []
    for t in range(1, 5):
        Q, _ = sinkhorn([[0, 1], [1, 0]], [.6, .4], [.5, .5], 1, 0, t)
        rounds.append((round(sum(Q[0]), 4), round(sum(Q[1]), 4), round(cost([[0, 1], [1, 0]], Q), 4)))
    bad = 0
    for name, got, want in (
            ('多花的成本、輪數中位數、收斂組數，eps = 1, 0.3, 0.1, 0.03', table,
             [(0.245, 4, 100), (0.139, 9, 100), (0.039, 31, 100), (0.007, 572, 76)]),
            ('收斂等式的誤差小於 1e-12', max(i) < 1e-12, True),
            ('softmax 是只有列限制的解', sum(s), 100),
            ('60 層相乘放大幾倍的中位數（不處理, softmax, Sinkhorn）', [round(x, 2) for x in mid], [3.86, 1.0, 1.0]),
            ('同上的最大值', [round(max(x[k] for x in l), 2) for k in range(3)], [22.31, 1.02, 1.0]),
            ('兩個倉庫的例子，eps = 1，前四輪的列總和與成本', rounds,
             [(.5793, .4207, .2763), (.5958, .4042, .2796), (.5992, .4008, .2803), (.5998, .4002, .2805)]),
            ('兩個倉庫的例子，eps = 0.2', [[round(x, 3) for x in q] for q in P], [[0.5, 0.1], [0.0, 0.4]]),
            ('一維：依序配對 = 最佳 = 累積分布差的面積', sum(o), 100)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
