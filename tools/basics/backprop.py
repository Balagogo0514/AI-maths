#!/usr/bin/env python3
"""重算 docs/Backpropagation.md 與 docs/Backpropagation-Chain-Rule.md 的數字。

用法： python3 tools/basics/backprop.py [--json 檔案]
需要 numpy、sympy。有任何一項不符就以非 0 結束。
都是小例子的數值檢查，不是證明，也沒有量測時間或記憶體。
"""
import json
import math
import sys

import numpy as np
import sympy

bad = 0
out = {}


def ck(name, got, want, tol=0.0):
    global bad
    g, w = np.asarray(got, float), np.asarray(want, float)
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    bad += not ok
    print("相符" if ok else "不符", name, np.round(g, 9).tolist() if g.size < 12 else "")


def small(name, got, limit):
    global bad
    ok = bool(got < limit)
    bad += not ok
    print("相符" if ok else "不符", f"{name} {got:.1e} < {limit:.0e}")


# ---------- 自動微分：每個節點記住「誰算出我」與局部導數 ----------
class Node:
    def __init__(s, v, parents=()):
        s.v, s.parents, s.g = v, parents, 0.0


def sweep(end, one=1.0):
    """從 end 往回掃，梯度累加；回傳（節點數, 經過的邊數）。"""
    order, seen, stack = [], set(), [(end, False)]
    while stack:
        n, done = stack.pop()
        if done:
            order.append(n)
        elif id(n) not in seen:
            seen.add(id(n))
            stack.append((n, True))
            stack += [(p, False) for p, _ in n.parents]
    end.g = one
    edges = 0
    for n in reversed(order):
        for p, rule in n.parents:
            p.g = p.g + (rule(n.g) if callable(rule) else n.g * rule)
            edges += 1
    return len(order), edges


def add(a, b): return Node(a.v + b.v, ((a, 1.0), (b, 1.0)))
def sub(a, b): return Node(a.v - b.v, ((a, 1.0), (b, -1.0)))
def mul(a, b): return Node(a.v * b.v, ((a, b.v), (b, a.v)))
def relu(a): return Node(a.v * (a.v > 0), ((a, 1.0 * (a.v > 0)),))
def half_sq(a): return Node(0.5 * np.sum(a.v ** 2), ((a, a.v),))
def tanh(a): return Node(np.tanh(a.v), ((a, 1 - np.tanh(a.v) ** 2),))
def matvec(W, a): return Node(W.v @ a.v, ((W, lambda d: np.outer(d, a.v)), (a, lambda d: W.v.T @ d)))


# ---------- 2→3→1 小網路 ----------
x, y = np.array([1.0, 2.0]), np.array([1.0])
W1 = np.array([[0.5, -1.0], [1.0, 0.5], [0.0, 1.0]])
b1 = np.array([0.0, 0.5, -1.0])
W2, b2 = np.array([[1.0, -1.0, 0.5]]), np.array([0.1])
theta = np.concatenate([W1.ravel(), b1, W2.ravel(), b2])


def unpack(t): return t[:6].reshape(3, 2), t[6:9], t[9:12].reshape(1, 3), t[12:13]


def fwd(t, x=x):
    A, b, C, c = unpack(t)
    z1 = A @ x + b
    a1 = np.maximum(z1, 0)
    z2 = C @ a1 + c
    return z1, a1, z2, float(0.5 * np.sum((z2 - y) ** 2))


def central(f, p, eps=1e-6):
    return np.array([(f(p + eps * e) - f(p - eps * e)) / (2 * eps) for e in np.eye(len(p))])


z1, a1, z2, L = fwd(theta)
ck("前向 z1", z1, [-1.5, 2.5, 1], 1e-12)
ck("前向 a1", a1, [0, 2.5, 1], 1e-12)
ck("前向 z2", z2, [-1.9], 1e-12)
ck("損失", L, 4.205, 1e-12)
d2 = z2 - y
d1 = (W2.T @ d2) * (z1 > 0)
ck("δ2", d2, [-2.9], 1e-12)
ck("δ1", d1, [0, 2.9, -1.45], 1e-12)
ck("dW2", np.outer(d2, a1), [[0, -7.25, -2.9]], 1e-12)
ck("dW1", np.outer(d1, x), [[0, 0], [2.9, 5.8], [-1.45, -2.9]], 1e-12)
ck("一條路徑的乘積", d2[0] * W2[0, 1] * 1 * x[1], 5.8, 1e-12)
hand = np.concatenate([np.outer(d1, x).ravel(), d1, np.outer(d2, a1).ravel(), d2])
num = central(lambda t: fwd(t)[-1], theta)
small("13 個參數：公式與數值微分的最大差", np.max(np.abs(hand - num)), 1e-8)

