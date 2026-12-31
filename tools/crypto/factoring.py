"""重算 docs/Factoring-Algorithms.md 的數字（只用標準庫，約 20 秒）。

用法：python3 tools/crypto/factoring.py
數字不符時以非 0 結束。隨機實驗換一批樣本重做，只看是否相近；
耗時（秒）因機器而異，沒有收進來。「搜尋」來的 RSA-155 等數字也不在這裡。
"""
from math import ceil, comb, log, log2, prod, sqrt

from lib import *

rng = random.Random(4)
mean = lambda v: sum(v) / len(v)
square = lambda v: v >= 0 and isqrt(v)**2 == v


def semiprime(a, b):
    p, q = sorted((rand_prime(a, rng), rand_prime(b, rng)))
    return semiprime(a, b) if p == q else (p, q)


# §6.4 光滑率：最大質因數小於 1000
base = primes(1000)
M = prod(base)


def is_smooth(n):
    while (g := gcd(n, M)) > 1:
        while n % g == 0:
            n //= g
    return n == 1


rate = [sum(is_smooth(rng.randrange(2**(k - 1), 2**k)) for _ in range(T)) / T for k, T in ((20, 20000), (30, 40000), (40, 100000))]
near("2^20、2^30、2^40 的光滑率", rate, [0.2883, 0.0452, 0.0045], 0.2)
L = lambda bits, a, c: c * (bits * log(2))**a * log(bits * log(2))**(1 - a) / log(2)
nfs = lambda bits: L(bits, 1 / 3, (64 / 9)**(1 / 3))
size = (512, 768, 1024, 2048, 3072)
check("L[1/2,1]", [round(L(b, 1 / 2, 1)) for b in size], [66, 83, 98, 146, 184])
check("NFS", [round(nfs(b)) for b in size], [64, 77, 87, 117, 139])
check("相對 512 位元：768、829、1024、2048", [nfs(b) - nfs(512) for b in (768, 829, 1024, 2048)], [12.6, 15.2, 22.8, 53.0], 0.06)
check("2048 比 1024、誤用 QS 公式", [nfs(2048) - nfs(1024), L(1024, 1 / 2, 1) - L(512, 1 / 2, 1)], [30.2, 32.6], 0.1)


