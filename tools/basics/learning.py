"""學習理論筆記的檢查：Hoeffding、聯集界、VC 維、Rademacher、偏差與變異、雙重下降、隱性偏好、交叉驗證、分布改變。
需要 numpy、scipy。用法： python3 tools/basics/learning.py [--json 輸出檔]
"""
import io, itertools, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy import stats
from scipy.optimize import linprog, minimize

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
sig = lambda v, k=2: [float(f"%.{k}g" % x) for x in v]


def concentration():
    r = np.random.default_rng(0)
    # 一個固定的規則：實際超出機率（精確二項）與 Hoeffding 上界
    n, e = 100, .1
    k = np.arange(n + 1)
    f = lambda n, e, p: float(stats.binom.pmf(np.arange(n + 1), n, p)[abs(np.arange(n + 1) / n - p) > e + 1e-12].sum())
    check("100 題、誤差超過 0.1：實際機率（p=0.5、0.1）、Hoeffding 上界", rd([f(100, .1, .5), f(100, .1, .1), 2 * math.exp(-2)], 3), [0.035, 0.001, 0.271])
    # 很多個純猜的規則，挑訓練成績最好的
    m = {M: float(r.binomial(n, .5, (2000, M)).max(1).mean() / n) if M <= 10000 else 0 for M in (1, 10, 100, 1000, 10000)}
    check("純猜的規則中挑最好的：訓練正確率，1、10、100、1000、10000 個", rd(m.values()), [0.5, 0.58, 0.62, 0.66, 0.69])
    b = lambda M, n, d=.05: math.sqrt(math.log(2 * M / d) / 2 / n)
    check("　聯集界保證的差距", rd([b(M, 100) for M in m]), [0.14, 0.17, 0.2, 0.23, 0.25])
    check("假設數 1000、誤差 0.05、把握 95%：要幾筆（不完美、存在完美規則）",
          [math.ceil(math.log(2 * 1000 / .05) / 2 / .05**2), math.ceil(math.log(1000 / .05) / .05)], [2120, 199])
    out["pick"] = dict(M=list(m), acc=list(m.values()), bound=[b(M, 100) for M in m])


def separable(P, y):
    """有沒有直線（超平面）把兩類完全分開。"""
    A = -y[:, None] * np.c_[P, np.ones(len(P))]
    return linprog(np.zeros(A.shape[1]), A, -np.ones(len(P)), bounds=[(None, None)] * A.shape[1]).status == 0


def vc():
    r = np.random.default_rng(1)

    def count(P):
        n = len(P)
        return sum(separable(P, np.array(s)) for s in itertools.product((-1, 1), repeat=n))

    c = [count(r.normal(size=(n, 2))) for n in (2, 3, 4, 5, 6)]
    check("平面上 2 到 6 個點，直線能做出幾種分法", c, [4, 8, 14, 22, 32])
    cover = lambda n, d: 2 * sum(math.comb(n - 1, k) for k in range(d + 1))
    check("　Cover 公式", [cover(n, 2) for n in (2, 3, 4, 5, 6)], c)
    check("　4 點：60 組隨機位置中，最多幾種", max(count(r.normal(size=(4, 2))) for _ in range(60)), 14)
    # sin(ωx) 只有一個參數，卻能打散任意多點
    x = 10.0 ** -np.arange(1, 7)
    ok = True
    for y in itertools.product((0, 1), repeat=6):
        w = math.pi * (1 + sum((1 - b) * 10 ** (i + 1) for i, b in enumerate(y)))
        ok &= all((math.sin(w * a) > 0) == bool(b) for a, b in zip(x, y))
    check("單一參數 sin(ωx) 做出 6 點的全部 64 種分法", ok, True)
    sauer = lambda n, d: sum(math.comb(n, k) for k in range(d + 1))
    check("VC 維 3：10、20、100 點最多幾種分法（全部是 2^n）", [sauer(n, 3) for n in (10, 20, 100)], [176, 1351, 166751])
    g = lambda n, d, dl=.05: math.sqrt(8 / n * (d * math.log(2 * math.e * n / d) + math.log(4 / dl)))
    check("VC 界的差距：d=3，n=100、1000、10000、100000", rd([g(n, 3) for n in (100, 1000, 10000, 100000)]), [1.26, 0.46, 0.16, 0.06])
    check("　d=一百萬、n=五萬", round(math.sqrt(8 / 5e4 * (5e4 * math.log(2) * 2 + math.log(80))), 1), 3.3)


