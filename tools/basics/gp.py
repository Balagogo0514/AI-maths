"""重算 docs/Gaussian-Process.md 的數字（numpy、scipy，約 7 秒）。

用法：python3 tools/basics/gp.py
隨機實驗的種子固定。全是自編的小例子，沒有用真實資料。
"""
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.stats import chi2, norm

rng = np.random.default_rng(0)
GOT = {}


def show(name, *v):
    """印出來並記下；最後與筆記的數字比對。"""
    assert name not in GOT, name
    GOT[name] = [float(x) for a in v if not isinstance(a, str) for x in np.ravel(a)]
    print(name, *(np.round(x, 4) if isinstance(x, (float, np.ndarray, np.floating)) else x for x in v))


# §1 多維高斯
S = np.array([[1, 0.8], [0.8, 1]])
w, V = np.linalg.eigh(S)
show("ρ=0.8 的特徵值、橢圓兩軸的標準差", w, np.sqrt(w))
L = np.linalg.cholesky(S)
x = rng.standard_normal((400000, 2)) @ L.T
show("Cholesky L", L)
show("Lz 的共變異數", np.cov(x.T))
d2 = (x @ np.linalg.inv(S) * x).sum(1)
show("馬氏距離 1、2、3 以內的比例：模擬", *[float((d2 < k * k).mean()) for k in (1, 2, 3)])
for d in (1, 2, 10, 100):
    show(f"d={d}：馬氏距離 1、2、3 以內，長度的 5%、95% 分位", chi2.cdf([1, 4, 9], d), np.sqrt(chi2.ppf([0.05, 0.95], d)))
show("(2,2) 與 (2,-2) 的馬氏距離", *[float(np.sqrt(np.array(p) @ np.linalg.inv(S) @ p)) for p in ((2, 2), (2, -2))])

# §2 條件、邊際
show("看到 x2=2：條件平均、標準差", 0.8 * 2, float(np.sqrt(1 - 0.64)))
near = x[abs(x[:, 1] - 2) < 0.05]
show("模擬：平均、標準差、筆數", near[:, 0].mean(), near[:, 0].std(), len(near))
# 鏈 1-2-3：相鄰才有直接關係
C = np.array([[1, 0.8, 0.64], [0.8, 1, 0.8], [0.64, 0.8, 1]])
show("鏈的反矩陣", np.linalg.inv(C))
# 不相關但不獨立：X 與 ±X
a = rng.standard_normal(400000)
b = a * rng.choice([-1, 1], a.size)
show("X 與 ±X：相關係數、|X| 與 |Y| 相同、X+Y=0 的比例", float(np.corrcoef(a, b)[0, 1]), bool((abs(a) == abs(b)).all()), float((a + b == 0).mean()))
# 兩個感測器合併
m, v = np.array([10.0, 12.0]), np.array([4.0, 1.0])
show("合併 10±2 與 12±1", float((m / v).sum() / (1 / v).sum()), float(np.sqrt(1 / (1 / v).sum())))


# §3、§4 高斯過程
def rbf(a, b, ell=1.0, s=1.0):
    return s * s * np.exp(-((a[:, None] - b[None]) ** 2) / (2 * ell * ell))


def fit(X, y, Z, k, noise):
    c = cho_factor(k(X, X) + noise**2 * np.eye(len(X)))
    K = k(X, Z)
    return K.T @ cho_solve(c, y), np.sqrt(np.maximum(np.diag(k(Z, Z)) - (K * cho_solve(c, K)).sum(0), 0))


