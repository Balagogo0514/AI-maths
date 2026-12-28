"""微分方程數值解筆記的檢查：階數、剛性、自動步長、能量、混沌、熱方程、對流方程、隨機微分方程、擴散模型取樣、倒著解。
需要 numpy、scipy。用法： python3 tools/basics/ode.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.integrate import solve_ivp

bad = 0
out = {}


def check(name, got, want, tol=0):
    """數字可帶容許誤差；其餘要完全相同。"""
    global bad
    num = isinstance(want, (int, float)) and not isinstance(want, bool)
    ok = abs(got - want) <= tol + 1e-12 if num else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


rd = lambda v, k=2: [round(float(x), k) for x in v]
e10 = lambda x: int(round(math.log10(x)))
sig = lambda x: float(f"{x:.2g}")


def euler(f, t, y, h):
    return y + h * f(t, y)


def heun(f, t, y, h):
    a = f(t, y)
    return y + h / 2 * (a + f(t + h, y + h * a))


def rk4(f, t, y, h):
    a = f(t, y)
    b = f(t + h / 2, y + h / 2 * a)
    c = f(t + h / 2, y + h / 2 * b)
    return y + h / 6 * (a + 2 * b + 2 * c + f(t + h, y + h * c))


def run(m, f, y, T, n):
    h = T / n
    for i in range(n):
        y = m(f, i * h, y, h)
    return y


def order():
    f = lambda t, y: y * math.cos(t)
    true = math.exp(math.sin(5))
    R, C = {}, {}
    for name, m, c in (("歐拉", euler, 1), ("Heun", heun, 2), ("RK4", rk4, 4)):
        e = [abs(run(m, f, 1., 5, n) - true) for n in (100, 200, 400)]
        R[name] = [sig(e[0]), round(e[1] / e[2], 1)]
        C[name] = [[c * n, abs(run(m, f, 1., 5, n) - true)] for n in (12, 25, 50, 100, 200, 400, 800, 1600, 3200)]
    check("y'=y cos t 到 t=5：100 步的誤差、步長減半誤差變幾分之一", R, {'歐拉': [0.016, 2.0], 'Heun': [0.00018, 4.0], 'RK4': [9.3e-09, 15.8]})
    need = {}
    for name, m, c in (("歐拉", euler, 1), ("Heun", heun, 2), ("RK4", rk4, 4)):
        n = 8
        while abs(run(m, f, 1., 5, n) - true) > 1e-4:
            n = int(n * 1.05) + 1
        need[name] = int(float(f"{c * n:.2g}"))
    check("　誤差到 1e-4 要算幾次斜率", need, {'歐拉': 16000, 'Heun': 280, 'RK4': 32})
    out["order"] = C


def stiff():
    k = 50.
    ex = lambda t: (k * k * math.cos(t) + k * math.sin(t)) / (k * k + 1)
    f = lambda t, y: -k * (y - math.cos(t))
    E, H = {}, {}
    for h in (.02, .039, .042, .1):
        y, z, n = ex(0) + .01, ex(0) + .01, round(3 / h)
        a, b = [y], [z]
        for i in range(n):
            y = euler(f, i * h, y, h)
            z = (z + h * k * math.cos((i + 1) * h)) / (1 + h * k)
            a.append(y), b.append(z)
        E[h] = [sig(abs(y - ex(n * h))), sig(abs(z - ex(n * h)))]
        H[h] = [a, b]
    check("y'=-50(y-cos t) 到 t=3：步長→[歐拉、隱式歐拉的誤差]", E, {0.02: [0.0002, 0.0002], 0.039: [0.00057, 0.00038], 0.042: [8.3, 0.00041], 0.1: [1e+16, 0.00098]})
    out["stiff"] = H
    v = lambda t, y: [y[1], 100 * (1 - y[0] ** 2) * y[1] - y[0]]
    N = {}
    for m in ("RK45", "Radau", "BDF"):
        s = solve_ivp(v, (0, 200), [2, 0], method=m, rtol=1e-6, atol=1e-8)
        N[m] = [len(s.t) - 1, sig(s.y[0, -1])]
    check("Van der Pol μ=100 到 t=200：步數、終點", N, {'RK45': [11868, 1.7], 'Radau': [650, 1.7], 'BDF': [913, 1.7]})


def kep(t, y):
    x, u, a, b = y
    r = (x * x + u * u) ** 1.5
    return np.array([a, b, -x / r, -u / r])


def adapt():
    e = .9
    y0 = np.array([1 - e, 0, 0, math.sqrt((1 + e) / (1 - e))])
    T = 2 * math.pi
    s = solve_ivp(kep, (0, T), y0, method="RK45", rtol=1e-7, atol=1e-7)
    d = np.diff(s.t)
    err = np.linalg.norm(s.y[:2, -1] - y0[:2])
    check("離心率 0.9 的軌道一圈，自動步長：步數、算幾次、最大最小步長比、誤差", [len(d), s.nfev, round(d.max() / d.min()), sig(err)], [74, 608, 384, 0.00014])
    n = 100
    while np.linalg.norm(run(rk4, kep, y0, T, n)[:2] - y0[:2]) > err:
        n = int(n * 1.1)
    check("　固定步長 RK4 達到同樣誤差要算幾次（約）", int(float(f"{4 * n:.1g}")), 10000)
    out["adapt"] = dict(x=s.y[0].tolist(), y=s.y[1].tolist())


def energy():
    h, q, p = .1, 1., 0.
    Q, P = 1., 0.
    worst = 0
    for i in range(1000):
        q, p = q + h * p, p - h * q
        P -= h * Q
        Q += h * P
        worst = max(worst, abs((P * P + Q * Q) - h * P * Q - 1))
    check("彈簧 h=0.1 走 1000 步，能量變幾倍：歐拉", int(float(f"{q * q + p * p:.2g}")), 21000)
    check("　公式 (1+h²)^1000", int(float(f"{1.01**1000:.2g}")), 21000)
    check("　先更新速度再更新位置：能量", round(Q * Q + P * P, 2), 1.04)
    check("　修正能量 p²+q²-hpq 不變", worst < 1e-12, True)
    # 克卜勒軌道 e=0.6，1000 圈
    e = .6
    N = 400

    def acc(x, y):
        r = (x * x + y * y) ** -1.5
        return -x * r, -y * r

    H = lambda x, y, a, b: (a * a + b * b) / 2 - 1 / math.hypot(x, y)
    h = 2 * math.pi / N
    x, y, a, b = 1 - e, 0., 0., math.sqrt((1 + e) / (1 - e))
    ax, ay = acc(x, y)
    V, hi = [], 0
    for k in range(1000 * N):
        a += h / 2 * ax; b += h / 2 * ay
        x += h * a; y += h * b
        ax, ay = acc(x, y)
        a += h / 2 * ax; b += h / 2 * ay
        hi = max(hi, abs(H(x, y, a, b) + .5) / .5)
        if (k + 1) % N == 0:
            V.append(hi)
            hi = 0
    # RK4 用 4 倍步長，使計算量相同
    h *= 4
    x, y, a, b = 1 - e, 0., 0., math.sqrt((1 + e) / (1 - e))
    R, hi = [], 0
    for k in range(1000 * N // 4):
        a1, b1 = acc(x, y)
        x2, y2 = a + h / 2 * a1, b + h / 2 * b1
        a2, b2 = acc(x + h / 2 * a, y + h / 2 * b)
        x3, y3 = a + h / 2 * a2, b + h / 2 * b2
        a3, b3 = acc(x + h / 2 * x2, y + h / 2 * y2)
        x4, y4 = a + h * a3, b + h * b3
        a4, b4 = acc(x + h * x3, y + h * y3)
        x += h / 6 * (a + 2 * x2 + 2 * x3 + x4)
        y += h / 6 * (b + 2 * y2 + 2 * y3 + y4)
        a += h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        b += h / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        hi = max(hi, abs(H(x, y, a, b) + .5) / .5)
        if (k + 1) % (N // 4) == 0:
            R.append(hi)
            hi = 0
    f = lambda v: [sig(100 * v[i]) for i in (0, 9, 99, 999)]
    check("行星 e=0.6，同計算量，第 1、10、100、1000 圈的能量誤差 %：蛙跳", f(V), [0.18, 0.18, 0.18, 0.18])
    check("　RK4", f(R), [0.021, 0.22, 2.1, 23.0])
    out["energy"] = dict(V=V, R=R)


def chaos():
    L = lambda t, y: [10 * (y[1] - y[0]), y[0] * (28 - y[2]) - y[1], y[0] * y[1] - 8 / 3 * y[2]]
    t = np.linspace(0, 60, 6001)
    a, b = (solve_ivp(L, (0, 60), [1, 1, 1], method="DOP853", rtol=r, atol=r, t_eval=t).y for r in (1e-8, 1e-12))
    d = np.linalg.norm(a - b, axis=0)
    check("Lorenz：容許誤差 1e-8 與 1e-12，差距超過 1 的時間", int(t[np.argmax(d > 1)]), 24)
    check("　兩者 z 的時間平均（t>20，兩段各 40）", rd([a[2, 2000:].mean(), b[2, 2000:].mean()], 0), [24.0, 24.0])


def pde():
    # 熱方程，兩端 0，起始是三角形
    J, res, G = 40, {}, {}
    x = np.linspace(0, 1, J + 1)
    u0 = np.minimum(x, 1 - x)
    ex = lambda t: sum(4 / (m * math.pi) ** 2 * math.sin(m * math.pi / 2) * np.exp(-(m * math.pi) ** 2 * t) * np.sin(m * math.pi * x) for m in range(1, 200, 2))
    for r in (.5, .52):
        dt, u = r / J**2, u0.copy()
        n = round(.1 / dt)
        for _ in range(n):
            u[1:-1] += r * (u[2:] - 2 * u[1:-1] + u[:-2])
        res[r] = sig(abs(u - ex(n * dt)).max())
        G[r] = u.tolist()
    check("熱方程 40 格到 t=0.1，最大誤差：r=0.5、0.52", res, {0.5: 0.00031, 0.52: 4900000.0})
    out["heat"] = G
    # 隱式：r=40（一步抵顯式 80 步）
    A = 2 * np.eye(J - 1) - np.eye(J - 1, k=1) - np.eye(J - 1, k=-1)
    I, res = np.eye(J - 1), {}
    for name, th in (("隱式歐拉", 1.), ("Crank–Nicolson", .5)):
        r, u = 4., u0[1:-1].copy()
        M = np.linalg.solve(I + th * r * A, I - (1 - th) * r * A)
        for _ in range(40):
            u = M @ u
        res[name] = sig(abs(u - ex(.1)[1:-1]).max())
    check("　r=4，只走 40 步", res, {'隱式歐拉': 0.002, 'Crank–Nicolson': 0.00015})
    # 粗糙資料：階梯函數，大步長第一步
    s = (abs(x - .5) < .2) * 1.
    W = {}
    for name, th in (("隱式歐拉", 1.), ("Crank–Nicolson", .5)):
        u = np.linalg.solve(I + th * 20 * A, (I - (1 - th) * 20 * A) @ s[1:-1])
        i = int(np.argmax(s)) - 1
        W[name] = rd([u[i], u[i - 1]])
    check("　方塊、r=20 走一步，邊緣內側與外側的值（內側應較高）", W, {'隱式歐拉': [0.54, 0.43], 'Crank–Nicolson': [0.15, 0.84]})
    # 對流
    J = 200
    x = np.arange(J) / J
    p = np.exp(-((x - .3) / .05) ** 2)
    res, G = {}, {}
    for c in (1., .5, 1.2):
        u = p.copy()
        for _ in range(round(J / c)):
            u = u - c * (u - np.roll(u, 1))
        res[c] = sig(abs(u).max())
        G[c] = u.tolist()
    u = p.copy()
    for _ in range(round(J / .5)):
        u = u - .25 * (np.roll(u, -1) - np.roll(u, 1))
    res["中央差分"] = sig(abs(u).max())
    check("對流：波走一圈後的高度（應為 1），c=1、0.5、1.2；中央差分 c=0.5", res, {1.0: 1.0, 0.5: 0.58, 1.2: 100000000.0, '中央差分': 4500.0})
    out["adv"] = dict(G={str(k): v for k, v in G.items()}, p=p.tolist())


def sde():
    r = np.random.default_rng(0)
    mu, s, M, n = .5, .8, 40000, 512
    dW = r.normal(size=(M, n)) / math.sqrt(n)
    X = np.exp(mu - s * s / 2 + s * dW.sum(1))
    A, B = [], []
    for m in (16, 32, 64, 128, 256):
        w = dW.reshape(M, m, n // m).sum(2)
        a = (1 + mu / m + s * w).prod(1)
        b = (1 + mu / m + s * w + s * s / 2 * (w * w - 1 / m)).prod(1)
        A.append(abs(a - X).mean())
        B.append(abs(b - X).mean())
    f = lambda e: round(float(-np.polyfit(np.log([16, 32, 64, 128, 256]), np.log(e), 1)[0]), 1)
    check("幾何布朗運動：每條路徑的誤差階數，Euler–Maruyama、Milstein", [f(A), f(B)], [0.5, 1.0])
    g = [math.exp(mu) - (1 + mu / m) ** m for m in (64, 128)]
    check("　平均值的誤差，步長減半的比值", round(g[0] / g[1], 1), 2.0)


def sampler():
    sd = .3
    # u = x/α、s = σ/α：du/ds = ε(u,s)。資料是 ±2 兩團
    def eps(u, s):
        v = sd * sd + s * s
        return s * (u - 2 * np.tanh(2 * u / v)) / v
    lin = lambda t: .25 * t * t * 19.9 + .05 * t
    al = lambda t: math.exp(-lin(t))
    sg = lambda t: math.sqrt(1 - al(t) ** 2)
    from scipy.stats import norm
    z = norm.ppf((np.arange(400) + .5) / 400)
    t0, t1 = 1., 1e-3
    S0, S1 = sg(t0) / al(t0), sg(t1) / al(t1)
    u0 = z * math.sqrt(S0**2)
    ref = solve_ivp(lambda s, u: eps(u, s), (S0, S1), u0, method="DOP853", rtol=1e-10, atol=1e-10).y[:, -1]
    err = lambda u: float(abs(u - ref).mean())
    R = {k: [] for k in ("E", "D", "K", "H", "M")}
    Ns = (10, 20, 40, 80)
    for n in Ns:
        ts = np.linspace(t0, t1, n + 1)
        x, u = u0 * al(t0), u0.copy()
        for a, b in zip(ts, ts[1:]):
            be = .1 + 19.9 * a
            x = x + (b - a) * (-.5 * be * x + .5 * be * eps(x / al(a), sg(a) / al(a)) / sg(a))
            s, w = sg(a) / al(a), sg(b) / al(b)
            u = u + (w - s) * eps(u, s)
        R["E"].append(err(x / al(t1)))
        R["D"].append(err(u))
        u = u0.copy()
        g = lambda m: np.geomspace(S0, S1, m + 1)
        for s, w in zip(g(n), g(n)[1:]):
            u = u + (w - s) * eps(u, s)
        R["K"].append(err(u))
        u = u0.copy()
        for s, w in zip(g(n // 2), g(n // 2)[1:]):
            d = eps(u, s)
            u = u + (w - s) / 2 * (d + eps(u + (w - s) * d, w))
        R["H"].append(err(u))
        # 二階多步法：每步只算一次網路，借用上一步的結果
        u, D0 = u0.copy(), None
        for s, w in zip(g(n), g(n)[1:]):
            D = u - s * eps(u, s)
            E = D if D0 is None else 1.5 * D - .5 * D0
            u = w / s * u + (1 - w / s) * E
            D0 = D
        R["M"].append(err(u))
    for k, nme, w in (("E", "直接對 x 用歐拉，時間等分", [0.053, 0.023, 0.011, 0.0055]), ("D", "DDIM，時間等分", [0.078, 0.041, 0.022, 0.011]), ("K", "DDIM，雜訊等比", [0.18, 0.087, 0.042, 0.021]), ("H", "Heun，雜訊等比", [1.0, 0.12, 0.022, 0.0048]), ("M", "二階多步，雜訊等比", [0.099, 0.019, 0.0048, 0.0013])):
        check(f"擴散取樣，算網路 10、20、40、80 次的平均誤差：{nme}", [sig(v) for v in R[k]], w)
    out["sampler"] = dict(N=Ns, **R)


def back():
    k = 20.
    s = solve_ivp(lambda t, y: -k * y, (0, 1), [1.], rtol=1e-6, atol=1e-6)
    b = solve_ivp(lambda t, y: -k * y, (1, 0), s.y[:, -1], rtol=1e-6, atol=1e-6)
    check("y'=-20y 從 1 出發走到 t=1，再倒著解回 t=0，得到", sig(b.y[0, -1]), 16.0)
    check("　e^20 的數量級", e10(math.exp(20)), 9)


PARTS = [(energy,), (stiff, order, back), (adapt, chaos, pde), (sde, sampler)]


def part(k):
    """在獨立行程跑其中幾段，傳回（印出的文字, 不符數, 畫圖數據）。"""
    f = io.StringIO()
    with redirect_stdout(f):
        for g in PARTS[k]:
            g()
    return f.getvalue(), bad, out


if __name__ == "__main__":
    data, wrong = {}, 0
    with multiprocessing.get_context("spawn").Pool(min(4, os.cpu_count()), maxtasksperchild=1) as p:
        for text, b, o in p.imap(part, range(4), chunksize=1):
            print(text, end="")
            wrong += b
            data.update(o)
    if "--json" in sys.argv:
        json.dump(data, open(sys.argv[sys.argv.index("--json") + 1], "w"), default=float)
    print("全部相符" if not wrong else f"{wrong} 項不符")
    sys.exit(bool(wrong))
