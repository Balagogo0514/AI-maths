"""凸優化筆記的檢查：凸性、梯度下降與加速、牛頓法、LASSO、對偶、SVM、SGD、Adam 反例、鞍點。
需要 numpy、scipy。用法： python3 tools/basics/convex.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.optimize import linprog, minimize

bad = 0
out = {}


def check(name, got, want, tol=0):
    global bad
    num = isinstance(want, (int, float)) and not isinstance(want, bool)
    ok = got is not None and abs(got - want) <= tol if num else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


def convexity():
    """隨機抽兩點，看弦是否都在函數上方。"""
    r = np.random.default_rng(0)
    lse = lambda z: np.log(np.exp(z - z.max()).sum()) + z.max()
    f = {
        "log-sum-exp": (5, lse),
        "交叉熵（對 logits）": (5, lambda z: lse(z) - z[2]),
        "最大值": (5, np.max),
        "兩層線性 (ab-1)^2": (2, lambda z: (z[0] * z[1] - 1) ** 2),
        "熵 -Σp log p": (5, None),
    }
    N = 20000
    res = {}
    for k, (d, g) in f.items():
        v = 0
        for _ in range(N):
            if g is None:
                x, y = r.dirichlet(np.ones(d)), r.dirichlet(np.ones(d))
                h = lambda p: -(p * np.log(p)).sum()
            else:
                x, y, h = r.normal(size=d) * 2, r.normal(size=d) * 2, g
            v += h((x + y) / 2) > (h(x) + h(y)) / 2 + 1e-9
        res[k] = float(v / N)
    print("      弦在函數下方（違反凸性）的比例", {k: round(v, 3) for k, v in res.items()})
    check("三個凸函數都沒有違反", [res[k] for k in list(f)[:3]], [0.0, 0.0, 0.0])
    check("(ab-1)^2 不是凸函數：違反比例", round(res["兩層線性 (ab-1)^2"], 2), .19, .005)
    check("熵是凹函數：每次都違反", res["熵 -Σp log p"], 1.0)


def quad(kappa, n=200):
    h = np.geomspace(1, kappa, n)
    return h, np.ones(n)


def run(method, h, x0, steps, tol=None):
    """f = 1/2 Σ h_i x_i^2 上的各種方法，傳回 f 的序列。"""
    L, mu = h.max(), h.min()
    q = math.sqrt(L / mu)
    f = lambda x: .5 * float((h * x * x).sum())
    x, y, prev = x0.copy(), x0.copy(), x0.copy()
    F = [f(x)]
    r = -h * x
    p = r.copy()
    for k in range(1, steps + 1):
        if method == "gd":
            x = x - h * x / L
        elif method == "nag":  # 強凸版 Nesterov
            new = y - h * y / L
            y = new + (q - 1) / (q + 1) * (new - x)
            x = new
        elif method == "nag_cvx":  # 一般凸版，動量 (k-1)/(k+2)
            new = y - h * y / L
            y = new + (k - 1) / (k + 2) * (new - x)
            x = new
        elif method == "hb":  # Polyak 重球
            a, b = 4 / (math.sqrt(L) + math.sqrt(mu)) ** 2, ((q - 1) / (q + 1)) ** 2
            x, prev = x - a * h * x + b * (x - prev), x
        elif method == "cg":
            Ap = h * p
            rr = float(r @ r)
            a = rr / float(p @ Ap)
            x = x + a * p
            r = r - a * Ap
            p = r + float(r @ r) / rr * p
        F.append(f(x))
        if tol and F[-1] <= tol * F[0]:
            break
    return F


def gradient_descent():
    for s, want in ((1.0, True), (1.9, True), (2.1, False)):
        h, x = quad(10)
        for _ in range(500):
            x = x - s / h.max() * h * x
        check(f"步長 {s}/L 收斂？", bool(np.abs(x).max() < 1e-3), want)
    tab = {}
    for k in (10, 100, 1000):
        h, x0 = quad(k)
        tab[k] = [len(run(m, h, x0, 100000, 1e-6)) - 1 for m in ("gd", "nag", "hb", "cg")]
    print("      誤差降到百萬分之一的步數（GD、Nesterov、重球、共軛梯度）", tab)
    check("步數表", tab, {10: [45, 17, 12, 11], 100: [364, 51, 48, 30], 1000: [2655, 140, 175, 69]})
    h, x0 = quad(100)
    F = run("gd", h, x0, 400)
    G = run("nag_cvx", h, x0, 400)
    R = float(x0 @ x0)
    ks = np.arange(1, 401)
    check("GD 每一步都在 L R²/(2k) 之下", bool((np.array(F[1:]) <= 100 * R / 2 / ks + 1e-9).all()), True)
    check("GD 每一步都在 (1-μ/L)^k 之下", bool((np.array(F) <= F[0] * (1 - .01) ** np.arange(401) + 1e-9).all()), True)
    check("Nesterov 每一步都在 2L R²/(k+1)² 之下", bool((np.array(G[1:]) <= 200 * R / (ks + 1) ** 2 + 1e-9).all()), True)
    out["gd"] = {m: run(m, h, x0, 400) for m in ("gd", "nag", "hb", "cg")}

    # Nesterov 的最壞例子：第 k 步對應 2k+1 維的三對角矩陣，前 k 步只碰得到前 k 個座標
    rows = dict(gd=[], nag=[], cg=[], lower=[])
    for K in range(1, 41):
        n = 2 * K + 1
        A = 2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
        b = np.zeros(n)
        b[0] = 1
        xs = np.linalg.solve(A, b)
        f = lambda x: .5 * x @ A @ x - b @ x
        for m in ("gd", "nag", "cg"):
            x = y = np.zeros(n)
            r = b.copy()
            p = r.copy()
            for k in range(1, K + 1):
                if m == "gd":
                    x = x - (A @ x - b) / 4
                elif m == "nag":
                    new = y - (A @ y - b) / 4
                    y = new + (k - 1) / (k + 2) * (new - x)
                    x = new
                else:
                    a = r @ r / (p @ A @ p)
                    x = x + a * p
                    s = r - a * A @ p
                    p = s + s @ s / (r @ r) * p
                    r = s
            rows[m].append(float(f(x) - f(xs)))
        rows["lower"].append(float(3 * 4 * xs @ xs / 32 / (K + 1) ** 2))
    check("最壞例子上三種方法都低不過下界 3LR²/32(k+1)²", [bool((np.array(rows[m]) >= np.array(rows["lower"])).all()) for m in ("gd", "nag", "cg")], [True] * 3)
    print("      k=40 時誤差是下界的幾倍", {m: round(rows[m][-1] / rows["lower"][-1], 1) for m in ("gd", "nag", "cg")})
    out["worst"] = rows


def heavy_ball():
    """Lessard 等人的反例：強凸、光滑，重球法卻繞圈不收斂。"""
    g = lambda x: 25 * x if x < 1 else (x + 24 if x < 2 else 25 * x - 24)
    a, b = 4 / 36, (4 / 6) ** 2
    x = p = 3.3
    for _ in range(3000):
        x, p = x - a * g(x) + b * (x - p), x
    c = []
    for _ in range(6):
        c.append(x)
        x, p = x - a * g(x) + b * (x - p), x
    print("      重球最後六步", np.round(c, 3))
    check("重球法繞圈（週期 3，不靠近 0）", [bool(abs(c[i] - c[i + 3]) < 1e-9) for i in range(3)] + [bool(min(map(abs, c)) > .5)], [True] * 4)
    y = 3.3
    for _ in range(300):
        y -= g(y) / 25
    check("同一個函數上，梯度下降收斂到 0", bool(abs(y) < 1e-4), True)
    out["hb"] = c


def newton():
    r = np.random.default_rng(1)
    X = r.normal(size=(200, 5)) * np.array([1, 1, 1, 10, 100])
    t = (r.random(200) < 1 / (1 + np.exp(-X @ np.array([1, -1, .5, .1, .01])))).astype(float)
    lam = 1e-3

    def fgh(w):
        z = X @ w
        p = 1 / (1 + np.exp(-z))
        return np.logaddexp(0, z).mean() - t @ z / 200 + lam / 2 * w @ w, X.T @ (p - t) / 200 + lam * w, (X.T * (p * (1 - p))) @ X / 200 + lam * np.eye(5)

    w = np.zeros(5)
    W = [w]
    for _ in range(12):
        f, g, H = fgh(w)
        w = w - np.linalg.solve(H, g)
        W.append(w)
    e = [float(np.linalg.norm(a - W[-1])) for a in W[:9]]
    n = next(i for i, v in enumerate(e) if v < 1e-10)
    print("      牛頓法誤差", ["%.1e" % v for v in e])
    check("牛頓法幾步到 1e-10", n, 6)
    H = fgh(W[-1])[2]
    print("      最佳點 Hessian 條件數 %.0f" % np.linalg.cond(H))
    L = float(np.linalg.eigvalsh(X.T @ X / 800).max()) + lam
    w = np.zeros(5)
    G = [e[0]]
    for _ in range(30000):
        w = w - fgh(w)[1] / L
        G.append(float(np.linalg.norm(w - W[-1])))
    print("      梯度下降 3 萬步後的誤差 %.2g" % G[-1])
    check("梯度下降跑 3 萬步，誤差仍大於 0.01", G[-1] > .01, True)
    Z = X / X.std(0)
    p = 1 / (1 + np.exp(-X @ W[-1]))
    c = np.linalg.cond((Z.T * (p * (1 - p))) @ Z / 200)
    check("各變數除以標準差後的條件數", round(float(c), 1), 3.5, .05)
    # 牛頓法不保證：f = sqrt(1+x²) 從 1.1 出發
    x = 1.1
    seq = [x]
    for _ in range(4):
        x = x - x / math.sqrt(1 + x * x) * (1 + x * x) ** 1.5
        seq.append(x)
    check("√(1+x²) 從 1.1 出發：牛頓法發散", [round(v, 2) for v in seq[:4]], [1.1, -1.33, 2.36, -13.11])
    out["newton"] = dict(err=e, gd=G[:9])


def lasso():
    r = np.random.default_rng(3)
    n, d, s = 60, 200, 5
    A = r.normal(size=(n, d)) / math.sqrt(n)
    w0 = np.zeros(d)
    S = np.sort(r.choice(d, s, False))
    w0[S] = r.choice([-1, 1], s) * r.uniform(1, 2, s)
    b = A @ w0 + .02 * r.normal(size=n)
    lam = .05
    L = np.linalg.eigvalsh(A.T @ A).max()
    soft = lambda v, t: np.sign(v) * np.maximum(np.abs(v) - t, 0)
    f = lambda w: .5 * ((A @ w - b) ** 2).sum() + lam * np.abs(w).sum()

    def solve(fast, K):
        x = y = np.zeros(d)
        t, F = 1, [f(x)]
        for _ in range(K):
            new = soft(y - A.T @ (A @ y - b) / L, lam / L)
            if fast:
                t2 = (1 + math.sqrt(1 + 4 * t * t)) / 2
                y = new + (t - 1) / t2 * (new - x)
                t = t2
            else:
                y = new
            x = new
            F.append(f(x))
        return x, F

    x, _ = solve(True, 20000)
    best = f(x)
    I, J = solve(False, 3000)[1], solve(True, 3000)[1]
    st = [next(i for i, v in enumerate(F) if v - best < 1e-6) for F in (I, J)]
    print("      ISTA、FISTA 到 1e-6 的步數", st)
    check("ISTA、FISTA 步數", st, [224, 90])
    nz = np.flatnonzero(np.abs(x) > 1e-8)
    check("LASSO 留下的非零係數個數（真正 5 個都在內）", [len(nz), set(S) <= set(nz)], [9, True])
    g = A.T @ (A @ x - b)
    check("最優條件：|梯度|≤λ，非零處恰等於 λ", [bool(np.abs(g).max() <= lam + 1e-6), bool(np.allclose(np.abs(g[nz]), lam, atol=1e-6))], [True, True])
    check("多出來的 4 個係數，最大的絕對值", round(float(np.abs(np.delete(x, S)).max()), 3), .023, .0005)
    m = np.linalg.pinv(A) @ b
    e = [float(np.linalg.norm(v - w0) / np.linalg.norm(w0)) for v in (x, m)]
    check("相對誤差：LASSO、最小長度解", [round(v, 2) for v in e], [.05, .83])
    check("最小長度解的非零個數", int((np.abs(m) > 1e-8).sum()), 200)
    out["lasso"] = dict(w0=w0.tolist(), l1=x.tolist(), l2=m.tolist())


def duality():
    # 注水：max Σ log(1+p/n)，Σp=P
    n = np.array([1., 2., 5.])

    def water(P):
        lo, hi = 0, 100
        for _ in range(200):
            w = (lo + hi) / 2
            lo, hi = (w, hi) if np.maximum(w - n, 0).sum() < P else (lo, w)
        p = np.maximum(w - n, 0)
        return w, p, float(np.log1p(p / n).sum())

    w, p, v = water(5)
    check("注水：水位與分配", [round(w, 6), np.round(p, 6).tolist()], [4.0, [3.0, 2.0, 0.0]])
    check("　影子價格 1/水位 = 多一點功率的收益", (water(5.001)[2] - water(4.999)[2]) / .002, .25, 1e-6)
    r = np.random.default_rng(0)
    P = r.dirichlet(np.ones(3), 200000) * 5
    check("　隨機 20 萬種分配都沒有更好", bool(np.log1p(P / n).sum(1).max() <= v), True)
    # 線性規劃：max 3x+5y, x≤4, 2y≤12, 3x+2y≤18
    c, A, b = np.array([3., 5]), np.array([[1., 0], [0, 2], [3, 2]]), np.array([4., 12, 18])
    a, d = linprog(-c, A, b), linprog(b, -A.T, -c)
    check("線性規劃：原問題與對偶", [np.round(a.x, 6).tolist(), round(-a.fun, 6), np.round(d.x, 6).tolist(), round(d.fun, 6)], [[2.0, 6.0], 36.0, [0.0, 1.5, 1.0], 36.0])
    check("　第二個資源多 1 單位，獲利多", round(-linprog(-c, A, b + [0, 1, 0]).fun - 36, 6), 1.5)
    # 非凸：min x⁴-2x²，x=1/2
    x = np.linspace(-3, 3, 600001)
    f = x**4 - 2 * x**2
    g = max(float((f + u * (x - .5)).min()) for u in np.linspace(-2, 2, 401))
    check("非凸例子：原問題、對偶、間隙", [.5**4 - 2 * .25, round(g, 6), round(.5**4 - .5 - g, 4)], [-.4375, -1.0, .5625])
    # Slater 不成立：min x，x²≤0；對偶 -1/(4λ) 只趨近 0
    check("Slater 不成立的例子：對偶值", [-1 / (4 * l) for l in (1, 10, 100)], [-.25, -.025, -.0025])


def svm():
    r = np.random.default_rng(4)
    X = np.vstack([r.normal(size=(20, 2)) * .8 + [2, 2], r.normal(size=(20, 2)) * .8 - [1, 1]])
    y = np.r_[np.ones(20), -np.ones(20)]

    def dual(X, y):
        K = (y[:, None] * X) @ (y[:, None] * X).T
        s = minimize(lambda a: .5 * a @ K @ a - a.sum(), np.zeros(len(y)), jac=lambda a: K @ a - 1, bounds=[(0, None)] * len(y), constraints=dict(type="eq", fun=lambda a: a @ y, jac=lambda a: y), method="SLSQP", options=dict(ftol=1e-14, maxiter=1000))
        return s.x, (s.x * y) @ X, -s.fun

    a, w, d = dual(X, y)
    sv = np.flatnonzero(a > 1e-5)
    b = float(np.mean(y[sv] - X[sv] @ w))
    m = y * (X @ w + b)
    print("      支撐向量", len(sv), "間隔寬", 2 / np.linalg.norm(w))
    check("支撐向量個數（40 點中）", len(sv), 3)
    check("所有點都在間隔外，支撐向量恰在邊上", [bool(m.min() > 1 - 1e-4), bool(np.allclose(m[sv], 1, atol=1e-4))], [True, True])
    check("原問題值 = 對偶值", float(.5 * w @ w), d, 1e-5)
    check("只留支撐向量重訓，答案一樣", bool(np.allclose(dual(X[sv], y[sv])[1], w, atol=1e-4)), True)
    out["svm"] = dict(X=X.tolist(), y=y.tolist(), sv=sv.tolist(), w=w.tolist(), b=b)


def sgd():
    r = np.random.default_rng(5)
    n, d, T, B = 1000, 10, 20000, 20
    A = r.normal(size=(n, d))
    b = A @ r.normal(size=d) + r.normal(size=n)
    ws = np.linalg.lstsq(A, b, rcond=None)[0]
    H = A.T @ A / n
    pick = r.integers(0, n, (T, B))
    curve = {}
    for name, eta in (("0.04", lambda t: .04), ("0.01", lambda t: .01), ("遞減", lambda t: 1 / (t + 25))):
        W = np.zeros((B, d))
        E = np.empty(T)
        for t in range(T):
            Z = A[pick[t]]
            W -= eta(t) * ((Z * W).sum(1) - b[pick[t]])[:, None] * Z
            D = W - ws
            E[t] = .5 * ((D @ H) * D).sum(1).mean()
        curve[name] = E
    fl = {k: float(v[-5000:].mean()) for k, v in curve.items()}
    print("      SGD 最後的平均誤差", fl)
    check("步長 0.04 的地板約為 0.01 的幾倍", round(fl["0.04"] / fl["0.01"], 1), 5.0, .5)
    check("遞減步長低於固定 0.01 的地板的 1/10", fl["遞減"] < fl["0.01"] / 10, True)
    idx = np.unique(np.geomspace(1, T, 150).astype(int)) - 1
    out["sgd"] = dict(t=(idx + 1).tolist(), **{k: [float(v[max(0, i - i // 10):i + 1].mean()) for i in idx] for k, v in curve.items()})


def adam():
    """Reddi 等人的反例：每 3 步的損失是 3x、-x、-x，平均斜率為正，最佳解是 x=-1。"""
    res = {}
    for name in ("SGD", "Adam", "AMSGrad", "Adam，β2=0.999"):
        x, v, vm = 0.0, 0.0, 0.0
        X = []
        b2 = .999 if "999" in name else .1
        for t in range(1, 3001):
            g = 3.0 if t % 3 == 1 else -1.0
            v = b2 * v + (1 - b2) * g * g
            vm = max(vm, v)
            den = {"SGD": 1, "Adam": math.sqrt(v), "AMSGrad": math.sqrt(vm)}[name.split("，")[0]]
            x = min(1, max(-1, x - .5 / math.sqrt(t) * g / den))
            X.append(x)
        res[name] = X
    check("Adam 反例最後三步的平均位置（最佳是 -1）", {k: round(sum(v[-3:]) / 3, 1) for k, v in res.items()}, {"SGD": -1.0, "Adam": 1.0, "AMSGrad": -1.0, "Adam，β2=0.999": -1.0})
    out["adam"] = {k: v[:600] for k, v in res.items()}


def saddle():
    """f=(ab-1)²/2：非凸，但只有鞍點與全域最低點。"""
    r = np.random.default_rng(6)

    def go(p, K=3000):
        P = [p]
        for _ in range(K):
            a, b = P[-1]
            e = a * b - 1
            P.append((a - .05 * e * b, b - .05 * e * a))
        return P

    n = 0
    for _ in range(500):
        a, b = go(tuple(r.uniform(-2, 2, 2)))[-1]
        n += abs(a * b - 1) < 1e-6
    check("500 個隨機起點走到全域最低點的個數", n, 500)
    a, b = go((1.5, -1.5))[-1]
    check("恰好從 b=-a 出發，停在鞍點", abs(a) + abs(b) < 1e-6, True)
    check("鞍點的 Hessian 特徵值", np.linalg.eigvalsh([[0, -1], [-1, 0]]).round(9).tolist(), [-1.0, 1.0])
    out["saddle"] = [go(p)[:400] for p in ((1.5, -1.5), (1.5, -1.45), (-.2, 1.8), (-1.8, .3))]


PARTS = [(convexity, heavy_ball, duality), (gradient_descent, svm, adam), (newton, lasso, saddle), (sgd,)]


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
        json.dump(data, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not wrong else f"{wrong} 項不符")
    sys.exit(bool(wrong))
