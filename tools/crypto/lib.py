"""tools/crypto 各腳本共用：比對、質數、離散對數、橢圓曲線。只用標準庫。"""
import random
import sys
from math import gcd, isqrt

BAD = 0


def check(name, got, want, tol=0):
    """固定的例子：算出來的值要等於筆記的值（tol 是容許的絕對誤差）。"""
    global BAD
    g, w = (list(v) if isinstance(v, (list, tuple)) else [v] for v in (got, want))
    ok = len(g) == len(w) and all(a == b if a is None or b is None else abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    show = [float(f"{v:.6g}") if isinstance(v, float) else v for v in g]
    print("相符" if ok else "不符", name, show if len(show) < 12 else "", "" if ok else f"筆記寫 {want}")


def true(name, ok):
    global BAD
    BAD += not ok
    print("相符" if ok else "不符", name)


def near(name, got, note, tol):
    """隨機實驗：換一批樣本重做，看與筆記的值差多少倍（tol=0.2 表示容許 20%）。"""
    global BAD
    g, w = (list(v) if isinstance(v, (list, tuple)) else [v] for v in (got, note))
    ok = len(g) == len(w) and all(abs(a / b - 1) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相近" if ok else "不符", name, [float(f"{v:.4g}") for v in g], f"筆記 {w}")


def done():
    print("不符", BAD) if BAD else print("全部相符")
    sys.exit(bool(BAD))


def is_prime(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rand_prime(bits, rng=random):
    while True:
        p = rng.getrandbits(bits) | 1 << (bits - 1) | 1
        if is_prime(p):
            return p


def primes(limit):
    """小於 limit 的質數。"""
    s = bytearray([1]) * limit
    s[:2] = b"\0\0"
    for i in range(2, isqrt(limit) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, limit, i)))
    return [i for i in range(limit) if s[i]]


SMALL = primes(1 << 17)


def factor(n):
    """試除法；剩下的部分必須是質數。"""
    out = {}
    for p in SMALL:
        if p * p > n:
            break
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    if n > 1:
        assert is_prime(n), n
        out[n] = 1
    return out


def smooth(n, base):
    """n 對 base 的指數；分不乾淨就回傳 None。"""
    e = []
    for p in base:
        k = 0
        while n % p == 0:
            n //= p
            k += 1
        e.append(k)
    return e if n == 1 else None


def order(a, n, group):
    """a 在模 n 乘法群的階；group 是群的階的倍數。"""
    k = group
    for p in factor(group):
        while k % p == 0 and pow(a, k // p, n) == 1:
            k //= p
    return k


def primitive_root(p):
    f = factor(p - 1)
    return next(g for g in range(2, p) if all(pow(g, (p - 1) // q, p) != 1 for q in f))


def crt(mods, rems):
    x, m = 0, 1
    for n, r in zip(mods, rems):
        x += m * ((r - x) * pow(m, -1, n) % n)
        m *= n
    return x % m


class Mod:
    """質數模數的乘法群，g 的階是 n。"""
    e = 1

    def __init__(s, p, g, n):
        s.p, s.g, s.n = p, g, n

    def mul(s, a, b):
        return a * b % s.p

    def inv(s, a):
        return pow(a, -1, s.p)

    def pow(s, a, k):
        return pow(a, k, s.p)

    def part(s, a):
        return a % 3


class Curve:
    """y² = x³ + ax + b 模 p；None 是無窮遠點。公式沒有用到 b。"""
    e = None

    def __init__(s, p, a, b, g=None, n=None):
        s.p, s.a, s.b, s.g, s.n = p, a, b, g, n

    def mul(s, P, Q):
        if P is None or Q is None:
            return Q if P is None else P
        (x1, y1), (x2, y2), p = P, Q, s.p
        if x1 == x2:
            if (y1 + y2) % p == 0:
                return None
            t = (3 * x1 * x1 + s.a) * pow(2 * y1, -1, p)
        else:
            t = (y2 - y1) * pow(x2 - x1, -1, p)
        x = (t * t - x1 - x2) % p
        return x, (t * (x1 - x) - y1) % p

    def inv(s, P):
        return P and (P[0], -P[1] % s.p)

    def pow(s, P, k):
        R = None
        while k:
            if k & 1:
                R = s.mul(R, P)
            P = s.mul(P, P)
            k >>= 1
        return R

    def part(s, P):
        return P[0] % 3 if P else 0

    def points(s):
        root = {}
        for y in range(s.p):
            root.setdefault(y * y % s.p, []).append(y)
        return [None] + [(x, y) for x in range(s.p) for y in root.get((x**3 + s.a * x + s.b) % s.p, [])]

    def random_point(s, rng=random):
        """需要 p 除以 4 餘 3。"""
        while True:
            x = rng.randrange(s.p)
            r = (x**3 + s.a * x + s.b) % s.p
            y = pow(r, (s.p + 1) // 4, s.p)
            if y and y * y % s.p == r:
                return x, y


def bsgs(G, g, h, n, m=None):
    """解 g^x = h，g 的階是 n。回傳 (x, 步數)；m 是小步表的大小。"""
    m = m or isqrt(n) + 1
    table, c = {}, G.e
    for j in range(m):
        table.setdefault(c, j)
        c = G.mul(c, g)
    back, y = G.inv(G.pow(g, m)), h
    for i in range(n // m + 2):
        if y in table:
            return (i * m + table[y]) % n, m + i + 1
        y = G.mul(y, back)


def walk3(G, g, h, n):
    """三分支走法：平方、乘 g、乘 h。"""
    def step(t):
        x, a, b = t
        k = G.part(x)
        if k == 0:
            return G.mul(x, x), 2 * a % n, 2 * b % n
        return (G.mul(x, g), (a + 1) % n, b) if k == 1 else (G.mul(x, h), a, (b + 1) % n)
    return step


def rho(G, g, h, n, rng=random):
    """Pollard rho 加 Floyd，n 是質數。回傳 (x, 輪數)；每輪 3 次群運算。"""
    step, total = walk3(G, g, h, n), 0
    while True:
        a, b = rng.randrange(n), rng.randrange(n)
        slow = fast = (G.mul(G.pow(g, a), G.pow(h, b)), a, b)
        while True:
            slow, fast, total = step(slow), step(step(fast)), total + 1
            if slow[0] == fast[0]:
                break
        d = (fast[2] - slow[2]) % n
        if d:
            return (slow[1] - fast[1]) * pow(d, -1, n) % n, total


def subgroup(q, rng=random):
    """找質數 p = kq+1 與階為 q 的 g。"""
    k = 2
    while not is_prime(k * q + 1):
        k += 2
    p = k * q + 1
    g = 1
    while g == 1:
        g = pow(rng.randrange(2, p - 1), k, p)
    return Mod(p, g, q)


__all__ = [n for n in dir() if not n.startswith("_") and n not in ("sys", "BAD")]
