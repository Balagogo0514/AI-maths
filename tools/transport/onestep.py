"""一步生成的實測（Flow-Matching.md §5.1）。需要 numpy 與 scipy；用到 flow.py。

例子和 flow.py 相同：從標準高斯走到 -2、+2 兩團。用查表代替神經網路。
一、Consistency 與 MeanFlow 的等式。二、訓練切成 K 段、生成只走一步的誤差。
三、一步對應在 0 附近的形狀，以及限制斜率的後果。
"""
import math
import sys
from multiprocessing import Pool

sys.dont_write_bytecode = True
from flow import LINE, S1, flow, line_start, velocity
import numpy as np

KS = (1, 8, 32, 128, 256)
GRID = np.linspace(-6, 6, 6001)


def v(x, t):
    return velocity(x[:, None], t, LINE, S1)[:, 0]


def ride(x, t, s, n=400):
    """用四階 Runge-Kutta 從時間 t 走到 s。"""
    h = (s - t) / n
    for k in range(n):
        a = t + k * h
        k1 = v(x, a)
        k2 = v(x + h / 2 * k1, a + h / 2)
        k3 = v(x + h / 2 * k2, a + h / 2)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + v(x + h * k3, a + h))
    return x


def error(end):
    """終點分布和資料的搬土距離。"""
    return float(np.abs(np.sort(end) - line_start()[1]).mean())


def identities():
    """只測離 0 超過 0.3 的點：太靠近 0 時斜率太大，數值微分不可靠。"""
    r, h = np.random.default_rng(0), 1e-4
    same = mean = 0
    for t in (.1, .4, .7):
        for s in (.8, 1.):
            x = r.normal(0, 1.5, 100)
            x = x[abs(x) > .3]
            u = lambda x, t: (ride(x, t, s) - x) / (s - t)
            same = max(same, np.abs(ride(ride(x, t, t + .05), t + .05, s) - ride(x, t, s)).max())
            speed = v(x, t)
            slope = (u(x + h * speed, t + h) - u(x - h * speed, t - h)) / 2 / h
            mean = max(mean, np.abs(u(x, t) - (speed + (s - t) * slope)).max())
    return bool(same < 1e-10), bool(mean < 1e-6)


def taught(K):
    """f(x, t) = f(x + v/K, t + 1/K)，從 t = 1 往前算；生成只查一次表。"""
    f = GRID.copy()
    for k in range(K - 1, -1, -1):
        f = np.interp(GRID + v(GRID, k / K) / K, GRID, f)
    return error(np.interp(line_start()[0][:, 0], GRID, f))


def untaught(K):
    """不用平均速度：對所有經過 (x, t) 的直線，把下一點的答案取平均（高斯求積，沒有抽樣誤差）。"""
    node, weight = np.polynomial.hermite_e.hermegauss(21)
    weight = weight / weight.sum()
    f = GRID.copy()
    for k in range(K - 1, -1, -1):
        t = k / K
        var, cov = (1 - t) ** 2 + (t * S1) ** 2, t * S1 ** 2 - (1 - t)
        d = GRID[:, None] - t * LINE[:, 0]
        q = -d ** 2 / 2 / var
        w = np.exp(q - q.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        std = math.sqrt(max(1 + S1 ** 2 - cov ** 2 / var, 0))
        to = GRID[:, None, None] + (LINE[:, 0] + cov / var * d)[..., None] / K + std * node / K
        f = (w[..., None] * weight * np.interp(to, GRID, f)).sum((1, 2))
    return error(np.interp(line_start()[0][:, 0], GRID, f))


def plain(K):
    return error(flow(line_start()[0], K, LINE, S1)[0][:, 0])


def cut():
    """起點 ±0.001 的終點，以及 0 那一點斜率的數量級（兩邊密度的比）。"""
    a, b = ride(np.array([-.001, .001]), 0, 1, 4000)
    slope = math.exp((2 / S1) ** 2 / 2) * S1
    return round(float(a), 2), round(float(b), 2), round(math.log10(slope))


def limited():
    """把正確的對應限制在斜率 L 以內：掉在 -1 到 1 之間的百分比與誤差。"""
    x, goal = line_start()
    out = []
    for L in (2, 10, 50):
        end = np.sign(x[:, 0]) * np.minimum(np.abs(goal), L * np.abs(x[:, 0]))
        out.append((round(float((np.abs(end) < 1).mean() * 100), 1), round(error(end), 3)))
    return out


def main():
    with Pool() as p:
        many = [p.map_async(f, KS[::-1], 1) for f in (untaught, taught, plain)]
        one = [p.apply_async(f) for f in (identities, cut, limited)]
        no, yes, step = ([round(e, 3) for e in j.get()[::-1]] for j in many)
        same, edge, cap = (j.get() for j in one)
    bad = 0
    for name, got, want in (
            ('等式：（Consistency, MeanFlow）', same, (True, True)),
            ('一步，用精確速度教，K = 1, 8, 32, 128, 256', yes, [2.0, .106, .028, .008, .005]),
            ('一步，只用隨機配對的樣本', no, [2.0, .692, .319, .148, .102]),
            ('流匹配走 K 步', step, [2.0, .106, .027, .007, .003]),
            ('（-0.001 的終點, +0.001 的終點, 斜率的次方）', edge, (-1.05, 1.05, 9)),
            ('斜率上限 2, 10, 50：（中間的 %, 誤差）', cap, [(38.3, .634), (8.0, .09), (1.6, .013)])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
