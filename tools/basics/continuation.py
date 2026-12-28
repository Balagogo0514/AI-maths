"""解析延拓筆記的數字：冪級數重新展開、Γ 與 ζ 的延拓、函數方程式、零點計數、顯式公式、多值與缺項級數。
都是有限個點的數值檢查，不是證明。零點計數靠 mpmath 的 nzeros 與 zetazero。
需要 numpy、mpmath。用法： python3 tools/basics/continuation.py [--json 輸出檔]
"""
import cmath, json, math, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from mpmath import mp, mpc, mpf

bad = 0
out = {}
S1 = "0.5+14.134725141734693790457251983562j"


def check(name, got, want, tol=0):
    global bad
    ok = got == want if not tol else bool(np.all(np.abs(np.array(got, complex) - np.array(want, complex)) <= tol))
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


def r(x, n):
    x = complex(x)
    return round(x.real, n) if abs(x.imag) < 1e-15 else [round(x.real, n), round(x.imag, n)]


def reexpand():
    """只用原級數的係數（全是 1）算新係數，不用封閉式"""
    mp.dps = 80
    z = mpc("0.8", "0.8")
    exact = 1 / (1 - z)
    out["reexp"] = []
    for c in (mpc(0, "0.5"), mpc("0.4", "0.4")):
        b = [mpc(0)] * 81
        for k in range(81):
            t = mpc(1)                                   # C(n,k) c^(n-k)，從 n = k 開始
            for n in range(k, k + 1500):
                b[k] += t
                t = t * c * (n + 1) / (n + 1 - k)
                if abs(t) < mpf(10) ** -75:
                    break
        s, w, err = mpc(0), mpc(1), []
        for k in range(81):
            s += b[k] * w
            w *= z - c
            err.append(float(abs(s - exact)))
        rad, d = float(abs(1 - c)), float(abs(z - c))
        out["reexp"].append(err)
        check(f"中心 {complex(c)}：半徑、距離、距離比、實測每項誤差比", [round(v, 3) for v in (rad, d)] + [round(v, 2) for v in (d / rad, (err[80] / err[40]) ** (1 / 40))],
              [1.118, 0.854, 0.76, 0.76] if not c.real else [0.721, 0.566, 0.78, 0.78])
        check("  80 項後的值與誤差", [r(s, 4), float("%.0e" % err[79])], [[0.2941, 1.1765], 5e-10 if not c.real else 4e-9])
    check("原級數前 200 項的和（大小）", float("%.0e" % float(abs(sum(z ** n for n in range(200))))), 6e10)


