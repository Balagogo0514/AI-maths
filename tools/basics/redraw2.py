"""第二批重畫的 20 張圖所用的數據與檢查：滲流、科赫雪花、低秩近似、參數量、AMM、互資訊、Merkle、逆向 SDE、
泰勒、傅立葉、激活函數、熱方程、Fokker-Planck。
需要 numpy、scipy。用法： python3 tools/basics/redraw2.py [--json 輸出檔]
"""
import hashlib, io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

bad = 0
out = {}


def check(name, got, want):
    global bad
    ok = got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


rd = lambda v, k=2: [round(float(x), k) for x in v]


def lattice():
    from scipy.ndimage import label
    PS, L = (.35, .593, .8), 40
    u = np.random.default_rng(4).random((L, L))

    def span(a):
        lab, _ = label(a)
        s = np.intersect1d(lab[0], lab[-1])
        return lab, bool((s > 0).any())

    G = []
    for p in PS:
        lab, s = span(u < p)
        big = np.bincount(lab.ravel())[1:].argmax() + 1
        G.append(((lab > 0).astype(int) + (lab == big)).tolist())
    check("40×40 的同一組亂數，p=0.35、0.593、0.80 是否上下貫通", [span(u < p)[1] for p in PS], [False, True, True])
    r = np.random.default_rng(2)
    check("　各重複 1000 次的貫通比例", rd([np.mean([span(r.random((L, L)) < p)[1] for _ in range(1000)]) for p in PS]), [0.0, 0.54, 1.0])
    out["lattice"] = G


def order():
    from scipy.ndimage import label
    r = np.random.default_rng(4)
    L = 256
    ps = np.round(np.r_[np.arange(.30, .54, .04), np.arange(.55, .66, .01), np.arange(.68, .95, .05)], 3)
    P, X = [], []
    y, x = np.mgrid[0:L, 0:L]
    for p in ps:
        a = b = c = 0
        for _ in range(16):
            lab, _k = label(r.random((L, L)) < p)
            l = lab.ravel()
            s = np.bincount(l).astype(float)
            m = lambda w: np.bincount(l, w.ravel()) / np.maximum(s, 1)
            R2 = m(x * x) - m(x) ** 2 + m(y * y) - m(y) ** 2
            s[0] = 0
            k = s.argmax()
            a += s[k] / L**2 / 16
            s[k] = 0        # 相關長度不計最大的一團
            b += (2 * R2 * s**2).sum()
            c += (s**2).sum()
        P.append(a)
        X.append(math.sqrt(b / c))
    i = [int(np.argmin(abs(ps - v))) for v in (.38, .55, .59, .78)]
    check("邊長 256，p=0.38、0.55、0.59、0.78：最大一團的佔比", rd([P[k] for k in i]), [0.0, 0.02, 0.22, 0.78])
    check("　其餘各團的平均線尺寸（格，不計最大一團）", rd([X[k] for k in i], 0), [4.0, 25.0, 60.0, 2.0])
    check("　線尺寸的最大值出現在 p", float(ps[int(np.argmax(X))]), 0.61)
    out["order"] = dict(p=ps.tolist(), P=P, X=X)


