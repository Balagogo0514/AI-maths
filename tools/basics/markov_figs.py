"""重算 docs/Markov-Chain.md 後來新增六張圖的數字（需要 numpy，約 4 秒）。

用法：python3 tools/basics/markov_figs.py
數字不符時以非 0 結束。數值相符不等於證明；最後一段是單一亂數種子的模擬。
"""
import sys
from itertools import product

import numpy as np

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    ok = np.allclose(got, want, rtol=0, atol=tol)
    BAD += not ok
    print("相符" if ok else "不符", name, np.round(got, 5).tolist(), "" if ok else f"筆記寫 {want}")


# §4 兩個起點走到同一個地方
P = np.array([[0.8, 0.2], [0.4, 0.6]])


def run(M, start, n):
    out = [np.array(start, float)]
    for _ in range(n):
        out.append(out[-1] @ M)
    return np.array(out)


SUN, RAIN = run(P, [1, 0], 10)[:, 0], run(P, [0, 1], 10)[:, 0]
check("從晴天開始，第 0 到 5 天是晴天的機率", SUN[:6], [1, 0.8, 0.72, 0.688, 0.6752, 0.67008])
check("從雨天開始", RAIN[:6], [0, 0.4, 0.56, 0.624, 0.6496, 0.65984])
check("兩者的差每天乘 0.4", SUN - RAIN, 0.4 ** np.arange(11), 1e-12)
check("平穩分布乘 P 不變", np.array([2 / 3, 1 / 3]) @ P, [2 / 3, 1 / 3], 1e-12)
check("300 個城市：晴變雨、雨變晴", [200 * 0.2, 100 * 0.4], [40, 40])

# §4 不會穩定的兩種鏈
FLIP = run(np.array([[0, 1], [1, 0]]), [1, 0], 10)[:, 0]
check("每天必換：來回跳", FLIP, [1, 0] * 5 + [1])
check("它仍有平穩分布 (1/2, 1/2)", np.array([0.5, 0.5]) @ np.array([[0, 1], [1, 0]]), [0.5, 0.5])
APART = np.array([[.5, .5, 0, 0], [.5, .5, 0, 0], [0, 0, .5, .5], [0, 0, .5, .5]])
check("兩區不相通：從甲區、乙區出發，20 天後在甲區的機率", [run(APART, s, 20)[-1][:2].sum() for s in ([1, 0, 0, 0], [0, 0, 1, 0])], [1, 0])

# §6 雨一定連下兩天：晴 → 雨1（0.25）、雨1 → 雨2、雨2 → 晴
R3 = np.array([[0.75, 0.25, 0], [0, 0, 1], [1, 0, 0]])
pi3 = np.linalg.matrix_power(R3, 400)[0]
check("三種狀態的長期比例", pi3, [2 / 3, 1 / 6, 1 / 6])
stay = pi3[1] / (pi3[1] + pi3[2])
check("只看「今天下雨」：明天還下的機率", stay, 0.5)
two = np.linalg.matrix_power(np.array([[0.75, 0.25], [0.5, 0.5]]), 400)[0]
check("兩狀態模型的長期雨天比例也一樣", two[1], 1 / 3)
SPELL = [stay ** (k - 1) * (1 - stay) for k in range(1, 6)]
check("兩狀態模型說：一場雨下 1 到 5 天的機率", SPELL, [0.5, 0.25, 0.125, 0.0625, 0.03125])

# §11、§13.1 心情模型：0 開心、1 憂鬱；觀測 0 微笑、1 沉默
PI = np.array([0.5, 0.5])
A = np.array([[0.8, 0.2], [0.3, 0.7]])
B = np.array([[0.95, 0.05], [0.2, 0.8]])
OBS = [0, 0, 1, 0]
alpha = [PI * B[:, OBS[0]]]
for o in OBS[1:]:
    alpha.append(alpha[-1] @ A * B[:, o])