# §6.5 二次篩：篩、模 2 消去、取 gcd
def combine(n, rels):
    """rels 是 (x, 指數向量, 因子基)；找乘起來全是偶數次的一組。"""
    pivot = {}
    for i, (x, e, _) in enumerate(rels):
        bits, used = sum((v & 1) << j for j, v in enumerate(e)), 1 << i
        while bits:
            k = bits.bit_length()
            if k not in pivot:
                pivot[k] = bits, used
                break
            bits, used = bits ^ pivot[k][0], used ^ pivot[k][1]
        else:
            pick = [r for j, r in enumerate(rels) if used >> j & 1]
            total = [sum(c) // 2 for c in zip(*(r[1] for r in pick))]
            X, Y = 1, 1
            for r in pick:
                X = X * r[0] % n
            for p, k in zip(pick[0][2], total):
                Y = Y * pow(p, k, n) % n
            if 1 < gcd(X - Y, n) < n:
                return gcd(X - Y, n)


def qs(n, B, width):
    fb = [2] + [p for p in primes(B)[1:] if pow(n, (p - 1) // 2, p) == 1]
    s = isqrt(n) + 1
    left = [log2(max(1, (s + i)**2 - n)) for i in range(width)]
    for p in fb:
        for r in range(p):
            if (r * r - n) % p == 0:
                for j in range((r - s) % p, width, p):
                    left[j] -= log2(p)
    rels = []
    for i, v in enumerate(left):
        if v < 0.55 * log2((s + i)**2 - n):
            e = smooth((s + i)**2 - n, fb)
            if e:
                rels.append((s + i, e, fb))
    return combine(n, rels), len(fb), len(rels), log2((s + width - 1)**2 - n)


check("n=1649：gcd", [gcd(41 * 43 - 80, 1649), gcd(41 * 43 + 80, 1649), 32 * 200], [17, 97, 6400])
p, q = semiprime(20, 20)
d, k, r, top = qs(p * q, 200, 20000)
true(f"39 到 40 位元的 QS 成功（因子基 {k} 個，關係 {r} 條）", d in (p, q) and r > k)
near("最大 Q(x) 的位元數", top - log2(p * q) / 2, 34.8 - 19.5, 0.05)


# §6.6 連分數
def cfrac(n, terms):
    """逐項給出 (分子 mod n, Q)，分子² ≡ ±Q。"""
    a0 = a = isqrt(n)
    m, d, p1, p0 = 0, 1, 1, 0
    for k in range(terms):
        p1, p0 = (a * p1 + p0) % n, p1
        m = d * a - m
        d = (n - m * m) // d
        yield p1, d, a
        a = (a0 + m) // d


row = list(cfrac(1649, 50))
check("√1649 的連分數", [v[2] for v in row[:8]], [40, 1, 1, 1, 1, 4, 2, 9])
check("前五項的分子", [v[0] for v in row[:5]], [40, 41, 81, 122, 203])
check("前五項的 Q", [v[1] for v in row[:5]], [49, 32, 35, 43, 16])
true("50 項都是 ±Q", all(P * P % 1649 == (Q if i % 2 else 1649 - Q) for i, (P, Q, _) in enumerate(row)))
check("最大的 Q", max(v[1] for v in row), 53)
n = 300007 * 500009
s = isqrt(n) + 1
check("前 200 項：CFRAC 最大 Q、QS 第 200 項（÷√n）", [max(v[1] for v in cfrac(n, 200)) / sqrt(n), ((s + 199)**2 - n) / sqrt(n)], [1.93, 399], 0.6)
for bits, B, terms in ((19, 200, 3000), (28, 400, 20000)):
    p, q = semiprime(bits, bits)
    fb = [2] + [v for v in primes(B)[1:] if pow(p * q, (v - 1) // 2, v) == 1]
    rels, top = [], 0
    for i, (P, Q, _) in enumerate(cfrac(p * q, terms)):
        e, top = smooth(Q, fb), max(top, Q)
        if e:
            rels.append((P, [(i + 1) % 2] + e, [p * q - 1] + fb))
    true(f"{(p * q).bit_length()} 位元的 CFRAC 成功，Q 恆小於 2√n", combine(p * q, rels) in (p, q) and top < 2 * sqrt(p * q))


# §6.7 Fermat
def fermat(n, cap=10**7):
    x = isqrt(n - 1) + 1
    for k in range(1, cap):
        if square(x * x - n):
            return k, x - isqrt(x * x - n)
        x += 1


check("1649：步數、因數", fermat(1649), [17, 17])
pairs = [(10007, 10009), (10007, 10501), (10007, 20011), (10007, 100003), (1009, 1000003)]
true("五組都是質數", all(is_prime(a) and is_prime(b) for a, b in pairs))
steps = [fermat(a * b)[0] for a, b in pairs]
check("Fermat 步數", steps, [1, 3, 859, 23371, 468742])
check("理論 (p+q)/2 - ⌊√n⌋", [(a + b) // 2 - isqrt(a * b) for a, b in pairs], steps)
first = []
for a, b in pairs[1:]:
    n = a * b
    first.append(next(i for i, (P, Q, _) in enumerate(cfrac(n, 5000), 1) if i % 2 == 0 and square(Q) and 1 < gcd(P - isqrt(Q), n) < n))
near("連分數第一次出現有用的平方 Q 的項數", first, [290, 468, 88, 252], 0.02)


# §6.8 Lehman
def lehman(n):
    c, tests = ceil(n**(1 / 3)), 0
    for d in range(2, c + 1):
        tests += 1
        if n % d == 0:
            return d, tests
    for k in range(1, c + 1):
        lo = isqrt(4 * k * n - 1) + 1
        for a in range(lo, isqrt(4 * k * n) + int(n**(1 / 6) / (4 * sqrt(k))) + 2):
            tests += 1
            if square(a * a - 4 * k * n):
                g = gcd(a + isqrt(a * a - 4 * k * n), n)
                if 1 < g < n:
                    return g, tests


check("1649：k=1、k=5", [82**2 - 4 * 1649, 182**2 - 20 * 1649, gcd(194, 1649)], [128, 144, 97])
true("k=2、3、4 的第一個 a 都不是平方", not any(square((isqrt(4 * k * 1649) + 1)**2 - 4 * k * 1649) for k in (1, 2, 3, 4)))
ratio = []
for a, b in ((18, 19), (20, 20), (24, 24), (22, 32), (28, 28)):
    p, q = semiprime(a, b)
    d, tests = lehman(p * q)
    assert d in (p, q)
    ratio.append(tests / (p * q)**(1 / 3))
true(f"Lehman 都成功，次數是 n^(1/3) 的 {min(ratio):.2f} 到 {max(ratio):.2f} 倍（筆記 0.9 到 1.5）", min(ratio) > 0.85 and max(ratio) < 1.75)


# §6.9 rho
def rho_split(n):
    k = 0
    while True:
        c, a = rng.randrange(1, n), rng.randrange(n)
        b = a
        while True:
            a, b, k = (a * a + c) % n, ((b * b + c)**2 + c) % n, k + 1
            g = gcd(a - b, n)
            if g > 1:
                break
        if g < n:
            return g, k


# §6.36 難度隨金鑰長度的成長：rho 是指數（每位元固定倍數），數域篩是次指數
step = lambda b: nfs(b + 1) - nfs(b)
size = (1024, 2048, 4096, 15360)
check("NFS：1024、2048、4096、15360", [round(nfs(b)) for b in size], [87, 117, 156, 269], 1)
check("每多 1 位元的倍數", [2**step(b) for b in size], [1.026, 1.017, 1.011, 1.005], 6e-4)
check("難度加倍要加長幾位元", [1 / step(b) for b in size], [27, 41, 63, 141], 0.6)
check("RSA-1024 是 RSA-260（862 位元）的幾倍；RSA-2048 是 2 的幾次方倍", [2**(nfs(1024) - nfs(862)), nfs(2048) - nfs(862)], [77.7, 36.4], 0.06)
med = [sorted(rho_split((v := semiprime(h, h))[0] * v[1])[1] for _ in range(151))[75] for h in (10, 14, 18, 22, 24)]
near("rho 步數：20、28、36、44、48 位元", med, [18, 72, 288, 1160, 2115], 0.35)
near("rho 每位元的倍數", 2 ** (log2(med[-1] / med[0]) / 28), 1.19, 0.03)

# 安全強度：2^k 步要多久（每秒 10^18 步），以及三種長度不同、力氣相近的玩具金鑰
year = 365.25 * 86400
near("2^56、2^64 秒；2^80 天；2^112、2^128 年", [2**56 / 1e18, 2**64 / 1e18, 2**80 / 1e18 / 86400, 2**112 / 1e18 / year, 2**128 / 1e18 / year], [0.072, 18, 14, 1.65e8, 1.08e13], 0.03)
check("NFS：RSA-512", round(nfs(512)), 64)
runs, brute, group, split = 300, [], [], []
for _ in range(runs):
    brute.append(rng.randrange(2**10) + 1)
    q = rand_prime(20, rng)
    G = subgroup(q, rng)
    x = rng.randrange(1, q)
    got, k = bsgs(G, G.g, pow(G.g, x, G.p), q)
    assert got == x
    group.append(k)
    split.append(rho_split((v := semiprime(20, 20))[0] * v[1])[1])
near("平均步數：10 位元逐一試、20 位元的群、40 位元的 n", [mean(brute), mean(group), mean(split)], [540, 1310, 610], 0.25)

xs = [2]
for _ in range(7):
    xs.append((xs[-1]**2 + 1) % 8051)
check("模 8051 的數列", xs, [2, 5, 26, 677, 7474, 2839, 871, 1848])
check("第 3 輪", gcd(xs[3] - xs[6], 8051), 97)
got = []
for a, b in ((18, 19), (20, 20), (24, 24), (18, 36), (22, 32)):
    for _ in range(40):
        p, q = semiprime(a, b)
        d, k = rho_split(p * q)
        assert d in (p, q)
        got.append(k / sqrt(p))
near("輪數 ÷ √p（筆記七組平均）", mean(got), mean([0.94, 0.65, 0.74, 0.74, 0.63, 1.29, 1.11]), 0.25)


# §6.10 p-1 法
def power(B):
    return prod(p**int(log(B + 0.5) / log(p)) for p in primes(B + 1))


check("2^M 模 83", [pow(2, power(B), 83) for B in (10, 20, 32, 40, 41)], [23, 25, 78, 17, 1])
check("2^M 模 97", [pow(2, power(B), 97) for B in (10, 20, 32, 40, 41)], [96, 1, 1, 1, 1])
check("gcd", [gcd(pow(2, power(B), 8051) - 1, 8051) for B in (10, 20, 32, 40, 41)], [1, 97, 97, 97, 8051])
p = prod((2, 101, 293, 313, 593, 823)) + 1
true("44 位元的光滑 p、40 位元的安全質數", is_prime(p) and p.bit_length() == 44 and is_prime(2 * 520703614019 + 1) and is_prime(520703614019))
q = rand_prime(40, rng)
check("光滑的 p：B=100 失敗、1000 成功", [gcd(pow(2, power(B), p * q) - 1, p * q) for B in (100, 1000)], [1, p])
near("模乘次數", power(1000).bit_length(), 1.44 * 1000, 0.02)
Ms = [power(10**k) for k in (3, 4)]
win = [0, 0]
for _ in range(150):
    p, q = semiprime(32, 32)
    for i, v in enumerate(Ms):
        # M 對 p-1 取餘數，結果與直接算 2^M 相同，但快很多
        win[i] += (pow(2, v % (p - 1), p) == 1) != (pow(2, v % (q - 1), q) == 1)
near("64 位元半素數的成功率：B=10^3、10^4", [v / 150 for v in win], [0.10, 0.31], 0.45)


# §6.11 橢圓曲線分解法
def ecm(n, a, P, M):
    """在 Z/n 上算 M·P；除不動時分母與 n 的公因數。"""
    def add(P, Q):
        if P is None or Q is None:
            return Q if P is None else P
        (x1, y1), (x2, y2) = P, Q
        top, bot = (3 * x1 * x1 + a, 2 * y1) if P == Q else (y2 - y1, x2 - x1)
        g = gcd(bot, n)
        if g > 1:
            raise ZeroDivisionError(g)
        t = top * pow(bot, -1, n) % n
        x = (t * t - x1 - x2) % n
        return x, (t * (x1 - x) - y1) % n
    R = None
    try:
        while M:
            if M & 1:
                R = add(R, P)
            P, M = add(P, P), M >> 1
    except ZeroDivisionError as e:
        return e.args[0]
    return 1


def curves(n, M, cap):
    for k in range(1, cap + 1):
        g = ecm(n, rng.randrange(n), (rng.randrange(n), rng.randrange(1, n)), M)
        if 1 < g < n:
            return k


# 曲線 a=7831 等的起點沒有寫在筆記裡：找得到同時有那兩個階的點，就算相符
def orders(a, p):
    """模 p 所有可能的 (點的階)，b 任意。"""
    out = set()
    for x in range(p):
        for y in range(1, p):
            E, P, k = Curve(p, a % p, 0), (x, y), 1
            R = P
            while R is not None:
                R, k = E.mul(R, P), k + 1
            out.add(k)
    return out


want = {7831: (18, 30), 6955: (83, 10), 695: (78, 57), 5486: (17, 19), 5922: (82, 47), 7665: (10, 5)}
true("六條曲線的階都可能出現", all(u in orders(a, 83) and v in orders(a, 97) for a, (u, v) in want.items()))
found = {10: (83, 97, 0, 0, 0, 0), 20: (83, 97, 83, 83, 0, 0)}
for B, row in found.items():
    hit = [[f for f, k in zip((83, 97), o) if power(B) % k == 0] for o in want.values()]
    true(f"B={B}：找到的因數，階都整除 M；沒找到的，兩個階都不整除或都整除",
         all(f in h if f else len(h) != 1 for f, h in zip(row, hit)))
for bits, note in ((24, (5.9, 3.2)), (28, (26.0, 10.7))):
    r = rand_prime(bits - 1, rng)
    while not is_prime(2 * r + 1):
        r = rand_prime(bits - 1, rng)
    n = (2 * r + 1) * rand_prime(bits, rng)
    true(f"{bits} 位元安全質數：p-1 法失敗", all(gcd(pow(2, power(B), n) - 1, n) != 2 * r + 1 for B in (100, 1000, 10000)))
    got = [mean([curves(n, power(B), 400) for _ in range(25)]) for B in (200, 500)]
    print(f"參考 {bits} 位元：ECM 平均用 {got} 條曲線，筆記 {note}（與選到的質數有關，不比對）")
Mk = power(1000)
ok = sum(curves(p * q, Mk, 30) is not None for p, q in (semiprime(32, 32) for _ in range(40)))
near("64 位元半素數、B=1000、30 條曲線的成功率", ok / 40, 0.87, 0.2)
p = 1257827
true("1257827 是安全質數", is_prime(p) and is_prime(628913))
chi = bytearray(p)
for y in range(1, p // 2 + 1):
    chi[y * y % p] = 2
chi[0] = 1
hits, T = 0, 40
for _ in range(T):
    a, b = rng.randrange(p), rng.randrange(p)
    # 用三階差分逐點算 x³ + ax + b，避免大量乘法
    v, d1, d2, total = b, 1 + a, 6, 1
    for _ in range(p):
        total += chi[v]
        v, d1, d2 = (v + d1) % p, (d1 + d2) % p, d2 + 6
    hits += max(factor(total)) <= 100
near("100-光滑的曲線比例（只抽 40 條，誤差很大）", hits / T, 0.083, 1.0)


# §6.13 F2 上的多項式：光滑的比例
def irreducible(d):
    mu = lambda n: 0 if any(e > 1 for e in factor(n).values()) else (-1)**len(factor(n))
    return sum(mu(k) * 2**(d // k) for k in range(1, d + 1) if d % k == 0) // d


def count(N, m):
    """次數 N、所有不可約因式次數 ≤ m 的首一多項式個數。"""
    ways = [1] + [0] * N
    for d in range(1, m + 1):
        c = irreducible(d)
        ways = [sum(comb(c + j - 1, j) * ways[n - j * d] for j in range(n // d + 1)) for n in range(N + 1)]
    return ways[N]


tab = [count(N, N // u) / 2**N for u in (2, 3, 4, 5) for N in (20, 30, 40, 60)]
near("u=2、3、4、5 的比例", tab, [0.334, 0.324, 0.319, 0.315, 0.042, 0.061, 0.049, 0.054, 0.0165, 0.0053, 0.0072, 0.0063, 0.0040, 0.0013, 0.0008, 0.0006], 0.07)
near("三個域的精確光滑率", [sum(count(d, m) for d in range(n)) / 2**n for n, m in ((13, 4), (17, 5), (19, 6))], [0.176, 0.105, 0.110], 0.01)
check("因子基的大小", [sum(irreducible(d) for d in range(1, m + 1)) for m in (4, 5, 6)], [8, 14, 23])
# 次數 12：從小次數往上，暴力分解 4096 個
lead = [0] * 8192
for f in range(2, 8192):
    if lead[f] == 0:
        for k in range(1, 1 << max(0, 14 - f.bit_length())):
            v = 0
            for i in range(k.bit_length()):
                if k >> i & 1:
                    v ^= f << i
            if v < 8192:
                lead[v] = max(lead[v], f.bit_length() - 1)
brute = [sum(lead[f] <= m for f in range(4096, 8192)) for m in (3, 4, 6)]
check("次數 12：暴力分解、動態規劃", brute + [count(12, m) for m in (3, 4, 6)], [186, 457, 1489] * 2)
g, seen = 1, set()
for _ in range(31):
    seen.add(g)
    g = g << 1 ^ (37 if g & 16 else 0)
check("F_32：x 的階", [len(seen), g], [31, 1])

# §6.37 從公鑰到解出明文（n=1649 的玩具例子）
n, e, c = 1649, 5, pow(809, 5, 1649)
check("密文", c, 1519)
x, y = 41 * 43 % n, isqrt((41 * 41 % n) * (43 * 43 % n))
p, q = gcd(x - y, n), gcd(x + y, n)
check("平方差分解：x、y、兩個因數", [x, y, p, q], [114, 80, 17, 97])
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
check("φ(n)、私鑰、解出的明文", [phi, d, pow(c, d, n)], [1536, 1229, 809])
check("較小的私鑰：模 lcm(p-1,q-1)", [pow(e, -1, 96), pow(c, 77, n)], [77, 809])
true("1649 個明文全部能還原", all(pow(pow(m, e, n), d, n) == m for m in range(n)))
check("不分解，逐一加密 1649 個候選", [m for m in range(n) if pow(m, e, n) == c], [809])
done()
