"""重算 docs/Group-Theory-Cryptography.md 的數字（需要 numpy，約 20 秒）。

用法：python3 tools/crypto/groups.py
數字不符時以非 0 結束。耗時的量測（IC 與 PH 的秒數）因機器而異，沒有收進來。
"""
from math import lcm, prod, sqrt

import numpy as np

from lib import *

rng = random.Random(2)
units = lambda n: [a for a in range(1, n) if gcd(a, n) == 1]
phi = lambda n: prod(p**(k - 1) * (p - 1) for p, k in factor(n).items())
orders = lambda n: [order(a, n, phi(n)) for a in units(n)]

# §1 與 §2 群的結構
true("300 以內的質數：乘法群都是循環群", all(max(orders(p)) == p - 1 for p in primes(300)))
check("模 23 的生成元", [a for a in units(23) if order(a, 23, 22) == 22], [5, 7, 10, 11, 14, 15, 17, 19, 20, 21])
check("模 15、模 21 出現的階", sorted(set(orders(15))) + sorted(set(orders(21))), [1, 2, 4, 1, 2, 3, 6])
true("x → 5^x 是模 23 的同構", len({pow(5, x, 23) for x in range(22)}) == 22)
p, q, e, d = 61, 53, 17, 2753
n = p * q
check("ed", [e * d, 1 + 15 * 3120, lcm(60, 52)], [46801, 46801, 780])
true("3233 個 m 全部還原", all(pow(pow(m, e, n), d, n) == m for m in range(n)))
check("與 n 不互質的 m", n - len(units(n)), 113)
true("所有元素的階整除 780", all(780 % k == 0 for k in orders(n)))

# §3 CRT
true("n=15 一一對應、7×13", len({(a % 3, a % 5) for a in units(15)}) == 8 and 91 % 15 == 1)
U = units(n)
check("n=3233 的對應個數", len({(a % p, a % q) for a in U}), 3120)
true("3600 組乘法逐座標相同", all(a * b % n == crt((p, q), (a * b % p, a * b % q)) for a in U[:60] for b in U[:60]))
true("RSA-CRT 解密", all(crt((p, q), (pow(c, d % 60, p), pow(c, d % 52, q))) == pow(c, d, n) for c in range(n)))
big = rand_prime(60, rng)
g, x = rng.randrange(1, big), rng.randrange(big)
check("加法群：一次模反元素", x * g % big * pow(g, -1, big) % big - x, 0)


# §5 同一份程式，兩個群
def curve_with_prime_order(p, a=None):
    """用平方剩餘表數點，直到點數是質數。"""
    square = np.zeros(p, np.int64) - 1
    ys = np.arange(p, dtype=np.int64)
    square[ys * ys % p] = 1
    square[0] = 0
    cube = ys * ys % p * ys % p
    while True:
        A, B = a or rng.randrange(1, p), rng.randrange(1, p)
        N = int(p + 1 + square[(cube + A * ys + B) % p].sum())
        if is_prime(N):
            return Curve(p, A, B, None, N)


E = curve_with_prime_order(454231)
while E.g is None:
    x = rng.randrange(E.p)
    E.g = next(((x, y) for y in range(E.p) if (y * y - x**3 - E.a * x - E.b) % E.p == 0), None)
check("曲線的 G 階是質數", E.pow(E.g, E.n), None)
rows = []
for G in (subgroup(263227, rng), E):
    s = r = 0
    for _ in range(25):
        x = rng.randrange(1, G.n)
        h = G.pow(G.g, x)
        (u, n1), (v, n2) = bsgs(G, G.g, h, G.n), rho(G, G.g, h, G.n, rng)
        assert u == v == x
        s, r = s + n1 / 25, r + 3 * n2 / 25
    rows += [s / sqrt(G.n), r / sqrt(G.n)]
near("步數除以 √n：乘法群 BSGS、rho；曲線 BSGS、rho", rows, [1.4, 4.0, 1.5, 4.5], 0.4)