def shapes():
    # 科赫雪花：邊數、周長、面積
    Z = [np.exp(1j * (math.pi / 2 - 2 * math.pi * np.arange(3) / 3))]
    for _ in range(3):
        a = Z[-1]
        d = (np.roll(a, -1) - a) / 3
        Z.append(np.stack([a, a + d, a + d + d * np.exp(1j * math.pi / 3), a + 2 * d], 1).ravel())
    per = lambda z: abs(np.roll(z, -1) - z).sum()
    area = lambda z: abs((z.conj() * np.roll(z, -1)).imag.sum()) / 2
    check("科赫雪花 0 到 3 次：邊數", [len(z) for z in Z], [3, 12, 48, 192])
    check("　周長倍數", rd([per(z) / per(Z[0]) for z in Z]), [1.0, 1.33, 1.78, 2.37])
    check("　面積倍數（極限 1.6）", rd([area(z) / area(Z[0]) for z in Z]), [1.0, 1.33, 1.48, 1.55])
    out["koch"] = [[z.real.tolist(), z.imag.tolist()] for z in Z]
    # 低秩近似：48×48 的簡單圖像
    n = 48
    y, x = np.mgrid[0:n, 0:n]
    I = .25 + .35 * y / n
    I[(y - 23.5) ** 2 + (x - 23.5) ** 2 < 18.5**2] = .95
    for c in (17, 30):
        I[(y - 19) ** 2 + (x - c) ** 2 < 9] = .1
    t = np.hypot(y - 23, x - 23.5)
    I[(abs(t - 11) < 1.6) & (y > 27)] = .1
    U, s, V = np.linalg.svd(I)
    K = (1, 3, 8, n)
    A = [(U[:, :k] * s[:k]) @ V[:k] for k in K]
    check("48×48 圖像取前 1、3、8 項：相對誤差（%）", rd([100 * np.linalg.norm(I - a) / np.linalg.norm(I) for a in A[:3]], 0), [31.0, 18.0, 7.0])
    check("　與公式 √(剩餘奇異值平方和) 相差不到 1e-12", all(abs(np.linalg.norm(I - a) - math.sqrt((s[k:] ** 2).sum())) < 1e-12 for a, k in zip(A, K)), True)
    check("　要存的數字（原圖 2304）", [k * (2 * n + 1) for k in K[:3]], [97, 291, 776])
    check("　1000×1000 取 50 項要存的數字", 50 * 2001, 100050)
    out["svd"] = dict(A=[a.tolist() for a in A], s=s.tolist())


def params():
    M = lambda v: round(v / 1e6, 1)
    # LLaMA-3 8B：d=4096、32 個 Q 頭、8 個 KV 頭、每頭 128、FFN 14336，三個矩陣
    q, kv, w = 4096 * 32 * 128, 4096 * 8 * 128, 4096 * 14336
    att, ffn = 2 * q + 2 * kv, 3 * w
    check("LLaMA-3 8B 每層（百萬）：Q、K、V、輸出、FFN 每個矩陣", [M(v) for v in (q, kv, kv, q, w)], [16.8, 4.2, 4.2, 16.8, 58.7])
    check("　注意力、FFN、FFN 占比（%）", [M(att), M(ffn), round(100 * ffn / (att + ffn), 1)], [41.9, 176.2, 80.8])
    check("　若 KV 頭不共用（32 個），FFN 占比（%）", round(100 * ffn / (4 * q + ffn), 1), 72.4)
    check("標準設定（4 個投影、FFN 4 倍寬）的 FFN 占比（%）", round(100 * 8 / 12, 1), 66.7)
    d = 768
    parts = [50257 * d, 1024 * d, 12 * 4 * d * d, 12 * 2 * d * 4 * d]
    check("GPT-2 small（百萬）：詞嵌入、位置、注意力、FFN、合計", [M(v) for v in parts + [sum(parts)]], [38.6, 0.8, 28.3, 56.6, 124.3])
    check("參數、資料各變 10 倍，損失乘上（指數 0.073、0.050）", rd([10**-.073, 10**-.05]), [0.85, 0.89])
    check("LLaMA-3 8B：15 兆 token 除以 80 億參數", 15e12 / 8e9, 1875.0)


