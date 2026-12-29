"""舊筆記第七批的檢查：深度學習演化史，群論四篇（群論、環域模、伽羅瓦理論、統一範例）。
需要 numpy、sympy。用法： python3 tools/basics/check7.py [--json 輸出檔]
"""
import itertools, json, math, multiprocessing, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from collections import Counter
from math import gcd
import numpy as np

bad = 0
out = {}


def check(name, got, want, tol=0):
    global bad
    ok = abs(got - want) <= tol if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


# ---------- 深度學習演化史 ----------
def perceptron():
    X = np.array([[0, 0, 1], [0, 1, 1], [1, 0, 1], [1, 1, 1]])

    def run(y, epochs=1000):
        w = np.zeros(3)
        for e in range(epochs):
            wrong = 0
            for x, t in zip(X, y):
                p = int(w @ x > 0)
                w += (t - p) * x
                wrong += p != t
            if not wrong:
                return e + 1
        return None

    check("感知機學 AND：第幾輪開始全對", run([0, 0, 0, 1]), 6)
    check("感知機學 XOR：1000 輪都學不會", run([0, 1, 1, 0]), None)
    h = np.stack([X[:, 0] + X[:, 1] > 0, X[:, 0] + X[:, 1] > 1], 1).astype(int)
    check("加兩個隱藏神經元就能算 XOR", ((h @ [1, -1]) > 0).astype(int).tolist(), [0, 1, 1, 0])


def depth():
    """同一組隨機權重，比較有無殘差時傳回最底層的梯度。"""
    n, L = 128, 50

    def grads(res, gain, seed):
        r = np.random.default_rng(seed)
        W = [r.normal(size=(n, n)) * gain * math.sqrt(2 / n) for _ in range(L)]
        x = r.normal(size=n)
        ms = []
        for w in W:
            z = w @ x
            ms.append(z > 0)
            x = np.maximum(z, 0) + (x if res else 0)
        g = r.normal(size=n)
        g /= np.linalg.norm(g)
        G = [1.0]
        for w, m in zip(W[::-1], ms[::-1]):
            g = w.T @ (g * m) + (g if res else 0)
            G.append(float(np.linalg.norm(g)))
        return G

    med = lambda res, gain: np.median([grads(res, gain, s) for s in range(20)], 0)
    a, b, c = med(False, .7), med(True, .7), med(True, .1)
    print("      50 層後的梯度長度：普通 %.2g，殘差 %.3g，殘差且 F 縮小 %.3g" % (a[-1], b[-1], c[-1]))
    check("普通網路 50 層後梯度小於 1e-6", bool(a[-1] < 1e-6), True)
    check("殘差網路不消失，但會變大", bool(b[-1] > 1e3), True)
    check("把 F 縮小後維持在 1 附近", bool(.5 < c[-1] < 3), True)
    out["depth"] = dict(plain=a.tolist(), res=b.tolist(), small=c.tolist())


def rnn():
    n, T = 64, 60

    def run(rho, seed):
        r = np.random.default_rng(seed)
        W = r.normal(size=(n, n)) / math.sqrt(n) * rho
        h = r.normal(size=n)
        D = []
        for _ in range(T):
            h = np.tanh(W @ h + .1 * r.normal(size=n))
            D.append(1 - h**2)
        g = r.normal(size=n)
        g /= np.linalg.norm(g)
        G = [1.0]
        for d in D[::-1]:
            g = W.T @ (g * d)
            G.append(float(np.linalg.norm(g)))
        return G

    res = {k: np.median([run(k, s) for s in range(20)], 0) for k in (.8, 1.0, 3.0)}
    lstm = .98 ** np.arange(T + 1)
    print("      往回 60 步的梯度長度：", {k: float("%.3g" % v[-1]) for k, v in res.items()}, "LSTM 遺忘門 0.98：%.3g" % lstm[-1])
    check("權重小：往回 60 步剩不到 1e-5", bool(res[.8][-1] < 1e-5), True)
    check("權重大（3.0）：爆炸", bool(res[3.0][-1] > 1e3), True)
    check("LSTM 遺忘門 0.98 的細胞路徑", float(lstm[-1]), 0.298, .0005)
    out["rnn"] = {str(k): v.tolist() for k, v in res.items()} | {"lstm": lstm.tolist()}


