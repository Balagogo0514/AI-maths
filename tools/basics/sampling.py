"""抽樣與變分推論筆記的檢查：蒙地卡羅、拒絕與重要性抽樣、Metropolis、Gibbs、Langevin、HMC、變分、EM、投機解碼。
需要 numpy、scipy。用法： python3 tools/basics/sampling.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy import stats
from scipy.optimize import minimize
from scipy.special import gammaln, logsumexp

bad = 0
out = {}


def check(name, got, want, tol=0):
    """數字可帶容許誤差；其餘要完全相同。"""
    global bad
    num = isinstance(want, (int, float)) and not isinstance(want, bool)
    ok = abs(got - want) <= tol + 1e-12 if num else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


rd = lambda v, k=3: [round(float(x), k) for x in v]
sig = lambda v, k=2: [float(f"%.{k}g" % x) for x in v]


def ess(X):
    """X：（鏈, 步）。回傳每條鏈平均的有效樣本數（自相關加到第一對和為負為止）。"""
    m, n = X.shape
    Y = X - X.mean()
    F = np.fft.rfft(Y, 2 * n, axis=1)
    a = np.fft.irfft(F * F.conj(), axis=1)[:, :n].mean(0) / np.arange(n, 0, -1)
    a = a / a[0]
    t = -1.0
    for k in range(0, n - 1, 2):
        s = a[k] + a[k + 1]
        if s < 0:
            break
        t += 2 * s
    return n / max(t, 1e-9)


def basic():
    r = np.random.default_rng(0)
    # 誤差只看 n，不看維度：E cos((x1+...+xd)/√d) = e^{-1/2}
    e = {}
    for d in (1, 10, 100):
        X = r.normal(size=(1000, 400, d)).sum(2) / math.sqrt(d) if d < 100 else np.stack([r.normal(size=(400, d)).sum(1) for _ in range(1000)]) / 10
        e[d] = float(np.sqrt(((np.cos(X).mean(1) - math.exp(-.5)) ** 2).mean()))
    check("400 個樣本的誤差，1、10、100 維", rd(e.values()), [0.021, 0.023, 0.022])
    vol = lambda d: math.exp(d / 2 * math.log(math.pi) - gammaln(d / 2 + 1) - d * math.log(2))
    check("正方體裡抽中內切球的機率，2、5、10、20 維", sig([vol(d) for d in (2, 5, 10, 20)]), [0.79, 0.16, 0.0025, 2.5e-08])
    # 重要性抽樣：P(X>4)
    t = stats.norm.sf(4)
    n = 10000
    a = (r.normal(size=(2000, n)) > 4).mean(1)
    X = r.normal(size=(2000, n)) + 4
    b = ((X > 4) * np.exp(8 - 4 * X)).mean(1)
    check("P(X>4)", float("%.4g" % t), 3.167e-05)
    check("一萬個樣本的相對誤差：直接抽、重要性抽樣（%）", sig([100 * a.std() / t, 100 * b.std() / t]), [180.0, 2.2])
    check("　直接抽時，一個都沒抽到的比例", round(float((a == 0).mean()), 2), 0.73)
    # 有效樣本比例：目標 N(0,I)，提案標準差 1.5
    f = lambda d: (math.sqrt(2 * 2.25 - 1) / 2.25) ** d
    check("提案太寬 1.5 倍時的有效樣本比例，1、10、50 維（公式）", sig([f(d) for d in (1, 10, 50)]), [0.83, 0.16, 9.8e-05])
    X = r.normal(size=(200000, 10)) * 1.5
    lw = (-(X**2) / 2 + X**2 / 4.5).sum(1)
    w = np.exp(lw - lw.max())
    check("　10 維模擬", round(float(w.sum() ** 2 / (w**2).sum() / len(w)), 2), round(f(10), 2), .01)
    # 提案太窄：權重變異數無限大
    X = r.normal(size=(2000, 1000)) * .5
    w = np.exp(-(X**2) / 2 + 2 * X**2)
    v = (w * X**2).sum(1) / w.sum(1)
    check("提案太窄（標準差 0.5）估 E[x²]=1：中位數", round(float(np.median(v)), 2), 0.73)
    out["curse"] = dict(vol=[vol(d) for d in range(1, 21)], ess=[f(d) for d in range(1, 21)])


def rwm(logp, x, s, T, r):
    """多條鏈同時跑隨機漫步 Metropolis；x：（鏈, 維）。只記第一維。"""
    L = logp(x)
    H, acc = np.empty((len(x), T)), 0.0
    for t in range(T):
        y = x + s * r.normal(size=x.shape)
        M = logp(y)
        ok = np.log(r.random(len(x))) < M - L
        x = np.where(ok[:, None], y, x)
        L = np.where(ok, M, L)
        H[:, t] = x[:, 0]
        acc += ok.mean()
    return H, acc / T


def metropolis():
    r = np.random.default_rng(1)
    lg = lambda x: -.5 * (x**2).sum(1)
    res, tr = {}, {}
    for s in (.1, 2.4, 50):
        H, a = rwm(lg, r.normal(size=(200, 1)), s, 5000, r)
        res[str(s)] = [round(float(a), 2), float("%.2g" % (100 * ess(H) / 5000))]
        tr[str(s)] = rwm(lg, np.array([[3.0]]), s, 500, r)[0][0].tolist()
    check("步伐 0.1、2.4、50：接受率、每 100 步的有效樣本", res, {'0.1': [0.97, 0.25], '2.4': [0.44, 22.0], '50': [0.03, 1.6]})
    out["trace"] = tr
    H, a = rwm(lg, r.normal(size=(200, 100)), .238, 5000, r)
    check("100 維、步伐 2.38/√100：接受率、每 100 步的有效樣本", [round(float(a), 2), float("%.2g" % (100 * ess(H) / 5000))], [0.24, 0.36])
    out["rwm100"] = ess(H) / 5000
    # 兩個峰
    lb = lambda x: np.logaddexp(-.5 * (x[:, 0] - 5) ** 2, -.5 * (x[:, 0] + 5) ** 2)
    x0 = np.array([[-5.0], [-5.0], [5.0], [5.0]])
    H, a = rwm(lb, x0, 1.0, 5000, r)
    check("兩個峰（±5）、步伐 1：四條鏈各自在右邊的比例", rd((H > 0).mean(1), 2), [0.0, 0.0, 1.0, 1.0])

    def rhat(H):
        n = H.shape[1]
        W, B = H.var(1, ddof=1).mean(), n * H.mean(1).var(ddof=1)
        return math.sqrt(((n - 1) / n * W + B / n) / W)

    check("　R-hat：兩峰、單峰", [round(rhat(H), 1), round(rhat(rwm(lg, r.normal(size=(4, 1)), 2.4, 5000, r)[0]), 2)], [5.8, 1.0])
    H2, _ = rwm(lb, x0, 8.0, 5000, r)
    check("　步伐改 8：右邊的比例", rd((H2 > 0).mean(1), 1), [0.5, 0.4, 0.5, 0.5])
    out["bimodal"] = H[:, ::10].tolist()


def gibbs_langevin():
    r = np.random.default_rng(2)
    res = {}
    for rho in (.5, .9, .99):
        m, T = 400, 6000
        x = r.normal(size=m)
        y = rho * x + math.sqrt(1 - rho**2) * r.normal(size=m)
        H = np.empty((m, T))
        for t in range(T):
            x = rho * y + math.sqrt(1 - rho**2) * r.normal(size=m)
            y = rho * x + math.sqrt(1 - rho**2) * r.normal(size=m)
            H[:, t] = x
        res[rho] = [round(float((H[:, 1:] * H[:, :-1]).mean() / (H**2).mean()), 2), float("%.2g" % (100 * ess(H) / T))]
    check("Gibbs，相關 0.5、0.9、0.99：相鄰自相關、每 100 輪有效樣本", res, {0.5: [0.25, 60.0], 0.9: [0.81, 11.0], 0.99: [0.98, 1.0]})
    check("　理論：ρ²、100(1-ρ²)/(1+ρ²)", {p: [round(p * p, 2), float("%.2g" % (100 * (1 - p * p) / (1 + p * p)))] for p in (.5, .9, .99)}, {0.5: [0.25, 60.0], 0.9: [0.81, 10.0], 0.99: [0.98, 1.0]})
    # 未校正的 Langevin：平穩變異數 1/(1-ε/2)
    v = {}
    for e in (.01, .2, 1.0):
        x = r.normal(size=20000)
        s = []
        for t in range(600):
            x = x - e * x + math.sqrt(2 * e) * r.normal(size=len(x))
            if t >= 300 and t % 10 == 0:
                s.append((x**2).mean())
        v[e] = round(float(np.mean(s)), 2)
    check("Langevin 不校正，步長 0.01、0.2、1：變異數（應為 1）", v, {0.01: 1.01, 0.2: 1.11, 1.0: 2.0})

    # HMC，100 維標準常態
    def hmc(d, eps, L, T, m=100):
        x = r.normal(size=(m, d))
        H, acc = np.empty((m, T)), 0
        for t in range(T):
            p = r.normal(size=x.shape)
            e = eps * r.uniform(.8, 1.2)
            q, k = x.copy(), p - e / 2 * x
            for i in range(L):
                q = q + e * k
                k = k - (e if i < L - 1 else e / 2) * q
            dE = .5 * ((x**2).sum(1) + (p**2).sum(1) - (q**2).sum(1) - (k**2).sum(1))
            ok = np.log(r.random(m)) < dE
            x = np.where(ok[:, None], q, x)
            acc += ok.mean()
            H[:, t] = x[:, 0]
        return H, acc / T

    H, a = hmc(100, .4, 4, 1500)
    check("HMC，100 維：接受率、每 100 次梯度的有效樣本", [round(float(a), 2), float("%.2g" % (100 * ess(H) / 1500 / 4))], [0.84, 19.0])
    # 畫圖用：細長高斯上的 Gibbs 與 HMC 路徑
    rho = .97
    P = np.linalg.inv([[1, rho], [rho, 1]])
    x = np.array([-2.2, -2.2])
    G = [x.tolist()]
    for t in range(20):
        a_ = rho * x[1] + math.sqrt(1 - rho**2) * r.normal()
        G.append([a_, x[1]])
        x = np.array([a_, rho * a_ + math.sqrt(1 - rho**2) * r.normal()])
        G.append(x.tolist())
    q = np.array([-2.2, -2.2])
    paths = []
    for t in range(5):
        p = r.normal(size=2)
        tr = [q.tolist()]
        p = p - .05 * P @ q
        for i in range(18):
            q = q + .1 * p
            p = p - .1 * P @ q
            tr.append(q.tolist())
        paths.append(tr)
    out["paths"] = dict(gibbs=G, hmc=paths)


def variational():
    r = np.random.default_rng(3)
    # 平均場高斯：最小化 KL(q||p)，p 為相關 ρ 的二維常態
    for rho in (.5, .9):
        P = np.linalg.inv([[1, rho], [rho, 1]])
        f = lambda s: .5 * (P[0, 0] * math.exp(2 * s[0]) + P[1, 1] * math.exp(2 * s[1])) - s[0] - s[1]
        s = np.exp(minimize(f, [0, 0], tol=1e-12).x)
        check(f"平均場、相關 {rho}：得到的標準差（真值 1）", rd(s, 2), rd([math.sqrt(1 - rho**2)] * 2, 2))
        check("　公式 √(1-ρ²)", round(math.sqrt(1 - rho**2), 2), {.5: .87, .9: .44}[rho])
    # 兩個峰，單一高斯
    g = np.linspace(-15, 15, 6001)
    dx = g[1] - g[0]
    lp = np.logaddexp(stats.norm.logpdf(g, -3), stats.norm.logpdf(g, 3)) - math.log(2)

    def kl(u):
        lq = stats.norm.logpdf(g, u[0], math.exp(u[1]))
        return float((np.exp(lq) * (lq - lp)).sum() * dx)

    fit = [minimize(kl, [m, 0.0], method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-12)) for m in (-1, 1)]
    check("兩峰（±3）最小化 KL(q||p)：從 -1、1 出發的 (中心, 標準差)", [rd([o.x[0], math.exp(o.x[1])], 2) for o in fit], [[-2.98, 1.02], [2.98, 1.02]])
    check("　KL 值", round(fit[0].fun, 3), 0.689)
    check("　反過來最小化 KL(p||q)：中心與標準差", rd([0, math.sqrt((np.exp(lp) * g * g).sum() * dx)], 2), [0.0, 3.16])
    # ELBO + KL = log 證據：z~N(0,1), x|z~N(z,1)，x=2
    q = (.3, .8)
    lq = stats.norm.logpdf(g, *q)
    elbo = float((np.exp(lq) * (stats.norm.logpdf(g) + stats.norm.logpdf(2, g) - lq)).sum() * dx)
    k = float((np.exp(lq) * (lq - stats.norm.logpdf(g, 1, math.sqrt(.5)))).sum() * dx)
    check("ELBO、KL、相加、真正的 log 證據", rd([elbo, k, elbo + k, stats.norm.logpdf(2, 0, math.sqrt(2))]), [-2.772, 0.507, -2.266, -2.266])
    # 梯度估計的雜訊：E_{N(μ,I)}||z||²，對 μ1，μ 全為 1
    v = {}
    for d in (1, 10, 100):
        z = 1 + r.normal(size=(100000, d))
        s = (z**2).sum(1) * (z[:, 0] - 1)
        v[d] = [round(float((2 * z[:, 0]).std()), 1), float("%.2g" % s.std())]
    check("梯度的標準差（真值 2）：重參數化、分數函數，1、10、100 維", v, {1: [2.0, 5.5], 10: [2.0, 23.0], 100: [2.0, 200.0]})
    out["grad"] = v
    # 去掉基準線可大幅降低
    z = 1 + r.normal(size=(100000, 100))
    s = ((z**2).sum(1) - 200) * (z[:, 0] - 1)
    check("　100 維、分數函數減去基準線", float("%.2g" % s.std()), 25.0)


def logistic():
    """兩個參數的貝氏邏輯迴歸：格點精確解對照 MCMC 與變分。"""
    r = np.random.default_rng(4)
    n = 40
    t = r.normal(3, 1, n)
    X = np.c_[np.ones(n), t]
    y = (r.random(n) < 1 / (1 + np.exp(-(1.5 * t - 4.5)))).astype(float)
    lp = lambda W: (W @ X.T) @ y - np.logaddexp(0, W @ X.T).sum(-1) - .5 * (W**2).sum(-1) / 25
    a, b = np.linspace(-14, 4, 500), np.linspace(-1, 5, 500)
    A, B = np.meshgrid(a, b, indexing="ij")
    L = lp(np.stack([A, B], -1).reshape(-1, 2)).reshape(500, 500)
    p = np.exp(L - L.max())
    p /= p.sum()
    m = np.array([(p * A).sum(), (p * B).sum()])
    C = np.array([[(p * (A - m[0]) ** 2).sum(), (p * (A - m[0]) * (B - m[1])).sum()], [0, (p * (B - m[1]) ** 2).sum()]])
    ex = [m[0], m[1], math.sqrt(C[0, 0]), math.sqrt(C[1, 1])]
    check("精確後驗：平均、標準差（截距、斜率）", rd(ex, 2), [-7.57, 2.43, 2.05, 0.66])
    check("　兩參數的相關", round(float(C[0, 1] / ex[2] / ex[3]), 2), -0.98)
    # 先把資料平移到平均 0，再算兩參數的相關
    Xc = np.c_[np.ones(n), t - t.mean()]
    lc = lambda W: (W @ Xc.T) @ y - np.logaddexp(0, W @ Xc.T).sum(-1) - .5 * (W**2).sum(-1) / 25
    A2, B2 = np.meshgrid(np.linspace(-6, 6, 400), np.linspace(-2, 8, 400), indexing="ij")
    p2 = lc(np.stack([A2, B2], -1).reshape(-1, 2)).reshape(400, 400)
    p2 = np.exp(p2 - p2.max())
    p2 /= p2.sum()
    e = lambda Q: float((p2 * Q).sum())
    u, v = A2 - e(A2), B2 - e(B2)
    check("　先平移資料後的相關", round(e(u * v) / math.sqrt(e(u * u) * e(v * v)), 2), -0.37)
    # MCMC
    x = np.tile(m, (50, 1)) + r.normal(size=(50, 2)) * .1
    ch = np.linalg.cholesky(np.array([[C[0, 0], C[0, 1]], [C[0, 1], C[1, 1]]])) * 1.7
    l, keep, acc = lp(x), [], 0
    for k in range(4000):
        yy = x + r.normal(size=x.shape) @ ch.T
        l2 = lp(yy)
        ok = np.log(r.random(50)) < l2 - l
        x, l = np.where(ok[:, None], yy, x), np.where(ok, l2, l)
        acc += ok.mean()
        if k >= 500:
            keep.append(x)
    K = np.concatenate(keep)
    check("Metropolis：平均、標準差", rd([*K.mean(0), *K.std(0)], 1), rd(ex, 1))
    # 變分：用高斯–埃爾米特積分算 ELBO
    h, w = np.polynomial.hermite_e.hermegauss(20)
    Z = np.array([(i, j) for i in h for j in h])
    Wt = np.array([i * j for i in w for j in w]) / (2 * math.pi)

    def nelbo(u, full):
        T = np.array([[math.exp(u[2]), 0], [u[4] if full else 0, math.exp(u[3])]])
        return -float(Wt @ lp(u[:2] + Z @ T.T)) - u[2] - u[3]

    sd = {}
    for full in (False, True):
        u = minimize(nelbo, [*m, 0, -1] + [0.0] * full, args=(full,), method="BFGS").x
        s2 = math.hypot(math.exp(u[3]), u[4]) if full else math.exp(u[3])
        sd[full] = [u[0], u[1], math.exp(u[2]), s2]
    check("變分、互相獨立：平均、標準差", rd(sd[False], 2), [-7.32, 2.35, 0.44, 0.14])
    check("變分、允許相關：平均、標準差", rd(sd[True], 2), [-7.59, 2.44, 1.99, 0.64])
    out["logit"] = dict(p=p[::10, ::10].tolist(), a=a[::10].tolist(), b=b[::10].tolist(), mf=sd[False], samples=K[:: len(K) // 300][:300].tolist())


def em():
    r = np.random.default_rng(5)
    x = np.r_[r.normal(-2, 1, 300), r.normal(2, .7, 200)]
    w, m, s = np.array([.5, .5]), np.array([-.5, .5]), np.array([2., 2.])
    H = []
    for _ in range(200):
        l = np.log(w) + stats.norm.logpdf(x[:, None], m, s)
        t = logsumexp(l, 1)
        H.append(float(t.sum()))
        g = np.exp(l - t[:, None])
        n = g.sum(0)
        w, m = n / 500, (g * x[:, None]).sum(0) / n
        s = np.sqrt((g * (x[:, None] - m) ** 2).sum(0) / n)
    check("EM：每一步 log 概似都不下降", bool((np.diff(H) > -1e-9).all()), True)
    check("　最後的比例、中心、標準差", [rd(v, 2) for v in (w, m, s)], [[0.6, 0.4], [-2.04, 2.05], [0.96, 0.66]])


def tokens():
    r = np.random.default_rng(6)
    p = np.array([.5, .25, .15, .07, .03])
    q = np.array([.35, .4, .1, .05, .1])
    N = 2000000
    x = r.choice(5, N, p=q)
    ok = r.random(N) < np.minimum(1, p[x] / q[x])
    res = np.maximum(p - q, 0)
    y = np.where(ok, x, r.choice(5, N, p=res / res.sum()))
    f = np.bincount(y, minlength=5) / N
    check("投機解碼：輸出的分布與大模型的最大差距小於 0.001", bool(abs(f - p).max() < .001), True)
    check("　接受率、Σmin(p,q)、1-總變差", rd([ok.mean(), np.minimum(p, q).sum(), 1 - abs(p - q).sum() / 2], 2), [0.78, 0.78, 0.78])
    a = float(np.minimum(p, q).sum())
    check("　每輪猜 1、4、8 個，平均推進幾個 token", rd([(1 - a ** (k + 1)) / (1 - a) for k in (1, 4, 8)], 2), [1.78, 3.23, 4.06])
    check("　若改成「拒絕時直接用 p 重抽」，分布的最大偏差", round(float(abs(np.minimum(p, q) + (1 - a) * p - p).max()), 3), 0.055)
    g = np.log(p) + r.gumbel(size=(400000, 5))
    f = np.bincount(g.argmax(1), minlength=5) / 400000
    check("Gumbel 技巧：頻率與 softmax 的最大差距小於 0.003", bool(abs(f - p).max() < .003), True)
    T = lambda t: rd(p ** (1 / t) / (p ** (1 / t)).sum(), 2)
    check("溫度 0.5、1、2", [T(t) for t in (.5, 1, 2)], [[0.73, 0.18, 0.07, 0.01, 0.0], [0.5, 0.25, 0.15, 0.07, 0.03], [0.35, 0.25, 0.19, 0.13, 0.09]])
    out["spec"] = dict(p=p.tolist(), q=q.tolist())


PARTS = [(basic, em, tokens), (metropolis,), (gibbs_langevin,), (variational, logistic)]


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