def rademacher():
    r = np.random.default_rng(2)
    # 隨機標籤：線性分類器（對全部方向取最大相關），單位球上的向量，‖w‖≤1
    a = {}
    for n in (100, 400, 1600):
        X = r.normal(size=(n, 50))
        X /= np.linalg.norm(X, axis=1)[:, None]
        s = r.choice([-1, 1], (2000, n))
        a[n] = round(float(np.linalg.norm(s @ X, axis=1).mean() / n), 3)
    check("‖w‖≤1、‖x‖=1 的 Rademacher 複雜度，n=100、400、1600", a, {100: 0.099, 400: 0.05, 1600: 0.025})
    check("　上界 1/√n", rd([1 / math.sqrt(n) for n in a], 3), [0.1, 0.05, 0.025])
    # 加很多沒用的維度也不變
    X = r.normal(size=(400, 5000))
    X /= np.linalg.norm(X, axis=1)[:, None]
    s = r.choice([-1, 1], (300, 400))
    check("　維度從 50 變 5000，n=400", round(float(np.linalg.norm(s @ X, axis=1).mean() / 400), 3), 0.05)
    # 參數比資料多：隨機標籤也能完全記住
    n, tr, te = 200, [], []
    for p in (20, 100, 200, 400):
        A, T = [], []
        for _ in range(20):
            X, Z = r.normal(size=(n, p)), r.normal(size=(1000, p))
            y, z = r.choice([-1, 1], n), r.choice([-1, 1], 1000)
            w = np.linalg.pinv(X) @ y
            A.append((np.sign(X @ w) == y).mean())
            T.append((np.sign(Z @ w) == z).mean())
        tr.append(np.mean(A))
        te.append(np.mean(T))
    check("隨機標籤、200 筆、特徵 20、100、200、400 個：訓練正確率", rd(tr), [0.64, 0.85, 1.0, 1.0])
    check("　新資料正確率（真值 0.5）", rd(te, 1), [0.5, 0.5, 0.5, 0.5])


def poly():
    """多項式迴歸：偏差、變異、訓練與測試誤差。"""
    r = np.random.default_rng(3)
    f = lambda x: np.sin(2 * math.pi * x)
    g = np.linspace(-1, 1, 201)
    n, s, R = 30, .3, 3000
    leg = np.polynomial.legendre.legvander
    res = {}
    for d in (1, 3, 5, 7, 9, 12, 15):
        F, tr = np.empty((R, len(g))), 0
        for i in range(R):
            x = r.uniform(-1, 1, n)
            y = f(x) + s * r.normal(size=n)
            c = np.linalg.lstsq(leg(x, d), y, rcond=None)[0]
            F[i] = leg(g, d) @ c
            tr += ((leg(x, d) @ c - y) ** 2).mean() / R
        F = np.clip(F, -5, 5)
        b, v = ((F.mean(0) - f(g)) ** 2).mean(), F.var(0).mean()
        res[d] = [tr, b, v, b + v + s * s]
    check("多項式次數：訓練誤差、偏差²、變異、新資料誤差", {d: rd(v, 3) for d, v in res.items()}, {1: [0.486, 0.423, 0.031, 0.544], 3: [0.376, 0.372, 0.115, 0.577], 5: [0.103, 0.06, 0.098, 0.248], 7: [0.067, 0.003, 0.185, 0.277], 9: [0.06, 0.0, 0.458, 0.548], 12: [0.05, 0.0, 1.149, 1.24], 15: [0.042, 0.004, 2.286, 2.381]})
    out["poly"] = res
    # 交叉驗證挑次數；挑最好的驗證分數會偏樂觀
    hit, cvm, tem = [], [], []
    for i in range(300):
        x = r.uniform(-1, 1, n)
        y = f(x) + s * r.normal(size=n)
        ix = np.arange(n) % 5
        cv = {}
        for d in range(1, 13):
            e = 0
            for k in range(5):
                a = ix != k
                c = np.linalg.lstsq(leg(x[a], d), y[a], rcond=None)[0]
                e += ((leg(x[~a], d) @ c - y[~a]) ** 2).sum() / n
            cv[d] = e
        d = min(cv, key=cv.get)
        c = np.linalg.lstsq(leg(x, d), y, rcond=None)[0]
        hit.append(d)
        cvm.append(cv[d])
        tem.append(((leg(g, d) @ c - f(g)) ** 2).mean() + s * s)
    check("5 折交叉驗證選到 5 到 9 次的比例", round(float(np.mean([5 <= d <= 9 for d in hit])), 2), 0.89)
    check("　被選中者的驗證誤差、真正誤差（中位數）", rd([np.median(cvm), np.median(tem)], 3), [0.155, 0.188])