# 純量圖
P = [Node(float(v)) for v in theta]
X = [Node(1.0), Node(2.0)]
h = [relu(add(add(mul(P[2 * j], X[0]), mul(P[2 * j + 1], X[1])), P[6 + j])) for j in range(3)]
o = add(add(add(mul(P[9], h[0]), mul(P[10], h[1])), mul(P[11], h[2])), P[12])
nodes, edges = sweep(half_sq(sub(o, Node(1.0))))
ck("純量圖的節點數、邊數", [nodes, edges], [39, 42])
rev = np.array([p.g for p in P])
ck("反向模式 = 公式", rev, hand, 1e-12)


def forward_mode(t, d):
    """同時帶著值與方向導數往前推（JVP）。"""
    A, b, C, c = unpack(t)
    dA, db, dC, dc = unpack(d)
    z, dz = A @ x + b, dA @ x + db
    a, da = np.maximum(z, 0), dz * (z > 0)
    q, dq = C @ a + c, dC @ a + C @ da + dc
    return float((q - y) @ dq)


ck("前向模式 13 次 = 反向模式", [forward_mode(theta, e) for e in np.eye(13)], rev, 1e-12)
ck("局部導數次數：反向、前向", [edges, 13 * edges], [42, 546])

# 向量圖：每個節點是一整個向量
V = [Node(W1), Node(b1), Node(W2), Node(b2)]
e_ = half_sq(sub(add(matvec(V[2], relu(add(matvec(V[0], Node(x)), V[1]))), V[3]), Node(y)))
n_vec, _ = sweep(e_)
ck("向量圖的節點數", n_vec, 13)
ck("向量圖的梯度 = 公式", np.concatenate([np.ravel(v.g) for v in V]), hand, 1e-12)

# 求值順序：8 個運算排成一列，來源節點插在用到它的運算之前
need = {0: 2, 1: 1, 3: 1, 4: 1, 5: 1}
ways = 1
placed = 0
for op in range(8):
    for _ in range(need.get(op, 0)):
        placed += 1
        ways *= placed
    placed += 1
ck("有效的求值順序數", ways, 5544)
ck("訓練要保留的中間值 2L−1", [2 * k - 1 for k in (4, 20, 100)], [7, 39, 199])
ck("展開成樹的呼叫次數、k = 20", 2 ** 21 - 1, 2097151)

# ---------- 梯度累加、多條路徑 ----------
u = Node(2.1)
sweep(add(mul(u, u), mul(Node(5.0), u)))
ck("u·u + 5u 在 2.1 的梯度", u.g, 9.2, 1e-12)
w = Node(0.7)
u = mul(Node(3.0), w)
sweep(add(mul(u, u), mul(Node(5.0), u)))
ck("w = 0.7 的梯度", w.g, 27.6, 1e-12)

# ---------- 符號微分的膨脹 ----------
s = sympy.Symbol("x")
ex, ops, ad = s, [], []
for n in range(1, 9):
    ex = 4 * ex * (1 - ex)
    de = sympy.diff(ex, s)
    ops.append(int(sympy.count_ops(de)))
    v0 = v = Node(0.3)
    for _ in range(n):
        v = mul(mul(Node(4.0), v), sub(Node(1.0), v))
    ad.append(sweep(v)[1])
    if n in (1, 4, 8):
        small(f"n = {n}：自動微分與符號微分的差", abs(v0.g - float(de.subs(s, 0.3))), 1e-8)
ck("符號導數的運算數", ops, [2, 21, 82, 264, 768, 2096, 5472, 13824])
ck("自動微分的邊數", ad, [6 * n for n in range(1, 9)])

# ---------- while 迴圈 ----------
for x0, steps, want in ((3.7, 3, 0.159375), (10.0, 4, 0.1015625)):
    v0 = v = Node(x0)
    k = 0
    while v.v > 1:
        v = add(mul(v, Node(0.5)), Node(0.1))
        k += 1
    sweep(mul(v, v))
    ck(f"while 迴圈 x = {x0}：次數、導數", [k, v0.g], [steps, want], 1e-12)

# ---------- 不是神經網路的函數，與二階導數 ----------
a, b = sympy.symbols("a b")
f = sympy.sin(a) * b + sympy.exp(a * b)
at = {a: 0.7, b: -1.3}
grad = [float(sympy.diff(f, t).subs(at)) for t in (a, b)]
H = np.array(sympy.hessian(f, (a, b)).subs(at).evalf().tolist(), float)
A, B = Node(0.7), Node(-1.3)
ab = mul(A, B)
sweep(add(mul(Node(math.sin(A.v), ((A, math.cos(A.v)),)), B), Node(math.exp(ab.v), ((ab, math.exp(ab.v)),))))
ck("f 的梯度", [A.g, B.g], grad, 1e-12)
ck("f 的梯度（數字）", [A.g, B.g], [-1.517576, 0.925985], 1e-6)


