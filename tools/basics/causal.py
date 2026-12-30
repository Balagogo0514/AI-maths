"""重算 docs/Causal-Inference.md 的數字（只需要 numpy，約 1 秒）。

用法：python3 tools/basics/causal.py
腎結石的人數來自文獻，其餘都是自己設定的玩具世界，所以知道正確答案。
"""
import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.4g}" for x in GOT[name]))


sig = lambda x: 1 / (1 + np.exp(-x))
corr = lambda a, b: np.corrcoef(a, b)[0, 1]


def ols(y, *cols):
    return np.linalg.lstsq(np.column_stack([np.ones(len(y)), *cols]), y, rcond=None)[0]


# §1 腎結石：小結石、大結石（成功, 總數）
A, B = np.array([[81, 87], [192, 263]]), np.array([[234, 270], [55, 80]])
rate = lambda M: M[:, 0] / M[:, 1]
size = (A + B)[:, 1] / (A + B)[:, 1].sum()
show("開刀：小、大、合計", rate(A), A[:, 0].sum() / A[:, 1].sum())
show("微創：小、大、合計", rate(B), B[:, 0].sum() / B[:, 1].sum())
show("小結石的比例、調整後的開刀與微創", size[0], size @ rate(A), size @ rate(B))

# §2–3 選擇偏差與隨機分派
rng = np.random.default_rng(0)
N = 1_000_000
ill = rng.random(N) < 0.5
y0 = (rng.random(N) < np.where(ill, 0.3, 0.8)).astype(float)
y1 = np.maximum(y0, rng.random(N) < 0.2)  # 只會變好
for name, t in (("看病情決定", rng.random(N) < np.where(ill, 0.8, 0.2)), ("擲硬幣決定", rng.random(N) < 0.5)):
    y = np.where(t, y1, y0)
    show(f"{name}：直接相減、治療者的真效果、選擇偏差、全體的真效果", y[t].mean() - y[~t].mean(), (y1 - y0)[t].mean(), y0[t].mean() - y0[~t].mean(), (y1 - y0).mean())

# §4 三種形狀：相關、控制中間變數後的相關（精確值）
for name, L in (("鏈", [[1, 0, 0], [1, 1, 0], [1, 1, 1]]), ("叉", [[1, 1, 0], [0, 1, 0], [0, 1, 1]]), ("撞", [[1, 0, 0], [1, 1, 1], [0, 0, 1]])):
    C = np.array(L, float) @ np.array(L, float).T  # 順序 X, M, Y
    P = np.linalg.inv(C)
    show(f"{name}：X 與 Y 的相關、控制 M 後", C[0, 2] / np.sqrt(C[0, 0] * C[2, 2]), -P[0, 2] / np.sqrt(P[0, 0] * P[2, 2]))
a, b = rng.normal(size=(2, 200000))
keep = a + b > 1.5
show("錄取前的相關、錄取後的相關、錄取率", corr(a, b), corr(a[keep], b[keep]), keep.mean())

# §5 調整的方法：真效果 1，結果的模型故意設錯
pos = lambda x: np.maximum(x, 0)


def logit(t, x):
    X, w = np.column_stack([np.ones(len(x)), x]), np.zeros(2)
    for _ in range(8):
        e = sig(X @ w)
        w += np.linalg.solve((X * (e * (1 - e))[:, None]).T @ X, X.T @ (t - e))
    return sig(X @ w)


def estimates(rng, n=1000):
    x = rng.normal(size=n)
    t = (rng.random(n) < sig(1.2 * x - 1)).astype(float)
    y = t + 3 * pos(x) + rng.normal(size=n)
    e, flat = logit(t, x), np.full(n, t.mean())
    line, right = ols(y, t, x), ols(y, t, x, pos(x))
    fit = lambda c, k: np.column_stack([np.ones(n), np.full(n, k), x, pos(x)][:len(c)]) @ c
    ipw = lambda e: (t * y / e).sum() / (t / e).sum() - ((1 - t) * y / (1 - e)).sum() / ((1 - t) / (1 - e)).sum()
    dr = lambda c, e: np.mean(fit(c, 1) - fit(c, 0) + t * (y - fit(c, 1)) / e - (1 - t) * (y - fit(c, 0)) / (1 - e))
    return [y[t == 1].mean() - y[t == 0].mean(), line[1], right[1], ipw(e), dr(line, e), dr(right, flat), dr(line, flat)]


EST = np.array([estimates(rng) for _ in range(600)])
NAMES = ["直接相減", "迴歸（形狀設錯）", "迴歸（形狀正確）", "傾向分數加權", "雙重穩健：迴歸錯、分數對", "雙重穩健：迴歸對、分數錯", "雙重穩健：兩個都錯"]
for k, name in enumerate(NAMES):
    show(f"{name}：平均、標準差", EST[:, k].mean(), EST[:, k].std())