def market():
    X, Y = 10, 10
    dy = Y * 5 / (X + 5)
    check("AMM (10,10) 換入 5：得到、比原價 5 少（%）、池子剩", [round(dy, 2), round(100 * (1 - dy / 5)), round(Y - dy, 2)], [3.33, 33, 6.67])
    # 無常損失：直接比較「放進池子」與「拿著不動」
    il = []
    for r in (.25, .5, 1, 2, 4):
        x, y = 10 / math.sqrt(r), 10 * math.sqrt(r)
        il.append(round(100 * ((x * r + y) / (10 * r + 10) - 1), 1))
    check("無常損失（%），r=0.25、0.5、1、2、4", il, [-20.0, -5.7, 0.0, -5.7, -20.0])
    # 囚徒困境與進入賽局
    A = {("C", "C"): (3, 3), ("C", "D"): (0, 5), ("D", "C"): (5, 0), ("D", "D"): (1, 1)}
    ne = [s for s in A if all(A[s][0] >= A[t, s[1]][0] and A[s][1] >= A[s[0], t][1] for t in "CD")]
    check("囚徒困境的純策略 Nash 均衡", ne, [("D", "D")])
    E = {"合作": (3, 3), "打價格戰": (-1, -1)}
    b = max(E, key=lambda k: E[k][1])
    check("進入賽局逆向歸納：在位者選、新進入者選", [b, "進入" if E[b][0] > 0 else "不進入"], ["合作", "進入"])
    # 互資訊：公平硬幣 X，Y 有一成機率翻面
    J = np.array([[.45, .05], [.05, .45]])
    H = lambda p: float(-(p[p > 0] * np.log2(p[p > 0])).sum())
    hx, hy, hj = H(J.sum(1)), H(J.sum(0)), H(J)
    check("一成雜訊的位元：H(X)、H(X,Y)、I、H(X|Y)", rd([hx, hj, hx + hy - hj, hj - hy], 3), [1.0, 1.469, 0.531, 0.469])
    # Merkle：四筆交易
    h = lambda *a: hashlib.sha256(b"".join(a)).digest()
    a, b, c, d = (h(t) for t in (b"A", b"B", b"C", b"D"))
    root = h(h(a, b), h(c, d))
    ver = lambda tx: h(h(a, b), h(h(tx), d)) == root
    check("Merkle：用 H(D)、H(AB) 驗 C；把 C 改掉", [ver(b"C"), ver(b"C'")], [True, False])
    check("　一百萬筆交易要附幾個雜湊", math.ceil(math.log2(1e6)), 20)


def sde():
    r = np.random.default_rng(6)
    n = 80
    x = np.linspace(0, 1, n)
    K = np.exp(-(x[:, None] - x) ** 2 / 2 / .12**2)
    w, Q = np.linalg.eigh(K)
    w = np.maximum(w, 0)
    ab = lambda t: math.exp(-(.1 * t + 9.95 * t * t))
    beta = lambda t: .1 + 19.9 * t
    x0 = Q @ (np.sqrt(w) * r.normal(size=n))
    e = r.normal(size=n)
    F = [(math.sqrt(ab(t)) * x0 + math.sqrt(1 - ab(t)) * e).tolist() for t in (0, .1, .3, 1)]
    # 逆向 SDE；資料是高斯過程，score 有精確公式
    N = 200
    X = r.normal(size=(N, n)) @ Q
    ts = np.linspace(1, 0, 4001) ** 2 * (1 - 1e-5) + 1e-5
    B, want = [], [.3, .1]
    for s, t in zip(ts, ts[1:]):
        if not B:
            B.append((Q @ X[0]).tolist())
        while want and s <= want[0]:
            B.append((Q @ X[0]).tolist())
            want.pop(0)
        dt = s - t
        sc = -X / (ab(s) * w + 1 - ab(s))
        X = X + (.5 * beta(s) * X + beta(s) * sc) * dt + math.sqrt(beta(s) * dt) * r.normal(size=X.shape)
    Y = X @ Q.T
    B.append(Y[0].tolist())
    rough = lambda v: float(np.sqrt((np.diff(v, axis=-1) ** 2).mean()))
    T = r.normal(size=(N, n)) * np.sqrt(w) @ Q.T
    check("相鄰兩點的平均差：真資料、逆向生成、純雜訊", rd([rough(T), rough(Y), rough(r.normal(size=(N, n)))]), [0.1, 0.1, 1.4])
    check("　整體標準差：真資料、逆向生成", rd([T.std(), Y.std()], 1), [1.0, 1.0])
    out["sde"] = dict(F=F, B=B)


