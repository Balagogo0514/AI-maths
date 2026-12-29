"""重算 docs/PDE.md §6.1、§6.4、§7 新增內容的數字（只需要 numpy，約 10 秒）。

用法：python3 tools/basics/pde_ai.py
資料是自編的一維分布與小圖，種子固定；不是任何真實模型的表現。
"""
import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(np.round(a, 4) for a in v))


# §6.1 一維資料：0.7 N(-2, 0.3²) + 0.3 N(1.5, 0.4²)。加噪 dx = -x/2 dt + dW（β=1）
W, M, V = np.array([0.7, 0.3]), np.array([-2.0, 1.5]), np.array([0.09, 0.16])
END = 6.0


def parts(x, t):
    a = np.exp(-t / 2)
    m, v = a * M, a * a * V + 1 - a * a
    g = W * np.exp(-((x[..., None] - m) ** 2) / (2 * v)) / np.sqrt(2 * np.pi * v)
    return g, m, v


pdf = lambda x, t: parts(x, t)[0].sum(-1)


def score(x, t):
    g, m, v = parts(x, t)
    return (g * (m - x[..., None]) / v).sum(-1) / g.sum(-1)


def data(n, r):
    k = (r.random(n) > W[0]).astype(int)
    return M[k] + np.sqrt(V[k]) * r.standard_normal(n)


flow = lambda x, t: -0.5 * x - 0.5 * score(x, t)  # 機率流 ODE 的速度
# 改寫恆等式：½p'' = ∂(½ p ∂log p)，並檢查改寫後的式子等於 -∂(速度 p)
x, h = np.linspace(-5, 5, 2001), 1e-4
t0 = 0.7
dt = (pdf(x, t0 + h) - pdf(x, t0 - h)) / (2 * h)
flux = lambda y: flow(y, t0) * pdf(y, t0)
show("∂p/∂t 與 -∂(速度·p) 的最大差距", float(abs(dt + (flux(x + h) - flux(x - h)) / (2 * h)).max()))


def forward(n, r, times, steps=600):
    a = data(n, r)
    b = a.copy()
    dt, out, at = END / steps, {0.0: (a.copy(), b.copy())}, 0.0
    for i in range(steps):
        a = a - 0.5 * a * dt + np.sqrt(dt) * r.standard_normal(n)  # 隨機
        k = flow(b, at)
        b = b + dt * flow(b + dt / 2 * k, at + dt / 2)  # 確定（中點法）
        at += dt
        for s in times:
            if abs(at - s) < dt / 2:
                out[s] = a.copy(), b.copy()
    return out


