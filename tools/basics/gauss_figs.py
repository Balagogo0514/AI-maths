"""重算 docs/Gaussian-distribution.md 後來新增六張圖的數字（需要 numpy，約 1 秒）。

用法：python3 tools/basics/gauss_figs.py
數字不符時以非 0 結束。都是數值積分或公式值，相符不等於證明。
"""
import sys
from math import atan, erf, erfc, exp, log, pi, sqrt

import numpy as np

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    ok = np.allclose(got, want, rtol=0, atol=tol)
    BAD += not ok
    print("相符" if ok else "不符", name, np.round(got, 6).tolist(), "" if ok else f"筆記寫 {want}")


def phi(z):
    return np.exp(-np.asarray(z, float) ** 2 / 2) / sqrt(2 * pi)


def cdf(z):
    return (1 + erf(z / sqrt(2))) / 2


def integral(y, x):
    return float(((y[1:] + y[:-1]) / 2 * np.diff(x)).sum())


# §3.1 圓環
r = np.linspace(0, 12, 120001)
check("r·e^(−r²/2) 下的面積", integral(r * np.exp(-r ** 2 / 2), r), 1, 1e-6)
x = np.linspace(-12, 12, 240001)
check("I 與 I²", [integral(np.exp(-x ** 2 / 2), x), integral(np.exp(-x ** 2 / 2), x) ** 2], [2.5066, 6.2832])
check("最有份量的圓環在 r =", r[np.argmax(r * np.exp(-r ** 2 / 2))], 1, 1e-3)
check("半徑 1、2、3 以內佔的比例", [1 - exp(-k * k / 2) for k in (1, 2, 3)], [0.3935, 0.8647, 0.9889])

# §4 標準化：國文 80（平均 70、標準差 5），數學 85（平均 75、標準差 10）
check("兩科的 z", [(80 - 70) / 5, (85 - 75) / 10], [2, 1])
check("贏過多少人", [cdf(2), cdf(1)], [0.9772, 0.8413])

# §5.2 變異數從哪裡來
z2 = x ** 2 * phi(x)
check("z²φ(z) 下的面積", integral(z2, x), 1, 1e-6)


def share(a, b):                                    # |z| 在 a 與 b 之間：資料比例、變異數比例
    m = (x >= a) & (x <= b)
    return 2 * integral(phi(x[m]), x[m]), 2 * integral(z2[m], x[m])


SHARE = [share(0, 1), share(1, 2), share(2, 12)]
check("資料比例", [s[0] for s in SHARE], [0.6827, 0.2718, 0.0455])
check("對變異數的貢獻", [s[1] for s in SHARE], [0.1987, 0.5398, 0.2615])

# §6.2 多久遇到一次；厚尾：自由度 3 的 t 分布，縮放到標準差 1
TAIL = [erfc(k / sqrt(2)) for k in range(1, 6)]
check("幾次遇到一次", [1 / p for p in TAIL], [3.15, 21.98, 370.4, 15787, 1744278], 0.6)


def t3_tail(k):                                     # 兩側機率；t₃ 的標準差是 √3
    t = k * sqrt(3)
    return 2 * (0.5 - (atan(t / sqrt(3)) + (t / sqrt(3)) / (1 + t * t / 3)) / pi)


FAT = [t3_tail(k) for k in range(1, 6)]
t = np.linspace(-4000, 4000, 4000001)
d3 = 2 / (pi * sqrt(3) * (1 + t ** 2 / 3) ** 2)
check("t₃ 的變異數（數值積分）", integral(t ** 2 * d3, t), 3, 5e-3)
check("t₃ 尾巴公式與數值積分在 5σ 的差", FAT[4] - 2 * integral(d3[t >= 5 * sqrt(3)], t[t >= 5 * sqrt(3)]), 0, 1e-5)
check("厚尾：幾次遇到一次", [1 / p for p in FAT], [5.50, 24.68, 72.22, 162.20, 308.73], 0.01)

# §6.3 線性變換與相加
check("攝氏 20 ± 5 換成華氏", [20 * 1.8 + 32, 5 * 1.8], [68, 9])
g = np.linspace(-40, 40, 8001)
h = g[1] - g[0]
conv = np.convolve(phi(g / 3) / 3, phi(g / 4) / 4, "same") * h
check("標準差 3 與 4 相加，和標準差 5 的高斯最大差距", np.abs(conv - phi(g / 5) / 5).max(), 0, 1e-9)

# §7.1 三種誤差：很多小的、有一個特別大、相乘
STEP = 0.001


def box(half):
    n = round(half / STEP)
    k = np.ones(2 * n + 1)
    k[[0, -1]] = 0.5
    return k / k.sum()


def add(ps):
    out = np.ones(1)
    size = 1 << int(np.ceil(np.log2(sum(len(p) for p in ps))))
    f = np.ones(size // 2 + 1, complex)
    for p in ps:
        f = f * np.fft.rfft(p, size)
    out = np.fft.irfft(f, size)[: sum(len(p) for p in ps) - len(ps) + 1]
    return (np.arange(len(out)) - (len(out) - 1) / 2) * STEP, out / STEP


def moments(v, d):
    m = integral(v * d, v)
    s = sqrt(integral((v - m) ** 2 * d, v))
    return m, s, integral(((v - m) / s) ** 3 * d, v)


V1, D1 = add([box(0.5)] * 12)
V2, D2 = add([box(0.5)] * 11 + [box(5)])


def gap(v, d):                                      # 標準化後，累積分布與高斯的最大差距
    m, s, _ = moments(v, d)
    c = np.cumsum(d) * (v[1] - v[0]) - d * (v[1] - v[0]) / 2
    return max(abs(c[i] - cdf((v[i] - m) / s)) for i in range(0, len(v), 20))


check("12 個小誤差：標準差、與高斯的差距", [moments(V1, D1)[1], gap(V1, D1)], [1, 0.0023], 3e-4)
check("有一個特別大：標準差、差距、它佔的變異數", [moments(V2, D2)[1], gap(V2, D2), (100 / 12) / (111 / 12)], [3.0414, 0.0453, 0.9009], 1e-4)
# 相乘：每個因子在 0.7 到 1.3 之間均勻，取對數後就變成相加
lo, hi = log(0.7), log(1.3)
n = round((hi - lo) / STEP)
q = np.exp(np.linspace(lo, hi, n + 1))
q[[0, -1]] /= 2
q /= q.sum()
f = np.fft.rfft(q, 1 << 14) ** 12
pl = np.fft.irfft(f, 1 << 14)[: 12 * n + 1]
V3 = np.exp(12 * lo + np.arange(12 * n + 1) * (hi - lo) / n)
D3 = pl / ((hi - lo) / n) / V3
c3 = np.cumsum(pl)
sk = (1.09 ** 12 - 3 * 1.03 ** 12 + 2) / (1.03 ** 12 - 1) ** 1.5      # 由 E[U²]=1.03、E[U³]=1.09 直接算偏態
check("相乘的偏態，用公式", sk, 1.927)
check("相乘：平均、中位數、偏態", [integral(V3 * D3, V3), V3[np.searchsorted(c3, 0.5)], moments(V3, D3)[2]], [1, 0.836, 1.927], 1e-3)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