def descent():
    """最小範數解的雙重下降：真實訊號分散在很多特徵上，只用前 p 個。"""
    r = np.random.default_rng(4)
    n, D, s = 100, 1000, .5
    b = 1 / np.sqrt(np.arange(1, D + 1))
    b /= np.linalg.norm(b)
    P = [5, 10, 20, 40, 60, 80, 90, 95, 100, 105, 110, 120, 150, 200, 300, 500, 1000]
    T, N, G = (np.zeros((40, len(P))) for _ in range(3))
    for i in range(40):
        X = r.normal(size=(n, D))
        y = X @ b + s * r.normal(size=n)
        for j, p in enumerate(P):
            w = np.linalg.pinv(X[:, :p]) @ y
            N[i, j] = np.linalg.norm(w)
            T[i, j] = ((w - b[:p]) ** 2).sum() + (b[p:] ** 2).sum() + s * s
            K = X[:, :p]
            # 事先不知道最佳強度：取 σ²總雜訊／先驗變異的理論值
            lam = p * ((b[p:] ** 2).sum() + s * s) / (b[:p] ** 2).sum()
            u = np.linalg.solve(K.T @ K + lam * np.eye(p), K.T @ y) if p <= n else K.T @ np.linalg.solve(K @ K.T + lam * np.eye(n), y)
            G[i, j] = ((u - b[:p]) ** 2).sum() + (b[p:] ** 2).sum() + s * s
    t = dict(zip(P, np.median(T, 0)))
    check("100 筆資料，特徵 20、60、100、200、1000 個的新資料誤差（中位數）", sig([t[p] for p in (20, 60, 100, 200, 1000)]), [0.96, 1.5, 250.0, 1.3, 1.2])
    check("　全部猜 0 的誤差", 1 + s * s, 1.25)
    g = dict(zip(P, np.median(G, 0)))
    check("　加上適當的 L2 正則", sig([g[p] for p in (20, 60, 100, 200, 1000)]), [0.89, 0.92, 0.97, 1.0, 1.2])
    check("　權重長度（中位數）", sig([dict(zip(P, np.median(N, 0)))[p] for p in (20, 60, 100, 200, 1000)]), [0.82, 1.2, 16.0, 0.92, 0.35])
    out["dd"] = dict(P=P, test=[t[p] for p in P], ridge=[g[p] for p in P])


def benign():
    """完全記住雜訊卻無害：少數強方向，加上大量微弱方向。"""
    r = np.random.default_rng(7)
    n, k, s = 100, 5, .5
    b = np.ones(k) / math.sqrt(k)
    A, B, Z = [], [], []
    for _ in range(20):
        U = r.normal(size=(n, k))
        y = U @ b + s * r.normal(size=n)
        ols = np.linalg.lstsq(U, y, rcond=None)[0]
        Z.append(((ols - b) ** 2).sum() + s * s)
        for m, L in ((5000, A), (105, B)):
            q = 10 / m  # 每個微弱方向的變異數，總和固定為 10
            V = r.normal(size=(n, m)) * math.sqrt(q)
            X = np.c_[U, V]
            w = X.T @ np.linalg.solve(X @ X.T, y)
            L.append([((w[:k] - b) ** 2).sum() + q * (w[k:] ** 2).sum() + s * s, ((X @ w - y) ** 2).mean()])
    check("雜訊 0.25 時的新資料誤差：只用 5 個強方向、再加 5000 個、再加 105 個微弱方向",
          rd([np.median(Z), np.median([a[0] for a in A]), np.median([a[0] for a in B])]), [0.26, 0.28, 3.23])
    check("　後兩者的訓練誤差都小於 1e-20", bool(max(a[1] for a in A + B) < 1e-20), True)