class Dual:
    """值加上一個方向導數；讓同一個 sweep 順便算出二階。"""
    def __init__(s, v, d=0.0): s.v, s.d = v, d
    def __add__(s, o): o = o if isinstance(o, Dual) else Dual(o); return Dual(s.v + o.v, s.d + o.d)
    __radd__ = __add__
    def __mul__(s, o): o = o if isinstance(o, Dual) else Dual(o); return Dual(s.v * o.v, s.d * o.v + s.v * o.d)


for vec in ((1, 0), (0, 1), (0.6, -0.8)):
    A, B = Node(Dual(0.7, vec[0])), Node(Dual(-1.3, vec[1]))
    sn = Node(Dual(math.sin(A.v.v), math.cos(A.v.v) * A.v.d), ((A, Dual(math.cos(A.v.v), -math.sin(A.v.v) * A.v.d)),))
    ab = mul(A, B)
    eb = Dual(math.exp(ab.v.v), math.exp(ab.v.v) * ab.v.d)
    sweep(add(mul(sn, B), Node(eb, ((ab, eb),))), Dual(1.0))
    ck(f"Hessian 乘 {vec}", [A.g.d, B.g.d], H @ np.array(vec, float), 1e-12)
ck("Hessian", H, [[1.5177, 0.8011], [0.8011, 0.1972]], 5e-5)


# R^3 → R^2：每個輸出掃一次
def g_out(v, k):
    if k == 0:
        return add(mul(Node(math.sin(v[0].v), ((v[0], math.cos(v[0].v)),)), v[1]), mul(v[2], v[2]))
    p = mul(v[0], v[2])
    return sub(Node(math.exp(p.v), ((p, math.exp(p.v)),)), v[1])


p0 = np.array([0.3, -0.8, 1.1])
J = []
for k in range(2):
    v = [Node(t) for t in p0]
    sweep(g_out(v, k))
    J.append([t.g for t in v])
Jn = [central(lambda q: g_out([Node(t) for t in q], k).v, p0) for k in range(2)]
small("2×3 雅可比矩陣（掃 2 次）與數值微分的差", np.max(np.abs(np.array(J) - Jn)), 1e-8)

# ---------- RNN：同一個 W 用 5 次 ----------
r = np.random.default_rng(0)
Wr, xs = r.standard_normal((3, 3)) * 0.6, r.standard_normal((5, 3))


def rnn(W):
    hs = [np.zeros(3)]
    for t in range(5):
        hs.append(np.tanh(W @ hs[-1] + xs[t]))
    return hs


W = Node(Wr)
h = Node(np.zeros(3))
for t in range(5):
    h = tanh(add(matvec(W, h), Node(xs[t])))
sweep(half_sq(h))
hs = rnn(Wr)
dh, parts = hs[-1].copy(), []
for t in reversed(range(5)):
    dz = dh * (1 - hs[t + 1] ** 2)
    parts.insert(0, np.outer(dz, hs[t]))
    dh = Wr.T @ dz
ck("RNN：自動微分 = 手寫 BPTT", W.g, sum(parts), 1e-12)
nr = central(lambda t: 0.5 * np.sum(rnn(t.reshape(3, 3))[-1] ** 2), Wr.ravel())
small("RNN：與數值微分的差", np.max(np.abs(np.ravel(W.g) - nr)), 1e-8)
out["rnn"] = [float(np.linalg.norm(p)) for p in parts]

# ---------- 共用節點：圖與展開成樹 ----------
for k in (5, 10, 20):
    c0 = c = Node(1.0)
    for _ in range(k):
        c = Node(5 * c.v, ((c, 2.0), (c, 3.0)))
    ck(f"k = {k}：圖上的邊、梯度", [sweep(c)[1], c0.g], [2 * k, 5.0 ** k])


def tree(k, leaves):
    if k == 0:
        leaves.append(Node(1.0))
        return leaves[-1]
    p, q = tree(k - 1, leaves), tree(k - 1, leaves)
    return Node(2 * p.v + 3 * q.v, ((p, 2.0), (q, 3.0)))


for k in (5, 10, 14):
    lv = []
    e_ = sweep(tree(k, lv))[1]
    ck(f"k = {k}：樹上的邊、梯度", [e_, sum(t.g for t in lv)], [2 ** (k + 1) - 2, 5.0 ** k])


# ---------- softmax 加交叉熵：拆開與融合 ----------
def split(z, t):
    e = np.exp(z)
    S_ = e.sum()
    p = e / S_
    dp = np.zeros_like(z)
    dp[t] = -1 / p[t]
    return -np.log(p[t]), (dp / S_ - (dp * e / S_ ** 2).sum()) * e


