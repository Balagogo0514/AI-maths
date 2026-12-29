"""重算 docs/Cycle-Detection.md 的數字（只用標準庫，約 20 秒）。

用法：python3 tools/crypto/cycles.py
數字不符時以非 0 結束。隨機實驗換一批樣本重做，組數比筆記少，只看是否相近；
耗時的量測（毫秒）因機器而異，沒有收進來。
"""
from bisect import bisect_left
from math import exp, log, sqrt

from lib import *

rng = random.Random(3)
mean = lambda v: sum(v) / len(v)


# 每個函數回傳 (圈長或其倍數, f 的求值次數, 存的值的最大個數)
def table(f, x):
    seen, n = {}, 0
    while x not in seen:
        seen[x] = n
        x, n = f(x), n + 1
    return seen[x], n - seen[x]


def floyd(f, x):
    slow, fast, i = f(x), f(f(x)), 1
    while slow != fast:
        slow, fast, i = f(slow), f(f(fast)), i + 1
    return i


def brent(f, x):
    slow, fast, power, lam, n = x, f(x), 1, 1, 1
    while slow != fast:
        if power == lam:
            slow, power, lam = fast, 2 * power, 0
        fast, lam, n = f(fast), lam + 1, n + 1
    return lam, n


def gosper(f, x, limit=10**9):
    slot, n, size = {}, 0, 0
    while True:
        x, n = f(x), n + 1
        for v, k in slot.values():
            if v == x:
                return n - k, n, size / n, len(slot)
        slot[(n & -n).bit_length()] = x, n
        size += len(slot)


def nivasch(f, x):
    vals, when, n, size, peak = [x], [0], 0, 1, 1
    while True:
        x, n = f(x), n + 1
        i = bisect_left(vals, x)
        if i < len(vals) and vals[i] == x:
            return n - when[i], n, size / n, peak
        del vals[i:], when[i:]
        vals.append(x)
        when.append(n)
        size += len(vals)
        peak = max(peak, len(vals))


def tail(f, x, lam):
    a = b = x
    for _ in range(lam):
        b = f(b)
    mu = 0
    while a != b:
        a, b, mu = f(a), f(b), mu + 1
    return mu


# 最小例子：x² + 1 模 83，從 2 出發
f = lambda x: (x * x + 1) % 83
xs = [2]
for _ in range(12):
    xs.append(f(xs[-1]))
check("數列", xs[:11], [2, 5, 26, 13, 4, 17, 41, 22, 70, 4, 17])
check("μ、λ", table(f, 2), [4, 5])
check("Floyd 相遇的輪數、值", [floyd(f, 2), xs[5], xs[10]], [5, 17, 17])
check("Brent：λ、求值次數", brent(f, 2), [5, 12])
check("類 Gosper：λ、步數、表的大小", [gosper(f, 2)[i] for i in (0, 1, 3)], [5, 9, 4])
check("Nivasch：λ、步數、堆疊最大", [nivasch(f, 2)[i] for i in (0, 1, 3)], [5, 9, 5])
marks = lambda ok: [i for i in range(10) if ok(xs[i])]
check("特徵點：除以 4 餘 0；除以 10 餘 3", marks(lambda v: v % 4 == 0) + marks(lambda v: v % 10 == 3), [4, 9, 3])
true("圈上沒有除以 10 餘 3 的值", all(v % 10 != 3 for v in xs[4:9]))

