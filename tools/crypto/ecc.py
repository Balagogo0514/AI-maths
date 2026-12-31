"""重算 docs/Elliptic-Curve-Cryptography.md 的數字（只用標準庫，約 3 秒）。

用法：python3 tools/crypto/ecc.py
數字不符時以非 0 結束。耗時的量測（毫秒）因機器而異，沒有收進來。
"""
import hashlib
from itertools import product
from math import log, log2, pi, sqrt

from lib import *

rng = random.Random(1)

# §1 實數上的弦：y² = x³ + 7
(x1, y1), (x2, y2) = (-1, sqrt(6)), (2, sqrt(15))
t = (y2 - y1) / (x2 - x1)
x3 = t * t - x1 - x2
y3 = t * (x1 - x3) - y1
check("弦的斜率、P+Q、代回曲線", [t, x3, y3, y3**2 - x3**3 - 7], [0.4745, -0.7749, -2.5563, 0], 6e-5)

# §2 玩具曲線的群公理
E = Curve(17, 2, 2, (5, 1), 19)
S = E.points()
check("點數（含無窮遠點）", len(S), 19)
add = {(P, Q): E.mul(P, Q) for P, Q in product(S, S)}
true("封閉、交換律、反元素", all(v in S and v == add[Q, P] for (P, Q), v in add.items()) and all(add[P, E.inv(P)] is None for P in S))
true("結合律 6859 組", all(add[add[P, Q], R] == add[P, add[Q, R]] for P, Q, R in product(S, S, S)))
M = [E.pow(E.g, k) for k in range(20)]
true("G 生成全部 19 個元素", set(M[:19]) == set(S) and M[19] is None)

# §3 倍點再加點、secp256k1
true("13G 的中間結果", [M[1], M[3], M[6], M[13]] == [(5, 1), (10, 6), (16, 13), (16, 4)])
P256 = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
K = Curve(P256, 0, 7, (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
                       0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8), N)
kG = lambda k: K.pow(K.g, k)
true("secp256k1 的階是質數、N·G 是單位元", is_prime(N) and is_prime(P256) and kG(N) is None)
near("256 位元的 k：倍點加加點的平均次數", sum(256 + rng.getrandbits(256).bit_count() for _ in range(2000)) / 2000, 378, 0.03)

