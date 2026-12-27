"""引導生成（CFG）的實測（Flow-Matching.md §6.1）。需要 numpy，約 10 秒（4 核心）。

一維，每一類是幾團高斯，有條件與無條件的速度都有精確公式，不必訓練網路。
一、變準也變窄。二、丟掉靠近另一類的那一團，和「加強版分布」比較。
三、只在某段時間引導。四、速度外推等於 score 外推。
"""
import os
import sys
from multiprocessing import Pool
from statistics import NormalDist

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np

# (這一類的中心與權重, 全部資料的中心與權重, 標準差)
SIDES = (([1.], [1.]), ([1., -1.], [.5, .5]), .7)
PAIR = (([1.5, 4.], [.5, .5]), ([0, 1.5, 4.], [.5, .25, .25]), .5)


def velocity(x, t, mix, s):
    m, p = np.array(mix[0]), np.array(mix[1])
    var = (1 - t) ** 2 + (t * s) ** 2
    d = x[:, None] - t * m
    q = np.log(p) - d ** 2 / 2 / var
    w = np.exp(q - q.max(1, keepdims=True))
    w /= w.sum(1, keepdims=True)
    return (w * (m + (t * s * s - (1 - t)) / var * d)).sum(1)


def generate(case, w, lo=0, hi=1, n=20000, steps=1000):
    """只在 lo <= t < hi 引導，其餘時間 w = 1。"""
    cond, every, s = case
    q = NormalDist().inv_cdf
    x = np.array([q((i + .5) / n) for i in range(n)])
    for k in range(steps):
        t = k / steps
        c = velocity(x, t, cond, s)
        if w != 1 and lo <= t < hi:
            u = velocity(x, t, every, s)
            c = u + w * (c - u)
        x = x + c / steps
    return x


def sides(w):
    x = generate(SIDES, w)
    return round(float(x.mean()), 2), round(float(x.std()), 2), round(float((x < 0).mean() * 100), 2)


def pair(job):
    """靠近另一類的那團的占比（%）、太靠近另一類的比例（%）、那團的平均與標準差。"""
    x = generate(PAIR, *job)
    near = x[x < 2.75]
    shape = (round(float(near.mean()), 2), round(float(near.std()), 2)) if len(near) else None
    return round(len(near) / len(x) * 100), round(float((x < .75).mean() * 100), 1), shape


def stronger(w):
    """加強版分布 p(x)^(1-w) p(x|c)^w 裡，靠近另一類的那團的占比（%），用細格點積分。"""
    cond, every, s = PAIR
    x = np.linspace(-8, 14, 220001)
    log = lambda mix: np.logaddexp.reduce([np.log(p) - (x - m) ** 2 / 2 / s / s for m, p in zip(*mix)])
    q = (1 - w) * log(every) + w * log(cond)
    q = np.exp(q - q.max())
    return round(float(q[x < 2.75].sum() / q.sum() * 100))


def same_as_score():
    """v_w = (x + (1-t) * score_w) / t，其中 score_w 用同樣的權重外推。"""
    cond, every, s = PAIR
    x, h, worst = np.linspace(-2, 6, 200), 1e-5, 0
    for t in (.2, .5, .8):
        var = (1 - t) ** 2 + (t * s) ** 2
        log = lambda y, mix: np.logaddexp.reduce([np.log(p) - (y - t * m) ** 2 / 2 / var for m, p in zip(*mix)])
        c, u = ((log(x + h, m) - log(x - h, m)) / 2 / h for m in (cond, every))
        a, b = velocity(x, t, cond, s), velocity(x, t, every, s)
        worst = max(worst, np.abs(b + 3 * (a - b) - (x + (1 - t) * (u + 3 * (c - u))) / t).max())
    return bool(worst < 1e-6)


def main():
    spans = [(3, 0, .2), (3, .5, 1), (3, .8, 1)]
    with Pool() as p:
        one = p.map_async(sides, (1, 1.5, 2, 3, 8), 1)
        two = p.map_async(pair, [(w,) for w in (1, 1.5, 2, 3, 5)] + spans, 1)
        one, two = one.get(), two.get()
    share, late = [r[0] for r in two[:5]], two[6]
    bad = 0
    for name, got, want in (
            ('w = 1, 1.5, 2, 3, 8：（平均, 標準差, 錯的一側 %）', one,
             [(1.0, .7, 7.63), (1.26, .57, .61), (1.45, .51, .01), (1.73, .44, 0), (2.59, .35, 0)]),
            ('w = 1, 1.5, 2, 3, 5：靠近另一類那團的占比 %', share, [50, 35, 21, 4, 0]),
            ('同上，加強版分布', [stronger(w) for w in (1, 1.5, 2, 3, 5)], [50, 48, 46, 44, 42]),
            ('不引導、全程、0-0.2、0.5-1、0.8-1：（占比 %, 太靠近 %）', [r[:2] for r in (two[0], two[3], *two[5:])],
             [(50, 3.3), (4, 0), (25, .5), (49, 0), (50, 1.1)]),
            ('那一團的（平均, 標準差）：不引導、後半段引導', [two[0][2], late[2]], [(1.5, .49), (1.77, .3)]),
            ('速度外推 = score 外推', same_as_score(), True)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