# 隨機映射 x² + c：真正的 μ、λ 用雜湊表求出
T, p = 1500, 1337663
true("p 是質數", is_prime(p) and is_prime(1941827) and is_prime(1237739))
root = sqrt(p)
row = {k: [] for k in ("mu", "lam", "floyd", "brent", "gosper", "nivasch", "g_avg", "g_max", "n_avg", "n_max", "r_g", "r_n", "ffull", "bfull")}
good = {k: 0 for k in ("meet", "brent", "gosper", "nivasch", "mu", "early", "late", "less")}
dist = {t: [0, [], [], 0, []] for t in (8, 32, 128, 512)}
for _ in range(T):
    c, x = rng.randrange(1, p), rng.randrange(p)
    f = lambda v: (v * v + c) % p
    mu, lam = table(f, x)
    i = floyd(f, x)
    good["meet"] += i == max(lam, -(-mu // lam) * lam)
    lb, nb = brent(f, x)
    lg, ng, ga, gm = gosper(f, x)
    ln, nn, na, nm = nivasch(f, x)
    good["brent"] += lb == lam
    good["gosper"] += lg == lam
    good["nivasch"] += ln == lam
    good["mu"] += tail(f, x, lam) == mu
    good["early"] += ng < mu + lam
    good["late"] += nn <= mu + 2 * lam
    # 完整版：Floyd 再走 2μ 找 μ、再走 λ 數圈；Brent 先走 λ 再走 2μ
    ff, bf = 3 * i + 2 * mu + lam, nb + lam + 2 * mu
    good["less"] += bf < ff and nb < 3 * i
    for k, v in zip(row, (mu, lam, 3 * i, nb, ng, nn, ga, gm, na, nm, ng / (mu + lam), nn / (mu + lam), ff, bf)):
        row[k].append(v)
    # 單一走法的特徵點：第一次走到「已經走過一次的特徵點」
    walk = [x]
    for _ in range(mu + lam - 1):
        walk.append(f(walk[-1]))
    h = [2654435761 * v & 0xFFFFFFFF for v in walk]
    for t, d in dist.items():
        on = next((j for j in range(mu, mu + lam) if h[j] < 2**32 // t), None)
        d[4].append(exp(-lam / t))
        if on is None:
            d[3] += 1
        else:
            d[0] += 1
            d[1].append((on + lam) / root)
            d[2].append(sum(v < 2**32 // t for v in h))
m = {k: mean(v) for k, v in row.items()}
for k in ("meet", "brent", "gosper", "nivasch", "mu", "late", "less"):
    check({"meet": "Floyd 相遇公式", "mu": "找到的 μ", "late": "Nivasch 不超過 μ+2λ", "less": "Brent 都比 Floyd 少"}.get(k, k + " 的週期"), good[k], T)
check("Gosper 早於 μ+λ", good["early"], 0)
near("μ、λ（÷√p）", [m["mu"] / root, m["lam"] / root], [0.628, 0.620], 0.1)
near("偵測的求值：Floyd、Brent、Gosper、Nivasch", [m[k] / root for k in ("floyd", "brent", "gosper", "nivasch")], [3.082, 1.98, 1.54, 1.58], 0.1)
near("完整找出 μ、λ：Floyd、Brent、兩者的比", [m["ffull"] / root, m["bfull"] / root, m["bfull"] / m["ffull"]], [4.931, 3.823, 0.775], 0.1)
near("相對 μ+λ：Gosper、Nivasch", [m["r_g"], m["r_n"]], [1.22, 1.25], 0.05)
near("Gosper 對 Brent", m["gosper"] / m["brent"], 0.766, 0.06)
near("任一時刻的大小：Gosper（筆記的計法多 1）、Nivasch", [m["g_avg"] + 1, m["n_avg"]], [10.6, 6.97], 0.05)
near("峰值：Gosper（同上）、Nivasch", [m["g_max"] + 1, m["n_max"]], [12.1, 14.9], 0.05)
near("特徵點的成功率 1/8、1/32、1/128、1/512", [d[0] / T for d in dist.values()], [2975 / 3000, 2895 / 3000, 0.87, 0.59], 0.07)
near("成功者的步數", [mean(d[1]) for d in dist.values()], [1.280, 1.310, 1.430, 1.720], 0.1)
near("存的特徵點", [mean(d[2]) for d in dist.values()], [177.5, 44.5, 11.7, 3.6], 0.15)
near("圈上沒有特徵點：1/128、1/512", [dist[t][3] / T for t in (128, 512)], [0.130, 0.410], 0.2)
near("理論 e^{-θλ}：1/128、1/512", [mean(dist[t][4]) for t in (128, 512)], [0.136, 0.400], 0.12)


# 離散對數的兩種走法，質數階子群
def adding(G, g, h, n):
    """20 分支：每一步乘上事先算好的 20 個元素之一。"""
    jump = []
    for _ in range(20):
        a, b = rng.randrange(n), rng.randrange(n)
        jump.append((G.mul(G.pow(g, a), G.pow(h, b)), a, b))

    def step(t):
        m, a, b = jump[t[0] % 20]
        return G.mul(t[0], m), (t[1] + a) % n, (t[2] + b) % n
    return step


def detect(step, s, how):
    """只比第一個座標；回傳兩個相撞的狀態、求值次數。"""
    if how == "floyd":
        a, b, n = step(s), step(step(s)), 3
        while a[0] != b[0]:
            a, b, n = step(a), step(step(b)), n + 3
        return a, b, n
    if how == "brent":
        a, b, power, lam, n = s, step(s), 1, 1, 1
        while a[0] != b[0]:
            if power == lam:
                a, power, lam = b, 2 * power, 0
            b, lam, n = step(b), lam + 1, n + 1
        return a, b, n
    if how == "gosper":
        slot, n = {}, 0
        while True:
            s, n = step(s), n + 1
            hit = next((v for v in slot.values() if v[0] == s[0]), None)
            if hit:
                return hit, s, n
            slot[(n & -n).bit_length()] = s
    stack, n = [s], 0
    while True:
        s, n = step(s), n + 1
        while stack and stack[-1][0] > s[0]:
            stack.pop()
        if stack and stack[-1][0] == s[0]:
            return stack[-1], s, n
        stack.append(s)


hows = ("floyd", "brent", "gosper", "nivasch")
G = subgroup(rand_prime(20, rng), rng)
q = G.n
for name, make, want in (("三分支", walk3, (3.97, 2.58, 1.95)), ("20 分支", adding, (3.17, 2.04, 1.57))):
    used = {k: [] for k in hows}
    solved = 0
    for _ in range(250):
        x = rng.randrange(1, q)
        h = pow(G.g, x, G.p)
        step = make(G, G.g, h, q)
        a, b = rng.randrange(q), rng.randrange(q)
        s = (pow(G.g, a, G.p) * pow(h, b, G.p) % G.p, a, b)
        for how in hows:
            u, v, n = detect(step, s, how)
            used[how].append(n / sqrt(q))
            d = (v[2] - u[2]) % q
            solved += bool(d) and (u[1] - v[1]) * pow(d, -1, q) % q == x
    check(f"{name}：四種判圈都解對", solved, 1000, 3)
    near(f"{name}：Floyd、Brent、Gosper 的求值次數（÷√q）", [mean(used[k]) for k in hows[:3]], want, 0.2)
    near(f"{name}：Brent/Floyd、Gosper/Brent", [mean(used["brent"]) / mean(used["floyd"]), mean(used["gosper"]) / mean(used["brent"])], [0.66, 0.77], 0.1)

# 分解的 rho：n = 8051
f = lambda x: (x * x + 1) % 8051
xs = [2]
for _ in range(8):
    xs.append(f(xs[-1]))
check("模 8051 的數列", xs[:7], [2, 5, 26, 677, 7474, 2839, 871])
check("x4 - x1、x6 - x3 與 n 的 gcd", [gcd(7474 - 5, 8051), gcd(871 - 677, 8051)], [97, 97])


def split(n, c, x, how, cap):
    """回傳 (求值次數, gcd 次數)；超過 cap 步就放棄。"""
    f = lambda v: (v * v + c) % n
    if how == "floyd":
        a = b = x
        for i in range(1, cap):
            a, b = f(a), f(f(b))
            if gcd(a - b, n) > 1:
                return 3 * i, i
    elif how == "brent":
        a, b, power, lam, g = x, f(x), 1, 1, 0
        for i in range(1, cap):
            # 只在兩者的距離超過目前 power 的一半時才需要比較
            if lam > power // 2 or power == 1:
                g += 1
                if gcd(a - b, n) > 1:
                    return i, g
            if power == lam:
                a, power, lam = b, 2 * power, 0
            b, lam = f(b), lam + 1
    elif how == "batch":
        a, b, power, lam, g, acc = x, f(x), 1, 1, 0, 1
        for i in range(1, cap):
            acc = acc * (a - b) % n
            if i % 64 == 0:
                g += 1
                if gcd(acc, n) > 1:
                    return i, g
            if power == lam:
                a, power, lam = b, 2 * power, 0
            b, lam = f(b), lam + 1
    else:
        vals, g = [x], 0
        for i in range(1, cap):
            x = f(x)
            del vals[bisect_left(vals, x):]
            for v in (vals[-1:] if how == "top" else vals):
                g += 1
                if gcd(v - x, n) > 1:
                    return i, g
            vals.append(x)
    return None


T = 120
res = {k: [] for k in ("floyd", "brent", "batch", "all", "top")}
for _ in range(T):
    p, q = rand_prime(24, rng), rand_prime(29, rng)
    c, x = rng.randrange(1, p * q), rng.randrange(p * q)
    for how in res:
        v = split(p * q, c, x, how, int(40 * sqrt(p)))
        if v:
            res[how].append((v[0] / sqrt(p), v[1] / sqrt(p)))
check("成功次數：Floyd、Brent、批次、整個堆疊", [len(res[k]) for k in ("floyd", "brent", "batch", "all")], [T] * 4)
near("只看堆疊頂端的成功率", len(res["top"]) / T, 72 / 200, 0.4)
near("求值：Floyd、Brent、批次、整個堆疊", [mean([v[0] for v in res[k]]) for k in ("floyd", "brent", "batch", "all")], [2.99, 2.10, 2.15, 1.69], 0.25)
near("gcd：Floyd、批次、整個堆疊", [mean([v[1] for v in res[k]]) for k in ("floyd", "batch", "all")], [1.00, 0.034, 14.1], 0.3)

# 平行 rho：m 台輪流走，q = 2744921
q = 2744921
true("q 與 2q+1 都是質數", is_prime(q) and is_prime(2 * q + 1))
G = Mod(2 * q + 1, 4, q)


def parallel(t, m):
    x = rng.randrange(1, q)
    h = pow(4, x, G.p)
    step = adding(G, 4, h, q)

    def fresh():
        a, b = rng.randrange(q), rng.randrange(q)
        return pow(4, a, G.p) * pow(h, b, G.p) % G.p, a, b
    walks, age, store, total = [fresh() for _ in range(m)], [0] * m, {}, 0
    while True:
        for i in range(m):
            s = step(walks[i])
            total, age[i] = total + 1, age[i] + 1
            if 2654435761 * s[0] & 0xFFFFFFFF < 2**32 // t:
                u = store.setdefault(s[0], s)
                d = (s[2] - u[2]) % q
                if d:
                    assert (u[1] - s[1]) * pow(d, -1, q) % q == x
                    return total / sqrt(q), len(store)
                s, age[i] = fresh(), 0
            elif age[i] > 20 * t:
                s, age[i] = fresh(), 0
            walks[i] = s


got = [[mean(c) for c in zip(*(parallel(t, m) for _ in range(60)))] for t, m in ((16, 16), (64, 4), (64, 16), (64, 64), (256, 16))]
near("平行 rho 的總步數", [v[0] for v in got], [1.35, 1.56, 1.68, 2.62, 2.82], 0.3)
near("中央存的特徵點", [v[1] for v in got], [141, 38.5, 44.1, 65.6, 16.2], 0.35)
done()