def curves():
    x = np.linspace(-1.15 * math.pi, 1.15 * math.pi, 4001)
    T = {}
    v = 0 * x
    for k in range(4):
        n = 2 * k + 1
        v = v + (-1) ** k * x**n / math.factorial(n)
        T[n] = v
    check("sin 的 1、3、5、7 次多項式，誤差到 0.1 時的 x", rd([x[(x > 0) & (abs(v - np.sin(x)) > .1)][0] for v in T.values()], 1), [0.9, 1.7, 2.5, 3.2])
    z = np.linspace(-math.pi, math.pi, 200001)
    P = {m: 4 / math.pi * sum(np.sin((2 * j + 1) * z) / (2 * j + 1) for j in range(m)) for m in (1, 2, 4, 6, 200)}
    check("方波 1、2、4、6、200 項的最大值", rd([v.max() for v in P.values()]), [1.27, 1.2, 1.18, 1.18, 1.18])
    s = lambda t: 1 / (1 + np.exp(-t))
    from scipy.special import erf
    gelu = lambda t: t * (1 + erf(t / math.sqrt(2))) / 2
    y = np.linspace(-6, 6, 120001)
    check("GELU 的最低點與最小值", rd([y[gelu(y).argmin()], gelu(y).min()]), [-0.75, -0.17])
    d = lambda f: np.gradient(f(y), y)
    i = np.searchsorted(y, 4)
    check("斜率最大值：Sigmoid、Tanh、GELU", rd([d(f).max() for f in (s, np.tanh, gelu)]), [0.25, 1.0, 1.13])
    check("　x=4 的斜率：Sigmoid、Tanh、GELU", rd([d(f)[i] for f in (s, np.tanh, gelu)], 3), [0.018, 0.001, 1.001])
    # 熱方程：差分法對照公式
    n = 200
    X = np.linspace(0, 1, n + 1)
    f = lambda t: np.exp(-math.pi**2 * t) * np.sin(math.pi * X) + .3 * np.exp(-9 * math.pi**2 * t) * np.sin(3 * math.pi * X)
    u = f(0)
    dt = .4 / n**2
    err = 0
    for k in range(1, 20001):
        u[1:-1] += dt * n * n * (u[2:] - 2 * u[1:-1] + u[:-2])
        if k % 2000 == 0:
            err = max(err, abs(u - f(k * dt)).max())
    check("熱方程：差分法與公式最多相差不到 0.0001（算到 t=0.2）", bool(err < 1e-4), True)
    check("　t=0.02 時，慢、快兩個分量剩下", rd([math.exp(-math.pi**2 * .02), math.exp(-9 * math.pi**2 * .02)]), [0.82, 0.17])


def fokker():
    r = np.random.default_rng(8)
    TS, N, m = (.1, .5, 1.5), 200000, 150
    W = np.zeros(N)
    path = [np.zeros(12)]
    H, sd = {}, []
    e = np.linspace(-4, 4, 41)
    for k in range(1, m + 1):
        W += r.normal(size=N) * math.sqrt(1.5 / m)
        path.append(W[:12].copy())
        t = round(k * 1.5 / m, 2)
        if t in TS:
            H[t] = (np.histogram(W, e)[0] / N / (e[1] - e[0])).tolist()
            sd.append(W.var())
    check("dx=dW 走到 t=0.1、0.5、1.5：位置的變異數", rd(sd, 1), [0.1, 0.5, 1.5])
    c = (e[1:] + e[:-1]) / 2
    g = lambda x, v: np.exp(-x * x / 2 / v) / math.sqrt(2 * math.pi * v)
    from scipy.special import erf
    G = lambda v: np.diff(erf(e / math.sqrt(2 * v))) / 2 / (e[1] - e[0])
    check("　t=0.5 的直方圖與兩個公式的最大差距：變異數 t、變異數 2t（舊圖）", rd([abs(np.array(H[.5]) - G(v)).max() for v in (.5, 1.)]), [0.0, 0.16])
    # 直接代進方程 ∂p/∂t = ½ ∂²p/∂x²
    x, h = np.linspace(-3, 3, 601), 1e-4
    res = lambda s: abs((g(x, s * (1 + h)) - g(x, s * (1 - h))) / 2 / h - .5 * (g(x + .001, s) - 2 * g(x, s) + g(x - .001, s)) / 1e-6).max()
    check("　t=1 代回方程的誤差：變異數 t、變異數 2t", rd([res(1.), res(2.)]), [0.0, 0.07])
    out["fokker"] = dict(c=c.tolist(), H=H, path=np.array(path).T.tolist())


PARTS = [(order,), (sde,), (lattice, shapes, params, market), (curves, fokker)]


def part(k):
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