def gamma_zeta():
    mp.dps = 30
    check("Γ(−1.5)：遞迴、4√π/3", [r(mp.gamma(.5) / .75, 8), r(4 * mp.sqrt(mp.pi) / 3, 8)], [2.3632718, 2.3632718], 1.1e-8)
    check("ζ 在 2、0.5、0、−1、−2、−3", [r(mp.zeta(s), 6) for s in (2, .5, 0, -1, -2, -3)], [1.644934, -1.460355, -.5, -.083333, 0, .008333])
    check("ζ(1+10⁻⁶)", round(float(mp.zeta(1 + mpf(10) ** -6))), 1000001)
    chi = lambda s: 2 ** s * mp.pi ** (s - 1) * mp.sin(mp.pi * s / 2) * mp.gamma(1 - s)
    check("方程式搬值：ζ(−1)", r(chi(mpf(-1)) * mp.pi ** 2 / 6 * -12, 12), 1.0)
    a = np.cumsum((-1.0) ** np.arange(10 ** 5) / np.sqrt(np.arange(1, 10 ** 5 + 1)))
    check("η(0.5)：由 ζ、由相鄰部分和平均", [round(float((1 - mp.sqrt(2)) * mp.zeta(.5)), 8), round((a[-1] + a[-2]) / 2, 8)], [.60489864] * 2, 1.1e-8)
    s = 1 + 2j * mp.pi / mp.log(2)
    check("s = 1+2πi/ln 2：分母與 η 都是 0，但 ζ 有限", [r(abs(1 - 2 ** (1 - s)), 9), r(abs(mp.altzeta(s)), 9), r(abs(mp.zeta(s)), 3)], [0, 0, 1.351])
    check("1+2+…+10⁴", sum(range(10 ** 4 + 1)), 50005000)

    def em(s, N=10, P=4):
        v = sum(mpf(n) ** -s for n in range(1, N)) + mpf(N) ** (1 - s) / (s - 1) + mpf(N) ** -s / 2
        for k in range(1, P + 1):
            v += mp.bernoulli(2 * k) / mp.factorial(2 * k) * mp.rf(s, 2 * k - 1) * mpf(N) ** (-s - 2 * k + 1)
        return v
    check("Euler–Maclaurin 的誤差（10⁻¹³）", [round(float(abs(em(mpf(s)) - mp.zeta(s))) * 1e13) for s in ("2", "0.5", "-1")], [7, 4, 0])
    check("  s = 2、0.5 的值", [r(em(mpf(2)), 11), r(em(mpf("0.5")), 11)], [1.64493406685, -1.46035450881])

    psi = lambda x: sum(mp.exp(-mp.pi * n * n * x) for n in range(1, 7))
    comp = lambda s: mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s)
    pts = (mpc(.5, 2), mpc(-1, "0.3"), mpc(3))
    right = [-1 / s - 1 / (1 - s) + mp.quad(lambda x: (x ** (s / 2 - 1) + x ** ((1 - s) / 2 - 1)) * psi(x), [1, 2, 4, 8, 25]) for s in pts]
    check("Riemann 積分表示：三點的值", [r(v, 12) for v in right], [-.213223462735, [.452008089627, .20165056001], .191313298016])
    check("  與左邊相差都小於 10⁻²⁸", all(abs(v - comp(s)) < 1e-28 for s, v in zip(pts, right)), True)
    check("ζ(s) − 1/(s−1)", [r(mp.zeta(1 + mpf(10) ** -k) - mpf(10) ** k, 10) for k in (3, 6, 9)], [.5772884759, .5772157377, .577215665])
    xi = lambda s: s * (s - 1) * comp(s) / 2
    q = (mpc("0.3", 2), mpc(2, 5), mpc("-1.5", 1))
    check("ξ(s) = ξ(1−s) 三點", [r(xi(s), 9) for s in q] + [all(abs(xi(s) - xi(1 - s)) < 1e-28 for s in q)],
          [[.453448619, -.008436738], [.273593944, .103070575], [.530615038, -.048941973], True])
    check("ξ 在 0、1 附近", [r(xi(mpf(10) ** -12), 6), r(xi(1 + mpf(10) ** -12), 6)], [.5, .5])
    check("ζ(−2)、ζ(−4)、ζ(−6)", [float(abs(mp.zeta(k))) for k in (-2, -4, -6)], [0, 0, 0])
    out["gamma"] = [[x, float(mp.gamma(x))] for x in np.arange(-3.99, 4.001, .01) if abs(x - round(x)) > .005 or x > .5]
    out["zeta"] = [[float(x), float(mp.zeta(x))] for x in np.arange(-3, 4.001, .02) if abs(x - 1) > .01]


def zero_partial():
    mp.dps = 30
    s1 = mpc(S1.split("+")[0], S1.split("+")[1][:-1])
    z = mp.zetazero(1)
    check("第一個零點的虛部；ζ 在該點小於 10⁻²⁸", [round(float(z.imag), 10), bool(abs(mp.zeta(z)) < 1e-28)], [14.1347251417, True])
    n = np.arange(1, 10 ** 5 + 1)
    p = np.abs(np.cumsum(n ** -complex(s1)))
    out["partial"] = [float(p[10 ** k - 1]) for k in (2, 3, 4, 5)]
    check("原級數部分和的大小", [round(v, 3) for v in out["partial"]], [.709, 2.236, 7.071, 22.358])
    check("√N/|s₁|", [round(math.sqrt(10 ** k) / abs(complex(s1)), 3) for k in (2, 3, 4, 5)], [.707, 2.236, 7.07, 22.358])


