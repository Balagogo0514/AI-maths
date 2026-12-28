"""強化學習數學筆記的檢查：拉霸、Bellman、時序差分、Q 學習、策略梯度、獎勵塑形、發散例子、KL 正則與 DPO、過度最佳化。
需要 numpy、scipy。用法： python3 tools/basics/rl.py [--json 輸出檔]
"""
import io, itertools, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.optimize import minimize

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


REGRET = {"貪心": [69.0, 691.0, 3451.0], "ε=0.1": [28.0, 124.0, 524.0], "UCB": [46.0, 146.0, 230.0], "Thompson": [19.0, 32.0, 41.0]}


def bandit(names, seed):
    """三台機器，中獎率 0.5、0.4、0.3；400 個平行實驗，各玩 5 萬次。"""
    r = np.random.default_rng(seed)
    mu = np.array([.5, .4, .3])
    R, T = 400, 50000
    i = np.arange(R)
    for name in names:
        n, s = np.zeros((R, 3)), np.zeros((R, 3))
        acc, H = np.zeros(R), []
        for t in range(T):
            if t < 3:
                a = np.full(R, t)
            elif name == "UCB":
                a = (s / n + np.sqrt(2 * math.log(t + 1) / n)).argmax(1)
            elif name == "Thompson":
                a = r.beta(1 + s, 1 + n - s).argmax(1)
            else:
                a = (s / n + 1e-9 * r.random((R, 3))).argmax(1)
                if name != "貪心":
                    a = np.where(r.random(R) < .1, r.integers(0, 3, R), a)
            s[i, a] += r.random(R) < mu[a]
            n[i, a] += 1
            acc += .5 - mu[a]
            H.append(acc.mean())
        check(f"拉霸 {name}：1000、10000、50000 次時的累積遺憾", rd([H[999], H[9999], H[49999]], 0), REGRET[name])
        if name == "貪心":
            check("　貪心法卡在較差機器的比例", round(float((n[:, 0] < T / 2).mean()), 2), 0.51)
        out["bandit_" + name] = H[::100]


ROW, COL = 4, 6
CLIFF = [(3, c) for c in range(1, 5)]
MOVE = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def grid(slip):
    """4×6 懸崖格子：左下出發，右下是終點。每步 -1，掉下去 -100 並回起點。回傳 P[a,s,s']、R[s,a]。"""
    S = ROW * COL
    P, R = np.zeros((4, S, S)), np.zeros((S, 4))
    for s in range(S):
        x, y = divmod(s, COL)
        for a in range(4):
            if s == S - 1:
                P[a, s, s] = 1
                continue
            for b in range(4):
                p = slip / 4 + (1 - slip) * (a == b)
                u, v = min(max(x + MOVE[b][0], 0), ROW - 1), min(max(y + MOVE[b][1], 0), COL - 1)
                if (u, v) in CLIFF:
                    P[a, s, 3 * COL] += p
                    R[s, a] -= 100 * p
                else:
                    P[a, s, u * COL + v] += p
                    R[s, a] -= p
    return P, R


def solve(P, R, g, tol=1e-12):
    V, H = np.zeros(len(R)), []
    while True:
        Q = R + g * np.einsum("ast,t->sa", P, V)
        W = Q.max(1)
        H.append(abs(W - V).max())
        V = W
        if H[-1] < tol:
            return V, Q, H


def path(Q):
    s, L = 3 * COL, []
    while s != ROW * COL - 1 and len(L) < 40:
        L.append(divmod(s, COL))
        x, y = L[-1]
        d = MOVE[Q[s].argmax()]
        s = min(max(x + d[0], 0), ROW - 1) * COL + min(max(y + d[1], 0), COL - 1)
    return L + [(ROW - 1, COL - 1)]