def fused(z, t):
    lse = z.max() + np.log(np.exp(z - z.max()).sum())
    p = np.exp(z - lse)
    p[t] -= 1
    return lse - z[t], p


zz = np.random.default_rng(0).standard_normal(5)
small("一般 logits：拆開與融合的差", np.max(np.abs(split(zz, 2)[1] - fused(zz, 2)[1])), 1e-14)
big = np.array([1000.0, 0, -1000, 500, 0])
with np.errstate(all="ignore"):
    ls, gs = split(big, 0)
ck("logits 含 1000：拆開版全是 nan", [np.isnan(ls), np.isnan(gs[0])], [1, 1])
ck("logits 含 1000：融合版的損失、梯度", [fused(big, 0)[0], np.max(np.abs(fused(big, 0)[1]))], [0, 0], 1e-12)

# ---------- 前向、反向、更新 ----------
ck("學習率 0.01 走一步後的損失", fwd(theta - 0.01 * hand)[-1], 3.0094435, 1e-6)
dx = W1.T @ d1
ck("對輸入的梯度", dx, [2.9, 0], 1e-12)
small("對輸入的梯度與數值微分的差", np.max(np.abs(dx - central(lambda q: fwd(theta, q)[-1], x))), 1e-8)
ck("改輸入一步（每格 0.1）後的損失：減、加", [fwd(theta, x + t * np.sign(dx))[-1] for t in (-0.1, 0.1)], [3.92, 4.5], 1e-9)
r = np.random.default_rng(0)
est, curve = np.zeros(13), {}
for k in range(1, 20001):
    d = r.choice([-1.0, 1.0], size=13)
    est += (fwd(theta + 1e-3 * d)[-1] - fwd(theta - 1e-3 * d)[-1]) / 2e-3 * d
    if k in (1, 10, 100, 1000, 20000):
        curve[k] = float(est @ hand / np.linalg.norm(est) / np.linalg.norm(hand))
ck("SPSA 2 萬個樣本的餘弦", curve[20000], 0.9995, 1e-4)
out["spsa"] = curve

# ---------- 乘法順序 ----------
r = np.random.default_rng(0)
dims = [40, 30, 20, 10, 1]
Js = [r.standard_normal((dims[i + 1], dims[i])) for i in range(4)]
m, c_rev = np.eye(1), 0
for M in reversed(Js):
    c_rev += m.shape[0] * M.shape[0] * M.shape[1]
    m = m @ M
q, c_fwd = np.eye(40), 0
for M in Js:
    c_fwd += M.shape[0] * M.shape[1] * q.shape[1]
    q = M @ q
ck("乘加次數：反向、前向", [c_rev, c_fwd], [2010, 80400])
small("兩種順序結果的差", np.max(np.abs(m - q)), 1e-9)


# 一般全連接網路：前向與反向各要幾次乘法（只數矩陣那幾步）
def mults(d):
    f_ = sum(p * n for p, n in zip(d, d[1:]))
    return f_, f_ + sum(p * n for p, n in zip(d[1:], d[2:]))


ck("784→256→256→10 的乘法：前向、反向", mults([784, 256, 256, 10]), [268800, 336896])


# ---------- 20 層的梯度長度 ----------
def deep(act, seed, n=32, depth=20):
    r = np.random.default_rng(seed)
    a, t = r.standard_normal(n), r.standard_normal(n)
    Ws, ds = [], []
    for _ in range(depth):
        M = r.standard_normal((n, n)) * math.sqrt((2 if act == "relu" else 1) / n)
        z = M @ a
        a = np.maximum(z, 0) if act == "relu" else 1 / (1 + np.exp(-z))
        Ws.append(M)
        ds.append((z > 0) * 1.0 if act == "relu" else a * (1 - a))
    d = (a - t) * ds[-1]
    ln = [np.linalg.norm(d)]
    for k in range(depth - 2, -1, -1):
        d = (Ws[k + 1].T @ d) * ds[k]
        ln.insert(0, np.linalg.norm(d))
    return [float(v / ln[-1]) for v in ln]


out["deep"] = {k: [deep(k, s_) for s_ in range(3)] for k in ("sigmoid", "relu")}
ck("sigmoid：層 1 ÷ 層 20（×1e13）", [v[0] * 1e13 for v in out["deep"]["sigmoid"]], [7.3, 6.0, 8.2], 0.051)
ck("ReLU + He：層 1 ÷ 層 20", [v[0] for v in out["deep"]["relu"]], [4.33, 0.15, 1.54], 0.0051)
out["ops"], out["ad"] = ops, ad

if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
print("\n全部相符" if not bad else f"\n{bad} 項不符")
sys.exit(bool(bad))