def implicit():
    r = np.random.default_rng(5)
    # 參數比資料多：從 0 出發的梯度下降走到最小範數解
    X = r.normal(size=(20, 100))
    y = r.normal(size=20)
    m = np.linalg.pinv(X) @ y
    w = np.zeros(100)
    v = r.normal(size=100)
    v0 = v.copy()
    for _ in range(3000):
        w -= .005 * X.T @ (X @ w - y)
        v -= .005 * X.T @ (X @ v - y)
    check("從 0 出發的梯度下降等於最小範數解", bool(np.allclose(w, m, atol=1e-8)), True)
    check("　從隨機點出發：訓練誤差、權重長度；最小範數的長度", rd([((X @ v - y) ** 2).mean(), np.linalg.norm(v), np.linalg.norm(m)], 2), [0.0, 9.61, 0.5])
    # 可分資料上的邏輯迴歸：方向趨近最大間隔
    P = np.r_[r.normal(size=(20, 2)) * .6 + [2, 1.2], r.normal(size=(20, 2)) * .6 - [2, 1.2]]
    P = np.r_[P, [[.6, -.5], [-.6, .3]]]
    t = np.r_[np.ones(20), -np.ones(20), 1, -1]
    sv = minimize(lambda u: u @ u, [1, 1], constraints=dict(type="ineq", fun=lambda u: t * (P @ u) - 1), method="SLSQP").x
    cs = {}
    w = np.zeros(2)
    H = []
    for k in range(1, 100001):
        q = 1 / (1 + np.exp(t * (P @ w)))
        w += .5 * (t * q) @ P / len(t)
        if k in (1, 10, 100, 1000, 10000, 100000):
            a = math.degrees(math.acos(min(1, w @ sv / np.linalg.norm(w) / np.linalg.norm(sv))))
            H.append([k, a, float(np.linalg.norm(w)), float((t * (P @ w)).min() / np.linalg.norm(w)), *w])
    check("邏輯迴歸與最大間隔方向的夾角（度），走 1、100、10000、100000 步", rd([H[i][1] for i in (0, 2, 4, 5)], 1), [34.4, 25.6, 4.9, 3.1])
    check("　權重長度", rd([H[i][2] for i in (0, 2, 4, 5)], 1), [0.5, 2.8, 8.3, 12.0])
    out["margin"] = dict(P=P.tolist(), t=t.tolist(), H=H, sv=sv.tolist())


def shift():
    """訓練與測試來自不同分布。"""
    r = np.random.default_rng(6)

    def make(n, rho):
        y = r.choice([-1, 1], n)
        core = y * 1.0 + r.normal(size=n)
        env = y * np.where(r.random(n) < rho, 1, -1) * 2.0 + r.normal(size=n) * .5
        return np.c_[core, env], y

    X, y = make(20000, .95)
    w = np.linalg.lstsq(X, y, rcond=None)[0]
    acc = lambda Z, z, u: float((np.sign(Z @ u) == z).mean())
    a = [acc(*make(50000, q), w) for q in (.95, .5, .05)]
    b = [acc(*make(50000, q), np.array([1.0, 0])) for q in (.95, .5, .05)]
    check("背景與答案相關 95%、50%、5% 時的正確率：用全部特徵", rd(a), [0.95, 0.52, 0.08])
    check("　只用本質特徵", rd(b), [0.84, 0.84, 0.84])
    # 沒有免費午餐：3 位元輸入的全部 256 個函數，看過 5 點，猜剩下 3 點
    ok = {k: 0 for k in ("多數", "全猜1", "最近")}
    for f in itertools.product((0, 1), repeat=8):
        for x in (5, 6, 7):
            ok["多數"] += (sum(f[:5]) >= 3) == f[x]
            ok["全猜1"] += f[x] == 1
            ok["最近"] += f[min(range(5), key=lambda j: bin(j ^ x).count("1"))] == f[x]
    check("對所有可能的函數平均，三種學習法在沒看過的點上的正確率", [v / 768 for v in ok.values()], [.5, .5, .5])


PARTS = [(concentration, vc, shift), (rademacher, implicit), (poly,), (descent, benign)]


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