def zeros_block(a):
    mp.dps = 15
    return [float(mp.zetazero(n).imag) for n in range(*a)]


def line_block(a):
    mp.dps = 15
    t = np.linspace(.5, 100, 4000)[a[0]:a[1]]
    return [float(abs(mp.zeta(mpc(1, x)))) for x in t]


def riemann_hypothesis():
    with ProcessPoolExecutor(4) as ex:
        g = sum(ex.map(zeros_block, [(1 + 20 * i, 21 + 20 * i) for i in range(10)]), [])
        L = sum(ex.map(line_block, [(500 * i, 500 * i + 500) for i in range(8)]), [])
    g = np.array(g)
    mp.dps = 15
    T = (50, 100, 200, 300)
    check("臨界帶內的零點數（nzeros）", [int(mp.nzeros(t)) for t in T], [10, 29, 79, 138])
    check("線上的零點數（zetazero）", [int(np.sum(g <= t)) for t in T], [10, 29, 79, 138])
    check("Riemann–von Mangoldt 主項", [round(t / 2 / math.pi * (math.log(t / 2 / math.pi) - 1) + 7 / 8, 2) for t in T], [9.42, 29.0, 79.19, 137.71])

    def true_psi(x):
        s = 0
        for p in range(2, int(x) + 1):
            if all(p % d for d in range(2, math.isqrt(p) + 1)):
                s += int(math.log(x) / math.log(p) + 1e-12) * math.log(p)
        return s

    def approx(x, M):
        rho = .5 + 1j * g[:M]
        return x - 2 * float(np.sum((np.exp(rho * math.log(x)) / rho).real)) - math.log(2 * math.pi) - .5 * math.log(1 - x ** -2)
    for x, w in ((100.5, [94.045, 98.662, 95.776, 94.905, 95.009, 93.91]), (1000.5, [996.681, 998.662, 997.77, 994.733, 994.31, 996.048])):
        check(f"ψ({x})：真值與取 0、10、50、100、200 個零點", [round(true_psi(x), 3)] + [round(approx(x, M), 3) for M in (0, 10, 50, 100, 200)], w)
    X = np.arange(2, 60, .1) + .013
    out["psi"] = [[float(x), true_psi(x), approx(x, 0), approx(x, 200)] for x in X]
    i = int(np.argmin(L))
    out["line1"] = L[::4]
    check("|ζ(1+it)| 取樣 4000 點的最小值與位置", [round(L[i], 4), round(float(np.linspace(.5, 100, 4000)[i]), 2)], [.3261, 14.11])

    n = 10 ** 6
    mu = np.ones(n + 1, int)
    sv = np.ones(n + 1, bool)
    for p in range(2, n + 1):
        if sv[p]:
            sv[p * p::p] = False
            mu[p::p] *= -1
            if p * p <= n:
                mu[p * p::p * p] = 0
    mu[0] = 0
    M = np.cumsum(mu)
    q = np.abs(M[2:]) / np.sqrt(np.arange(2, n + 1))
    check("Mertens：|M|/√x 的最大值、位置、M(10⁶)", [round(float(q.max()), 3), int(q.argmax()) + 2, int(M[n])], [.894, 5, 212])
    xs = np.unique(np.geomspace(2, n, 700).astype(int))
    out["mertens"] = [[int(x), float(M[x] / math.sqrt(x))] for x in xs]