def attention():
    r = np.random.default_rng(0)
    n, d = 6, 8
    X = r.normal(size=(n, d))
    Wq, Wk, Wv = r.normal(size=(3, d, d))

    def att(X, mask=False):
        S = X @ Wq @ (X @ Wk).T / math.sqrt(d)
        if mask:
            S = np.where(np.tril(np.ones((n, n))) > 0, S, -np.inf)
        A = np.exp(S - S.max(1, keepdims=True))
        return A / A.sum(1, keepdims=True) @ X @ Wv

    p = np.array([1, 0, 2, 3, 4, 5])
    check("交換兩個 token：輸出也跟著交換（等變，不是不變）", bool(np.allclose(att(X[p]), att(X)[p])), True)
    check("　輸出本身並不相同", bool(np.allclose(att(X[p]), att(X))), False)
    check("　加上因果遮罩就不再等變", bool(np.allclose(att(X[p], True), att(X, True)[p])), False)
    pe = np.array([[math.sin(i / 100 ** (j / d)) if j % 2 == 0 else math.cos(i / 100 ** ((j - 1) / d)) for j in range(d)] for i in range(n)])
    check("　加上位置編碼也不再等變", bool(np.allclose(att(X[p] + pe), att(X + pe)[p])), False)

    q, k = r.normal(size=(2, 8))
    th = 10000 ** (-np.arange(4) / 4)
    rot = lambda v, m: (v[:4] + 1j * v[4:]) * np.exp(1j * m * th)
    ip = lambda a, b: float((rot(q, a) * np.conj(rot(k, b))).real.sum())
    check("RoPE 內積只看位置差：(7,3) 與 (107,103)", ip(7, 3), ip(107, 103), 1e-9)


