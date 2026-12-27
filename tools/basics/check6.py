"""舊筆記第六批的檢查：調和分析、波茲曼方程、Chain-of-Thought、擴散模型。
需要 numpy、scipy。用法： python3 tools/basics/check6.py [--json 輸出檔]
"""
import itertools, json, math, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from scipy.special import lpmv

bad = 0
out = {}


def check(name, got, want, tol=0):
    global bad
    ok = abs(got - want) <= tol if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


# ---------- 調和分析 ----------
def harmonic():
    n = np.arange(50)
    check("剛好 2 倍取樣：3 Hz 正弦用 6 Hz 取樣全是 0", float(np.abs(np.sin(2 * np.pi * 3 * n / 6)).max()), 0.0, 1e-12)
    check("混疊：7 Hz 用 10 Hz 取樣和 3 Hz 相同", float(np.abs(np.cos(2 * np.pi * 7 * n / 10) - np.cos(2 * np.pi * 3 * n / 10)).max()), 0.0, 1e-12)

    x = np.linspace(-12, 12, 4096, endpoint=False)
    d = x[1] - x[0]
    fr = np.fft.fftfreq(4096, d)

    def spread(f):
        a = np.abs(f) ** 2
        b = np.abs(np.fft.fft(f)) ** 2
        return math.sqrt((x**2 * a).sum() / a.sum() * (fr**2 * b).sum() / b.sum()) * 4 * math.pi

    check("高斯函數達到不確定性下限", spread(np.exp(-x**2)), 1.0, 1e-6)
    check("三角形函數的倍數", round(spread(np.maximum(0, 1 - np.abs(x))), 3), 1.096, 0.0005)

    a, b = np.array([1., 2, 3]), np.array([1., 1, 0])
    circ = np.fft.ifft(np.fft.fft(a) * np.fft.fft(b)).real.round(9).tolist()
    pad = np.fft.irfft(np.fft.rfft(a, 5) * np.fft.rfft(b, 5), 5).round(9).tolist()
    check("不補零的 FFT 相乘是循環卷積", circ, [4.0, 3.0, 5.0])
    check("補零後才是一般卷積", pad, np.convolve(a, b).tolist())

    # 球諧函數： 球面拉普拉斯算子的特徵值 -l(l+1)
    l, m = 3, 2
    c = math.sqrt((2 * l + 1) / (4 * math.pi) * math.factorial(l - m) / math.factorial(l + m))
    Y = lambda t: c * lpmv(m, l, np.cos(t))
    t = np.linspace(.4, 2.7, 9)
    h = 1e-4
    lap = (np.sin(t + h / 2) * (Y(t + h) - Y(t)) - np.sin(t - h / 2) * (Y(t) - Y(t - h))) / h**2 / np.sin(t) - m**2 / np.sin(t)**2 * Y(t)
    check("Y_3^2 的特徵值 -12", float(np.abs(lap + 12 * Y(t)).max()), 0.0, 1e-5)
    g = np.linspace(0, math.pi, 20001)
    check("Y_3^2 的歸一化", float(np.trapezoid(Y(g)**2 * np.sin(g), g) * 2 * math.pi), 1.0, 1e-6)

    # GCN 是低通：對稱正規化（含自環）的特徵值落在 (-1, 1]
    rng = np.random.default_rng(0)
    A = np.triu(rng.random((40, 40)) < .1, 1).astype(float)
    A += A.T + np.eye(40)
    s = 1 / np.sqrt(A.sum(1))
    w = np.linalg.eigvalsh(s[:, None] * A * s)
    check("GCN 傳播矩陣特徵值在 (-1,1]", bool(w.min() > -1 and abs(w.max() - 1) < 1e-9), True)

    # 有限體上的掛谷集：每個方向選一條線，聯集最小多大（平移固定前兩個方向）
    for q, want in ((3, 7), (5, 17), (7, 31)):
        lines = [[sum(1 << (x_ * q + (s_ * x_ + k) % q) for x_ in range(q)) for k in range(q)] for s_ in range(q)]
        lines.append([sum(1 << (k * q + y) for y in range(q)) for k in range(q)])
        base = lines[0][0] | lines[-1][0]
        best = q * q
        for ch in itertools.product(*lines[1:-1]):
            u = base
            for z in ch:
                u |= z
            best = min(best, u.bit_count())
        check(f"{q}×{q} 有限平面的最小掛谷集", best, want)