show("RBF 相關：距離 0.5、1、2、3", np.exp(-np.array([0.5, 1, 2, 3]) ** 2 / 2))
X1, Z1 = np.array([0.0]), np.array([0.0, 0.5, 1.0, 2.0, 3.0])
mu, sd = fit(X1, np.array([1.0]), Z1, rbf, 0)
show("一個點 f(0)=1：平均", mu)
show("一個點 f(0)=1：標準差", sd)
X, y = np.array([-2.0, 0.0, 1.0]), np.array([-1.0, 1.0, 0.5])
Z = np.array([-2.0, -1.0, 0.5, 1.0, 2.0, 4.0])
for noise in (0, 0.3):
    mu, sd = fit(X, y, Z, rbf, noise)
    show(f"三個點、雜訊 {noise}：平均", mu)
    show(f"三個點、雜訊 {noise}：標準差", sd)
show("把 y 乘 10，標準差不變", bool(np.allclose(fit(X, y, Z, rbf, 0.3)[1], fit(X, 10 * y, Z, rbf, 0.3)[1])))
# 涵蓋率：真的從這個 GP 抽函數
hit = tot = 0
for _ in range(3000):
    P = np.sort(rng.uniform(0, 10, 12))
    Q = rng.uniform(0, 10, 20)
    A = np.r_[P, Q]
    f = np.linalg.cholesky(rbf(A, A) + 1e-9 * np.eye(32)) @ rng.standard_normal(32)
    mu, sd = fit(P, f[:12] + 0.1 * rng.standard_normal(12), Q, rbf, 0.1)
    hit += (abs(f[12:] - mu) < 1.96 * sd).sum()
    tot += 20
show("模型對時，95% 帶的涵蓋率", hit / tot)


# §5 邊際概似
def logml(X, y, ell, noise, s=1.0):
    K = rbf(X, X, ell, s) + noise**2 * np.eye(len(X))
    c = cho_factor(K)
    parts = -0.5 * y @ cho_solve(c, y), -np.log(np.diag(c[0])).sum(), -0.5 * len(X) * np.log(2 * np.pi)
    return sum(parts), parts


r5 = np.random.default_rng(5)
X5 = np.sort(r5.uniform(0, 10, 15))
y5 = np.sin(X5) + 0.2 * r5.standard_normal(15)
G = np.linspace(0, 10, 500)
for ell in (0.1, 0.3, 1.0, 1.5, 2.0, 3.0, 10.0):
    t, (a, b, c) = logml(X5, y5, ell, 0.2)
    mu, _ = fit(X5, y5, G, lambda p, q: rbf(p, q, ell), 0.2)
    tr, _ = fit(X5, y5, X5, lambda p, q: rbf(p, q, ell), 0.2)
    show(f"長度 {ell}：log 邊際概似、配合、複雜度、常數", t, a, b, c, "訓練 RMSE", float(np.sqrt(np.mean((tr - y5) ** 2))), "真函數 RMSE", float(np.sqrt(np.mean((mu - np.sin(G)) ** 2))))
es = np.geomspace(0.1, 10, 400)
show("最好的長度", float(es[np.argmax([logml(X5, y5, e, 0.2)[0] for e in es])]))

# §6 連結
lam = 0.3**2
K = rbf(X, X)
show("核嶺迴歸 = GP 平均", bool(np.allclose(rbf(Z, X) @ np.linalg.solve(K + lam * np.eye(3), y), fit(X, y, Z, rbf, 0.3)[0])))
# 貝氏線性迴歸：f=w0+w1 x，權重標準常態
Phi, Pz = np.c_[np.ones(3), X], np.c_[np.ones(6), Z]
A = np.linalg.inv(Phi.T @ Phi / lam + np.eye(2))
lin = lambda a, b: 1 + np.outer(a, b)
mu, sd = fit(X, y, Z, lin, 0.3)
show("貝氏線性迴歸 = 線性核的 GP", bool(np.allclose(Pz @ A @ Phi.T @ y / lam, mu) and np.allclose((Pz @ A * Pz).sum(1), sd**2)))
# 布朗運動：核是 min(s,t)；兩端固定時是布朗橋
mn = lambda a, b: np.minimum(a[:, None], b[None])
mu, sd = fit(np.array([1.0]), np.array([0.0]), np.array([0.25, 0.5]), mn, 0)
show("布朗橋的變異數（t(1-t)）", sd**2)
# OU 核 = 一步的卡爾曼濾波：最後一點的估計相同
n = 200
t = np.arange(n) * 0.1
ou = lambda a, b: np.exp(-abs(a[:, None] - b[None]))
f = np.linalg.cholesky(ou(t, t) + 1e-12 * np.eye(n)) @ rng.standard_normal(n)
yk = f + 0.5 * rng.standard_normal(n)
F, Q = np.exp(-0.1), 1 - np.exp(-0.2)
mk, Pk = 0.0, 1.0
for i in range(n):
    if i:
        mk, Pk = F * mk, F * F * Pk + Q
    g = Pk / (Pk + 0.25)
    mk, Pk = mk + g * (yk[i] - mk), (1 - g) * Pk