# §4 大步小步法
check("√階、階的一半", [isqrt(n) for n in (10627, 255149, 15964423)] + [n // 2 for n in (10627, 255149, 15964423)],
      [103, 505, 3995, 5313, 127574, 7982211])
near("BSGS 平均步數除以 √階", sum(bsgs(E, E.g, M[k], 19)[1] for k in range(19)) / 19 / sqrt(19), 1.7, 0.15)
check("模 29：小步表", [pow(2, j, 29) for j in range(6)], [1, 2, 4, 8, 16, 3])
check("模 29：大步", [22 * pow(2, -6 * i, 29) % 29 for i in range(5)], [22, 23, 28, 24, 4])
check("2^26 模 29", pow(2, 26, 29), 22)
true("玩具曲線的小步表", M[:5] == [None, (5, 1), (6, 3), (10, 6), (3, 1)])
back = E.inv(M[5])
true("玩具曲線的大步", [(16, 4), E.mul((16, 4), back), E.mul(E.mul((16, 4), back), back)] == [(16, 4), (13, 7), (10, 6)])
true("19 個 k 都解對", all(bsgs(E, E.g, M[k], 19)[0] == k for k in range(19)))

# 時間換記憶體：期望總步數是 t + N/(2t)；12 次平均的相對標準誤約 17%
big = 2**32
table = {2**8: 7488204, 2**10: 2449975, 2**12: 453921, 2**14: 146079, 2**16: 98854}
near("筆記的量測與公式的比", [v / (t + big / (2 * t)) for t, v in table.items()], [1] * 5, 0.35)
p = big + 15
true("2^32 後的第一個質數", is_prime(p) and not any(is_prime(q) for q in range(big + 1, p)))
G = Mod(p, primitive_root(p), p - 1)
got = []
for t in (2**14, 2**16):
    xs = [rng.randrange(p - 1) for _ in range(12)]
    res = [bsgs(G, G.g, pow(G.g, x, p), p - 1, t) for x in xs]
    true(f"表大小 {t}：12 次都解對", [r[0] for r in res] == xs)
    got.append(sum(r[1] for r in res) / 12)
near("表大小 2^14、2^16 的平均步數", got, [146079, 98854], 0.4)

# §4.2 rho 的小例子：起點只要指數對得上就行，把所有起點找一遍
G = Mod(426737, 144375, 179)
h = 310353
true("g 的階是 179、h = g^144", pow(G.g, 179, G.p) == 1 and pow(G.g, 144, G.p) == h)
step = walk3(G, G.g, h, 179)


def path(a, b):
    out = [(pow(G.g, a, G.p) * pow(h, b, G.p) % G.p, a, b)]
    for _ in range(21):
        out.append(step(out[-1]))
    return out


hits = [w for a in range(179) for b in range(179)
        for w in [path(a, b)] if w[7][1:] == (145, 51) and w[21][1:] == (48, 38)]
true("存在筆記那條路：第 7 與第 21 步同值，前 21 個都不同",
     any(w[7][0] == w[21][0] and len({v[0] for v in w[:21]}) == 21 for w in hits))
check("解出 x", (48 - 145) * pow(51 - 38, -1, 179) % 179, 144)


def first_repeat(q, runs):
    G = subgroup(q, rng)
    total = 0
    for _ in range(runs):
        step = walk3(G, G.g, pow(G.g, rng.randrange(1, q), G.p), q)
        a, b = rng.randrange(q), rng.randrange(q)
        s = (pow(G.g, a, G.p), a, 0)
        seen = set()
        while s[0] not in seen:
            seen.add(s[0])
            s = step(s)
        total += len(seen)
    return total / runs / sqrt(q)


near("第一次重複前的步數（除以 √q）", [first_repeat(43049, 300), first_repeat(936487, 300), first_repeat(8987653, 100)], [1.55, 1.55, 1.70], 0.2)
rows = []
for q in (857137, 16589411):
    G = subgroup(q, rng)
    r = b = 0
    for _ in range(30):
        x = rng.randrange(1, q)
        h = pow(G.g, x, G.p)
        (u, n1), (v, n2) = rho(G, G.g, h, q, rng), bsgs(G, G.g, h, q)
        assert u == v == x
        r, b = r + 3 * n1 / 30, b + n2 / 30
    rows += [r / sqrt(q), b / sqrt(q)]
near("rho、BSGS 的步數除以 √q（20、24 位元）", rows, [4.4, 1.5, 2.8, 1.6], 0.65)

# §5 ECDH、ECDSA、重複使用 nonce
a, b = rng.randrange(1, N), rng.randrange(1, N)
A, B = kG(a), kG(b)
true("ECDH 兩邊相同、(a+b)G = aG+bG", K.pow(B, a) == K.pow(A, b) and kG((a + b) % N) == K.mul(A, B))
H = lambda m: int.from_bytes(hashlib.sha256(m).digest(), "big")


def sign(m, d, k):
    r = kG(k)[0] % N
    return r, pow(k, -1, N) * (H(m) + r * d) % N


def verify(m, sig, Q):
    r, s = sig
    w = pow(s, -1, N)
    R = K.mul(kG(H(m) * w % N), K.pow(Q, r * w % N))
    return R is not None and R[0] % N == r


k = rng.randrange(1, N)
(r, s1), (_, s2) = sign(b"one", a, k), sign(b"two", a, k)
true("簽章通過、換訊息被拒", verify(b"one", (r, s1), A) and not verify(b"two", (r, s1), A))
kk = (H(b"one") - H(b"two")) * pow(s1 - s2, -1, N) % N
check("同一個 nonce：還原的私鑰與真的相差", (s1 * kk - H(b"one")) * pow(r, -1, N) % N - a, 0)

# §5.1 變形總覽：同一條曲線的三種寫法（模 101）
p = 101
ed_add = lambda P, Q: ((P[0] * Q[1] + P[1] * Q[0]) * pow(1 - 3 * P[0] * Q[0] * P[1] * Q[1], -1, p) % p,
                       (P[1] * Q[1] - P[0] * Q[0]) * pow(1 + 3 * P[0] * Q[0] * P[1] * Q[1], -1, p) % p)
Ed = [(x, y) for x in range(p) for y in range(p) if (x * x + y * y - 1 + 3 * x * x * y * y) % p == 0]
third = pow(3, -1, p)
W = Curve(p, 2 * third % p, 7 * pow(27, -1, p) % p)      # y² = x³ + 2x/3 + 7/27


def to_mont(P):
    x, y = P
    if x == 0:
        return None if y == 1 else (0, 0)
    u = (1 + y) * pow(1 - y, -1, p) % p
    return u, u * pow(x, -1, p) % p


to_w = lambda P: (lambda m: m and ((m[0] - third) % p, m[1]))(to_mont(P))
true("Edwards 點都落在 Montgomery 曲線 v² = u³ - u² + u", all((v * v - u**3 + u * u - u) % p == 0 for u, v in filter(None, map(to_mont, Ed))))
check("模 101：Edwards、Weierstrass 的點數", [len(Ed), len(W.points())], [120, 120])
true("對應是一對一，而且保持加法（全部點對）", set(map(to_w, Ed)) == set(W.points())
     and all(to_w(ed_add(P, Q)) == W.mul(to_w(P), to_w(Q)) for P, Q in product(Ed, Ed)))


def ladder(k, u, p, A):
    """Montgomery 梯子：只用 u 座標算 kP 的 u 座標；無窮遠點回傳 None。"""
    a, b, c, d = 1, 0, u, 1
    for bit in bin(k)[2:]:
        if bit == "1":
            a, b, c, d = c, d, a, b
        c, d = (a * c - b * d)**2 % p, u * (a * d - b * c)**2 % p
        a, b = (a * a - b * b)**2 % p, 4 * a * b * (a * a + A * a * b + b * b) % p
        if bit == "1":
            a, b, c, d = c, d, a, b
    return a * pow(b, -1, p) % p if b else None


ok = True
for P in Ed:
    m, R = to_mont(P), (0, 1)
    if m is None or m[0] == 0:
        continue
    for k in range(1, 40):
        R = ed_add(R, P)
        r = to_mont(R)
        ok &= ladder(k, m[0], p, -1) == (r and r[0])
true("只用 u 座標的梯子與完整加法一致", ok)
q25519 = 2**255 - 19
a, b = rng.randrange(2**254, 2**255) & -8, rng.randrange(2**254, 2**255) & -8
X = lambda k, u: ladder(k, u, q25519, 486662)
true("Curve25519：只傳 u 座標，兩邊算出同一個祕密", X(a, X(b, 9)) == X(b, X(a, 9)))
y = 4 * pow(5, -1, q25519) % q25519
check("Ed25519 基點 y = 4/5 換算成 u", (1 + y) * pow(1 - y, -1, q25519) % q25519, 9)

# 點 (0,0) 的階是 2，所以 Montgomery 曲線的點數是偶數；實際上都是 4 的倍數
p = 1009
sq = [0] * p
for v in range(p):
    sq[v * v % p] += 1
cnt = [1 + sum(sq[(x**3 + A * x * x + x) % p] for x in range(p)) for A in range(3, 60)]
check("模 1009 的 57 條 Montgomery 曲線：點數不是 4 的倍數的有幾條", [len(cnt), sum(c % 4 != 0 for c in cnt)], [57, 0])
n256 = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
nist = Curve(2**256 - 2**224 + 2**192 + 2**96 - 1, -3, 0, (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
                                                           0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5))
true("P-256 的階是質數（奇數），所以不能寫成 Montgomery 形式", is_prime(n256) and nist.pow(nist.g, n256) is None)

# Koblitz 型的捷徑：λG = (βx, y)
beta = next(v for v in (pow(c, (P256 - 1) // 3, P256) for c in range(2, 20)) if v != 1)
lam = next(v for v in (pow(c, (N - 1) // 3, N) for c in range(2, 20)) if v != 1)
true("secp256k1：λG 只要把 x 乘上 β", kG(lam) in [(b_ * K.g[0] % P256, K.g[1]) for b_ in (beta, beta * beta % P256)])


# ECIES：ECDH 得到金鑰，再做對稱加密（雜湊當金鑰流，只示範流程）
def ecies_key(P):
    return hashlib.sha256(P[0].to_bytes(32, "big")).digest()


def seal(m, Q):
    r = rng.randrange(1, N)
    key = ecies_key(K.pow(Q, r))
    c = bytes(u ^ v for u, v in zip(m, hashlib.sha256(key + b"enc").digest()))
    return kG(r), c, hashlib.sha256(key + b"mac" + c).digest()


def unseal(box, d):
    R, c, tag = box
    key = ecies_key(K.pow(R, d))
    if hashlib.sha256(key + b"mac" + c).digest() != tag:
        return None
    return bytes(u ^ v for u, v in zip(c, hashlib.sha256(key + b"enc").digest()))


d = rng.randrange(1, N)
box = seal(b"hello", kG(d))
true("ECIES：私鑰解得開、改過的密文與別把私鑰都被拒", unseal(box, d) == b"hello" and unseal((box[0], b"x" + box[1][1:], box[2]), d) is None and unseal(box, d + 1) is None)

# 配對：y² = x³ + x 模 p（p 除以 4 餘 3），點數 p+1；扭曲映射 (x, y) -> (-x, iy)
r = 1009
p = next(h * r - 1 for h in range(4, 4000, 4) if is_prime(h * r - 1))
S1 = Curve(p, 1, 0)
f2 = lambda a, b: ((a[0] * b[0] - a[1] * b[1]) % p, (a[0] * b[1] + a[1] * b[0]) % p)


def f2pow(a, k):
    out = (1, 0)
    while k:
        if k & 1:
            out = f2(out, a)
        a, k = f2(a, a), k >> 1
    return out


def pair(P, Q):
    """Tate 配對；垂直線的值在 F_p 裡，最後的次方會消掉，所以略過。"""
    if P is None or Q is None:
        return 1, 0
    f, T = (1, 0), P

    def line(A, B):
        if A is None or B is None or (A[0] == B[0] and (A[1] + B[1]) % p == 0):
            return 1, 0
        t = (3 * A[0]**2 + 1) * pow(2 * A[1], -1, p) if A == B else (B[1] - A[1]) * pow(B[0] - A[0], -1, p)
        return (-A[1] - t * (-Q[0] - A[0])) % p, Q[1]
    for bit in bin(r)[3:]:
        f, T = f2(f2(f, f), line(T, T)), S1.mul(T, T)
        if bit == "1":
            f, T = f2(f, line(T, P)), S1.mul(T, P)
    return f2pow(f, (p * p - 1) // r)


def sub_point():
    while True:
        P = S1.pow(S1.random_point(rng), (p + 1) // r)
        if P:
            return P


G1 = sub_point()
e = pair(G1, G1)
true("配對不是常數 1、階是 1009", e != (1, 0) and f2pow(e, r) == (1, 0))
true("e(aP, bP) = e(P, P)^(ab)：200 組", all(pair(S1.pow(G1, a), S1.pow(G1, b)) == f2pow(e, a * b) for a, b in [(rng.randrange(1, r), rng.randrange(1, r)) for _ in range(200)]))
sk, msg = [rng.randrange(1, r) for _ in range(100)], [sub_point() for _ in range(100)]
agg, right = None, (1, 0)
for s, h in zip(sk, msg):
    agg = S1.mul(agg, S1.pow(h, s))
    right = f2(right, pair(h, S1.pow(G1, s)))
true("100 個簽章加成一個點，一次驗證通過；換掉一個就失敗", pair(agg, G1) == right and pair(S1.mul(agg, msg[0]), G1) != right)
check("玩具配對的質數", p, 12107)

# §6 安全強度的算術
year = 365.25 * 86400
near("2^128、每秒 10^9／10^12／10^18 次要幾年", [2**128] + [2**128 / v / year for v in (1e9, 1e12, 1e18)], [3.4e38, 1.1e22, 1.1e19, 1.1e13], 0.03)
nfs = lambda bits: (64 / 9 * bits * log(2))**(1 / 3) * log(bits * log(2))**(2 / 3) / log(2)
check("數域篩的粗估（位元）", [round(nfs(b)) for b in (1024, 2048, 3072)], [87, 117, 139])

# §6.1 光滑數
check("最大質因數", [max(factor(n)) for n in (12, 100, 105, 91, 97)], [3, 5, 7, 13, 97])
check("7-光滑的個數：到 100、到 10000", [sum(smooth(n, (2, 3, 5, 7)) is not None for n in range(1, m + 1)) for m in (100, 10000)], [46, 338])
check("1649", [41**2 % 1649, 42**2 % 1649, 43**2 % 1649, 41 * 43 % 1649, gcd(114 - 80, 1649), gcd(114 + 80, 1649)], [32, 115, 200, 114, 17, 97])

# §6.2 看起來隨機，不等於沒有結構
Q31 = 2**31 - 1
C = Curve(Q31, 0, 7)
g = C.random_point(rng)
c, low = None, 0
for _ in range(20000):
    c = C.mul(c, g)
    low += c[0] < Q31 // 2
n = (2**30 + 3) * (2**31 - 1)
lowR = sum(pow(m, 65537, n) < n // 2 for m in range(2, 20002))
near("落在下半區的比例：kG、m^e", [low / 20000, lowR / 20000], [0.4962, 0.5034], 0.04)
frac = []
for B, T in ((100, 60000), (1000, 20000), (10000, 4000)):
    base = [q for q in SMALL if q < B]
    frac.append(sum(smooth(rng.randrange(2**29, 2**30), base) is not None for _ in range(T)) / T)
near("2^30 附近的光滑比例：B=100、1000、10000", frac, [0.0016, 0.0445, 0.1937], 0.35)
check("u = ln x / ln B", [30 * log(2) / log(B) for B in (30, 100, 1000, 10000)], [6.11, 4.52, 3.01, 2.26], 0.01)
pts = [(x, y) for x in range(1, 3000) for y in [pow(x**3 + 7, (Q31 + 1) // 4, Q31)] if (y * y - x**3 - 7) % Q31 == 0]
check("x 小於 3000 的點數", len(pts), 1528)
hit = 0
for _ in range(20000):
    s = C.mul(rng.choice(pts), rng.choice(pts))
    hit += s is not None and s[0] < 3000
check("兩個小點相加仍小的次數", hit, 0, 1)
near("隨機的期望", 3000 / Q31, 1.4e-6, 0.01)
p, q = 3571, 2999
true("n = 3571×2999：x^17 由兩邊決定", all(pow(x, 17, p * q) == crt((p, q), (pow(x, 17, p), pow(x, 17, q))) for x in range(0, p * q, 997)))
done()