# §6 工具變數
u = rng.random(N)
always, never = u < 0.2, u > 0.7  # 一定吃、一定不吃、其餘聽建議
z = rng.random(N) < 0.5
t = always | (z & ~never)
base = 3 * always - 1 * never + rng.normal(size=N)
eff = np.where(always, 0.5, np.where(never, 1, 2))
y = base + eff * t
itt, comply = y[z].mean() - y[~z].mean(), t[z].mean() - t[~z].mean()
show("工具變數：直接相減、建議的效果、多聽話的比例、相除、全體的真效果", y[t].mean() - y[~t].mean(), itt, comply, itt / comply, eff.mean())
# 雙重差分
show("雙重差分：事後相減、前後相減、雙重差分", 75 - 60, 75 - 62, (75 - 62) - (60 - 55))
# 斷點
score = rng.uniform(0, 100, 20000)
grant = score >= 60
out = 20 + 0.5 * score + 5 * grant + rng.normal(0, 5, 20000)
near = abs(score - 60) < 10
c = ols(out[near], grant[near], score[near] - 60, (score[near] - 60) * grant[near])
show("斷點：領與沒領直接相減、斷點的跳躍", out[grant].mean() - out[~grant].mean(), c[1])
# 前門：U→T、T→M、(M,U)→Y
pu, pt, pm = np.array([0.5, 0.5]), np.array([0.2, 0.8]), np.array([0.1, 0.9])
py = np.array([[0.1, 0.5], [0.3, 0.7]])  # [m][u]
bern = lambda p, v: p if v else 1 - p
J = np.array([[[[pu[u] * bern(pt[u], t) * bern(pm[t], m) * bern(py[m, u], y) for y in (0, 1)] for m in (0, 1)] for t in (0, 1)] for u in (0, 1)])
truth = [sum(pu[u] * bern(pm[t], m) * py[m, u] for u in (0, 1) for m in (0, 1)) for t in (0, 1)]
O = J.sum(0)  # 只看得到 t, m, y
Pt = O.sum((1, 2))
front = [sum(O[t, m].sum() / Pt[t] * sum(O[s, m, 1] / O[s, m].sum() * Pt[s] for s in (0, 1)) for m in (0, 1)) for t in (0, 1)]
naive = [O[t, :, 1].sum() / Pt[t] for t in (0, 1)]
show("前門：直接相減、前門公式、真效果", naive[1] - naive[0], front[1] - front[0], truth[1] - truth[0])

# §8 方向看不出來
x = rng.normal(size=N)
y = 0.8 * x + 0.6 * rng.normal(size=N)
y2 = rng.normal(size=N)
x2 = 0.8 * y2 + 0.6 * rng.normal(size=N)
show("兩個世界的相關、把 X 設成 2 時 Y 的平均", corr(x, y), corr(x2, y2), 1.6, 0)

# §9 捷徑：C→Y→S，換地方後 S 的機制改變
def world(k, n=200000):
    c = rng.normal(size=n)
    y = c + rng.normal(size=n)
    return c, y, k * y + 0.5 * rng.normal(size=n)


c, y, s = world(1)
cause, both = ols(y, c), ols(y, c, s)
show("學到的權重：原因、捷徑", both[1:])
for name, k in (("同一個地方", 1), ("捷徑失效", 0), ("捷徑相反", -1)):
    c, y, s = world(k)
    show(f"{name}：只用原因、兩個都用的平均平方誤差", ((y - cause[0] - cause[1] * c)**2).mean(), ((y - both[0] - both[1] * c - both[2] * s)**2).mean())

WANT = {
    "開刀：小、大、合計": [0.931, 0.730, 0.780],
    "微創：小、大、合計": [0.867, 0.688, 0.826],
    "小結石的比例、調整後的開刀與微創": [0.51, 0.833, 0.779],
    "看病情決定：直接相減、治療者的真效果、選擇偏差、全體的真效果": [-0.18, 0.12, -0.30, 0.09],
    "擲硬幣決定：直接相減、治療者的真效果、選擇偏差、全體的真效果": [0.09, 0.09, 0.00, 0.09],
    "鏈：X 與 Y 的相關、控制 M 後": [0.58, 0],
    "叉：X 與 Y 的相關、控制 M 後": [0.50, 0],
    "撞：X 與 Y 的相關、控制 M 後": [0, -0.50],
    "錄取前的相關、錄取後的相關、錄取率": [0.00, -0.67, 0.145],
    "直接相減：平均、標準差": [2.62, 0.15],
    "迴歸（形狀設錯）：平均、標準差": [1.24, 0.10],
    "迴歸（形狀正確）：平均、標準差": [1.01, 0.08],
    "傾向分數加權：平均、標準差": [1.01, 0.11],
    "雙重穩健：迴歸錯、分數對：平均、標準差": [1.00, 0.14],
    "雙重穩健：迴歸對、分數錯：平均、標準差": [1.01, 0.08],
    "雙重穩健：兩個都錯：平均、標準差": [1.24, 0.10],
    "工具變數：直接相減、建議的效果、多聽話的比例、相除、全體的真效果": [3.22, 1.00, 0.50, 2.01, 1.40],
    "雙重差分：事後相減、前後相減、雙重差分": [15, 13, 8],
    "斷點：領與沒領直接相減、斷點的跳躍": [30.2, 5.2],
    "前門：直接相減、前門公式、真效果": [0.40, 0.16, 0.16],
    "兩個世界的相關、把 X 設成 2 時 Y 的平均": [0.80, 0.80, 1.6, 0],
    "學到的權重：原因、捷徑": [0.20, 0.80],
    "同一個地方：只用原因、兩個都用的平均平方誤差": [1.00, 0.20],
    "捷徑失效：只用原因、兩個都用的平均平方誤差": [1.00, 1.80],
    "捷徑相反：只用原因、兩個都用的平均平方誤差": [1.00, 5.94],
}
if __name__ == "__main__":
    bad = [k for k, w in WANT.items() if any(abs(a - b) > max(0.006, 0.005 * abs(b)) for a, b in zip(GOT[k], w))]
    print(f"與筆記的數字比對 {len(WANT)} 項：", "全部相符" if not bad else f"不符 {bad}")
    raise SystemExit(bool(bad))