mu, sd = fit(t, yk, t[-1:], ou, 0.5)
show("卡爾曼與 GP 在最後一點：平均、變異數的差", float(abs(mk - mu[0])), float(abs(Pk - sd[0] ** 2)))
# 寬網路：一層 ReLU、隨機權重，輸出趨近高斯
u, vv = np.array([1.0, 0.0]), np.array([0.6, 0.8])
th = np.arccos(u @ vv)
arc = (np.sin(th) + (np.pi - th) * np.cos(th)) / np.pi
show("ReLU 的理論相關（夾角的餘弦 0.6）", float(arc))
for m_ in (1, 3, 10, 100):
    reps = 200000 if m_ < 100 else 60000
    W = rng.standard_normal((reps, m_, 2))
    o = rng.standard_normal((reps, m_))
    h1, h2 = np.maximum(W @ u, 0), np.maximum(W @ vv, 0)
    f1, f2 = (np.sqrt(2 / m_) * (o * h).sum(1) for h in (h1, h2))
    show(f"寬 {m_}：變異數、相關、超額峰度", f1.var(), float(np.corrcoef(f1, f2)[0, 1]), float(np.mean(f1**4) / f1.var() ** 2 - 3), "理論峰度", 15 / m_)

# §7 貝氏最佳化：在 [0,10] 找最大值，每次問都很貴
G = np.linspace(0, 10, 501)
goal = lambda x: np.sin(x) + 0.5 * np.sin(2.7 * x + 1) + 0.08 * x
best = goal(G).max()
show("真正的最大值與位置", float(best), float(G[goal(G).argmax()]))


def bo(r, steps):
    P = list(r.uniform(0, 10, 3))
    out = [goal(np.array(P)).max()]
    for _ in range(steps):
        X = np.array(P)
        yv = goal(X)
        c, s = yv.mean(), yv.std() + 1e-9
        mu, sd = fit(X, (yv - c) / s, G, rbf, 1e-3)
        z = (mu - (yv.max() - c) / s) / np.maximum(sd, 1e-9)
        ei = np.maximum(sd, 1e-9) * (z * norm.cdf(z) + norm.pdf(z))
        P.append(G[ei.argmax()])
        out.append(goal(np.array(P)).max())
    return np.array(out), P


r7 = np.random.default_rng(7)
B = np.array([bo(r7, 12)[0] for _ in range(200)])
Rn = np.maximum.accumulate(goal(r7.uniform(0, 10, (200, 60))), 1)
for k in (6, 8, 10, 12, 15):
    show(f"問 {k} 次：GP 與隨機的平均差距、差 0.05 以內的比例", float(best - B[:, k - 3].mean()), float(best - Rn[:, k - 1].mean()), float((best - B[:, k - 3] < 0.05).mean()), float((best - Rn[:, k - 1] < 0.05).mean()))
show("隨機問 60 次：差距、比例", float(best - Rn[:, -1].mean()), float((best - Rn[:, -1] < 0.05).mean()))