def planning():
    r = np.random.default_rng(1)
    P, R = grid(0)
    V, Q, _ = solve(P, R, 1)
    check("不打滑：從起點到終點的最佳總分、步數", [round(float(V[18]), 2), len(path(Q)) - 1], [-7.0, 7])
    res = {}
    for sl in (0, .1, .4):
        Q = solve(*grid(sl), 1)[1]
        L = path(Q)
        res[sl] = [len(L) - 1, min(x for x, _ in L)]
        out[f"path{sl}"] = [V_.tolist() if hasattr(V_, "tolist") else V_ for V_ in L]
    check("打滑 0、0.1、0.4：不打滑時的路徑步數、最高走到第幾列（0 最上）", res, {0: [7, 2], 0.1: [9, 1], 0.4: [11, 0]})
    # 壓縮：任兩個 V 經 Bellman 之後，最大差距縮成 γ 倍以內
    P, R = grid(.1)
    ok = True
    for _ in range(200):
        a, b = r.normal(size=(2, 24)) * 10
        f = lambda V: (R + .9 * np.einsum("ast,t->sa", P, V)).max(1)
        ok &= abs(f(a) - f(b)).max() <= .9 * abs(a - b).max() + 1e-12
    check("Bellman 算子把差距縮成 γ 倍以內（200 組）", ok, True)
    n = {}
    for g in (.9, .99):
        V, Q, H = solve(P, R, g, 1e-6)
        pi, k = np.zeros(24, int), 0
        while True:
            Pp = P[pi, np.arange(24)]
            v = np.linalg.solve(np.eye(24) - g * Pp, R[np.arange(24), pi])
            q = R + g * np.einsum("ast,t->sa", P, v)
            new = np.where(q.max(1) > q[np.arange(24), pi] + 1e-10, q.argmax(1), pi)
            k += 1
            if (new == pi).all():
                break
            pi = new
        n[g] = [len(H), k, bool(np.allclose(v, V, atol=1e-4))]
    check("γ=0.9、0.99：價值迭代次數、策略迭代次數、答案相同", n, {0.9: [29, 4, True], 0.99: [33, 4, True]})
    out["V"] = solve(P, R, 1)[0].tolist()
    # 折扣：100 步後的 1 分值多少
    check("γ=0.9、0.99：100 步後的 1 分", [float("%.2g" % (g**100)) for g in (.9, .99)], [2.7e-05, 0.37])


def td():
    """隨機漫步 A–E：從中間出發，右端得 1，左端得 0；真值 1/6…5/6。"""
    r = np.random.default_rng(2)
    v = np.arange(1, 6) / 6
    res = {}
    for name, al in (("MC", .02), ("TD", .1)):
        E = np.zeros(101)
        for _ in range(400):
            V = np.full(7, .5)
            V[0] = V[6] = 0
            E[0] += np.sqrt(((V[1:6] - v) ** 2).mean())
            for k in range(1, 101):
                s, tr = 3, []
                while 0 < s < 6:
                    n = s + (1 if r.random() < .5 else -1)
                    if name == "TD":
                        V[s] += al * ((n == 6) + V[n] - V[s])
                    tr.append(s)
                    s = n
                if name == "MC":
                    for u in tr:
                        V[u] += al * ((s == 6) - V[u])
                E[k] += np.sqrt(((V[1:6] - v) ** 2).mean())
        res[name] = (E / 400).tolist()
    check("隨機漫步：10、50、100 局後的誤差", {k: rd([e[10], e[50], e[100]], 3) for k, e in res.items()}, {'MC': [0.197, 0.112, 0.082], 'TD': [0.128, 0.05, 0.055]})
    out["td"] = res


def control():
    """懸崖：Q 學習與 SARSA，ε=0.1，200 次平均。"""
    r = np.random.default_rng(3)
    P, R = grid(0)
    nx = P.argmax(2)
    m, ep = 100, 500
    res, pol = {}, {}
    for name in ("Q", "SARSA"):
        Q = np.zeros((m, 24, 4))
        I = np.arange(m)
        G = np.zeros(ep)
        pick = lambda s: np.where(r.random(m) < .1, r.integers(0, 4, m), (Q[I, s] + 1e-9 * r.random((m, 4))).argmax(1))
        for e in range(ep):
            s, live = np.full(m, 18), np.ones(m, bool)
            a = pick(s)
            for _ in range(400):
                t = nx[a, s]
                rw = R[s, a]
                b = pick(t)
                nxt = Q[I, t].max(1) if name == "Q" else Q[I, t, b]
                nxt = np.where(t == 23, 0, nxt)
                Q[I, s, a] += np.where(live, .3 * (rw + nxt - Q[I, s, a]), 0)
                G[e] += (rw * live).sum() / m
                live &= t != 23
                s, a = np.where(live, t, 23), b
                if not live.any():
                    break
        res[name] = G.tolist()
        L = path(np.median(Q, 0))
        pol[name] = [len(L) - 1, min(x for x, _ in L)]
        out["path" + name] = L
    check("懸崖：最後 100 局平均得分", {k: round(float(np.mean(v[-100:])), 1) for k, v in res.items()}, {'Q': -22.6, 'SARSA': -15.8})
    check("　學到的路徑：步數、最高列", pol, {'Q': [7, 2], 'SARSA': [11, 0]})
    # 取最大值造成高估：10 個動作，真值都是 0
    X = r.normal(size=(200000, 10)) / math.sqrt(10)
    Y = r.normal(size=(200000, 10)) / math.sqrt(10)
    check("10 個動作真值都是 0、各試 10 次：max 的平均、雙重估計", [round(float(X.max(1).mean()), 2), round(abs(float(Y[np.arange(200000), X.argmax(1)].mean())), 2)], [0.49, 0.0])