KS, GRID = (1, 3, 8), [0, 100, 200, 400, 800, 1500, 3000, 5000]


def train(job):
    """小型 MLP 擬合 sin(2πx)+sin(6πx)+sin(16πx)，回傳各時間點、各頻率剩下的誤差。"""
    name, seed = job
    N = 128
    x = np.arange(N)[:, None] / N
    y = sum(np.sin(2 * np.pi * k * x) for k in KS)
    feat = 2 * x - 1 if name == "plain" else np.hstack([f(2 * np.pi * k * x) for k in range(1, 9) for f in (np.sin, np.cos)])
    rng = np.random.default_rng(seed)
    sz = [feat.shape[1], 64, 64, 1]
    P = []
    for a, b in zip(sz, sz[1:]):
        P += [rng.normal(0, math.sqrt(1 / a), (a, b)), rng.uniform(-1, 1, (1, b)) * (b > 1)]
    M = [np.zeros_like(p) for p in P]
    V = [np.zeros_like(p) for p in P]
    rec = []
    for it in range(GRID[-1] + 1):
        h1 = np.tanh(feat @ P[0] + P[1])
        h2 = np.tanh(h1 @ P[2] + P[3])
        r = h2 @ P[4] + P[5] - y
        if it in GRID:
            R = np.fft.fft(r[:, 0]) * 2 / N
            rec.append([float(abs(R[k])) for k in KS])
        g3 = 2 * r / N
        g2 = (g3 @ P[4].T) * (1 - h2**2)
        g1 = (g2 @ P[2].T) * (1 - h1**2)
        G = [feat.T @ g1, g1.sum(0, keepdims=True), h1.T @ g2, g2.sum(0, keepdims=True), h2.T @ g3, g3.sum(0, keepdims=True)]
        for i, gr in enumerate(G):
            M[i] = .9 * M[i] + .1 * gr
            V[i] = .999 * V[i] + .001 * gr**2
            P[i] = P[i] - 1e-3 * (M[i] / (1 - .9**(it + 1))) / (np.sqrt(V[i] / (1 - .999**(it + 1))) + 1e-8)
    return rec


def spectral():
    jobs = [(n, s) for n in ("plain", "fourier") for s in range(3)]
    with Pool() as pool:
        runs = pool.map(train, jobs)
    res = {n: np.mean([r for r, j in zip(runs, jobs) if j[0] == n], 0).round(3).tolist() for n in ("plain", "fourier")}
    for n in res:
        print("     ", n, dict(zip(GRID, res[n])))
    p4 = res["plain"][4]
    check("第 800 步：低頻剩下的誤差 < 中頻 < 高頻", p4[0] < p4[1] < p4[2], True)
    check("加了傅立葉特徵，第 100 步三個頻率誤差都小於 0.01", max(res["fourier"][1]) < .01, True)
    out["spectral"] = dict(grid=GRID, ks=KS, **res)