# §8 限制
for n in (10, 20, 40):
    show(f"[0,10] 上 {n} 點的 RBF 矩陣條件數（log10）", float(np.log10(np.linalg.cond(rbf(np.linspace(0, 10, n), np.linspace(0, 10, n))))))
hit = tot = 0
r8 = np.random.default_rng(8)
for _ in range(2000):
    P, Q = np.sort(r8.uniform(0, 10, 12)), r8.uniform(0, 10, 20)
    A = np.r_[P, Q]
    f = np.linalg.cholesky(rbf(A, A, 0.5) + 1e-9 * np.eye(32)) @ r8.standard_normal(32)
    for j, ell in enumerate((0.5, 1.0, 2.0)):
        mu, sd = fit(P, f[:12] + 0.1 * r8.standard_normal(12), Q, lambda a, b: rbf(a, b, ell), 0.1)
        hit = hit + np.eye(3)[j] * (abs(f[12:] - mu) < 1.96 * sd).sum()
    tot += 20
show("真的長度 0.5，用 0.5、1、2 去做，95% 帶的涵蓋率", hit / tot)
for d in (1, 2, 5, 10, 20):
    P, q = r8.uniform(0, 1, (1000, d)), r8.uniform(0, 1, (200, d))
    near = np.sqrt(((q[:, None] - P[None]) ** 2).sum(-1)).min(1).mean()
    show(f"{d} 維、1000 點：最近資料點的平均距離", float(near), "RBF（長度 0.3）的相關", float(np.exp(-near**2 / 0.18)))

