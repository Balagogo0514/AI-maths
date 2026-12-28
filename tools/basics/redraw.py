"""擴散模型與滲流筆記四張重畫的圖所用的數據與檢查：曲線資料的 score 場、加噪與逆向路徑、有限尺度縮放、SIR 與隨機圖。
需要 numpy、scipy。用法： python3 tools/basics/redraw.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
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


def field():
    r = np.random.default_rng(0)
    a = np.linspace(-1.5 * math.pi, 1.5 * math.pi, 600)
    C = np.stack([1.6 * np.sin(a), np.sign(a) * (np.cos(a) - 1)], 1)
    dist = lambda P: np.sqrt(((P[:, None] - C) ** 2).sum(2)).min(1)
    i, j = r.integers(0, 600, (2, 4000))
    M = (C[i] + C[j]) / 2
    check("S 形曲線上任取兩點，中點離曲線超過 0.1 的比例", round(float((dist(M) > .1).mean()), 2), 0.73)

    def score(P, s):
        d = C - P[:, None]
        w = -(d**2).sum(2) / (2 * s * s)
        w = np.exp(w - w.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        return (w[:, :, None] * d).sum(1) / s**2

    g = np.stack(np.meshgrid(np.linspace(-2.4, 2.4, 13), np.linspace(-2.4, 2.4, 13)), -1).reshape(-1, 2)
    F = {}
    for s in (1.5, .2):
        v = score(g, s)
        F[s] = (v / np.linalg.norm(v, axis=1, keepdims=True)).tolist()
    # 從純雜訊沿確定性路徑走回來：dx/ds = -s·score
    X = r.normal(size=(500, 2)) * 8
    S = np.geomspace(8, .02, 200)
    for s, t in zip(S, S[1:]):
        X = X - (t - s) * s * score(X, s)
    check("　從純雜訊沿 score 走回來，離曲線 0.05 以內的比例", round(float((dist(X) < .05).mean()), 2), 0.99)
    out["field"] = dict(C=C.tolist(), g=g.tolist(), F=F, M=M[:60].tolist(), ends=C[np.r_[i[:4], j[:4]]].tolist(), X=X[:150].tolist())


def paths():
    r = np.random.default_rng(3)
    # 資料：±1.5 兩團，標準差 0.25；線性 β（0.1 → 20）
    ab = lambda t: np.exp(-(.1 * t + 9.95 * t * t))
    m, sd = 1.5, .25

    def eps(x, t):
        A = ab(t)
        v = A * sd * sd + 1 - A
        return math.sqrt(1 - A) * (x - math.sqrt(A) * m * np.tanh(math.sqrt(A) * m * x / v)) / v

    ts = np.linspace(1, 1e-3, 301)
    D = r.normal(size=5000)
    R = D.copy()
    P, Q = [D[:7].tolist()], [R[:7].tolist()]
    for s, t in zip(ts, ts[1:]):
        A, B = ab(s), ab(t)
        for X, det in ((D, True), (R, False)):
            e = eps(X, s)
            x0 = (X - math.sqrt(1 - A) * e) / math.sqrt(A)
            v = 0 if det else (1 - B) / (1 - A) * (1 - A / B)
            X[:] = math.sqrt(B) * x0 + math.sqrt(1 - B - v) * e + math.sqrt(v) * r.normal(size=len(X))
        P.append(D[:7].tolist())
        Q.append(R[:7].tolist())
    check("逆向 300 步的樣本：｜x｜ 的平均與標準差（真值 1.5、0.25），確定、隨機", [rd([abs(X).mean(), abs(X).std()]) for X in (D, R)], [[1.5, 0.25], [1.5, 0.25]])
    x = np.linspace(-3.5, 3.5, 281)
    H = {}
    for t in (0, .15, .35, 1):
        A = float(ab(t))
        v = A * sd * sd + 1 - A
        k = lambda c: np.exp(-(x - c) ** 2 / 2 / v) / math.sqrt(2 * math.pi * v) / 2
        H[t] = (k(math.sqrt(A) * m) + k(-math.sqrt(A) * m)).tolist()
    # 圖像：簡單圖形逐漸加噪
    y, z = np.mgrid[0:24, 0:24]
    I = np.where((y - 11.5) ** 2 + (z - 11.5) ** 2 < 81, 1., -1.)
    for c in (8, 15):
        I[7:11, c - 1:c + 2] = -1
    I[15:17, 8:16] = -1
    I[14, 7] = I[14, 16] = -1
    n = r.normal(size=I.shape)
    out["paths"] = dict(t=ts.tolist(), P=P, Q=Q, x=x.tolist(), H=H, img=[(math.sqrt(a) * I + math.sqrt(1 - a) * n).tolist() for a in (1, .8, .5, .2, 0)])


def scaling(seed=5):
    from scipy.ndimage import label
    r = np.random.default_rng(seed)
    pc, bn, inu = .592746, 5 / 48, .75
    ps = np.round(np.arange(.54, .6501, .01), 3)
    R = {}
    for L, n in ((32, 1200), (64, 400), (128, 150), (256, 50)):
        R[L] = []
        for p in ps:
            v = 0
            for _ in range(n):
                lab, _k = label(r.random((L, L)) < p)
                v += np.bincount(lab.ravel())[1:].max()
            R[L].append(v / n / L**2)
    P = {L: np.array(v) for L, v in R.items()}
    check("最大叢集比例，p=0.54：邊長 32、64、128、256", rd([P[L][0] for L in R]), [0.15, 0.09, 0.04, 0.02])
    # 塌縮程度：在共同範圍內插，比較各尺寸之間的最大差距
    X = {L: (ps - pc) * L**inu for L in R}
    c = np.linspace(-.6, .7, 40)
    a = np.array([np.interp(c, X[L], P[L] * L**bn) for L in R])
    q = np.linspace(.555, .635, 40)
    b = np.array([np.interp(q, ps, P[L]) for L in R])
    check("　各尺寸曲線的最大差距：縮放前、縮放後", rd([(b.max(0) - b.min(0)).max(), (a.max(0) - a.min(0)).max()]), [0.17, 0.04])
    out["scaling"] = dict(ps=ps.tolist(), P=R, X={L: v.tolist() for L, v in X.items()}, Y={L: (P[L] * L**bn).tolist() for L in R})


def giant():
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    r = np.random.default_rng(7)
    N = 50000
    K = (.5, .8, 1.2, 1.5, 2., 2.5, 3., 3.5)
    G, E = [], []
    for k in K:
        i, j = r.integers(0, N, (2, int(N * k / 2)))
        _, lab = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (N, N)), directed=False)
        G.append(float(np.bincount(lab).max() / N))
        big = []
        for _ in range(40):
            # 一代一代傳染：每個易感者被感染的機率 1-exp(-R0·I/N)
            s, n, tot = N - 1, 1, 1
            while n:
                n = r.binomial(s, 1 - math.exp(-k * n / N))
                s -= n
                tot += n
            if tot > .02 * N:
                big.append(tot / N)
        E.append(float(np.mean(big)) if big else 0.)
    T = []
    for k in K:
        s = .9
        for _ in range(2000):
            s = 1 - math.exp(-k * s)
        T.append(s)
    f = lambda v: [round(x, 2) for x in v]
    check("k=0.5…3.5 的理論", f(T), [0.0, 0.0, 0.31, 0.58, 0.8, 0.89, 0.94, 0.97])
    check("　隨機圖最大連通分量", f(G), [0.0, 0.0, 0.32, 0.58, 0.8, 0.89, 0.94, 0.97])
    check("　傳染病（只算有爆發的）", f(E), [0.0, 0.0, 0.31, 0.58, 0.8, 0.89, 0.94, 0.97])
    out["giant"] = dict(K=K, G=G, E=E)


PARTS = [(scaling,), (field,), (paths,), (giant,)]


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