# §6 Pohlig–Hellman
def ph(G, g, h, n, fac, solve):
    rem, steps = [], 0
    for l, k in fac.items():
        m = l**k
        x, s = solve(G, G.pow(g, n // m), G.pow(h, n // m), m)
        rem.append(x)
        steps += s
    return crt([l**k for l, k in fac.items()], rem), steps


for p, fac, want in ((71166625531, {2: 1, 3: 1, 5: 1, 7: 1, 11: 2, 13: 1, 17: 1, 19: 1, 23: 1, 29: 1}, (70, 401289)),
                     (7169561459, {2: 1, 3584780729: 1}, (87095, 125089))):
    true(f"{p} 是質數，p-1 的分解", is_prime(p) and factor(p - 1) == fac)
    G = Mod(p, primitive_root(p), p - 1)
    a = b = 0
    for _ in range(6):
        x = rng.randrange(p - 1)
        h = pow(G.g, x, p)
        (u, s1), (v, s2) = ph(G, G.g, h, p - 1, fac, bsgs), bsgs(G, G.g, h, p - 1)
        assert u == v == x
        a, b = a + s1 / 6, b + s2 / 6
    near("PH、直接 BSGS 的平均步數", [a, b], want, 0.35)

# §6.1 小例子、逐位提升
check("模 31：三個小問題", [pow(v, k, 31) for k in (15, 10, 6) for v in (3, 22)], [30, 30, 25, 5, 16, 8])
check("合併", [crt((2, 3, 5), (1, 2, 2)), pow(3, 17, 31)], [17, 22])


def lift(p, g, h, l, e):
    """逐位提升：每一位只在階 l 的子群裡解。"""
    G, digits, steps = Mod(p, g, l**e), [], 0
    top = pow(g, l**(e - 1), p)
    for k in range(e):
        x = sum(v * l**i for i, v in enumerate(digits))
        v, s = bsgs(G, top, pow(pow(g, -x, p) * h % p, l**(e - 1 - k), p), l)
        digits.append(v)
        steps += s
    return digits, steps


check("模 17：四個位元", lift(17, 3, 7, 2, 4)[0], [1, 1, 0, 1])
check("驗算 3^11 模 17", pow(3, 11, 17), 7)
rows = []
for e in (16, 24, 32):
    k = 3
    while not is_prime(k * 2**e + 1):
        k += 2
    p = k * 2**e + 1
    g = pow(primitive_root(p), k, p)
    a = b = 0
    for _ in range(10):
        x = rng.randrange(2**e)
        h = pow(g, x, p)
        (u, s1), (bits, s2) = bsgs(Mod(p, g, 2**e), g, h, 2**e), lift(p, g, h, 2, e)
        assert u == x == sum(v << i for i, v in enumerate(bits))
        a, b = a + s1 / 10, b + s2 / 10
    rows += [a, b]
near("2^16、2^24、2^32：直接、逐位提升", rows, [393, 48, 7105, 72, 92467, 96], 0.35)


# §6.2 PH 加 rho，與整個群直接跑 rho
def brute(G, g, h, m):
    c = G.e
    for k in range(m):
        if c == h:
            return k, k + 1
        c = G.mul(c, g)


def small_or(solve, weight=1):
    def run(G, g, h, m):
        if m <= 50:
            return brute(G, g, h, m)
        x, s = solve(G, g, h, m)
        return x, s * weight
    return run


rows = []
for q in (39769, 3246179):
    k = next(k for k in (210, 2310, 2730, 420, 630, 4620) if is_prime(k * q + 1))
    p = k * q + 1
    G, fac = Mod(p, primitive_root(p), p - 1), factor(p - 1)
    a = b = 0
    for _ in range(12):
        x = rng.randrange(p - 1)
        h = pow(G.g, x, p)
        (u, s1), (v, s2) = (ph(G, G.g, h, p - 1, fac, small_or(*w)) for w in ((bsgs,), (rho, 3)))
        assert u == v == x
        a, b = a + s1 / 12, b + s2 / 12
    rows += [a / sqrt(q), b / sqrt(q)]
near("PH+BSGS、PH+rho 除以 √q", rows, [1.6, 3.9, 1.5, 4.8], 0.45)
p = 901230331
n = p - 1
fac = factor(n)
check("901230331 - 1 的質因數", list(fac), [2, 3, 5, 7, 11, 13, 30011])
G = Mod(p, primitive_root(p), n)


def collide(g, h, n):
    step = walk3(G, g, h, n)
    a, b = rng.randrange(n), rng.randrange(n)
    s = f = (pow(g, a, p) * pow(h, b, p) % p, a, b)
    t = 0
    while True:
        s, f, t = step(s), step(step(f)), t + 1
        if s[0] == f[0]:
            return t, (s[1] - f[1]) % n, (f[2] - s[2]) % n


# 同一個 h 的碰撞都在同一張圖上，步數差異很大，所以每次換一個 h
hits = [collide(G.g, pow(G.g, rng.randrange(n), p), n) for _ in range(120)]
check("gcd = 1 的碰撞（筆記 400 次有 0 次）", sum(gcd(v, n) == 1 for _, _, v in hits), 0, 3)
near("差是偶數的比例", sum(v % 2 == 0 for _, _, v in hits) / 120, 0.9975, 0.04)
# 筆記的 28941（0.96√n）是單一個 h；換 h 平均約 1.2√n，個別的 h 從約 0.6√n 到 3.2√n
near("到碰撞的平均步數 ÷ √n（換 h 平均）", sum(t for t, _, _ in hits) / 120 / sqrt(n), 1.20, 0.35)
s = 0
for _ in range(30):
    x = rng.randrange(n)
    u, k = ph(G, G.g, pow(G.g, x, p), n, fac, lambda G, g, h, m: brute(G, g, h, m)[:1] + (0,) if m <= 50 else rho(G, g, h, m, rng))
    assert u == x
    s += k / 30
near("PH 加 rho 的步數", s, 207.5, 0.4)

# §6.3 index calculus 的小例子
p, g, h = 227, 5, 100
check("四條關係", [pow(g, k, p) for k in (1, 14, 21, 6)], [5, 7, 32, 189])
log = {5: 1, 7: 14, 2: 21 * pow(5, -1, 113) % 113}
log[3] = (6 - 14) * pow(3, -1, 113) % 113
check("log 2、log 3", [log[2], log[3]], [72, 35])
true("四個對數只差正負號", all(pow(g, v, p) in (l, p - l) for l, v in log.items()))
check("100·5²、x、驗算", [100 * 25 % p, crt((113, 2), (33, 0)), pow(g, 146, p)], [3, 146, 100])


def index_calculus(p, B, rng):
    q, g, base = (p - 1) // 2, primitive_root(p), primes(B)
    rows, tries = [], 0
    while len(rows) < len(base) + 10:
        k = rng.randrange(1, p - 1)
        tries += 1
        e = smooth(pow(g, k, p), base)
        if e:
            rows.append([v % q for v in e] + [k % q])
    for c in range(len(base)):
        i = next(i for i in range(c, len(rows)) if rows[i][c])
        rows[c], rows[i] = rows[i], rows[c]
        inv = pow(rows[c][c], -1, q)
        rows[c] = [v * inv % q for v in rows[c]]
        for i, r in enumerate(rows):
            if i != c and r[c]:
                rows[i] = [(v - r[c] * w) % q for v, w in zip(r, rows[c])]
    logs = [rows[i][-1] for i in range(len(base))]
    ok = all(pow(g, v, p) in (l, p - l) for l, v in zip(base, logs))
    x = rng.randrange(1, p - 1)
    h, e = pow(g, x, p), None
    while not e:
        s = rng.randrange(1, p - 1)
        e = smooth(h * pow(g, s, p) % p, base)
    half = (sum(a * b for a, b in zip(e, logs)) - s) % q
    return len(base), tries, ok and crt((q, 2), (half, pow(h, q, p) != 1)) == x


got = [index_calculus(p, B, rng) for p, B in ((12653099, 30), (3151727339, 60), (1029327049139, 150))]
check("因子基的大小", [v[0] for v in got], [10, 17, 35])
true("三個離散對數都解對", all(v[2] for v in got))
near("收集關係的嘗試次數", [v[1] for v in got], [5443, 52751, 219534], 0.6)

# §6.34 小子群攻擊
small = [2, 3, 5, 7, 11, 13, 17, 19, 23]
M = prod(small)
q = rng.randrange(2**29, 2**30) | 1
while not (is_prime(q) and is_prime(M * q + 1)):
    q += 2
p = M * q + 1
g = next(g for g in range(2, p) if all(pow(g, (p - 1) // l, p) != 1 for l in small + [q]))
check("M、洩漏的位元數", [M, np.log2(M)], [223092870, 27.7], 0.05)


def leak(x):
    rem = []
    for l in small:
        t = pow(g, (p - 1) // l, p)
        rem.append(next(v for v in range(l) if pow(t, v, p) == pow(t, x, p)))
    return crt(small, rem)


xs = [rng.randrange(p - 1) for _ in range(100)]
true("100 次都得到 x mod M", all(leak(x) == x % M for x in xs))
G = Mod(p, pow(g, M, p), q)
true("完整還原 5 次", all(crt((M, q), (leak(x), bsgs(G, G.g, pow(G.g, x, p), q)[0])) == x for x in xs[:5]))
q = rng.randrange(2**29, 2**30) | 1
while not (is_prime(q) and is_prime(2 * q + 1)):
    q += 2
xs = [rng.randrange(1, q) for _ in range(200)]
true("安全質數：-1 洩漏奇偶；驗證 h^q 會拒絕", all((pow(2 * q, x, 2 * q + 1) != 1) == x % 2 for x in xs) and pow(2 * q, q, 2 * q + 1) != 1)

# §6.34 量子步驟：理想的量測結果是 c 均勻、e = cd mod r（由二維 QFT 直接算出，小 r 驗證）
for r, d in ((6, 5), (10, 3), (15, 7)):
    X, Y = np.meshgrid(np.arange(r), np.arange(r), indexing="ij")
    amp = np.fft.fft2(((X + d * Y - 2) % r == 0) / sqrt(r)) / r
    P = abs(amp)**2
    true(f"r={r}：機率只落在 e = cd，各 1/r", all(abs(P[c, e] - (e == c * d % r) / r) < 1e-12 for c in range(r) for e in range(r)))


def runs(r, how):
    d, k, x, m = rng.randrange(1, r), 0, 0, 1
    if how == "ph":
        for l in factor(r):
            while True:
                k += 1
                if rng.randrange(l):
                    break
        return k
    while m < r:
        c = rng.randrange(r)
        k += 1
        n1 = r // gcd(c, r)
        if how == "retry" and n1 < r:
            continue
        m = lcm(m, n1)
    return k


got = [sum(runs(r, how) for _ in range(4000)) / 4000 for r in (210, 2310) for how in ("retry", "merge", "ph")]
near("平均執行次數：重來、合併、PH", got, [4.54, 2.33, 5.73, 4.20, 2.67, 6.83], 0.2)
check("理論值", [r / phi(r) for r in (210, 2310)] + [sum(l / (l - 1) for l in factor(r)) for r in (210, 2310)], [4.375, 4.81, 5.92, 7.02], 0.006)

# §6.35 橢圓曲線：p = 1048571，y² = x³ + 2x + b
p = 1048571
true("p 是質數，除以 4 餘 3", is_prime(p) and p % 4 == 3)
xs = np.arange(p, dtype=np.int64)
square = np.full(p, -1, np.int8)
square[xs * xs % p] = 1
square[0] = 0
rhs = (xs * xs % p * xs + 2 * xs) % p
count = {b: int(p + 1 + square[(rhs + b) % p].sum(dtype=np.int64)) for b in range(1, 700)}
fac = {b: factor(n) for b, n in count.items()}
check("質數階、光滑階、8 乘質數的條數", [sum(is_prime(n) for n in count.values()), sum(max(f) <= 60 for f in fac.values()),
                               sum(n % 8 == 0 and is_prime(n // 8) for n in count.values())], [22, 29, 3])
check("b=165、42、137 的點數", [count[b] for b in (165, 42, 137)], [1049760, 1049339, 1048808])
check("1049760 的分解", [2**5 * 3**8 * 5, 1048808 // 8], [1049760, 131101])


def point_order(C, P, n):
    for l in factor(n):
        while n % l == 0 and C.pow(P, n // l) is None:
            n //= l
    return n


C = Curve(p, 2, 165)
P = max((C.random_point(rng) for _ in range(60)), key=lambda P: point_order(C, P, 1049760))
n = point_order(C, P, 1049760)
check("60 個隨機點中最大的階", n, 524880)
V = Curve(p, 2, 42)
Pv = V.random_point(rng)
rows = [0, 0, 0]
for _ in range(30):
    x, y = rng.randrange(n), rng.randrange(1049339)
    (u, s1), (v, s2) = ph(C, P, C.pow(P, x), n, factor(n), bsgs), bsgs(C, P, C.pow(P, x), n)
    w, s3 = bsgs(V, Pv, V.pow(Pv, y), 1049339)
    assert u == v == x and w == y
    rows = [a + b / 30 for a, b in zip(rows, (s1, s2, s3))]
near("PH、光滑曲線直接、質數階曲線直接", rows, [130, 1012, 1554], 0.2)
W, q = Curve(p, 2, 137), 131101
good = 0
for _ in range(100):
    T = None
    while T is None or W.pow(T, 4) is None:
        T = W.pow(W.random_point(rng), q)
    x = rng.randrange(1, q)
    got = next(t for t in range(8) if W.pow(T, t) == W.pow(T, x))
    good += got == x % 8 and W.pow(T, x - x % 8) is None and W.pow(T, q) is not None
check("餘因子攻擊、位元清除、子群檢查", good, 100)
need = [2, 3, 7, 13, 43, 131]
check("小質數的乘積", prod(need), 3075618)
trap = {}
for b, f in fac.items():
    for l in need:
        if l in f and l not in trap and b != 42:
            Z = Curve(p, 2, b)
            T = None
            while T is None:
                T = Z.pow(Z.random_point(rng), count[b] // l)
                while T is not None and Z.pow(T, l) is not None:
                    T = Z.pow(T, l)
            trap[l] = T
good = 0
for _ in range(100):
    x = rng.randrange(1, 1049339)
    rem = [next(t for t in range(l) if V.pow(trap[l], t) == V.pow(trap[l], x)) for l in need]
    good += crt(need, rem) == x
check("無效曲線攻擊：100 個祕密", good, 100)
done()
