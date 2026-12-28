"""質數理論筆記的數字：質數計數、特殊質數、孿生質數、RSA、Diffie–Hellman、橢圓曲線、Shor 的後處理。
都是玩具大小或固定種子的抽樣，不是安全性證明；不要拿這裡的程式做真的加密。
需要 numpy、sympy、mpmath；有裝 cryptography 時會多檢查填充與 ECDH。
用法： python3 tools/basics/primes.py [--json 輸出檔] [--time]
--time 另外印出這台機器上的耗時，只供參考，不列入比對。
"""
import json, math, random, statistics, sys, time
import numpy as np
from sympy import factorint, isprime, primitive_root, totient
from sympy.ntheory.modular import crt

bad = 0
out = {}


def check(name, got, want, tol=0):
    global bad
    ok = got == want if not tol else bool(np.all(np.abs(np.array(got, float) - np.array(want, float)) <= tol))
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


def randprime(a, b):
    """[a, b) 裡的隨機質數；sympy 的同名函式不受 random.seed 控制，所以自己寫"""
    while True:
        p = random.randrange(a, b)
        if isprime(p):
            return p


def sieve(n):
    s = np.ones(n + 1, bool)
    s[:2] = False
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = False
    return s


def prime_count(n):
    """Lucy 的方法：不必列出全部質數"""
    r = math.isqrt(n)
    v = [n // i for i in range(1, r + 1)]
    v += range(v[-1] - 1, 0, -1)
    c = {x: x - 1 for x in v}
    for p in range(2, r + 1):
        if c[p] > c[p - 1]:
            for x in v:
                if x < p * p:
                    break
                c[x] -= c[x // p] - c[p - 1]
    return c[n]


def distribution():
    from mpmath import li
    n = [10**k for k in (3, 6, 9)]
    check("質數個數", [prime_count(x) for x in n], [168, 78498, 50847534])
    check("x / ln x", [round(x / math.log(x)) for x in n], [145, 72382, 48254942])
    check("Li(x)，從 2 開始積分", [round(float(li(x) - li(2))) for x in n], [177, 78627, 50849234])
    s = sieve(10**7)
    P = np.flatnonzero(s)
    check("(n, 2n) 內沒有質數的 n（到 100 萬）", [x for x in range(1, 10**6 + 1) if np.searchsorted(P, 2 * x) == np.searchsorted(P, x, "right")], [1])
    check("30031 的分解", factorint(30031), {59: 1, 509: 1})
    check("n²+n+41 連續幾個質數", next(k for k in range(99) if not isprime(k * k + k + 41)), 40)
    check("561：對所有互質底數都通過費馬測試，卻是合數", [all(pow(a, 560, 561) == 1 for a in range(1, 561) if math.gcd(a, 561) == 1), isprime(561)], [True, False])
    check("費馬數 k = 0 到 5 是不是質數", [isprime(2**2**k + 1) for k in range(6)], [True] * 5 + [False])
    check("6 與 44 的互質餘數個數", [int(totient(6)), int(totient(44))], [2, 20])
    check("已知最大孿生質數的位數", math.floor(math.log10(2996863034895) + 1290000 * math.log10(2)) + 1, 388342)
    t = P[:-1][np.diff(P) == 2]
    C2 = float(np.prod(1 - 1 / (P[1:].astype(float) - 1)**2))
    x = np.arange(2, 10**7 + 1)
    check("孿生質數常數", round(C2, 4), .6602)
    check("1000 萬以內的孿生質數對數、預測值", [len(t), round(2 * C2 * float(np.trapezoid(1 / np.log(x)**2, x)))], [58980, 58754])


def rsa():
    p, q, e = 61, 53, 17
    n, f = p * q, (p - 1) * (q - 1)
    d, lam = pow(e, -1, f), math.lcm(p - 1, q - 1)
    d2 = pow(e, -1, lam)
    check("n、φ、d、λ、d'", [n, f, d, lam, d2], [3233, 3120, 2753, 780, 413])
    check("e·d 是幾圈多 1", [e * d, divmod(e * d, f)], [46801, (15, 1)])
    check("65 加密、解密", [pow(65, e, n), pow(2790, d, n)], [2790, 65])
    check("每個 m 都還原（兩把私鑰）；與 n 不互質的個數", [all(pow(m, e * k, n) == m for k in (d, d2) for m in range(n)), sum(math.gcd(m, n) > 1 for m in range(n))], [True, 113])
    s = n - f + 1
    r = math.isqrt(s * s - 4 * n)
    check("知道 φ 就解出 p、q", [s, (s + r) // 2, (s - r) // 2], [114, 61, 53])
    k = e * d - 1
    while k % 2 == 0:
        k //= 2
    for g in range(2, 100):             # 換底數，直到平方根不是 ±1
        x = pow(g, k, n)
        while pow(x, 2, n) != 1:
            x = x * x % n
        if x not in (1, n - 1):
            break
    check("知道 d 就找到 1 的另一個平方根，得到因數", sorted((math.gcd(x - 1, n), math.gcd(x + 1, n))), [53, 61])
    r = []
    for n_, a in ((15, 7), (21, 2), (3233, 3)):
        o = next(k for k in range(1, n_) if pow(a, k, n_) == 1)
        r.append([o] + sorted(math.gcd(pow(a, o // 2) + s, n_) for s in (-1, 1)))
    check("由階得到因數（n = 15、21、3233）", r, [[4, 3, 5], [6, 3, 7], [260, 53, 61]])
    random.seed(1)
    P, Q = (randprime(2**1023, 2**1024) for _ in range(2))
    while P % 3 != 2:
        P = randprime(2**1023, 2**1024)
    while Q % 3 != 2:
        Q = randprime(2**1023, 2**1024)
    N, E = P * Q, 65537
    D = pow(E, -1, (P - 1) * (Q - 1))
    m1, m2, M = random.randrange(10**6), random.randrange(10**6), random.randrange(N)
    en = lambda m: pow(m, E, N)
    sg = lambda m: pow(m, D, N)
    short = int.from_bytes(b"attack at dawn", "big")
    c, lo, hi = pow(short, 3, N), 0, 1 << 200
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (mid + 1, hi) if mid**3 < c else (lo, mid)
    check("2048 位元：還原、密文相乘、簽章相乘、e=3 開立方根", [sg(en(M)) == M, en(m1) * en(m2) % N == en(m1 * m2), pow(sg(m1) * sg(m2), E, N) == m1 * m2, lo == short, short.bit_length()], [True] * 4 + [111])
    try:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding, rsa as R
    except ImportError:
        return print("略過  沒有 cryptography，填充與 ECDH 沒檢查")
    key = R.generate_private_key(65537, 2048)
    pub, h = key.public_key(), hashes.SHA256()
    o = padding.OAEP(padding.MGF1(h), h, None)

    def works(g):
        try:
            g()
            return True
        except Exception:
            return False

    a, b = pub.encrypt(b"hi", o), pub.encrypt(b"hi", o)
    check("OAEP：兩次密文不同、都能解、190 與 191 位元組", [a != b, key.decrypt(a, o) == key.decrypt(b, o) == b"hi", works(lambda: pub.encrypt(b"x" * 190, o)), works(lambda: pub.encrypt(b"x" * 191, o))], [True, True, True, False])
    s = padding.PSS(padding.MGF1(h), 32)
    a, b = key.sign(b"msg", s, h), key.sign(b"msg", s, h)
    check("PSS：原訊息、竄改後、兩次簽章不同", [works(lambda: pub.verify(a, b"msg", s, h)), works(lambda: pub.verify(a, b"msh", s, h)), a != b], [True, False, True])


def rho(n, r):
    while True:
        c, x, d, k = r.randrange(1, n), r.randrange(n), 1, 0
        y = x
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(x - y, n)
            k += 1
        if d != n:
            return k


def factoring():
    r = random.Random(3)
    random.seed(3)
    m = []
    for b in (24, 32, 40, 48):
        k = []
        while len(k) < 101:
            p, q = (randprime(2**(b // 2 - 1), 2**(b // 2)) for _ in range(2))
            if p != q:
                k.append(rho(p * q, r))
        m.append(int(statistics.median(k)))
    check("Pollard rho 分解 24、32、40、48 位元的步數（各 101 個，中位數）", m, [33, 160, 572, 2170])
    out["rho"] = m


def bsgs(op, times, inv, one, g, h, n):
    """大步小步法；回傳 (指數, 步數)"""
    m = math.isqrt(n) + 1
    tab, c = {}, one
    for j in range(m):
        tab[c] = j
        c = op(c, g)
    back, y = inv(times(m, g)), h
    for i in range(m + 1):
        if y in tab:
            return (i * m + tab[y]) % n, m + i + 1
        y = op(y, back)


def pohlig(op, times, inv, g, h, n):
    res, mod, k = [], [], 0
    for q, e in factorint(n).items():
        gq, x = times(n // q, g), 0
        for i in range(e):
            t = times(n // q**(i + 1), op(h, inv(times(x, g))))
            for d in range(q):
                k += 1
                if times(d, gq) == t:
                    x += d * q**i
                    break
        res.append(x)
        mod.append(q**e)
    return int(crt(mod, res)[0]), k


modp = lambda p: (lambda u, v: u * v % p, lambda k, u: pow(u, k, p), lambda u: pow(u, -1, p))


def curve(p, a):
    def add(P, Q):
        if P is None or Q is None:
            return Q if P is None else P
        if P[0] == Q[0] and (P[1] + Q[1]) % p == 0:
            return None
        l = ((3 * P[0]**2 + a) * pow(2 * P[1], -1, p) if P == Q else (Q[1] - P[1]) * pow(Q[0] - P[0], -1, p)) % p
        x = (l * l - P[0] - Q[0]) % p
        return x, (l * (P[0] - x) - P[1]) % p

    def mul(k, P):
        R = None
        while k:
            if k & 1:
                R = add(R, P)
            P = add(P, P)
            k >>= 1
        return R

    return add, mul, lambda P: P and (P[0], -P[1] % p)


def count(p, a, b):
    x = np.arange(p, dtype=np.int64)
    sq = np.bincount(x * x % p, minlength=p)
    return 1 + int(sq[(x * x % p * x + a * x + b) % p].sum())


def point(p, a, b, r):
    while True:
        x = r.randrange(p)
        z = (x**3 + a * x + b) % p
        if z and pow(z, (p - 1) // 2, p) == 1:
            return x, pow(z, (p + 1) // 4, p) if p % 4 == 3 else next(y for y in range(p) if y * y % p == z)


def dlog():
    p, g, a, b = 23, 5, 6, 15
    A, B = pow(g, a, p), pow(g, b, p)
    check("DH 小例子 A、B、雙方的祕密", [A, B, pow(B, a, p), pow(A, b, p)], [8, 19, 2, 2])
    seq = [pow(g, x, p) for x in range(1, 23)]
    check("5 的冪把 1 到 22 各走一次", sorted(seq) == list(range(1, 23)), True)
    out["seq"] = seq
    random.seed(7)
    F, T = [], []
    for bits in (16, 20, 24, 28):
        p = randprime(2**(bits - 1), 2**bits)
        g, f, t = primitive_root(p), [], []
        for _ in range(12):
            x = random.randrange(1, p - 1)
            y, k = bsgs(*modp(p), 1, g, pow(g, x, p), p - 1)
            assert y == x
            f.append(x)                 # 暴力法從 g¹ 試起，剛好試 x 次
            t.append(k)
        F.append(round(statistics.mean(f)))
        T.append(round(statistics.mean(t)))
    check("暴力法平均步數，16 到 28 位元", F, [28731, 490259, 8177568, 99756423])
    check("大步小步法平均步數", T, [364, 1492, 6037, 20834])
    out["dlog"] = [F, T]


def elliptic():
    add, mul, neg = curve(17, 2)
    G = (5, 1)
    pts = {(x, y) for x in range(17) for y in range(17) if (y * y - x**3 - 2 * x - 2) % 17 == 0}
    M = [mul(k, G) for k in range(1, 20)]
    check("玩具曲線：點數、G 走遍全部、19G 是無窮遠點", [len(pts), set(M[:-1]) == pts, M[-1]], [18, True, None])
    check("(i+j)G = iG + jG", all(mul(i + j, G) == add(mul(i, G), mul(j, G)) for i in range(19) for j in range(19)), True)
    check("玩具 ECDH", [mul(7, G), mul(11, G), mul(7, mul(11, G)), mul(11, mul(7, G))], [(0, 6), (13, 10), (5, 1), (5, 1)])
    out["pts"] = M[:-1]
    r = random.Random(5)
    q = 1000003
    g, x = primitive_root(q), r.randrange(q - 1)
    y, k = bsgs(*modp(q), 1, g, pow(g, x, q), q - 1)
    steps = [[k, math.isqrt(q - 1)]]
    ok = x == y
    p = 1009
    r = random.Random(5)
    a, b = r.randrange(p), r.randrange(p)
    n = count(p, a, b)
    c = curve(p, a)
    P = point(p, a, b, r)
    o = next(d for d in range(1, n + 1) if n % d == 0 and c[1](d, P) is None)
    x = r.randrange(1, o)
    y, k = bsgs(*c, None, P, c[1](x, P), o)
    ok &= x == y
    steps.append([k, math.isqrt(o)])
    check("大步小步法：曲線上點的階、兩邊都解對", [o, ok], [524, True])
    p = 9189181
    g, x = primitive_root(p), r.randrange(p - 1)
    y, k = pohlig(*modp(p), g, pow(g, x, p), p - 1)
    check("9189181−1 的最大質因數", max(factorint(p - 1)), 17)
    ok = x == y
    steps.append([k, math.isqrt(p - 1)])
    from sympy import primerange
    r, hit = random.Random(11), None
    for p in primerange(1000, 3000):
        for _ in range(40):
            a, b = r.randrange(p), r.randrange(p)
            if (4 * a**3 + 27 * b * b) % p and max(factorint(count(p, a, b))) <= 7:
                hit = p, a, b
                break
        if hit:
            break
    n, c = count(*hit), curve(p, a)
    P = point(*hit, r)
    o = next(d for d in range(1, n + 1) if n % d == 0 and c[1](d, P) is None)
    x = r.randrange(1, o)
    y, k = pohlig(*c, P, c[1](x, P), o)
    ok &= x == y
    steps.append([k, math.isqrt(o)])
    check("Pohlig–Hellman：曲線上點的階、分解、都解對", [o, factorint(o), ok], [486, {2: 1, 3: 5}, True])
    check("步數與 √n：模 p、曲線、模 p 拆小、曲線拆小", steps, [[1654, 1000], [40, 22], [47, 3031], [11, 22]])
    out["steps"] = steps
    r = random.Random(3)
    random.seed(3)
    H = []
    while len(H) < 300:
        p, a, b = randprime(100, 3000), r.randrange(100), r.randrange(100)
        if (4 * a**3 + 27 * b * b) % p:
            H.append([p, count(p, a, b) - p - 1])
    check("300 條小曲線都在 Hasse 界內", all(d * d <= 4 * p for p, d in H), True)
    out["hasse"] = H
    ratio, ok = [], True
    for bits in (16, 20, 24, 28, 32, 36):
        while True:
            p = randprime(2**(bits - 1), 2**bits)
            a, b = r.randrange(p), r.randrange(p)
            if p % 4 == 3 and (4 * a**3 + 27 * b * b) % p:
                break
        c, P = curve(p, a), point(p, a, b, r)
        x = r.randrange(2, p // 2)
        Q = c[1](x, P)
        n = p + 2 * math.isqrt(p) + 4       # 不知道階，用上界
        y, k = bsgs(*c, None, P, Q, n)
        ok &= c[1](y, P) == Q
        ratio.append(round(k / math.sqrt(p), 2))
    check("16 到 36 位元的曲線都解出；步數除以 √p 的最小、最大", [ok, min(ratio), max(ratio)], [True, 1.02, 1.49])
    R = random.Random(9)
    ops = []
    for bits in (2048, 256):
        k = R.getrandbits(bits) | 1 << bits - 1
        ops.append([bits - 1, bin(k).count("1") - 1])
    check("平方與乘法、倍點與加點的次數", ops, [[2047, 1020], [255, 135]])
    ln = lambda b: b * math.log(2)
    nfs = lambda b: (64 / 9)**(1 / 3) * ln(b)**(1 / 3) * math.log(ln(b))**(2 / 3) / math.log(2)
    check("數域篩主項，1024、2048、3072 位元", [round(nfs(b)) for b in (1024, 2048, 3072)], [87, 117, 139])
    P, N = 2**256 - 2**32 - 977, 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798, 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
    _, m, _ = curve(P, 0)
    s, t = R.randrange(1, N), R.randrange(1, N)
    z = m(s, m(t, G))
    check("secp256k1 的 ECDH 兩邊相同", z == m(t, m(s, G)), True)
    try:
        from cryptography.hazmat.primitives.asymmetric import ec
        k1, k2 = (ec.derive_private_key(v, ec.SECP256K1()) for v in (s, t))
        check("　與 cryptography 的結果相同", int.from_bytes(k1.exchange(ec.ECDH(), k2.public_key()), "big") == z[0], True)
    except ImportError:
        pass
    u = R.randrange(1, N)
    check("secp256k1 大小的 Shor 後處理", s * u * pow(u, -1, N) % N == s, True)


def shor():
    n, k = 19, 7
    _, mul, _ = curve(17, 2)
    G = (5, 1)
    f = [[mul((a + k * b) % n, G) for b in range(n)] for a in range(n)]
    P = np.zeros((n, n))
    for v in {x for r in f for x in r}:     # 量測 f 的每個結果
        s = np.array([[x == v for x in r] for r in f], float) / n
        P += abs(np.fft.fft2(s) / n)**2
    line = [(u, k * u % n) for u in range(n)]
    check("量測機率：落在 v = 7u 上的總和、每格、其他格最大", [round(float(sum(P[c] for c in line)), 9), round(float(P[1, 7]), 4), round(float(max(P[u, v] for u in range(n) for v in range(n) if (u, v) not in line)), 9)], [1.0, .0526, 0.0])
    r = np.random.default_rng(1)
    u, v = np.divmod(r.choice(n * n, 1000, p=P.ravel() / P.sum()), n)
    check("1000 次量測：u = 0 的次數、其餘都還原 k", [int((u == 0).sum()), all(int(y) * pow(int(x), -1, n) % n == k for x, y in zip(u, v) if x)], [49, True])
    check("邏輯量子位元：ECC 256、RSA 2048（公式為記憶）", [9 * 256 + 2 * 8 + 10, 2 * 2048 + 3], [2330, 4099])


def timing():
    def ms(g, n):
        g()
        t = time.perf_counter()
        for _ in range(n):
            g()
        return (time.perf_counter() - t) / n * 1e3

    random.seed(1)
    P, Q = (randprime(2**1023, 2**1024) for _ in range(2))
    N = P * Q
    D = pow(65537, -1, (P - 1) * (Q - 1))
    m = random.randrange(N)
    dp, dq = D % (P - 1), D % (Q - 1)
    print("耗時  1024 位元相乘 %.2f 微秒；判定質數 %.1f 毫秒" % (ms(lambda: P * Q, 2000) * 1e3, ms(lambda: isprime(P), 10)))
    print("耗時  RSA-2048 加密 %.2f、解密 %.1f、CRT 解密 %.1f 毫秒" % (ms(lambda: pow(m, 65537, N), 50), ms(lambda: pow(m, D, N), 20), ms(lambda: (pow(m, dp, P), pow(m, dq, Q)), 20)))
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec, ed25519, padding, rsa as R
    h = hashes.SHA256()
    for b in (2048, 3072, 4096):
        k = R.generate_private_key(65537, b)
        s = k.sign(b"m", padding.PKCS1v15(), h)
        print("耗時  RSA-%d 簽 %.3f 驗 %.3f，%d 位元組" % (b, ms(lambda: k.sign(b"m", padding.PKCS1v15(), h), 30), ms(lambda: k.public_key().verify(s, b"m", padding.PKCS1v15(), h), 100), len(s)))
    for c in (ec.SECP256R1, ec.SECP256K1, ec.SECP384R1, ec.SECP521R1):
        k = ec.generate_private_key(c())
        s = k.sign(b"m", ec.ECDSA(h))
        print("耗時  ECDSA %s 簽 %.3f 驗 %.3f，%d 位元組" % (c.name, ms(lambda: k.sign(b"m", ec.ECDSA(h)), 100), ms(lambda: k.public_key().verify(s, b"m", ec.ECDSA(h)), 100), len(s)))
    k = ed25519.Ed25519PrivateKey.generate()
    s = k.sign(b"m")
    print("耗時  Ed25519 簽 %.3f 驗 %.3f，%d 位元組" % (ms(lambda: k.sign(b"m"), 200), ms(lambda: k.public_key().verify(s, b"m"), 200), len(s)))


if __name__ == "__main__":
    for g in (distribution, rsa, factoring, dlog, elliptic, shor):
        g()
    if "--time" in sys.argv:
        timing()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
