"""流匹配的實測（Flow-Matching.md）。需要 numpy 與 scipy：pip install numpy scipy。約 7 秒（4 核心）。

資料是幾團高斯，平均速度有精確公式，所以不必訓練網路。
一、平均速度的公式。二、步數與誤差。三、流的配對和最佳傳輸比較。
四、每批先配對的效果。五、reflow。六、速度與 score 的換算。
"""
import os
import sys
from multiprocessing import Pool
from statistics import NormalDist

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy.optimize import linear_sum_assignment

LINE, S1 = np.array([[-2.], [2.]]), .3
ANGLE = np.arange(8) * np.pi / 4
RING, S2 = 3 * np.c_[np.cos(ANGLE), np.sin(ANGLE)], .2


def velocity(x, t, M, s):
    """x_t = (1-t) x0 + t x1，x0 是標準高斯，x1 是中心 M、標準差 s 的幾團高斯。"""
    var = (1 - t) ** 2 + (t * s) ** 2
    d = x[:, None] - t * M[None]
    q = -(d ** 2).sum(-1) / 2 / var
    w = np.exp(q - q.max(1, keepdims=True))
    w /= w.sum(1, keepdims=True)
    return (w[..., None] * (M[None] + (t * s * s - (1 - t)) / var * d)).sum(1)


def flow(x, steps, M, s):
    """分 steps 步沿速度走；回傳終點與每個點走過的路長。"""
    length = np.zeros(len(x))
    for k in range(steps):
        step = velocity(x, k / steps, M, s) / steps
        x, length = x + step, length + np.linalg.norm(step, axis=1)
    return x, length


def table(a, b):
    return ((a[:, None] - b[None]) ** 2).sum(-1)


def mean_cost(a, b):
    return ((a - b) ** 2).sum(1).mean()


def spread(a, b):
    """t = 0.5 時，同一位置附近 16 個樣本的速度變異數。"""
    near = np.argpartition(table((a + b) / 2, (a + b) / 2), 16, 1)[:, :16]
    return (b - a)[near].var(1).sum(-1).mean()


def line_start(n=20000):
    q = NormalDist().inv_cdf
    half = np.array([S1 * q((i + .5) / (n // 2)) for i in range(n // 2)])
    return np.array([[q((i + .5) / n)] for i in range(n)]), np.concatenate([half - 2, half + 2])


def steps_table():
    x, goal = line_start()
    return [round(float(np.abs(np.sort(flow(x, k, LINE, S1)[0][:, 0]) - goal).mean()), 3) for k in (1, 2, 4, 8, 32, 128)]


def line_map():
    """一維：終點維持原本的順序（所以是依序配對），平均路長與直線距離。"""
    x, goal = line_start()
    end, length = flow(x, 2000, LINE, S1)
    same = bool((np.diff(end[:, 0]) > 0).all() and np.abs(end[:, 0] - goal).max() < .01)
    return same, round(float(length.mean()), 2), round(float(np.abs(end - x).mean()), 2)


def batches():
    """平均速度的公式（兩百萬個樣本），以及每批先用最佳傳輸配對的成本與分歧。"""
    r = np.random.default_rng(0)
    n, t = 2000000, .4
    a = r.standard_normal(n)
    b = LINE[r.integers(0, 2, n), 0] + S1 * r.standard_normal(n)
    x = (1 - t) * a + t * b
    gap = 0
    for p in (-1, -.3, .2, .8):
        v = (b - a)[abs(x - p) < .01]
        gap = max(gap, abs(v.mean() - velocity(np.array([[p]]), t, LINE, S1)[0, 0]) / (v.std() / len(v) ** .5))
    out = []
    for size in (1, 4, 16, 64, 256):
        A, B = [], []
        for _ in range(4096 // size):
            a = r.standard_normal((size, 2))
            b = RING[r.integers(0, 8, size)] + S2 * r.standard_normal((size, 2))
            A.append(a)
            B.append(b[linear_sum_assignment(table(a, b))[1]])
        a, b = np.concatenate(A), np.concatenate(B)
        out.append((round(float(mean_cost(a, b)), 2), round(float(spread(a, b)), 2)))
    return bool(gap < 4), out


def plane(seed):
    """二維四團高斯：隨機配對、流的配對、最佳配對的平均平方距離。"""
    r, n, s = np.random.default_rng(seed), 1500, .1
    M = r.normal(0, 2.5, (4, 2))
    a = r.standard_normal((n, 2))
    end, _ = flow(a, 1500, M, s)
    D = table(a, end)
    i, j = linear_sum_assignment(D)
    free = mean_cost(a, M[r.integers(0, 4, n)] + s * r.standard_normal((n, 2)))
    return tuple(round(float(v), 3) for v in (free, np.trace(D) / n, D[i, j].mean()))


def reflow():
    r = np.random.default_rng(5)
    a = r.standard_normal((4096, 2))
    b = RING[r.integers(0, 8, 4096)] + S2 * r.standard_normal((4096, 2))
    return tuple(round(float(spread(a, c)), 2) for c in (b, flow(a, 500, RING, S2)[0]))


def score():
    """v = (x + (1-t) * score) / t，score 用數值微分。"""
    r, s, h, worst = np.random.default_rng(1), .3, 1e-5, 0
    M, x = r.normal(0, 2, (4, 2)), r.normal(0, 2, (200, 2))
    for t in (.2, .5, .8):
        var = (1 - t) ** 2 + (t * s) ** 2
        logp = lambda z: np.log(np.exp(-table(z, t * M) / 2 / var).sum(1))
        g = np.stack([(logp(x + h * e) - logp(x - h * e)) / 2 / h for e in np.eye(2)], 1)
        worst = max(worst, np.abs(velocity(x, t, M, s) - (x + (1 - t) * g) / t).max())
    return bool(worst < 1e-7)


def main():
    with Pool() as p:
        jobs = [p.apply_async(f) for f in (batches, steps_table, line_map, reflow, score)]
        five = p.map_async(plane, range(1, 6), 1)
        (formula, groups), steps, line, again, same = (j.get() for j in jobs)
        five = five.get()
    bad = 0
    for name, got, want in (
            ('平均速度的公式和兩百萬個樣本一致（4 倍標準誤內）', formula, True),
            ('1, 2, 4, 8, 32, 128 步的誤差', steps, [2.0, .608, .206, .106, .027, .007]),
            ('一維：（終點是依序配對, 路長, 直線）', line, (True, 1.37, 1.2)),
            ('二維五組：（隨機, 流, 最佳傳輸）', five,
             [(8.668, 3.284, 3.272), (20.735, 11.729, 11.705), (26.178, 18.298, 18.257), (12.573, 6.531, 6.526), (9.801, 4.093, 4.071)]),
            ('每批 1, 4, 16, 64, 256 個：（成本, 分歧）', groups,
             [(10.89, 3.9), (6.95, 2.01), (4.51, .42), (3.79, .12), (3.54, .05)]),
            ('reflow 前後的分歧', again, (4.03, .01)),
            ('速度與 score 的換算', same, True)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
