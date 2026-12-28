"""雅可比矩陣筆記的數字：線性近似的誤差、極座標、鏈式法則、tanh 層、行列式與換元、密度變換、Hénon 映射、反函數。
隨機的部分都用固定種子；差分用中央差分 h = 10⁻⁶。都是數值檢查，不是證明。
需要 numpy。用法： python3 tools/basics/jacobian.py [--json 輸出檔]
"""
import json, math, sys
from fractions import Fraction
import numpy as np

bad = 0
out = {}


def check(name, got, want, tol=0):
    global bad
    ok = got == want if not tol else bool(np.all(np.abs(np.array(got, float) - np.array(want, float)) <= tol))
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


def num_jac(f, x, h=1e-6):
    x = np.asarray(x, float)
    return np.array([(f(x + h * e) - f(x - h * e)) / (2 * h) for e in np.eye(len(x))]).T


f = lambda p: np.array([p[0] ** 2 * p[1], 5 * p[0] + math.sin(p[1])])
Jf = lambda p: np.array([[2 * p[0] * p[1], p[0] ** 2], [5, math.cos(p[1])]])
polar = lambda q: np.array([q[0] * math.cos(q[1]), q[0] * math.sin(q[1])])
Jp = lambda q: np.array([[math.cos(q[1]), -q[0] * math.sin(q[1])], [math.sin(q[1]), q[0] * math.cos(q[1])]])
shoelace = lambda P: sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2


def linear():
    x0 = np.array([1.0, 2.0])
    check("J(1,2)", [[round(float(v), 3) for v in r] for r in Jf(x0)], [[4, 1], [5, -.416]])
    check("  行列式的大小", round(abs(float(np.linalg.det(Jf(x0)))), 3), 6.665)
    d = np.array([.6, .8])
    e = [float(np.linalg.norm(f(x0 + t * d) - f(x0) - Jf(x0) @ (t * d))) for t in (.1, .01, .001)]
    out["err"] = e
    check("線性近似的誤差，方向 (0.6, 0.8)", [float("%.3e" % v) for v in e], [1.733e-2, 1.708e-4, 1.705e-6])
    check("  誤差 / 長度²", [round(v / t ** 2, 3) for v, t in zip(e, (.1, .01, .001))], [1.733, 1.708, 1.705])
    r = np.random.default_rng(0)
    Q = np.c_[r.uniform(.1, 3, 200), r.uniform(0, 2 * math.pi, 200)]
    m = max(np.abs(num_jac(polar, q) - Jp(q)).max() for q in Q)
    check("極座標 200 點：與差分的最大誤差小於 10⁻⁹、行列式 = r", [bool(m < 1e-9), bool(max(abs(np.linalg.det(Jp(q)) - q[0]) for q in Q) < 1e-14)], [True, True])
    check("小格真實面積 / r Δr Δθ，r = 2，Δr = 1、0.5、0.1", [round((2 + t / 2) / 2, 3) for t in (1, .5, .1)], [1.25, 1.125, 1.025])


def chain():
    g = lambda u: np.array([u[0] + u[1], u[0] * u[1]])
    x0 = np.array([1.0, 2.0])
    u = f(x0)
    J = np.array([[1, 1], [u[1], u[0]]]) @ Jf(x0)
    check("鏈式法則與差分相差小於 10⁻⁸", bool(np.abs(num_jac(lambda x: g(f(x)), x0) - J).max() < 1e-8), True)
    r = np.random.default_rng(1)
    W, b, x, du, v = r.normal(size=(3, 5)), r.normal(size=3), r.normal(size=5), r.normal(size=5), r.normal(size=3)
    s = 1 - np.tanh(W @ x + b) ** 2
    J = s[:, None] * W
    out["tanh"] = [W.tolist(), s.tolist(), J.tolist()]
    check("tanh 層：⟨v, Ju⟩、⟨Jᵀv, u⟩", [round(float(v @ (s * (W @ du))), 9), round(float((W.T @ (s * v)) @ du), 9)], [.196838799] * 2)
    check("  三列的縮小倍率 1 − tanh²", [round(float(t), 3) for t in s], [.137, .987, .395])
    check("  與差分相差小於 10⁻⁹", bool(np.abs(num_jac(lambda x: np.tanh(W @ x + b), x) - J).max() < 1e-9), True)
    w = [1000, 1000, 1000, 1]                        # 每層的寬度，最後輸出一個數
    back = w[3] * w[2] * w[1] + w[3] * w[1] * w[0]   # 從輸出往輸入乘
    fwd = w[2] * w[1] * w[0] + w[3] * w[2] * w[0]    # 從輸入往輸出乘
    check("三個矩陣連乘的乘法次數：從輸出端、從輸入端", [back, fwd], [2000000, 1001000000])
    check("4096²", 4096 ** 2, 16777216)


