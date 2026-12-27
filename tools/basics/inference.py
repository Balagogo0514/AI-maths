"""統計推斷筆記的檢查：估計、最大概似、信賴區間、檢定、自助法、多重比較、偷看、貝氏、模型評測。
需要 numpy、scipy。用法： python3 tools/basics/inference.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy import stats

bad = 0
out = {}
Z = stats.norm.ppf(.975)


def check(name, got, want, tol=0):
    """數字可帶容許誤差；其餘要完全相同。"""
    global bad
    num = isinstance(want, (int, float)) and not isinstance(want, bool)
    ok = abs(got - want) <= tol + 1e-12 if num else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


rd = lambda v, k=3: [round(float(x), k) for x in v]


def estimate():
    r = np.random.default_rng(0)
    # 變異數該除以 n 還是 n-1（真值 1，n=5）
    X = r.normal(size=(400000, 5))
    ss = ((X - X.mean(1, keepdims=True)) ** 2).sum(1)
    check("變異數估計的平均：除以 n、n-1", rd([ss.mean() / 5, ss.mean() / 4], 2), [0.8, 1.0])
    check("　均方誤差：除以 n、n-1、n+1", rd([((ss / k - 1) ** 2).mean() for k in (5, 4, 6)], 2), [0.36, 0.5, 0.33])
    # 標準誤 = σ/√n（指數分布，σ=1）
    se = {n: float(r.exponential(size=(40000, n)).mean(1).std()) for n in (10, 100, 1000)}
    check("平均的標準誤，n=10、100、1000", rd(se.values()), [0.315, 0.1, 0.032])
    out["means"] = {str(n): np.histogram(r.exponential(size=(40000, n)).mean(1), 60, (0, 2.2), density=True)[0].tolist() for n in (5, 30, 200)}
    # 最大概似：指數分布的速率 λ=2，Fisher 資訊 1/λ²，下界 λ²/n
    lam = {n: 1 / (r.exponential(.5, size=(100000, n)).mean(1)) for n in (10, 100)}
    check("指數分布速率的 MLE：平均（n=10、100，真值 2）", rd([v.mean() for v in lam.values()], 2), [2.22, 2.02])
    check("　變異數是下界的幾倍", rd([v.var() / (4 / n) for n, v in lam.items()], 2), [1.54, 1.03])
    # 常態平均：樣本平均達到下界，中位數達不到
    X = r.normal(size=(100000, 101))
    check("常態資料 n=101：中位數的變異數是平均數的幾倍", round(float(np.median(X, 1).var() / X.mean(1).var()), 2), 1.57)
    # 均勻分布上界：MLE 誤差以 1/n 縮小
    e = {n: float((1 - r.uniform(size=(20000, n)).max(1)).mean()) for n in (10, 100, 1000)}
    check("均勻分布上界：最大值平均少估多少", rd(e.values(), 4), [0.0889, 0.0099, 0.001])
    # 交叉熵 = 平均負對數概似，最低點就是出現比例
    c = np.array([5, 3, 2])
    g = r.dirichlet(np.ones(3), 200000)
    nll = -(np.log(g) @ c) / 10
    check("交叉熵在比例 (0.5,0.3,0.2) 處最低", bool(nll.min() >= -(np.log(c / 10) @ c) / 10), True)


def interval():
    r = np.random.default_rng(1)
    X = r.normal(size=(200000, 5))
    m, s = X.mean(1), X.std(1, ddof=1) / math.sqrt(5)
    t = stats.t.ppf(.975, 4)
    check("n=5 的 95% 區間實際涵蓋率：用 1.96、用 t", rd([(abs(m) < Z * s).mean(), (abs(m) < t * s).mean()]), [0.879, 0.951])
    check("　t 的倍數（n=5、30）", rd([t, stats.t.ppf(.975, 29)], 2), [2.78, 2.05])

    def cover(n, p, kind):
        k = np.arange(n + 1)
        h = k / n
        if kind == "wald":
            c, w = h, Z * np.sqrt(h * (1 - h) / n)
        else:
            c = (h + Z**2 / 2 / n) / (1 + Z**2 / n)
            w = Z / (1 + Z**2 / n) * np.sqrt(h * (1 - h) / n + Z**2 / 4 / n**2)
        return float(stats.binom.pmf(k, n, p)[(c - w - 1e-12 <= p) & (p <= c + w + 1e-12)].sum())

    ps = np.linspace(.01, .99, 197)
    cv = {k: [cover(50, p, k) for p in ps] for k in ("wald", "wilson")}
    check("50 題、真正答對率 95%：Wald、Wilson 涵蓋率（精確）", rd([cover(50, .95, k) for k in ("wald", "wilson")]), [0.92, 0.962])
    check("　p 從 0.01 到 0.99 的平均與最低涵蓋率（Wald；Wilson）", [rd([np.mean(v), min(v)], 2) for v in cv.values()], [[0.91, 0.39], [0.95, 0.91]])
    check("　50 題全對時的 Wilson 下限", round(50 / (50 + Z**2), 3), 0.929)
    X = r.normal(size=(100, 20))
    m, w = X.mean(1), stats.t.ppf(.975, 19) * X.std(1, ddof=1) / math.sqrt(20)
    check("畫出的 100 個 95% 區間，沒蓋到真值的個數", int((abs(m) > w).sum()), 2)
    out["ci"] = dict(m=m.tolist(), w=w.tolist())
    out["cover"] = dict(p=ps.tolist(), **cv)


def testing():
    r = np.random.default_rng(2)
    p = lambda d, n, N: stats.ttest_ind(r.normal(size=(N, n)) + d, r.normal(size=(N, n)), axis=1).pvalue
    a, b = p(0, 50, 40000), p(.5, 50, 40000)
    check("沒有差別時 p<0.05 的比例；差 0.5 個標準差、每組 50 人", rd([(a < .05).mean(), (b < .05).mean()], 2), [0.05, 0.7])
    out["p"] = dict(null=np.histogram(a, 20, (0, 1))[0].tolist(), eff=np.histogram(b, 20, (0, 1))[0].tolist())
    # 顯著的結果有多少是假的：真效果占 10%
    f = lambda prior, power, al=.05: (1 - prior) * al / ((1 - prior) * al + prior * power)
    check("顯著卻是假的比例：10% 為真，檢定力 0.8、0.3", rd([f(.1, .8), f(.1, .3)], 2), [0.36, 0.6])
    # 每組需要的人數（常態近似）：2(z_{α/2}+z_β)²/d²
    n = lambda d: math.ceil(2 * (Z + stats.norm.ppf(.8)) ** 2 / d**2)
    check("80% 檢定力，差 0.8、0.5、0.2、0.1 個標準差，每組人數", [n(d) for d in (.8, .5, .2, .1)], [25, 63, 393, 1570])
    # 檢定力低時，顯著的估計會誇大
    d = r.normal(.2, math.sqrt(2 / 30), 400000)
    sig = abs(d) > Z * math.sqrt(2 / 30)
    check("真效果 0.2、每組 30：檢定力、顯著時估計的平均大小", rd([sig.mean(), abs(d[sig]).mean()], 2), [0.12, 0.63])
    # 顯著與不顯著的差別：2.5±1 與 1±1
    check("效果 25±10 與 10±10：各自的 p 與兩者相差的 p", rd(2 * stats.norm.sf([2.5, 1, 15 / math.sqrt(200)]), 3), [0.012, 0.317, 0.289])
    # 樣本夠大，再小的差別都顯著
    check("差 0.01 個標準差、每組 100 萬人的 p（期望位置）", bool(2 * stats.norm.sf(.01 * math.sqrt(5e5)) < 1e-11), True)


def bootstrap():
    r = np.random.default_rng(3)

    def trial(stat, draw, n, N=1500, B=600):
        """百分位自助區間的涵蓋率。"""
        X = draw((N, n))
        c = 0
        for x in X:
            b = stat(x[r.integers(0, n, (B, n))])
            lo, hi = np.quantile(b, [.025, .975])
            c += lo <= TRUE <= hi
        return c / N

    TRUE = math.log(2)
    a = trial(lambda v: np.median(v, 1), lambda s: r.exponential(size=s), 50)
    TRUE = 1.0
    b = trial(lambda v: v.max(1), lambda s: r.uniform(size=s), 50)
    print("      自助法涵蓋率：中位數 %.3f、最大值 %.3f" % (a, b))
    check("指數分布中位數（n=50）的自助區間涵蓋率", a, 0.932, .02)
    check("均勻分布最大值：涵蓋率", b, 0.0)
    x = r.exponential(size=50)
    bs = np.median(x[r.integers(0, 50, (20000, 50))], 1)
    tr = np.median(r.exponential(size=(20000, 50)), 1)
    check("中位數的標準誤：自助法、真正重抽 2 萬次", rd([bs.std(), tr.std()], 2), [0.13, 0.14])
    u = r.uniform(size=50)
    bm = u[r.integers(0, 50, (20000, 50))].max(1)
    check("最大值的自助樣本中，恰好等於原最大值的比例", round(float((bm == u.max()).mean()), 2), 0.63)
    check("　理論 1-(1-1/n)^n", round(1 - (1 - 1 / 50) ** 50, 2), 0.64)
    h = lambda v, a, b: np.histogram(v, 40, (a, b), density=True)[0].tolist()
    out["boot"] = dict(bs=h(bs - np.median(x), -.6, .6), tr=h(tr - math.log(2), -.6, .6), bm=h(bm - u.max(), -.12, .001), tm=h(r.uniform(size=(20000, 50)).max(1) - 1, -.12, .001))


def multiple():
    r = np.random.default_rng(4)
    check("20 次檢定都沒效果，至少一次顯著的機率", round(1 - .95**20, 2), 0.64)
    # 1000 個檢定，100 個真的有效果
    m, k = 1000, 100
    res = {n: [] for n in ("不校正", "Bonferroni", "BH")}
    for i in range(400):
        z = r.normal(size=m)
        z[:k] += 3
        p = 2 * stats.norm.sf(abs(z))
        o = np.sort(p)
        j = np.flatnonzero(o <= .05 * np.arange(1, m + 1) / m)
        for n, t in (("不校正", .05), ("Bonferroni", .05 / m), ("BH", o[j[-1]] if len(j) else -1)):
            s = p <= t
            res[n].append((s[:k].sum(), s[k:].sum(), s[k:].sum() / max(1, s.sum())))
        if i == 0:
            out["bh"] = dict(p=o[:200].tolist(), true=(np.argsort(p)[:200] < k).tolist(), cut=int(j[-1] + 1))
    check("1000 個檢定（100 個為真）：找對、找錯、假發現率", {n: [round(float(v), d) for v, d in zip(np.mean(x, 0), (0, 0, 3))] for n, x in res.items()}, {'不校正': [85.0, 45.0, 0.346], 'Bonferroni': [14.0, 0.0, 0.003], 'BH': [49.0, 2.0, 0.046]})
    # 偷看：每 100 人看一次，最多 20 次
    N = 100000
    s = np.cumsum(r.normal(size=(N, 20)), 1) / np.sqrt(np.arange(1, 21))
    hit = np.maximum.accumulate(abs(s) > Z, 1).mean(0)
    check("沒差別，每批看一次：看 1、5、10、20 次的誤判率", rd(hit[[0, 4, 9, 19]], 2), [0.05, 0.14, 0.19, 0.25])
    out["peek"] = hit.tolist()
    lo, hi = 1.9, 4
    M = abs(s).max(1)
    c = float(np.quantile(M, .95))
    check("看 20 次要維持 5%，每次門檻 z 須提高到", round(c, 1), 2.7)


def bayes():
    # Beta-二項
    a, b = 1 + 9, 1 + 1
    check("10 題對 9 題，均勻先驗：後驗平均、95% 區間", rd([a / (a + b), *stats.beta.ppf([.025, .975], a, b)], 2), [0.83, 0.59, 0.98])
    a2, b2 = 20 + 9, 10 + 1
    check("先驗 Beta(20,10)：後驗平均", round(a2 / (a2 + b2), 2), 0.72)
    check("資料變 100 倍後，兩種先驗的後驗平均", rd([901 / 1002, 920 / 1030], 3), [0.899, 0.893])
    r = np.random.default_rng(5)
    # MAP = 嶺迴歸
    A = r.normal(size=(30, 5))
    y = A @ np.ones(5) + r.normal(size=30)
    from scipy.optimize import minimize
    f = lambda w: ((A @ w - y) ** 2).sum() / 2 + (w @ w) / 2 / .5**2
    w1 = minimize(f, np.zeros(5), tol=1e-12).x
    w2 = np.linalg.solve(A.T @ A + 4 * np.eye(5), A.T @ y)
    check("常態先驗的後驗最高點 = 嶺迴歸（λ=σ²/τ²）", bool(np.allclose(w1, w2, atol=1e-5)), True)
    # James–Stein
    res = {}
    for d in (2, 10):
        for size in (0, 1, 3):
            th = np.full(d, float(size))
            X = r.normal(size=(100000, d)) + th
            js = (1 - (d - 2) / (X**2).sum(1, keepdims=True)) * X
            res[f"{d} 維，每個真值 {size}"] = round(float(((js - th) ** 2).sum(1).mean() / d), 2)
    check("James–Stein 的誤差（直接用觀測值 = 1）", res, {'2 維，每個真值 0': 1.0, '2 維，每個真值 1': 1.0, '2 維，每個真值 3': 1.0, '10 維，每個真值 0': 0.2, '10 維，每個真值 1': 0.62, '10 維，每個真值 3': 0.93})
    out["beta"] = {f"{k}/{n}": stats.beta.pdf(np.linspace(0, 1, 201), 1 + k, 1 + n - k).tolist() for k, n in ((0, 0), (4, 5), (16, 20), (80, 100))}


def evals():
    r = np.random.default_rng(6)
    check("答對率 80%：n=100、1000、10000 題的誤差範圍 ±（百分點）", rd([100 * Z * math.sqrt(.16 / n) for n in (100, 1000, 10000)], 1), [7.8, 2.5, 0.8])
    # 兩個模型做同一批題目，難度共用
    sg = lambda v: 1 / (1 + np.exp(-v))
    N, n = 4000, 1000
    D = r.normal(size=(N, n)) * 3
    pa, pb = sg(2.75 - D), sg(3.2 - D)
    A, B = r.random((N, n)) < pa, r.random((N, n)) < pb
    d = B.astype(int) - A
    se_p = d.std(1) / math.sqrt(n)
    se_u = np.sqrt(A.var(1) / n + B.var(1) / n)
    check("兩模型的答對率", rd([A.mean(), B.mean()], 3), [0.785, 0.821])
    check("差距的標準誤（百分點）：當成獨立、逐題相減、真正的", rd([100 * se_u.mean(), 100 * se_p.mean(), 100 * d.mean(1).std()], 2), [1.78, 1.26, 1.26])
    check("測得出差別的機率：當成獨立、逐題相減", rd([(d.mean(1) > Z * s).mean() for s in (se_u, se_p)], 2), [0.53, 0.81])
    # 題組：100 篇文章各 10 題
    G, k = 100, 10
    e = r.normal(size=(N, G, 1)) * 3
    Y = (r.random((N, G, k)) < sg(2.2 - e)).astype(float)
    naive = Y.reshape(N, -1).std(1) / math.sqrt(G * k)
    cl = Y.mean(2).std(1, ddof=1) / math.sqrt(G)
    true = Y.mean((1, 2)).std()
    check("題組：標準誤（百分點）直接算、依文章分群、真正的", rd([100 * naive.mean(), 100 * cl.mean(), 100 * true], 2), [1.39, 3.31, 3.33])
    m = Y.mean((1, 2))
    mu = m.mean()
    check("　95% 區間的實際涵蓋率：直接算、分群", rd([(abs(m - mu) < Z * s).mean() for s in (naive, cl)], 2), [0.58, 0.95])
    q = lambda gap, p=.8: math.ceil(2 * p * (1 - p) * (Z + stats.norm.ppf(.8)) ** 2 / gap**2)
    check("獨立比較、答對率約 80%，要測出 5、2、1 個百分點需幾題", [q(g) for g in (.05, .02, .01)], [1005, 6280, 25117])
    # 挑最好的：20 個一樣強的模型，考 500 題，冠軍看起來好多少
    M = r.binomial(500, .8, (100000, 20)).max(1) / 500
    check("20 個同為 80% 的模型考 500 題，冠軍的平均分數", round(float(M.mean()), 3), 0.833)
    out["evals"] = dict(u=(100 * se_u.mean()), p=(100 * se_p.mean()), naive=100 * naive.mean(), cl=100 * cl.mean(), true=100 * float(true))


PARTS = [(estimate, bayes), (interval, multiple), (testing, bootstrap), (evals,)]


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