# ---------- 波茲曼方程 ----------
def boltzmann():
    p = np.exp(-np.arange(5) / .5)
    check("低溫 T=0.5 基態機率", round(float((p / p.sum())[0]), 3), 0.865, 0.0005)
    # 有阻力時，相空間體積縮小，沿軌跡的 f 會變大
    vol = math.exp(-.2 * 3)
    check("阻力 0.2、時間 3：一維 f 沿軌跡放大倍數", round(1 / vol, 3), 1.822, 0.001)

    N = 200000
    rng = np.random.default_rng(1)
    v = rng.normal(size=(N, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    v -= v.mean(0)
    v0 = v.copy()
    e = np.linspace(0, 3.2, 65)
    mid = (e[1:] + e[:-1]) / 2
    shell = 4 * math.pi / 3 * (e[1:]**3 - e[:-1]**3)
    log = []

    def H(v):
        q = np.histogram(np.linalg.norm(v, axis=1), e)[0] / N
        z = q > 0
        return float((q[z] * np.log(q[z] / shell[z])).sum())

    def collide(v, i, j, n):
        w = ((v[i] - v[j]) * n).sum(1, keepdims=True) * n
        v[i] -= w
        v[j] += w

    def rand():
        o = rng.permutation(N)
        n = rng.normal(size=(N // 2, 3))
        return o[:N // 2], o[N // 2:], n / np.linalg.norm(n, axis=1, keepdims=True)

    E0 = float((v**2).sum())
    hs, hist = [H(v)], {0: np.histogram(np.linalg.norm(v, axis=1), e)[0] / N / (e[1] - e[0])}
    for r in range(1, 9):
        c = rand()
        log.append(c)
        collide(v, *c)
        hs.append(H(v))
        if r in (1, 2, 8):
            hist[r] = np.histogram(np.linalg.norm(v, axis=1), e)[0] / N / (e[1] - e[0])
    s2 = E0 / N / 3
    maxw = math.sqrt(2 / math.pi) * mid**2 / s2**1.5 * np.exp(-mid**2 / 2 / s2)
    Heq = -1.5 * math.log(2 * math.pi * math.e * s2)
    print("      H：", [round(h, 3) for h in hs], "理論平衡值", round(Heq, 3))
    check("H 每輪都不增加", all(b <= a + 1e-3 for a, b in zip(hs, hs[1:])), True)
    check("8 輪後的 H 接近馬克士威的理論值", hs[-1], Heq, 0.005)
    check("能量不變（相對誤差）", abs(float((v**2).sum()) / E0 - 1), 0.0, 1e-10)
    # 速度分布的可逆性：同樣的碰撞倒著放，回到起點；換成隨機對象，回不去
    back = [hs[-1]]
    u = v.copy()
    for c in reversed(log):
        collide(u, *c)
        back.append(H(u))
    check("倒放同一串碰撞，完全回到起點", float(np.abs(u - v0).max()), 0.0, 1e-9)
    u = v.copy()
    chaos = [hs[-1]]
    for _ in log:
        collide(u, *rand())
        chaos.append(H(u))
    check("改用隨機對象，H 留在平衡值", chaos[-1], Heq, 0.005)
    out["boltz"] = dict(mid=mid.tolist(), hist={k: h.tolist() for k, h in hist.items()}, maxw=maxw.tolist(), H=hs, back=back, chaos=chaos, Heq=Heq)


# ---------- Chain-of-Thought ----------
def cot():
    check("Roger 的網球", 5 + 2 * 3, 11)
    check("食堂的蘋果", 23 - 20 + 6, 9)

    @lru_cache(None)
    def fib(n):
        return n if n <= 1 else fib(n - 1) + fib(n - 2)

    check("fib(100)", fib(100), 354224848179261915075)
    check("蓄水池：剛好到 20 m³ 的時間", round((20 - 10) / 1.5, 2), 6.67)
    check("每步 99% 正確，50 步全對的機率", round(.99**50, 3), 0.605)
    rng = np.random.default_rng(0)
    ks = [1, 3, 5, 10, 20, 40]

    def vote(p):
        r = []
        for k in ks:
            c = rng.multinomial(k, p, 100000).astype(float)
            c += rng.random(c.shape) * .5  # 同票隨機選
            r.append(float((c.argmax(1) == 0).mean()))
        return r

    A = vote([.4] + [.06] * 10)
    B = vote([.4, .45] + [.03] * 5)
    print("      錯誤分散：", dict(zip(ks, np.round(A, 3))), "\n      錯誤集中：", dict(zip(ks, np.round(B, 3))))
    check("錯誤分散：40 票", round(A[-1], 2), 1.0, 0.005)
    check("錯誤集中：40 票", round(B[-1], 2), 0.36, 0.015)
    out["vote"] = dict(ks=ks, spread=A, trap=B)


# ---------- 擴散模型 ----------
def diffusion():
    T = 1000
    beta = np.linspace(1e-4, .02, T)
    ab = np.cumprod(1 - beta)
    f = np.cos((np.arange(T + 1) / T + .008) / 1.008 * np.pi / 2)**2
    abc = f[1:] / f[0]
    check("線性排程的終點 ᾱ_T", float(ab[-1]), 4.04e-5, 1e-7)
    check("線性排程 ᾱ 降到 0.5 的步數", int((ab > .5).sum()) + 1, 260)
    check("餘弦排程 ᾱ 降到 0.5 的步數", int((abc > .5).sum()) + 1, 497)
    out["sched"] = dict(lin=ab[::10].tolist() + [float(ab[-1])], cos=abc[::10].tolist() + [float(abc[-1])])

    # 後驗平均的兩種寫法一致
    rng = np.random.default_rng(0)
    err = 0
    for t in (1, 10, 400, 999):
        x0, eps = rng.normal(size=2)
        a, A, Ap = 1 - beta[t], ab[t], ab[t - 1]
        xt = math.sqrt(A) * x0 + math.sqrt(1 - A) * eps
        m1 = math.sqrt(Ap) * beta[t] / (1 - A) * x0 + math.sqrt(a) * (1 - Ap) / (1 - A) * xt
        m2 = (xt - beta[t] / math.sqrt(1 - A) * eps) / math.sqrt(a)
        err = max(err, abs(m1 - m2))
    check("後驗平均公式與 DDPM 取樣公式一致", err, 0.0, 1e-10)
    check("像素維度與潛在維度的比", 512 * 512 * 3 / (64 * 64 * 4), 48.0)

    # 兩張圖取平均：亮度不變、對比下降；高斯向量取平均：長度變 0.71 倍
    a, b = rng.random((2, 200000))
    check("平均圖的亮度", round(float(((a + b) / 2).mean()), 2), 0.5)
    g = rng.normal(size=(2, 200000))
    check("兩個高斯向量平均後的長度比", round(float(np.linalg.norm(g.mean(0)) / np.linalg.norm(g[0])), 3), 0.707, 0.002)

    # 用精確的 score，看隨機取樣與確定性取樣各要幾步
    mu, w, s = np.array([-2., 1.5]), np.array([.3, .7]), .3

    def eps_hat(x, A):
        var = A * s * s + 1 - A
        d = x[:, None] - math.sqrt(A) * mu
        l = np.log(w) - d**2 / 2 / var
        l = np.exp(l - l.max(1, keepdims=True))
        l /= l.sum(1, keepdims=True)
        return math.sqrt(1 - A) * (l * d).sum(1) / var

    N = 50000
    ref = np.sort(mu[(rng.random(N) < .7).astype(int)] + s * rng.normal(size=N))
    ref2 = np.sort(mu[(rng.random(N) < .7).astype(int)] + s * rng.normal(size=N))

    def sample(n, eta):
        ts = np.unique(np.linspace(0, T - 1, n).round().astype(int))[::-1]
        x = rng.normal(size=N)
        for i, t in enumerate(ts):
            A = ab[t]
            Ap = ab[ts[i + 1]] if i + 1 < len(ts) else 1.0
            e = eps_hat(x, A)
            sg = eta * math.sqrt((1 - Ap) / (1 - A) * (1 - A / Ap))
            x = math.sqrt(Ap) * (x - math.sqrt(1 - A) * e) / math.sqrt(A) + math.sqrt(max(0, 1 - Ap - sg**2)) * e + sg * rng.normal(size=N)
        return float(np.abs(np.sort(x) - ref).mean())

    steps = [5, 10, 20, 50, 100, 1000]
    ode, sde = [sample(n, 0) for n in steps], [sample(n, 1) for n in steps]
    noise = float(np.abs(ref - ref2).mean())
    print("      確定性：", dict(zip(steps, np.round(ode, 3))), "\n      隨機：  ", dict(zip(steps, np.round(sde, 3))), "\n      兩批真樣本之間：", round(noise, 3))
    check("10 步時確定性取樣較準", ode[1] < sde[1], True)
    out["steps"] = dict(n=steps, ode=ode, sde=sde, noise=noise)

    # CFG：兩類各是 N(±1, 1)，放大「類別 +1」的條件
    def cfg(w_, n=250):
        ts = np.linspace(0, T - 1, n).round().astype(int)[::-1]
        x = np.random.default_rng(3).normal(size=N)
        for i, t in enumerate(ts):
            A = ab[t]
            Ap = ab[ts[i + 1]] if i + 1 < n else 1.0
            r, q = math.sqrt(A), math.sqrt(1 - A)
            ec = q * (x - r)
            eu = q * (x - r * np.tanh(r * x))
            e = eu + w_ * (ec - eu)
            x = math.sqrt(Ap) * (x - q * e) / r + math.sqrt(1 - Ap) * e
        return float((x > 0).mean()), float(x.std()), float(x.mean())

    ws = [0, 1, 2, 3, 5, 7.5, 10, 15]
    c = [cfg(z) for z in ws]
    print("      CFG（落在正側比例, 標準差, 平均）：", {z: tuple(round(v, 3) for v in t) for z, t in zip(ws, c)})
    check("w=1 就是原本的條件分布：標準差", c[1][1], 1.0, 0.02)
    out["cfg"] = dict(w=ws, frac=[t[0] for t in c], std=[t[1] for t in c], mean=[t[2] for t in c])


if __name__ == "__main__":
    harmonic()
    spectral()
    boltzmann()
    cot()
    diffusion()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