alpha = np.array(alpha)
check("Forward：每天兩格", alpha, [[0.475, 0.1], [0.3895, 0.033], [0.01607, 0.0808], [0.03521, 0.01195]], 6e-5)
PATH = {q: PI[q[0]] * B[q[0], OBS[0]] * np.prod([A[q[i - 1], q[i]] * B[q[i], OBS[i]] for i in range(1, 4)]) for q in product((0, 1), repeat=4)}
check("16 條路全部加起來 = Forward 最後兩格相加", [sum(PATH.values()), alpha[-1].sum()], [0.0472, 0.0472], 5e-5)
best = max(PATH, key=PATH.get)
check("最可能的一條：開心、開心、憂鬱、開心", best, [0, 0, 1, 0])
check("它佔全部的比例", PATH[best] / sum(PATH.values()), 0.349, 1e-3)
check("第三天，看到沉默後是憂鬱的機率", alpha[2, 1] / alpha[2].sum(), 0.834, 1e-3)
check("20 天的路徑數與 Forward 的格數", [2 ** 20, 2 * 20], [1048576, 40])


# §13.4 Baum–Welch：同時跑多個起點
def simulate(T, seed):
    r = np.random.default_rng(seed)
    u, v = r.random(T), r.random(T)
    q, obs = int(u[0] > PI[0]), []
    for t in range(T):
        if t:
            q = int(u[t] > A[q, 0])
        obs.append(int(v[t] > B[q, 0]))
    return np.array(obs)


def baum_welch(obs, pi, a, b, iters):
    T, S = len(obs), len(pi)
    hist = []
    for _ in range(iters):
        e = b[:, :, obs]                              # 起點 × 狀態 × 時間
        al, c = np.empty((T, S, 2)), np.empty((T, S))
        x = pi * e[:, :, 0]
        for t in range(T):
            if t:
                x = np.einsum("si,sij->sj", al[t - 1], a) * e[:, :, t]
            c[t] = x.sum(1)
            al[t] = x / c[t][:, None]
        be = np.ones((T, S, 2))
        for t in range(T - 2, -1, -1):
            be[t] = np.einsum("sij,sj->si", a, e[:, :, t + 1] * be[t + 1]) / c[t + 1][:, None]
        hist.append(np.log(c).sum(0))
        g = al * be
        xi = np.einsum("tsi,sij,stj,tsj->sij", al[:-1] / c[1:][:, :, None], a, e.transpose(0, 2, 1)[:, 1:], be[1:])
        pi, a = g[0], xi / g[:-1].sum(0)[:, :, None]
        b = np.stack([g[obs == k].sum(0) for k in (0, 1)], 2) / g.sum(0)[:, :, None]
    return np.array(hist), a, b


OB = simulate(3000, 0)
rng = np.random.default_rng(1)
s = rng.uniform(0.15, 0.85, (4, 2, 2))
a0 = np.stack([s[:, 0], 1 - s[:, 0]], 2)
b0 = np.stack([s[:, 1], 1 - s[:, 1]], 2)
a0[3], b0[3] = [[0.5, 0.5], [0.5, 0.5]], [[0.6, 0.4], [0.6, 0.4]]   # 兩種心情設成一模一樣
HIST, AH, BH = baum_welch(OB, np.full((4, 2), 0.5), a0, b0, 150)
check("對數概似下降的次數", int((np.diff(HIST, axis=0) < -1e-8).sum()), 0)
check("150 輪後：三個隨機起點、一模一樣的起點", HIST[-1], [-1795.29, -1795.29, -1795.29, -1934.81], 0.01)
check("第二個起點學到的轉移", AH[1], [[0.788, 0.212], [0.255, 0.745]], 1e-3)
check("第二個起點學到的微笑機率（真值 0.95、0.2）", BH[1][:, 0], [0.975, 0.268], 1e-3)
check("第一個起點：兩種心情的名字對調", [AH[0][::-1, ::-1] - AH[1], BH[0][::-1] - BH[1]], 0, 2e-3)
check("一模一樣的起點：兩種心情永遠一樣", BH[3][:, 0], [(OB == 0).mean()] * 2, 1e-9)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