def sizes():
    # LLaMA-3 8B
    d, ff, L, V = 4096, 14336, 32, 128256
    ffn = 3 * d * ff * L
    mha = (d * d * 2 + 2 * d * (d // 4)) * L
    emb = 2 * V * d
    tot = ffn + mha + emb + (2 * L + 1) * d
    check("LLaMA-3 8B 總參數（十億）", round(tot / 1e9, 2), 8.03)
    check("　FFN、注意力、嵌入（十億）", [round(v / 1e9, 2) for v in (ffn, mha, emb)], [5.64, 1.34, 1.05])
    check("　占比（%）", [round(v / tot * 100) for v in (ffn, mha, emb)], [70, 17, 13])
    kv = lambda heads: 2 * 80 * heads * 128 * 2
    check("LLaMA-3 70B 的 KV cache 每 token（KB，8 組 KV）", kv(8) / 1024, 320.0)
    check("　若 64 頭各有一組（MB）", kv(64) / 1024**2, 2.5)
    check("　32K token（GB）", [round(kv(h) * 32768 / 2**30, 1) for h in (8, 64)], [10.0, 80.0])
    check("單頭 10 萬 token 的注意力矩陣（GB，16 位元）", 1e5**2 * 2 / 1e9, 20.0)
    # ZeRO：混合精度 Adam，每參數 2（權重）+2（梯度）+12（優化器）byte
    z = lambda N: [round(16 / v, 1) for v in (4 + 12 / N, 2 + 14 / N, 16 / N)]
    check("ZeRO 1/2/3 在 8 張卡省幾倍", z(8), [2.9, 4.3, 8.0])
    check("ZeRO 1/2/3 在 64 張卡省幾倍", z(64), [3.8, 7.2, 64.0])
    check("70B 全量微調（GB，每參數 16 byte）", 70 * 16, 1120)
    check("70B 的 4-bit 權重（GB）", 70 * .5, 35.0)
    check("雙重量化省 0.37 bit／參數，70B 省（GB）", round(70 * .37 / 8, 1), 3.2)
    check("LoRA r=16 的參數比例（%）", round(2 * 4096 * 16 / 4096**2 * 100, 2), .78)
    check("GRU 比 LSTM 少的參數比例", 1 - 3 / 4, .25)
    check("8 選 2 的組合數", math.comb(8, 2), 28)
    g = [.42, .31]
    check("MoE 例子的重新歸一化", [round(v / sum(g), 3) for v in g], [.575, .425])

    # Chinchilla：固定 C=6ND，找擬合公式的最低點
    loss = lambda N, D: 1.69 + 406.4 / N**.34 + 410.7 / D**.28
    C = 6 * 70e9 * 1.4e12
    N = np.geomspace(1e9, 1e12, 200001)
    i = int(np.argmin(loss(N, C / 6 / N)))
    print("      Chinchilla 算力下，公式最低點 N = %.1fB、D = %.2fT、D/N = %.0f" % (N[i] / 1e9, C / 6 / N[i] / 1e12, C / 6 / N[i] ** 2))
    check("擬合公式的最佳 D/N（不是 20）", round(C / 6 / N[i] ** 2), 93)
    check("　70B/1.4T 與最低點的損失差", round(float(loss(70e9, 1.4e12) - loss(N, C / 6 / N)[i]), 3), .007, .0005)
    check("LLaMA-3 8B、GPT-3、Gopher 的 D/N", [round(a, 1) for a in (15e12 / 8e9, 300 / 175, 300 / 280)], [1875.0, 1.7, 1.1])


# ---------- 群 ----------
mul = lambda a, b: tuple(a[i] for i in b)  # 先做 b 再做 a
inv = lambda a: tuple(sorted(range(len(a)), key=a.__getitem__))


def cyc(n, *cs):
    p = list(range(n))
    for c in cs:
        for a, b in zip(c, c[1:] + c[:1]):
            p[a - 1] = b - 1
    return tuple(p)


def ctype(p):
    seen, t = set(), []
    for i in range(len(p)):
        k = 0
        while i not in seen:
            seen.add(i)
            i = p[i]
            k += 1
        if k:
            t.append(k)
    return tuple(sorted(t, reverse=True))


def gen(gs):
    e = tuple(range(len(gs[0])))
    G, st = {e}, [e]
    while st:
        a = st.pop()
        for g in gs:
            b = mul(a, g)
            if b not in G:
                G.add(b)
                st.append(b)
    return frozenset(G)


def classes(G):
    left, cl = set(G), []
    while left:
        x = next(iter(left))
        c = {mul(mul(g, x), inv(g)) for g in G}
        cl.append(c)
        left -= c
    return cl


def subgroups(G):
    S = {gen([g]) for g in G}
    new = S
    while new:
        new = {gen(list(H) + [g]) for H in new for g in G if g not in H} - S
        S |= new
    return S


def derived(G):
    n = 0
    while len(G) > 1:
        H = gen([mul(mul(a, b), mul(inv(a), inv(b))) for a in G for b in G])
        if len(H) == len(G):
            return False
        G, n = H, n + 1
    return True


def groups():
    S4 = gen([cyc(4, (1, 2)), cyc(4, (1, 2, 3, 4))])
    A4 = gen([cyc(4, (1, 2, 3)), cyc(4, (2, 3, 4))])
    S5 = gen([cyc(5, (1, 2)), cyc(5, (1, 2, 3, 4, 5))])
    A5 = frozenset(p for p in S5 if sum(k - 1 for k in ctype(p)) % 2 == 0)
    check("A4 的子群大小（沒有 6）", sorted({len(H) for H in subgroups(A4)}), [1, 2, 3, 4, 12])
    check("S3、S4、S5 可解？", [derived(gen([cyc(3, (1, 2)), cyc(3, (1, 2, 3))])), derived(S4), derived(S5)], [True, True, False])
    sz = sorted(len(c) for c in classes(A5))
    check("A5 共軛類大小", sz, [1, 12, 12, 15, 20])
    ok = sorted({1 + sum(s) for k in range(5) for s in itertools.combinations([12, 12, 15, 20], k) if 60 % (1 + sum(s)) == 0})
    check("A5 能湊成正規子群的大小", ok, [1, 60])
    # 定理 22.8 的四種情形
    com = lambda s, d: mul(mul(s, d), mul(inv(s), inv(d)))
    check("情形 1", com(cyc(6, (1, 2, 3, 4, 5)), cyc(6, (1, 2, 3))) == cyc(6, (1, 4, 2)), True)
    check("情形 2", com(cyc(6, (1, 2, 3), (4, 5, 6)), cyc(6, (1, 2, 4))) == cyc(6, (1, 4, 3, 5, 2)), True)
    c = com(cyc(5, (1, 2), (3, 4)), cyc(5, (1, 2, 3)))
    b = cyc(5, (1, 3, 5))
    check("情形 4", [c == cyc(5, (1, 3), (2, 4)), mul(c, mul(mul(b, c), inv(b))) == b], [True, True])
    # 複共軛的奇偶：k 對非實根 = k 個對換
    check("1、2、3 對非實根時共軛是偶置換？", [sum(c - 1 for c in ctype(cyc(6, *q))) % 2 == 0 for q in ([(1, 2)], [(1, 2), (3, 4)], [(1, 2), (3, 4), (5, 6)])], [False, True, False])
    F20 = gen([cyc(5, (1, 2, 3, 4, 5)), cyc(5, (2, 3, 5, 4))])
    D5 = gen([cyc(5, (1, 2, 3, 4, 5)), cyc(5, (2, 5), (3, 4))])
    check("F20、D5 的階與可解性", [len(F20), derived(F20), len(D5), derived(D5)], [20, True, 10, True])
    # S5 的傳遞子群：由兩個元素生成即可窮舉
    five = cyc(5, (1, 2, 3, 4, 5))  # 傳遞子群必含 5-循環，至共軛可取這一個
    tr = {(len(H), derived(H)) for H in {gen([five, g]) for g in S5}}
    check("S5 的傳遞子群（階, 可解）", sorted(tr), [(5, True), (10, True), (20, True), (60, False), (120, False)])
    # 魔術方塊群的階
    f = math.factorial
    check("魔術方塊狀態數", f(8) * 3**7 * f(12) * 2**11 // 2, 43252003274489856000)


def frobenius(S5, F20, which):
    """多項式模 p 的分解型，對照伽羅瓦群的輪換型（Chebotarev）。"""
    from sympy import primerange
    P = [p for p in primerange(7, 6000)]

    def pmul(a, b, f, p):
        r = [0] * 9
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    r[i + j] += x * y
        for i in range(8, 4, -1):
            c = r[i] % p
            if c:
                for j in range(5):
                    r[i - 5 + j] -= c * f[j]
        return [v % p for v in r[:5]]

    def ptype(f, p):
        """f 為首一五次式（低次在前，省略首項）；用 x^(p^k) 固定的維度求分解型。"""
        base, r, e = [0, 1, 0, 0, 0], [1, 0, 0, 0, 0], p
        while e:
            if e & 1:
                r = pmul(r, base, f, p)
            base = pmul(base, base, f, p)
            e >>= 1
        pw = [[1, 0, 0, 0, 0]]
        for _ in range(4):
            pw.append(pmul(pw[-1], r, f, p))
        M = np.array(pw, dtype=object).T  # Frobenius 的矩陣

        def nul(A):
            A = [[int(v) % p for v in row] for row in A]
            rk = 0
            for c in range(5):
                piv = next((i for i in range(rk, 5) if A[i][c]), None)
                if piv is None:
                    continue
                A[rk], A[piv] = A[piv], A[rk]
                q = pow(A[rk][c], -1, p)
                A[rk] = [v * q % p for v in A[rk]]
                for i in range(5):
                    if i != rk and A[i][c]:
                        m = A[i][c]
                        A[i] = [(u - m * v) % p for u, v in zip(A[i], A[rk])]
                rk += 1
            return 5 - rk

        I = np.eye(5, dtype=int).astype(object)
        dims, Mk = [], I
        for _ in range(4):
            Mk = Mk.dot(M) % p
            dims.append(nul(Mk - I))
        for t in ((5,), (4, 1), (3, 2), (3, 1, 1), (2, 2, 1), (2, 1, 1, 1), (1, 1, 1, 1, 1)):
            if dims == [sum(gcd(k, c) for c in t) for k in (1, 2, 3, 4)]:
                return t

    types = [(1, 1, 1, 1, 1), (2, 1, 1, 1), (2, 2, 1), (3, 1, 1), (3, 2), (4, 1), (5,)]
    res = {}
    for name, f, disc, G in (("x^5-6x+3", [3, -6, 0, 0, 0], 256 * (-6) ** 5 + 3125 * 3**4, S5), ("x^5-2", [-2, 0, 0, 0, 0], 3125 * 16, F20))[which:which + 1]:
        use = [p for p in P if disc % p]
        got = Counter(ptype(f, p) for p in use)
        th = Counter(ctype(g) for g in G)
        a = [got[t] / len(use) for t in types]
        b = [th[t] / len(G) for t in types]
        print(f"      {name}：{len(use)} 個質數", [round(v, 3) for v in a], "理論", [round(v, 3) for v in b])
        check(f"{name}：出現的分解型與群的輪換型相同", [v > 0 for v in a], [v > 0 for v in b])
        check(f"{name}：比例與理論差不超過 0.03", bool(max(abs(u - v) for u, v in zip(a, b)) < .03), True)
        res[name] = dict(got=a, want=b, n=len(use))
    out["frob"] = dict(types=["+".join(map(str, t)) for t in types], **res)


def fields():
    from sympy import Poly, discriminant, factorint, isprime, symbols
    x = symbols("x")
    D = lambda e: int(discriminant(Poly(e, x)))
    check("三次式判別式", [D(x**3 - 3 * x + 1), D(x**3 - 2), D(x**3 - x + 1)], [81, -108, -23])
    f = lambda c, t: sum(a * t**i for i, a in enumerate(c))
    A, B = [3, -6, 0, 0, 0, 1], [2, -4, 0, 0, 0, 1]
    a, b = 1.2 ** .25, .8 ** .25
    check("x^5-6x+3 在臨界點的值", [round(f(A, -a), 1), round(f(A, a), 1)], [8.0, -2.0])
    check("x^5-4x+2 在臨界點的值", [round(f(B, -b), 2), round(f(B, b), 2)], [5.03, -1.03])
    check("實根個數", [sum(abs(r.imag) < 1e-9 for r in np.roots(c[::-1])) for c in (A, B)], [3, 3])
    w = np.exp(2j * np.pi / 3)
    p, q = -6, -9
    s = [np.roots([1, 0, p, q])[i] for i in range(3)]
    u, v = s[0] + w * s[1] + w * w * s[2], s[0] + w * w * s[1] + w * s[2]
    check("預解式：uv=-3p、u³+v³=-27q", [round((u * v).real), round((u**3 + v**3).real)], [18, 243])
    check("x³-6x-9 有根 3", f([-9, -6, 0, 1], 3), 0)
    check("8cos³20°-6cos20°-1", 8 * math.cos(math.pi / 9) ** 3 - 6 * math.cos(math.pi / 9) - 1, 0.0, 1e-12)
    phi = lambda n: sum(gcd(k, n) == 1 for k in range(1, n + 1))
    check("費馬數 F5 是合數", factorint(2**32 + 1), {641: 1, 6700417: 1})
    pw = lambda n: phi(n) & (phi(n) - 1) == 0

    def wz(n):
        while n % 2 == 0:
            n //= 2
        for q in (3, 5, 17, 257):
            if n % q == 0:
                n //= q
        return n == 1

    check("n≤300：φ(n) 是 2 的冪 ⇔ 2^k 乘相異費馬質數", all(pw(n) == wz(n) for n in range(3, 301)), True)

    # Z[√2]
    m2 = lambda a, b: (a[0] * b[0] + 2 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])
    e2, t, pell = m2((1, 1), (1, 1)), (1, 0), []
    for _ in range(3):
        t = m2(t, e2)
        pell.append(t)
    check("Pell 前三組解", pell, [(3, 2), (17, 12), (99, 70)])

    def ordp(p):
        t, k = (1, 1), 1
        while t != (1, 0):
            t = tuple(v % p for v in m2(t, (1, 1)))
            k += 1
        return k

    check("1+√2 在 F9、F25 中的階", [ordp(3), ordp(5)], [8, 12])
    check("分裂 ⇔ p≡±1 (mod 8)，p<500", all(any((r * r - 2) % p == 0 for r in range(p)) == (p % 8 in (1, 7)) for p in range(3, 500) if isprime(p)), True)

    def smith(a, b):
        g = math.gcd(a, 2 * b, b)
        return g, abs(a * a - 2 * b * b) // g

    check("Smith 標準型：3+√2、4+√2、2√2、5+√2、6、3√2", [smith(*v) for v in ((3, 1), (4, 1), (0, 2), (5, 1), (6, 0), (0, 3))], [(1, 7), (1, 14), (2, 4), (1, 23), (6, 6), (3, 6)])


def z12():
    n = 12
    U = [a for a in range(n) if gcd(a, n) == 1]
    check("Z12 單位、冪等元、冪零元", [U, [a for a in range(n) if a * a % n == a], [a for a in range(n) if a**4 % n == 0]], [[1, 5, 7, 11], [0, 1, 4, 9], [0, 6]])
    orb = {frozenset(u * x % n for u in U) for x in range(n)}
    fix = [sum(u * x % n == x for x in range(n)) for u in U]
    check("軌道數與 Burnside", [len(orb), fix, sum(fix) / 4], [6, [12, 4, 6, 2], 6.0])
    neck = lambda n, k: sum(k ** gcd(i, n) for i in range(n)) // n
    check("項鍊數 (12,2)、(6,2)、(3,2)、(4,3)", [neck(12, 2), neck(6, 2), neck(3, 2), neck(4, 3)], [352, 14, 4, 24])
    Z = lambda *m: gen([cyc(sum(m), tuple(range(sum(m[:i]) + 1, sum(m[:i]) + m[i] + 1))) for i in range(len(m))])
    G = dict(Z12=Z(4, 3), Z2xZ6=Z(2, 2, 3), A4=gen([cyc(4, (1, 2, 3)), cyc(4, (2, 3, 4))]), D6=gen([cyc(6, (1, 2, 3, 4, 5, 6)), cyc(6, (2, 6), (3, 5))]), Dic3=gen([cyc(7, (1, 2, 3)), cyc(7, (2, 3), (4, 5, 6, 7))]))
    r = {}
    for k, g in G.items():
        S = subgroups(g)
        r[k] = [len(g), len(S), sum(len(h) == 4 for h in S), sum(len(h) == 3 for h in S)]
    check("五種 12 階群：階、子群數、n2、n3", r, {"Z12": [12, 6, 1, 1], "Z2xZ6": [12, 10, 1, 1], "A4": [12, 10, 1, 4], "D6": [12, 16, 3, 1], "Dic3": [12, 8, 3, 1]})
    check("2 的冪模 13", [pow(2, k, 13) for k in range(12)], [1, 2, 4, 8, 3, 6, 12, 11, 9, 5, 10, 7])
    check("模 13 的平方", sorted({a * a % 13 for a in range(1, 13)}), [1, 3, 4, 9, 10, 12])
    hom = lambda a, b: sum(a * t % b == 0 for t in range(b))
    check("Hom(Z12, Z18/Z8/Z5) 的大小", [hom(12, 18), hom(12, 8), hom(12, 5)], [6, 4, 1])


def equivariance():
    """卷積、步幅、群卷積：先變換再算，和先算再變換差多少。"""
    r = np.random.default_rng(1)
    n = 16
    X, K = r.normal(size=(n, n)), r.normal(size=(3, 3))

    def conv(X, K, wrap=True):
        P = np.pad(X, 1, mode="wrap" if wrap else "constant")
        return sum(K[i, j] * P[i:i + n, j:j + n] for i in range(3) for j in range(3))

    rel = lambda a, b: float(np.linalg.norm(a - b) / np.linalg.norm(b))
    sh = lambda Y, k=1: np.roll(Y, k, 1)
    e = {}
    e["conv_wrap"] = rel(conv(sh(X), K), sh(conv(X, K)))
    e["conv_zero"] = rel(conv(sh(X), K, False), sh(conv(X, K, False)))
    s = lambda Y: conv(Y, K)[::2, ::2]
    e["stride_1"] = min(rel(s(sh(X)), sh(s(X), k)) for k in range(8))
    e["stride_2"] = rel(s(sh(X, 2)), sh(s(X)))
    e["conv_rot"] = rel(conv(np.rot90(X), K), np.rot90(conv(X, K)))
    lift = lambda Y: np.stack([conv(Y, np.rot90(K, g)) for g in range(4)])
    A, B = lift(np.rot90(X)), lift(X)
    e["gconv_rot"] = rel(A, np.stack([np.rot90(B[(g - 1) % 4]) for g in range(4)]))
    e["gpool_rot"] = rel(A.max(0), np.rot90(B.max(0)))
    print("      等變誤差：", {k: round(v, 3) for k, v in e.items()})
    check("循環邊界卷積：平移等變", e["conv_wrap"], 0.0, 1e-12)
    check("補零邊界：不完全等變", round(e["conv_zero"], 2), .39, .005)
    check("步幅 2、平移 1 格：不等變", bool(e["stride_1"] > .9), True)
    check("步幅 2、平移 2 格：等變", e["stride_2"], 0.0, 1e-12)
    check("普通卷積遇到旋轉：不等變", bool(e["conv_rot"] > .9), True)
    check("四方向群卷積：旋轉等變", [e["gconv_rot"] < 1e-12, e["gpool_rot"] < 1e-12], [True, True])
    out["equiv"] = e


def part(k):
    """跑其中一段，傳回（印出的文字, 不符數, 畫圖數據）。"""
    import io
    from contextlib import redirect_stdout
    global bad
    bad = 0
    out.clear()
    f = io.StringIO()
    with redirect_stdout(f):
        if k == 0:
            for g in (perceptron, depth, rnn, attention, sizes, fields, z12, equivariance):
                g()
        elif k == 1:
            groups()
        else:
            S5 = gen([cyc(5, (1, 2)), cyc(5, (1, 2, 3, 4, 5))])
            F20 = gen([cyc(5, (1, 2, 3, 4, 5)), cyc(5, (2, 3, 5, 4))])
            frobenius(S5, F20, k - 2)
    return f.getvalue(), bad, dict(out)


if __name__ == "__main__":
    data = {}
    with multiprocessing.Pool(min(4, os.cpu_count())) as p:
        for text, b, o in p.imap(part, range(4)):
            print(text, end="")
            bad += b
            for k, v in o.items():
                data[k] = {**data.get(k, {}), **v}
    if "--json" in sys.argv:
        json.dump(data, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