# 筆記裡寫的數字：名稱 → (從第幾個開始, 數字, 容許誤差)
NOTE = {
    "ρ=0.8 的特徵值、橢圓兩軸的標準差": (0, [0.2, 1.8, 0.447, 1.342], 6e-4),
    "Cholesky L": (0, [1, 0, 0.8, 0.6], 1e-9),
    "馬氏距離 1、2、3 以內的比例：模擬": (0, [0.393, 0.865, 0.989], 3e-3),
    "d=1：馬氏距離 1、2、3 以內，長度的 5%、95% 分位": (0, [0.683, 0.954, 0.997, 0.06, 1.96], 6e-3),
    "d=2：馬氏距離 1、2、3 以內，長度的 5%、95% 分位": (0, [0.393, 0.865, 0.989, 0.32, 2.45], 6e-3),
    "d=10：馬氏距離 1、2、3 以內，長度的 5%、95% 分位": (0, [0.0002, 0.053, 0.468, 1.98, 4.28], 6e-3),
    "d=100：馬氏距離 1、2、3 以內，長度的 5%、95% 分位": (0, [0, 0, 0, 8.8, 11.2], 0.06),
    "(2,2) 與 (2,-2) 的馬氏距離": (0, [2.11, 6.32], 6e-3),
    "看到 x2=2：條件平均、標準差": (0, [1.6, 0.6], 1e-9),
    "模擬：平均、標準差、筆數": (0, [1.61, 0.60], 6e-3),
    "鏈的反矩陣": (0, [2.78, -2.22, 0, -2.22, 4.56, -2.22, 0, -2.22, 2.78], 6e-3),
    "X 與 ±X：相關係數、|X| 與 |Y| 相同、X+Y=0 的比例": (0, [0.002, 1, 0.499], 1e-3),
    "合併 10±2 與 12±1": (0, [11.6, 0.894], 6e-4),
    "RBF 相關：距離 0.5、1、2、3": (0, [0.88, 0.61, 0.14, 0.01], 6e-3),
    "一個點 f(0)=1：平均": (0, [1, 0.88, 0.61, 0.14, 0.01], 6e-3),
    "一個點 f(0)=1：標準差": (0, [0, 0.47, 0.80, 0.99, 1.00], 6e-3),
    "三個點、雜訊 0：平均": (0, [-1, 0.06, 0.87, 0.5, 0, 0], 6e-3),
    "三個點、雜訊 0：標準差": (0, [0, 0.54, 0.17, 0, 0.74, 1], 6e-3),
    "三個點、雜訊 0.3：平均": (0, [-0.90, 0.03, 0.81, 0.51, 0.05, 0], 6e-3),
    "三個點、雜訊 0.3：標準差": (0, [0.29, 0.60, 0.28, 0.28, 0.78, 1], 6e-3),
    "把 y 乘 10，標準差不變": (0, [1], 0),
    "模型對時，95% 帶的涵蓋率": (0, [0.95], 6e-3),
    "長度 0.3：log 邊際概似、配合、複雜度、常數": (0, [-13.7, -4.2, 4.3, -13.8, 0.10, 0.40], 0.06),
    "長度 1.0：log 邊際概似、配合、複雜度、常數": (0, [-8.9, -4.4, 9.3, -13.8, 0.12, 0.15], 0.06),
    "長度 1.5：log 邊際概似、配合、複雜度、常數": (0, [-7.2, -5.2, 11.8, -13.8, 0.13, 0.15], 0.06),
    "長度 3.0：log 邊際概似、配合、複雜度、常數": (0, [-20.5, -22.2, 15.5, -13.8, 0.24, 0.29], 0.06),
    "長度 10.0：log 邊際概似、配合、複雜度、常數": (0, [-68.8, -74.1, 19.0, -13.8, 0.62, 0.67], 0.06),
    "最好的長度": (0, [1.7], 0.06),
    "核嶺迴歸 = GP 平均": (0, [1], 0),
    "貝氏線性迴歸 = 線性核的 GP": (0, [1], 0),
    "布朗橋的變異數（t(1-t)）": (0, [0.1875, 0.25], 1e-9),
    "卡爾曼與 GP 在最後一點：平均、變異數的差": (0, [0, 0], 1e-9),
    "ReLU 的理論相關（夾角的餘弦 0.6）": (0, [0.678], 6e-4),
    "寬 1：變異數、相關、超額峰度": (1, [0.68, 15], 1.0),
    "寬 10：變異數、相關、超額峰度": (1, [0.68, 1.5], 0.1),
    "寬 100：變異數、相關、超額峰度": (1, [0.68, 0.15], 0.06),
    "問 6 次：GP 與隨機的平均差距、差 0.05 以內的比例": (2, [0.37, 0.16], 6e-3),
    "問 8 次：GP 與隨機的平均差距、差 0.05 以內的比例": (2, [0.635, 0.215], 6e-3),
    "問 10 次：GP 與隨機的平均差距、差 0.05 以內的比例": (2, [0.845, 0.26], 6e-3),
    "問 12 次：GP 與隨機的平均差距、差 0.05 以內的比例": (2, [0.96, 0.275], 6e-3),
    "問 15 次：GP 與隨機的平均差距、差 0.05 以內的比例": (2, [0.985, 0.36], 6e-3),
    "隨機問 60 次：差距、比例": (1, [0.83], 6e-3),
    "[0,10] 上 10 點的 RBF 矩陣條件數（log10）": (0, [1.3], 0.06),
    "[0,10] 上 20 點的 RBF 矩陣條件數（log10）": (0, [6.6], 0.06),
    "真的長度 0.5，用 0.5、1、2 去做，95% 帶的涵蓋率": (0, [0.95, 0.56, 0.25], 6e-3),
    "2 維、1000 點：最近資料點的平均距離": (0, [0.016, 1.00], 6e-3),
    "10 維、1000 點：最近資料點的平均距離": (0, [0.50, 0.26], 6e-3),
    "20 維、1000 點：最近資料點的平均距離": (0, [1.03, 0.003], 0.012),
}
bad = [k for k, (i, v, tol) in NOTE.items() if len(GOT[k]) < i + len(v) or any(abs(a - b) > tol for a, b in zip(GOT[k][i:], v))]
print("與筆記不符：" + "、".join(bad) if bad else f"{len(NOTE)} 項全部與筆記相符")
raise SystemExit(bool(bad))
