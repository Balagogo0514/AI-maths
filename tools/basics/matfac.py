"""特徵值與矩陣分解筆記的檢查：對角化、敏感度、LU、QR、Cholesky、冪迭代、QR 演算法、PageRank、低秩近似、隨機化 SVD、PCA 門檻、極分解。
需要 numpy、scipy。用法： python3 tools/basics/matfac.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import scipy.linalg as sl

bad = 0
out = {}
norm = np.linalg.norm


def check(name, got, want, tol=0):
    """數字可帶容許誤差；其餘要完全相同。"""
    global bad
    num = isinstance(want, (int, float)) and not isinstance(want, bool)
    ok = abs(got - want) <= tol + 1e-12 if num else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


rd = lambda v, k=2: [round(float(x), k) for x in v]
e10 = lambda x: int(round(math.log10(x)))


def eigen():
    r = np.random.default_rng(0)
    A = np.array([[2., 1], [1, 2]])
    check("[[2,1],[1,2]] 的特徵值", rd(np.linalg.eigvalsh(A)), [1.0, 3.0])
    F = np.array([[1., 1], [1, 0]])
    w, V = np.linalg.eig(F)
    check("費氏數列 F_30：對角化算出", round(float((V @ np.diag(w**30) @ np.linalg.inv(V))[0, 1].real)), 832040)
    # 不對稱時：特徵值小於 1，次方仍先暴增
    B = np.array([[.9, 5], [0, .8]])
    H = [float(norm(np.linalg.matrix_power(B, k), 2)) for k in range(61)]
    check("特徵值 0.9、0.8 的例子：次方的最大放大倍率、發生在第幾次、第 60 次", [round(max(H), 1), int(np.argmax(H)), round(H[60], 2)], [13.5, 6, 0.09])
    out["transient"] = H
    # 敏感度
    J = np.eye(8, k=1)
    P = J.copy()
    P[7, 0] = 1e-8
    check("8×8 約當塊加 1e-8：特徵值移動多遠", round(float(abs(np.linalg.eigvals(P)).max()), 2), 0.1)
    ok = True
    for _ in range(300):
        X, E = r.normal(size=(2, 8, 8))
        X, E = X + X.T, 1e-3 * (E + E.T)
        ok &= abs(np.linalg.eigvalsh(X + E) - np.linalg.eigvalsh(X)).max() <= norm(E, 2) * (1 + 1e-9)
    check("對稱矩陣：特徵值移動不超過擾動的大小（300 組）", bool(ok), True)


def lu_qr():
    r = np.random.default_rng(1)

    def lu(A, piv):
        A, b = A.astype(float).copy(), None
        n = len(A)
        p = np.arange(n)
        for k in range(n - 1):
            if piv:
                j = k + abs(A[k:, k]).argmax()
                A[[k, j]], p[[k, j]] = A[[j, k]], p[[j, k]]
            A[k + 1:, k] /= A[k, k]
            A[k + 1:, k + 1:] -= np.outer(A[k + 1:, k], A[k, k + 1:])
        return p, np.tril(A, -1) + np.eye(n), np.triu(A)

    def solve(A, b, piv):
        p, L, U = lu(A, piv)
        return sl.solve_triangular(U, sl.solve_triangular(L, b[p], lower=True))

    A = np.array([[1e-20, 1], [1, 1]])
    b = np.array([1., 2])
    check("[[1e-20,1],[1,1]]x=[1,2]：不換列、換列", [rd(solve(A, b, q)) for q in (False, True)], [[0.0, 1.0], [1.0, 1.0]])
    M = r.normal(size=(60, 60))
    p, L, U = lu(M, True)
    check("PA=LU（60×60）", bool(np.allclose(M[p], L @ U)), True)
    check("n=1000：LU 與每次回代的乘法次數比", round(1000**3 / 3 / 1000**2), 333)

    # 正交化：古典、修正、Householder
    def gs(A, mod):
        Q = np.zeros_like(A)
        for j in range(A.shape[1]):
            v = A[:, j].copy()
            for i in range(j):
                v -= (Q[:, i] @ (v if mod else A[:, j])) * Q[:, i]
            Q[:, j] = v / norm(v)
        return Q

    U, V = np.linalg.qr(r.normal(size=(100, 20)))[0], np.linalg.qr(r.normal(size=(20, 20)))[0]
    X = U @ np.diag(np.logspace(0, -8, 20)) @ V.T
    d = lambda Q: float(norm(Q.T @ Q - np.eye(20), 2))
    check("條件數 1e8 的正交性誤差（10 的次方）：古典、修正、Householder", [e10(d(gs(X, False))), e10(d(gs(X, True))), e10(d(np.linalg.qr(X)[0]))], [0, -9, -15])
    # 最小平方：法方程對 QR
    w = r.normal(size=20)
    y = X @ w
    a = np.linalg.solve(X.T @ X, X.T @ y)
    Q, R = np.linalg.qr(X)
    c = sl.solve_triangular(R, Q.T @ y)
    check("同一矩陣解最小平方，相對誤差（10 的次方）：法方程、QR", [e10(norm(a - w) / norm(w)), e10(norm(c - w) / norm(w))], [-1, -10])
    # Cholesky
    C = np.array([[4., 2], [2, 3]])
    check("[[4,2],[2,3]] 的 Cholesky", [rd(x) for x in np.linalg.cholesky(C)], [[2.0, 0.0], [1.0, 1.41]])
    Z = np.linalg.cholesky(C) @ r.normal(size=(2, 400000))
    check("　用它造出的亂數，共變異數", [rd(x, 1) for x in np.cov(Z)], [[4.0, 2.0], [2.0, 3.0]])


def iterate():
    r = np.random.default_rng(2)
    n = 50
    Q = np.linalg.qr(r.normal(size=(n, n)))[0]
    res = {}
    for g in (.5, .9, .99):
        w = np.r_[1, g, np.linspace(0, g, n - 2) * .99]
        A = Q @ np.diag(w) @ Q.T
        x = Q.sum(1) / math.sqrt(n)
        k = 0
        while True:
            t = math.sqrt(max(0, 1 - (x @ Q[:, 0]) ** 2))
            if t < 1e-6:
                break
            x = A @ x
            x /= norm(x)
            k += 1
        res[g] = k
    check("冪迭代：第二大/最大 = 0.5、0.9、0.99，誤差到 1e-6 要幾步", res, {0.5: 21, 0.9: 132, 0.99: 1375})
    # QR 演算法
    X = r.normal(size=(12, 12))
    X = X + X.T
    true = np.linalg.eigvalsh(X)
    T, k, H = X.copy(), 0, [abs(X).tolist()]
    while norm(np.tril(T, -1)) > 1e-10:
        q, u = np.linalg.qr(T)
        T = u @ q
        k += 1
        if k in (5, 50):
            H.append(abs(T).tolist())
    check("QR 演算法（12×12 對稱）不位移：步數", k, 505)
    check("　答案正確", bool(np.allclose(np.sort(np.diag(T)), true, atol=1e-8)), True)
    out["qr"] = H
    T, ev, k = sl.hessenberg(X), [], 0
    while len(T) > 1:
        m = len(T)
        while abs(T[m - 1, m - 2]) > 1e-12:
            d = (T[m - 2, m - 2] - T[m - 1, m - 1]) / 2
            b2 = T[m - 1, m - 2] ** 2
            mu = T[m - 1, m - 1] - b2 / (d + (1 if d >= 0 else -1) * math.sqrt(d * d + b2))
            q, u = np.linalg.qr(T - mu * np.eye(m))
            T = u @ q + mu * np.eye(m)
            k += 1
        ev.append(T[-1, -1])
        T = T[:-1, :-1]
    ev.append(T[0, 0])
    check("　加上位移與縮小：步數", k, 25)
    check("　答案正確", bool(np.allclose(np.sort(ev), true, atol=1e-8)), True)
    # PageRank
    L = {0: [1, 2], 1: [2], 2: [0], 3: [2, 0], 4: [3, 2]}
    P = np.zeros((5, 5))
    for i, js in L.items():
        P[js, i] = 1 / len(js)
    G = .85 * P + .15 / 5
    x, k = np.ones(5) / 5, 0
    while True:
        y = G @ x
        k += 1
        if abs(y - x).sum() < 1e-8:
            break
        x = y
    check("PageRank：五頁的分數、步數", [rd(y), k], [[0.37, 0.19, 0.37, 0.04, 0.03], 37])
    w = np.sort(abs(np.linalg.eigvals(G)))[::-1]
    check("　第二大特徵值不超過 0.85", bool(w[1] <= .85 + 1e-9), True)


def lowrank():
    r = np.random.default_rng(3)
    ok = True
    for _ in range(200):
        A = r.normal(size=(10, 7))
        U, s, V = np.linalg.svd(A, full_matrices=False)
        best = math.sqrt((s[2:] ** 2).sum())
        ok &= np.isclose(norm(A - U[:, :2] * s[:2] @ V[:2]), best)
        # 交替最小平方從隨機起點找，也贏不了
        Y = r.normal(size=(2, 7))
        for _ in range(30):
            Z = A @ np.linalg.pinv(Y)
            Y = np.linalg.pinv(Z) @ A
        ok &= norm(A - Z @ Y) >= best - 1e-9
    check("秩 2 近似：沒有找到比截斷 SVD 更好的（200 組）", bool(ok), True)
    # 隨機化 SVD：奇異值慢慢衰減
    n, k = 600, 20
    U, V = (np.linalg.qr(r.normal(size=(n, n)))[0] for _ in range(2))
    s = np.arange(1, n + 1) ** -.5
    A = U * s @ V.T
    res = {}
    for q in (0, 1, 2, 4):
        e = []
        for _ in range(8):
            Y = A @ r.normal(size=(n, k + 10))
            for _ in range(q):
                Y = A @ np.linalg.qr(A.T @ np.linalg.qr(Y)[0])[0]
            Q = np.linalg.qr(Y)[0]
            u, t, v = np.linalg.svd(Q.T @ A, full_matrices=False)
            e.append(norm(A - Q @ (u[:, :k] * t[:k] @ v[:k]), 2) / s[k])
        res[q] = round(float(np.mean(e)), 2)
    check("隨機化 SVD（600×600 取 20）：誤差是最佳的幾倍，多乘 0、1、2、4 輪", res, {0: 2.05, 1: 1.08, 2: 1.02, 4: 1.0})


def pca():
    r = np.random.default_rng(4)
    n, p = 1000, 500
    g = p / n
    w = np.linalg.eigvalsh(np.cov(r.normal(size=(p, n)), bias=True))
    check("1000 筆、500 維純雜訊：最大、最小特徵值（真值都是 1）", rd([w[-1], w[0]], 1), [2.9, 0.1])
    check("　理論 (1±√0.5)²", rd([(1 + math.sqrt(g)) ** 2, (1 - math.sqrt(g)) ** 2], 1), [2.9, 0.1])
    out["mp"] = dict(w=w.tolist(), g=g)
    B = [.3, .7, 1., 2., 5.]
    c = {}
    for b in B:
        t = []
        for _ in range(6):
            X = r.normal(size=(p, n))
            X[0] *= math.sqrt(1 + b)
            v = sl.eigh(X @ X.T / n, subset_by_index=[p - 1, p - 1])[1][:, 0]
            t.append(v[0] ** 2)
        c[b] = round(float(np.mean(t)), 2)
    check("訊號強度 0.3、0.7、1、2、5：找到的方向與真方向的 cos²", c, {0.3: 0.01, 0.7: 0.07, 1.0: 0.31, 2.0: 0.7, 5.0: 0.89})
    f = lambda b: max(0, (1 - g / b**2) / (1 + g / b)) if b > math.sqrt(g) else 0
    check("　理論", {b: round(f(b), 2) for b in B}, {0.3: 0, 0.7: 0, 1.0: 0.33, 2.0: 0.7, 5.0: 0.89})
    out["spike"] = dict(b=B, c=list(c.values()))


def polar():
    r = np.random.default_rng(5)
    G = r.normal(size=(30, 20)) @ np.diag(np.logspace(0, -2, 20))
    U, s, V = np.linalg.svd(G, full_matrices=False)
    O = U @ V
    check("⟨G, UVᵀ⟩ 等於奇異值的總和", bool(np.isclose((G * O).sum(), s.sum())), True)
    ok = True
    for _ in range(2000):
        X = r.normal(size=G.shape)
        X /= norm(X, 2)
        ok &= (G * X).sum() < s.sum()
    check("　2000 個譜範數 1 的隨機方向都比較小", bool(ok), True)
    # Newton–Schulz：X ← 1.5X - 0.5XXᵀX
    X = G / norm(G)
    H = [np.linalg.svd(X)[1]]
    for _ in range(20):
        X = 1.5 * X - .5 * X @ X.T @ X
        H.append(np.linalg.svd(X)[1])
    check("Newton–Schulz：0、5、10、20 步後，最大與最小奇異值", {k: rd([H[k][0], H[k][-1]], 3) for k in (0, 5, 10, 20)}, {0: [0.682, 0.003], 5: [1.0, 0.021], 10: [1.0, 0.155], 20: [1.0, 1.0]})
    check("　20 步後等於 UVᵀ", bool(np.allclose(X, O, atol=1e-6)), True)
    out["ns"] = [h.tolist() for h in H]


PARTS = [(eigen, lu_qr), (iterate, polar), (lowrank,), (pca,)]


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