def triad():
    """兩個狀態的值寫成 w 與 2w，只更新第一個：γ>1/2 就發散。"""
    w = {}
    for g in (.4, .9):
        x = 1.0
        for _ in range(100):
            x += .1 * (g * 2 * x - x)
        w[g] = float("%.2g" % x)
    check("w 與 2w 的例子，走 100 步：γ=0.4、0.9", w, {0.4: 0.13, 0.9: 2200.0})


def gradient():
    r = np.random.default_rng(4)
    S, A, g = 4, 3, .9
    P = r.dirichlet(np.ones(S), (A, S))
    R = r.normal(size=(S, A))
    d0 = np.ones(S) / S

    def ev(th):
        p = np.exp(th - th.max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        Pp = np.einsum("sa,ast->st", p, P)
        V = np.linalg.solve(np.eye(S) - g * Pp, (p * R).sum(1))
        Q = R + g * np.einsum("ast,t->sa", P, V)
        d = np.linalg.solve(np.eye(S) - g * Pp.T, d0)
        return p, V, Q, d

    J = lambda th: float(d0 @ ev(th)[1])
    th = r.normal(size=(S, A))
    p, V, Q, d = ev(th)
    G = d[:, None] * p * (Q - V[:, None])  # softmax 的策略梯度
    N = np.zeros_like(th)
    for i in np.ndindex(S, A):
        e = np.zeros_like(th)
        e[i] = 1e-5
        N[i] = (J(th + e) - J(th - e)) / 2e-5
    check("策略梯度定理與數值微分相同", bool(np.allclose(G, N, atol=1e-7)), True)
    th2 = r.normal(size=(S, A))
    p2, V2, Q2, d2 = ev(th2)
    check("性能差引理", bool(np.isclose(J(th2) - J(th), (d2[:, None] * p2 * (Q - V[:, None])).sum())), True)
    # 基準線的效果：三個動作，獎勵 100、101、102 加雜訊
    q = np.array([.5, .3, .2])
    mu = np.array([100., 101., 102.])
    a = r.choice(3, 200000, p=q)
    rw = mu[a] + r.normal(size=len(a))
    sc = (a == 0) - q[0]
    x, y = rw * sc, (rw - q @ mu) * sc
    check("基準線：梯度的平均（無、有）、真值", rd([x.mean(), y.mean(), q[0] * (mu[0] - q @ mu)], 2), [-0.49, -0.35, -0.35])
    check("　標準差（無、有）", rd([x.std(), y.std()], 2), [50.35, 0.53])
    # 獎勵塑形：加 γΦ(s')-Φ(s)，最佳策略不變
    ok = True
    for _ in range(200):
        P_, R_ = r.dirichlet(np.ones(5), (3, 5)), r.normal(size=(5, 3))
        F = r.normal(size=5) * 5
        Rs = R_ + g * np.einsum("ast,t->sa", P_, F) - F[:, None]
        Va, Qa, _ = solve(P_, R_, g)
        Vb, Qb, _ = solve(P_, Rs, g)
        ok &= (Qa.argmax(1) == Qb.argmax(1)).all() and np.allclose(Vb, Va - F, atol=1e-8)
    check("位能塑形：200 個隨機問題，最佳策略不變且 V 恰好差 Φ", bool(ok), True)
    # 亂加獎勵：直線 0..5，終點 5 得 1；靠近一步給 0.3，倒退不扣
    g2 = .95
    P_, R_ = np.zeros((2, 6, 6)), np.zeros((6, 2))
    for s in range(5):
        P_[0, s, max(s - 1, 0)] = P_[1, s, s + 1] = 1
        R_[s, 1] = .3 + (s == 4)
    P_[:, 5, 5] = 1
    V_, Q_, _ = solve(P_, R_, g2)
    check("　靠近給 0.3、倒退不扣：站在終點旁邊會不會進終點", ["退後", "前進"][int(Q_[4].argmax())], "退後")
    check("　　進終點的總分、退後再來的總分", rd([Q_[4, 1], Q_[4, 0]], 2), [1.3, 2.92])


def alignment():
    r = np.random.default_rng(5)
    # KL 正則的最佳策略 ∝ π0 e^{r/β}
    p0 = np.array([.5, .25, .15, .07, .03])
    rw = np.array([0., 1., 0.5, 2., 4.])
    for b in (1.0,):
        f = lambda t: -((q := np.exp(t - np.logaddexp.reduce(t))) @ rw - b * q @ np.log(q / p0))
        t = minimize(f, np.zeros(5), tol=1e-13).x
        q = np.exp(t - np.logaddexp.reduce(t))
        w = p0 * np.exp(rw / b)
        check("KL 正則的最佳策略等於公式", bool(np.allclose(q, w / w.sum(), atol=1e-5)), True)
        check("　最佳值等於 β log Σπ0 e^{r/β}", bool(np.isclose(-f(t), b * math.log(w.sum()), atol=1e-8)), True)
    res = {b: rd((x := p0 * np.exp((rw - 4) / b)) / x.sum()) for b in (100, 1, .1)}
    check("　β=100、1、0.1 的策略", res, {100: [0.5, 0.25, 0.15, 0.07, 0.03], 1: [0.14, 0.19, 0.07, 0.14, 0.46], 0.1: [0.0, 0.0, 0.0, 0.0, 1.0]})
    # DPO：用無限多筆偏好（精確機率）學出來的，等於同一個策略
    b = 1.0
    sg = lambda x: 1 / (1 + np.exp(-x))
    pr = [(i, j, sg(rw[i] - rw[j])) for i in range(5) for j in range(5) if i != j]

    def dpo(t):
        l = b * (t - np.logaddexp.reduce(t) - np.log(p0))
        return -sum(p * math.log(sg(l[i] - l[j])) for i, j, p in pr)

    t = minimize(dpo, np.zeros(5), tol=1e-13).x
    q2 = np.exp(t - np.logaddexp.reduce(t))
    w = p0 * np.exp(rw / b)
    check("DPO 學到的策略等於 KL 正則的最佳策略", bool(np.allclose(q2, w / w.sum(), atol=1e-4)), True)
    # 過度最佳化：代理分數 = 真分數 + 誤差，取代理最高的
    N = [1, 4, 16, 64, 256, 1024, 4096]
    gold = {}
    for name in ("常態", "厚尾"):
        G, Pm = [], []
        for n in N:
            m = 4000 if n <= 256 else 1500
            a, c = [], []
            for _ in range(max(1, m * n // 2000000)):
                k = m // max(1, m * n // 2000000)
                x = r.normal(size=(k, n))
                e = r.normal(size=(k, n)) if name == "常態" else r.standard_t(2, size=(k, n))
                j = (x + e).argmax(1)
                a += x[np.arange(k), j].tolist()
                c += (x + e).max(1).tolist()
            G.append(float(np.mean(a)))
            Pm.append(float(np.median(c)))
        gold[name] = [G, Pm]
    check("從 1、4、16、64、256、1024、4096 個中選代理分數最高：真分數", {k: rd(v[0], 1) for k, v in gold.items()}, {'常態': [0.0, 0.7, 1.3, 1.6, 2.0, 2.3, 2.5], '厚尾': [0.0, 0.6, 0.7, 0.5, 0.3, 0.1, 0.0]})
    check("　代理分數（中位數）", {k: rd(v[1], 1) for k, v in gold.items()}, {'常態': [0.0, 1.4, 2.4, 3.2, 3.9, 4.5, 5.1], '厚尾': [0.0, 1.8, 3.6, 6.9, 13.8, 28.0, 54.6]})
    out["gold"] = dict(N=N, **gold)


PARTS = [(lambda: bandit(("貪心", "ε=0.1"), 0),), (lambda: bandit(("UCB",), 1),), (lambda: bandit(("Thompson",), 2),), (planning, triad, alignment, td, gradient, control)]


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