def functional():
    mp.dps = 30
    chi = lambda s: 2 ** s * mp.pi ** (s - 1) * mp.sin(mp.pi * s / 2) * mp.gamma(1 - s)
    P = (mpc("0.3", "0.7"), mpc("-1.4", 2))
    check("Γ 反射公式", [r(mp.gamma(P[0]) * mp.gamma(1 - P[0]), 10)] + [bool(abs(mp.gamma(z) * mp.gamma(1 - z) - mp.pi / mp.sin(mp.pi * z)) < 1e-27) for z in P],
          [[.5662771244, -.401427077], True, True])
    s = mpc(-2, 3)
    ser = lambda w: mp.nsum(lambda n: n ** -w, [1, mp.inf], method="euler-maclaurin")
    check("把收斂區的值搬過來：ζ(−1.5)、ζ(−2+3i)", [r(chi(mpf("-1.5")) * ser(mpf("2.5")), 12), r(chi(s) * mp.zeta(1 - s), 9)], [-.02548520189, [.132971156, .1230533]])
    check("  與內建值相同", [bool(abs(chi(w) * mp.zeta(1 - w) - mp.zeta(w)) < 1e-27) for w in (mpf("-1.5"), s)], [True, True])
    beta = lambda s: 4 ** -s * (mp.zeta(s, .25) - mp.zeta(s, .75))
    ok = [bool(abs(beta(1 - s) - (2 / mp.pi) ** s * mp.sin(mp.pi * s / 2) * mp.gamma(s) * beta(s)) < 1e-10) for s in (mpc("0.3", 2), mpc(.5, 3), mpf(2))]
    check("β 的方程式三點", [r(beta(1 - mpc("0.3", 2)), 9)] + ok, [[1.077176937, -.329210893], True, True, True])
    check("β(−1)、β(0)、β(1)·4/π", [r(beta(mpf(-1)), 9), r(beta(mpf(0)), 9), r(beta(1 + mpf(10) ** -15) * 4 / mp.pi, 9)], [0, .5, 1])
    check("|χ(½+it)|，t = 1、5、14.1347、50", [r(abs(chi(mpc(.5, t))), 12) for t in (1, 5, 14.1347, 50)], [1, 1, 1, 1])
    s = mpc(.5, 3)
    check("ζ(½+3i)，直接與經方程式", [r(mp.zeta(s), 8), r(chi(s) * mp.zeta(1 - s), 8)], [[.53273667, -.07889651]] * 2)
    per = lambda z: 1 + mpf("0.1") * mp.sin(2 * mp.pi * z)
    G = lambda z: mp.gamma(z) * per(z)
    Z = (mpf("0.7"), mpc("1.3", .5), mpf("2.4"))
    check("G(z)/Γ(z) 三點", [r(per(z), 6) for z in Z], [.904894, [2.10246, -.356876], 1.058779])
    check("  G(z+1) = z·G(z)", all(abs(G(z + 1) - z * G(z)) < 1e-27 for z in Z), True)
    out["G"] = [[float(x), float(mp.gamma(x)), float(G(mpf(x)))] for x in np.arange(.5, 4.21, .02)]


def limits():
    n = 4000
    lg, sq = 0j, 1 + 0j
    for k in range(1, n + 1):
        z = cmath.exp(2j * math.pi * k / n)
        w = cmath.log(z)
        lg = w + 2j * math.pi * round((lg - w).imag / (2 * math.pi))
        q = cmath.sqrt(z)
        sq = q if abs(q - sq) < abs(q + sq) else -q
    check("繞一圈後的 log（虛部）與 √", [round(lg.imag, 4), round(sq.real, 6)], [6.2832, -1.0])

    def lac(z):
        s = 0
        for _ in range(60):
            s += z
            z = z * z
        return abs(s)
    U = (1, 1j, cmath.exp(1j * math.pi / 4))
    out["lac"] = [[round(float(lac(x * u)), 1) for u in U] for x in (.9, .99, .999, .9999)]
    check("Σ z^(2ⁿ) 沿三個方向", out["lac"], [[3.0, 1.0, 1.6], [6.3, 3.5, 3.5], [9.6, 6.7, 6.6], [13.0, 10.0, 9.8]])


if __name__ == "__main__":
    for f in (reexpand, gamma_zeta, zero_partial, riemann_hypothesis, functional, limits):
        f()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
