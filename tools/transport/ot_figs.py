"""重算 docs/Optimal-Transport.md 新增圖表中的數字（只用標準庫，約 1 秒）。

用法：python3 tools/transport/ot_figs.py
數字不符時以非 0 結束。都是小例子，數值相符不等於證明。
"""
import itertools
import math
import random
import sys

from sinkhorn import cost, flat, kl, sinkhorn, tradeoff

BAD = 0


def check(name, got, want, tol=6e-4):
    global BAD
    ok = len(got) == len(want) and all(abs(g - w) <= tol for g, w in zip(got, want))
    BAD += not ok
    print('相符' if ok else '不符', name, [float(f'{v:.4g}') for v in got], '' if ok else f'筆記寫 {want}')


# §2 兩個寬度固定的小方塊（寬 1），相距 d：三種「距離」。用細格子算
def three(d, n=200):
    """格子寬 1/n；回傳 KL、JS、搬土距離"""
    k = round(d * n)
    p = [1 / n] * n + [0] * k
    q = [0] * k + [1 / n] * n
    mid = [(x + y) / 2 for x, y in zip(p, q)]
    part = lambda u, v: math.inf if any(x > 0 and y == 0 for x, y in zip(u, v)) else sum(x * math.log(x / y) for x, y in zip(u, v) if x)
    js = (part(p, mid) + part(q, mid)) / 2
    F = G = w = 0
    for x, y in zip(p, q):
        F, G = F + x, G + y
        w += abs(F - G) / n
    return part(p, q), js, w


DS = [i / 10 for i in range(31)]
THREE = [three(d) for d in DS]
check('相距 0.5、1、2、3 時的 JS（log 2 = 0.693）', [THREE[i][1] for i in (5, 10, 20, 30)], [0.347, 0.693, 0.693, 0.693])
check('同上，搬土距離', [THREE[i][2] for i in (5, 10, 20, 30)], [0.5, 1, 2, 3], 1e-9)
check('一錯開，KL 就是無限大', [float(all(math.isinf(t[0]) for t in THREE[1:]))], [1])

# §2 一維：依序配對，和窮舉比較
XS, YS = [1, 2, 5], [3, 6, 7]
costs = {p: sum(abs(XS[i] - YS[j]) for i, j in enumerate(p)) / 3 for p in itertools.permutations(range(3))}
check('成本＝距離：依序、反過來、所有配法裡最低的', [costs[0, 1, 2], costs[2, 1, 0], min(costs.values())], [8 / 3, 4, 8 / 3], 1e-12)
pts = sorted(XS + YS)
AREA = sum((v - u) * abs(sum(t <= u for t in XS) - sum(t <= u for t in YS)) / 3 for u, v in zip(pts, pts[1:]))
check('兩條累積分布之間的面積', [AREA], [8 / 3], 1e-12)

# §4 兩個倉庫，ε = 1：一步一步看
a, b = (.6, .4), (.5, .5)
STEPS = [[[1, math.exp(-1)], [math.exp(-1), 1]]]
for _ in range(2):
    P = [[x * s / sum(q) for x in q] for q, s in zip(STEPS[-1], a)]
    STEPS.append(P)
    c = [sum(q) for q in zip(*P)]
    STEPS.append([[x * s / z for x, s, z in zip(q, b, c)] for q in P])
check('起點', flat(STEPS[0]), [1, .368, .368, 1])
check('修正列之後', flat(STEPS[1]), [.439, .161, .108, .292])
check('修正欄之後', flat(STEPS[2]), [.401, .178, .099, .322])
check('修正欄之後的列總和', [sum(q) for q in STEPS[2]], [.5793, .4207], 1e-4)

# §5 一題 5×7：每一步減少的 KL 距離加起來，就是一開始的距離
r = random.Random(1000)
A5, B7 = ([r.random() + .1 for _ in range(k)] for k in (5, 7))
A5, B7 = [x / sum(A5) for x in A5], [x / sum(B7) for x in B7]
CC = [[r.random() for _ in B7] for _ in A5]
star = flat(sinkhorn(CC, A5, B7, .2, 1e-14, 3000)[0])
M = [[math.exp(-x / .2) for x in q] for q in CC]
M = [[x * s / sum(q) for x in q] for q, s in zip(M, A5)]
LEFT = [kl(star, flat(M))]
for t in range(12):
    if t % 2 == 0:
        c = [sum(q) for q in zip(*M)]
        M = [[x * s / z for x, s, z in zip(q, B7, c)] for q in M]
    else:
        M = [[x * s / sum(q) for x in q] for q, s in zip(M, A5)]
    LEFT.append(kl(star, flat(M)))
check('剩下的距離：一開始、2 步後、4 步後、12 步後（log10）', [math.log10(LEFT[i]) for i in (0, 2, 4, 12)], [-0.558, -1.926, -3.235, -8.307], 5e-3)
check('每兩步（一輪）縮小的倍數，最後幾輪', [LEFT[i] / LEFT[i + 2] for i in (8, 10)], [18, 18], 1)

# §6 ε 的取捨：和 sinkhorn.py 同一批 100 題
EPS = (1, .3, .1, .03)
TR = [tradeoff(s) for s in range(100)]
EXTRA = [sum(x[e][0] for x in TR if x[e][1]) / sum(1 for x in TR if x[e][1]) for e in EPS]
TURNS = [sorted(x[e][1] or math.inf for x in TR)[50] for e in EPS]
check('平均多花的成本', EXTRA, [.245, .139, .039, .007])
check('輪數中位數', TURNS, [4, 9, 31, 572])
check('上限 ε log 6', [e * math.log(6) for e in EPS], [1.79, .54, .18, .054], 5e-3)

# §6.1 WGAN 的 h：三個藍點搬到三個橘點，坡度不超過 1
HX, HY = [3, 4, 5], [1, 2, 7]
hp = sorted(HX + HY)


def critic(t):
    """坡度 = −sign(F−G)，F、G 是兩邊的累積分布；F = G 的區間坡度任意，這裡取 0"""
    h, pt = 0, [0] + [p for p in hp if p < t] + [t]
    for u, v in zip(pt, pt[1:]):
        d = sum(x <= u for x in HX) - sum(y <= u for y in HY)
        h -= (v - u) * ((d > 0) - (d < 0))
    return h


mean = lambda f, v: sum(map(f, v)) / len(v)
check('h 在藍點、橘點的高度', [*map(critic, HX), *map(critic, HY)], [2, 3, 3, 0, 1, 1], 1e-12)
check('h 的平均差', [mean(critic, HX) - mean(critic, HY)], [2], 1e-12)
check('依序配對的成本（搬土距離）', [sum(abs(x - y) for x, y in zip(HX, HY)) / 3], [2], 1e-12)
check('最高只到這裡：200 個隨機的、坡度不超過 1 的折線，沒有一個超過 2', [float(max(
    mean(h.get, HX) - mean(h.get, HY) for h in (dict(zip(range(1, 8), itertools.accumulate(r.uniform(-1, 1) for _ in range(7)))) for _ in range(200))) <= 2)], [1])

if __name__ == '__main__':
    print('全部相符' if not BAD else f'{BAD} 項不符')
    sys.exit(bool(BAD))