# 分布差距：兩組排序後的平均距離（一維最佳傳輸）
gap = lambda a, b: float(abs(np.sort(a) - np.sort(b)).mean())
if __name__ == "__main__":
    r = np.random.default_rng(0)
    N = 40000
    P = forward(N, r, (0.5, 1.5, 6.0))
    for s in (0.5, 1.5, 6.0):
        a, b = P[s]
        a0 = np.exp(-s / 2)
        ref = a0 * data(N, r) + np.sqrt(1 - a0 * a0) * r.standard_normal(N)
        ref2 = a0 * data(N, r) + np.sqrt(1 - a0 * a0) * r.standard_normal(N)
        show(f"t={s}：隨機、確定與正確分布的差距；兩組正確樣本彼此的差距", gap(a, ref), gap(b, ref), gap(ref2, ref))
    a, b = P[6.0]
    z = P[0.0][0]
    show("t=6 與起點的排名相關：隨機、確定", *[float(np.corrcoef(np.argsort(np.argsort(z)), np.argsort(np.argsort(q)))[0, 1]) for q in (a, b)])

    # 倒著生成：從標準常態走回 0；不同步數
    truth = data(N, r)
    noise = r.standard_normal(N)
    show("正確樣本彼此的差距", gap(data(N, r), truth))
    exact = np.exp(-END / 2) * data(N, r) + np.sqrt(1 - np.exp(-END)) * r.standard_normal(N)
    for name, start in (("標準常態", noise), ("真正的 p_T", exact)):
        for n in (200,):
            T = END * (1 - np.arange(n + 1) / n) ** 2 + 1e-3  # 接近資料時走小步
            a, b = start.copy(), start.copy()
            for s, e in zip(T, T[1:]):
                d = s - e
                a = a + d * (0.5 * a + score(a, s)) + np.sqrt(d) * r.standard_normal(N)
                b = b - d * flow(b, s)
            show(f"從{name}倒著走 {n} 步：隨機、確定的差距；右邊那群的比例", gap(a, truth), gap(b, truth), float((a > 0).mean()), float((b > 0).mean()))
    c = noise * 1.0
    # 不用 score、只把漂移倒過來
    show("不用 score 只倒漂移：標準差（資料是多少）", float(np.std(c * np.exp(END / 2))), float(truth.std()))

    # §6.4 圖上取平均：兩群各 10 個節點，群內機率 0.6，群間 0.08
    g = np.random.default_rng(4)
    lab = np.repeat([0, 1], 10)
    A = (g.random((20, 20)) < np.where(lab[:, None] == lab, 0.6, 0.08)).astype(float)
    A = np.triu(A, 1)
    A = A + A.T
    D = A.sum(1)
    assert D.min() > 0
    L = np.eye(20) - A / D[:, None]  # 隨機漫步版：每步向鄰居平均靠近
    lam = np.sort(np.linalg.eigvals(L).real)
    show("最小的兩個特徵值", lam[:2])
    H0 = np.where(lab == 0, -1.0, 1.0) + g.standard_normal(20)
    acc = lambda H: float(max(((H > np.median(H)) == lab).mean(), ((H <= np.median(H)) == lab).mean()))
    spread = lambda H: float(H.max() - H.min())
    H = H0.copy()
    for k in range(0, 201):
        if k in (0, 1, 2, 4, 8, 16, 32, 64, 200):
            fixed = H0.copy()
            for _ in range(k):
                fixed = fixed - L @ fixed / k
            show(f"{k} 層：步長固定 0.5 的最大差距、分對比例；步長 1/K 的最大差距", spread(H), acc(H), spread(fixed))
        H = H - 0.5 * L @ H
    D_ = np.diag(D) - A
    U = H0.copy()
    for _ in range(20):
        U = U - 0.5 * D_ @ U
    show("用 D-A、步長 0.5 走 20 層的最大差距；最大度數", spread(U), D.max())

    # §7 高維：熱方程 u_t = ½Δu，u0 = cos(Σx/√d)，解 e^{-t/2}cos(...)；抽樣求一點
    q = np.random.default_rng(6)
    for d in (1, 10, 100):
        x0 = np.full(d, 0.3 / np.sqrt(d))
        e = [np.cos((x0 + q.standard_normal((10000, d))).sum(1) / np.sqrt(d)).mean() - np.exp(-0.5) * np.cos(0.3) for _ in range(60)]
        show(f"{d} 維、1 萬個樣本：典型誤差", float(np.sqrt(np.mean(np.square(e)))))

    # 筆記寫的數字：名稱 → (數字, 容許誤差)
    note = {
        "∂p/∂t 與 -∂(速度·p) 的最大差距": ([0], 1e-6),
        "t=0.5：隨機、確定與正確分布的差距；兩組正確樣本彼此的差距": ([0.01, 0.01, 0.01], 0.012),
        "t=1.5：隨機、確定與正確分布的差距；兩組正確樣本彼此的差距": ([0.01, 0.01, 0.01], 0.012),
        "t=6.0：隨機、確定與正確分布的差距；兩組正確樣本彼此的差距": ([0.01, 0.01, 0.01], 0.012),
        "t=6 與起點的排名相關：隨機、確定": ([0.06, 1], 0.01),
        "從標準常態倒著走 200 步：隨機、確定的差距；右邊那群的比例": ([0.02, 0.08, 0.30, 0.31], 0.012),
        "從真正的 p_T倒著走 200 步：隨機、確定的差距；右邊那群的比例": ([0.02, 0.03, 0.30, 0.30], 0.012),
        "不用 score 只倒漂移：標準差（資料是多少）": ([20.1, 1.63], 0.2),
        "0 層：步長固定 0.5 的最大差距、分對比例；步長 1/K 的最大差距": ([6.13, 0.9, 6.13], 0.006),
        "4 層：步長固定 0.5 的最大差距、分對比例；步長 1/K 的最大差距": ([2.42, 1, 3.41], 0.006),
        "16 層：步長固定 0.5 的最大差距、分對比例；步長 1/K 的最大差距": ([0.68, 1, 3.55], 0.006),
        "64 層：步長固定 0.5 的最大差距、分對比例；步長 1/K 的最大差距": ([0.005, 1, 3.58], 0.006),
        "1 維、1 萬個樣本：典型誤差": ([0.005], 5e-4),
        "10 維、1 萬個樣本：典型誤差": ([0.005], 5e-4),
        "100 維、1 萬個樣本：典型誤差": ([0.005], 5e-4),
    }
    bad = [k for k, (v, tol) in note.items() if any(abs(a - b) > tol for a, b in zip(GOT[k], v))]
    bad += [] if GOT["用 D-A、步長 0.5 走 20 層的最大差距；最大度數"][0] > 1e14 else ["D-A 爆掉"]
    print("與筆記不符：" + "、".join(bad) if bad else f"{len(note) + 1} 項全部與筆記相符")
    raise SystemExit(bool(bad))