def determinant():
    A = np.array([[2, 1], [.5, 1.5]])
    sq = [(0, 0), (1, 0), (1, 1), (0, 1)]
    im = lambda M: [M @ np.array(p, float) for p in sq]
    check("有向面積：A、交換、奇異", [round(float(shoelace(im(np.array(M)))), 12) for M in (A, [[0, 1], [1, 0]], [[1, 2], [.5, 1]])], [2.5, -1.0, 0.0])
    n = 400
    R = (np.arange(n) + .5) / n
    h = 1e-6
    t = (np.arange(n) + .5) / n * 2 * math.pi
    rr, tt = np.meshgrid(R, t)
    X = lambda r, t: (r * np.cos(t), r * np.sin(t))
    a, c = [(p - q) / (2 * h) for p, q in zip(X(rr + h, tt), X(rr - h, tt))]
    b, d = [(p - q) / (2 * h) for p, q in zip(X(rr, tt + h), X(rr, tt - h))]
    check("單位圓面積", round(float(np.abs(a * d - b * c).sum() / n * 2 * math.pi / n), 8), 3.14159265, 2e-8)


def density():
    r = np.random.default_rng(0)
    R = np.hypot(r.standard_normal(400000), r.standard_normal(400000))
    check("平均半徑：樣本、理論", [round(float(R.mean()), 4), round(math.sqrt(math.pi / 2), 4)], [1.2538, 1.2533])
    H, E = np.histogram(R, bins=24, range=(0, 4))
    H = H / len(R) / (E[1] - E[0])
    m = (E[1:] + E[:-1]) / 2
    out["hist"] = H.tolist()
    check("  直方圖與密度的最大差；每格寬", [round(float(np.abs(H - m * np.exp(-m ** 2 / 2)).max()), 4), round(float(E[1]), 3)], [.0056, .167])
    Phi = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
    p = lambda y: np.exp(-np.log(y) ** 2 / 2) / math.sqrt(2 * math.pi) / y

    def simpson(a, b, n=20000):
        y = np.linspace(a, b, n + 1)
        w = np.ones(n + 1)
        w[1:-1:2], w[2:-1:2] = 4, 2
        return float((w * p(y)).sum() * (b - a) / n / 3)
    check("P(−0.5 < X < 1)、對應的 Y 區間", [round(Phi(1) - Phi(-.5), 6), round(simpson(math.exp(-.5), math.e), 6)], [.532807, .532807])
    A1, A2 = np.array([[2, 0], [1, 1]]), np.array([[1, 1], [0, 3]])
    check("兩層線性流的行列式", [round(float(np.linalg.det(M)), 9) for M in (A1, A2, A2 @ A1)], [2, 3, 6])


def dynamics():
    a, b = 1.4, .3
    x = (-(1 - b) + math.sqrt((1 - b) ** 2 + 4 * a)) / (2 * a)
    J = np.array([[-2 * a * x, 1], [b, 0]])
    L, V = (np.real(v) for v in np.linalg.eig(J))   # 兩個特徵值都是實數
    check("Hénon 不動點、特徵值、行列式", [round(x, 5)] + sorted(round(float(l), 4) for l in L) + [round(float(np.linalg.det(J)), 3)], [.63135, -1.9237, .1559, -.3])
    p, q, o, lg = .1, .1, [], 0
    for i in range(6100):
        lg += math.log(abs(np.linalg.det(np.array([[-2 * a * p, 1], [b, 0]])))) / 6100
        p, q = 1 - a * p * p + q, b * p
        if i >= 100:
            o.append([round(p, 4), round(q, 4)])
    check("沿軌道平均 ln|det J|", [round(lg, 4), round(math.log(.3), 4)], [-1.204, -1.204])
    out["henon"], out["fix"], out["eig"] = o, [x, b * x], [[float(l), V[:, i].tolist()] for i, l in enumerate(L)]
    T = lambda n: n // 2 if n % 2 == 0 else (3 * n + 1) // 2
    got = []
    for n in (0, -1, 1, -5, -17):
        m, lam = n, Fraction(1)
        while True:
            lam *= Fraction(3, 2) if m % 2 else Fraction(1, 2)
            m = T(m)
            if m == n:
                break
        got.append(str(lam))
    check("Collatz 五個循環的乘數", got, ["1/2", "3/2", "3/4", "9/8", "2187/2048"])


def inverse():
    q = np.array([2, .7])
    inv = lambda p: np.array([math.hypot(*p), math.atan2(p[1], p[0])])
    K = num_jac(inv, polar(q))
    check("反函數：K J 與單位矩陣相差小於 10⁻⁹、行列式", [bool(np.abs(K @ Jp(q) - np.eye(2)).max() < 1e-9), round(float(np.linalg.det(K)), 6)], [True, .5])


if __name__ == "__main__":
    for g in (linear, chain, determinant, density, dynamics, inverse):
        g()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
