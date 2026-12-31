"""重算 docs/Vector-Calculus.md 的數字（只需要 numpy，約 1 秒）。

用法：python3 tools/basics/vector_calc.py
"""
import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.4g}" for x in GOT[name]))


def jac(F, p, h=1e-5):
    p = np.asarray(p, float)
    return np.array([(F(p + h * e) - F(p - h * e)) / (2 * h) for e in np.eye(len(p))]).T


div = lambda F, p: float(np.trace(jac(F, p)))
curl2 = lambda F, p: float(jac(F, p)[1, 0] - jac(F, p)[0, 1])


def curl3(F, p):
    J = jac(F, p)
    return np.array([J[2, 1] - J[1, 2], J[0, 2] - J[2, 0], J[1, 0] - J[0, 1]])


source = lambda q: np.array([q[0], q[1]])
spin = lambda q: np.array([-q[1], q[0]])
shear = lambda q: np.array([q[1], 0 * q[0]])
hole = lambda q: np.array([-q[1], q[0]]) / (q[0] ** 2 + q[1] ** 2)


def loop(F, c, r, n=4000):
    """沿圓逆時針走一圈：切線方向的總量、往外穿出的總量。"""
    t = (np.arange(n) + 0.5) * 2 * np.pi / n
    p = np.array([c[0] + r * np.cos(t), c[1] + r * np.sin(t)])
    V = F(p)
    ds = 2 * np.pi * r / n
    return float((V[0] * -np.sin(t) + V[1] * np.cos(t)).sum() * ds), float((V[0] * np.cos(t) + V[1] * np.sin(t)).sum() * ds)


if __name__ == "__main__":
    # §1 梯度：f=x²+3y² 在 (1,2)，梯度 (2,12)
    f = lambda q: q[0] ** 2 + 3 * q[1] ** 2
    p = np.array([1.0, 2.0])
    ang = np.radians(np.arange(0, 360, 0.01))
    e = 1e-6
    rate = (f([p[0] + e * np.cos(ang), p[1] + e * np.sin(ang)]) - f([p[0] - e * np.cos(ang), p[1] - e * np.sin(ang)])) / (2 * e)
    show("上升最快的角度、速率；梯度的角度、長度", ang[rate.argmax()] * 180 / np.pi, rate.max(), np.degrees(np.arctan2(12, 2)), np.hypot(2, 12))
    # §2 散度、旋度
    for n, F in (("往外噴", source), ("繞圈", spin), ("直流", shear)):
        show(f"{n}：散度、旋度", div(F, p), curl2(F, p))
    show("有洞的漩渦：散度、旋度", div(hole, p), curl2(hole, p))
    show("剛體旋轉 ω=(1,2,3)：旋度", curl3(lambda q: np.cross([1.0, 2.0, 3.0], q), [0.3, -0.4, 0.5]))
    # §3 恆等式
    G = lambda q: np.array([np.cos(q[0]) * q[1] + q[2] ** 2, np.sin(q[0]) + np.exp(q[1]) * q[2], 2 * q[0] * q[2] + np.exp(q[1])])  # sin(x)y+xz²+e^y z 的梯度
    F3 = lambda q: np.array([q[1] ** 2 * q[2], np.sin(q[0] * q[2]), q[0] * q[1] ** 3])
    # F3 的旋度，手算公式；下一行會和數值結果比對
    rotF = lambda q: np.array([3 * q[0] * q[1] ** 2 - q[0] * np.cos(q[0] * q[2]), q[1] ** 2 - q[1] ** 3, q[2] * np.cos(q[0] * q[2]) - 2 * q[1] * q[2]])
    show("旋度(梯度) 的大小", abs(curl3(G, [0.4, 0.3, -0.7])).max())
    show("散度(旋度)", div(rotF, [0.4, 0.3, -0.7]))
    show("旋度公式與數值的差", abs(curl3(F3, [0.4, 0.3, -0.7]) - rotF([0.4, 0.3, -0.7])).max())
    # §4 兩個定理：F=(x³-y, x y²+x)，散度 3x²+2xy，旋度 y²+2，圓心 (1,0.5) 半徑 1
    F = lambda q: np.array([q[0] ** 3 - q[1], q[0] * q[1] ** 2 + q[0]])
    a, b = loop(F, (1, 0.5), 1)
    m = 1500
    R, TH = np.meshgrid((np.arange(m) + 0.5) / m, (np.arange(m) + 0.5) * 2 * np.pi / m)
    X, Y, dA = 1 + R * np.cos(TH), 0.5 + R * np.sin(TH), R / m * 2 * np.pi / m
    show("散度定理：穿出邊界、內部散度總和", b, ((3 * X**2 + 2 * X * Y) * dA).sum())
    show("Green 定理：繞邊界一圈、內部旋度總和", a, ((Y**2 + 2) * dA).sum())
    # §5 有洞
    show("有洞的漩渦：圍住原點一圈（半徑 1、3）、不圍住", loop(hole, (0, 0), 1)[0], loop(hole, (0, 0), 3)[0], loop(hole, (3, 0), 1)[0])
    # §6 分解：週期格子上，把隨便一個場拆成「梯度」加「不冒出」
    r = np.random.default_rng(0)
    n = 32
    k = np.fft.fftfreq(n, 1 / n)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    k2 = kx**2 + ky**2
    low = (k2 < 40) & (k2 > 0)
    A, Bf = (np.fft.fft2(r.standard_normal((n, n))) * low for _ in range(2))
    s = (kx * A + ky * Bf) / np.where(k2 == 0, 1, k2)
    ga, gb = kx * s, ky * s
    ra, rb = A - ga, Bf - gb
    rel = lambda u, v: float(abs(u).max() / abs(v).max())
    show("分解：梯度部分的旋度、剩下部分的散度、兩者內積（相對大小）", rel(kx * gb - ky * ga, k2 * s), rel(kx * ra + ky * rb, k2 * s), abs((ga.conj() * ra + gb.conj() * rb).sum()) / (abs(A) ** 2 + abs(Bf) ** 2).sum())
    # §7 對抗：min_x max_y xy
    def play(kind, h=0.1, steps=100):
        z = np.array([1.0, 0.0])
        for _ in range(steps):
            z = z + h * spin(z + h * spin(z)) if kind else z + h * spin(z)
        return float(np.hypot(*z))
    show("對抗 100 步後的距離：直接更新、先試走一步", play(0), play(1))
    show("理論值", 1.01**50, ((1 - 0.01) ** 2 + 0.01) ** 50)
    # §8 高維散度：只用幾次「J 乘向量」估計跡
    d = 200
    M = r.standard_normal((d, d)) / np.sqrt(d) + np.eye(d)
    tr = float(np.trace(M))
    for q in (1, 10, 100):
        v = r.choice([-1.0, 1.0], (4000, q, d)) if q < 100 else r.choice([-1.0, 1.0], (400, q, d))
        est = ((v @ M.T) * v).sum(-1).mean(1)
        show(f"{d} 維、抽 {q} 次：平均、標準差（正確值）", est.mean(), est.std(), tr)

    # §7 Maxwell 方程
    inv = lambda P, n: P / (P**2).sum(0) ** ((n + 1) / 2)  # 大小是 1/r^n 的向外場

    def flux(n, c, R_, m=400):
        """穿出「球心 c、半徑 R_」球面的總量（場源在原點）。"""
        u, wu = np.polynomial.legendre.leggauss(m)
        ph = (np.arange(m) + 0.5) * 2 * np.pi / m
        U, PH = np.meshgrid(u, ph, indexing="ij")
        N = np.array([np.sqrt(1 - U**2) * np.cos(PH), np.sqrt(1 - U**2) * np.sin(PH), U])
        P = np.array(c)[:, None, None] + R_ * N
        return float(((inv(P, n) * N).sum(0) * wu[:, None]).sum() * R_**2 * 2 * np.pi / m)

    show("點電荷 1/r²：球半徑 1、3、偏心但包住、沒包住", flux(2, (0, 0, 0), 1), flux(2, (0, 0, 0), 3), flux(2, (0.5, 0.2, 0), 1), flux(2, (3, 0, 0), 1))
    show("改成 1/r³：球半徑 1、3", flux(3, (0, 0, 0), 1), flux(3, (0, 0, 0), 3))
    show("由 μ0、ε0 算出的速度（公尺／秒）", 1 / np.sqrt(1.25663706127e-6 * 8.8541878188e-12))
    # 平面波 E=(0,cos(x-t),0)、B=(0,0,cos(x-t))，c=1，任取一點
    E_ = lambda q, t: np.array([0 * q[0], np.cos(q[0] - t), 0 * q[0]])
    B_ = lambda q, t: np.array([0 * q[0], 0 * q[0], np.cos(q[0] - t)])
    q0, t0, h = np.array([0.3, -0.7, 1.1]), 0.4, 1e-5
    dt_ = lambda G: (G(q0, t0 + h) - G(q0, t0 - h)) / (2 * h)
    show("平面波：div E、div B、curl E＋∂B/∂t、curl B－∂E/∂t 的大小", abs(div(lambda q: E_(q, t0), q0)), abs(div(lambda q: B_(q, t0), q0)), abs(curl3(lambda q: E_(q, t0), q0) + dt_(B_)).max(), abs(curl3(lambda q: B_(q, t0), q0) - dt_(E_)).max())

    # 三維 Yee 格子：B 放面上、E 放邊上，週期邊界，c=1、格距 1
    fd = lambda a, i: np.roll(a, -1, i) - a
    bd = lambda a, i: a - np.roll(a, 1, i)
    rot = lambda G, d: np.array([d(G[2], 1) - d(G[1], 2), d(G[0], 2) - d(G[2], 0), d(G[1], 0) - d(G[0], 1)])
    dv = lambda G, d: d(G[0], 0) + d(G[1], 1) + d(G[2], 2)
    n = 24
    B3 = rot(r.standard_normal((3, n, n, n)), fd)  # 由旋度得到，散度是 0
    E3 = rot(r.standard_normal((3, n, n, n)), bd)
    bad3 = r.standard_normal((3, n, n, n))
    ddt = 0.5
    for _ in range(400):
        B3 = B3 - ddt * rot(E3, fd)
        E3 = E3 + ddt * rot(B3, bd)
    show("Yee 格子走 400 步：div B、div E 的相對大小", abs(dv(B3, fd)).max() / abs(B3).max(), abs(dv(E3, bd)).max() / abs(E3).max())
    show("對照：隨機場的散度相對大小", abs(dv(bad3, fd)).max() / abs(bad3).max())
    # 一維脈衝：走 300 個時間單位後的位置
    m = 1000
    xs = np.arange(m)
    Ey = np.exp(-(((xs - 200) / 15) ** 2))
    Bz = np.exp(-(((xs + 0.5 + 0.25 - 200) / 15) ** 2))  # 半格、半步
    for _ in range(600):
        Bz = Bz - 0.5 * (np.roll(Ey, -1) - Ey)
        Ey = Ey - 0.5 * (Bz - np.roll(Bz, 1))
    show("脈衝走 300 個時間單位：移動的距離", xs[Ey.argmax()] - 200)

    # 隨機「網路」：直接輸出場，或先輸出 A 再取旋度
    K_, c_, b_ = r.standard_normal((40, 3)), r.standard_normal((40, 3)), r.uniform(0, 6, 40)
    raw = lambda q: np.cos(K_ @ q + b_) @ c_
    safe = lambda q: np.cos(K_ @ q + b_) @ np.cross(K_, c_)  # A = Σ c sin(k·x+b) 的旋度
    pts = r.standard_normal((200, 3))
    rms = lambda G: float(np.sqrt(np.mean([div(G, q) ** 2 for q in pts])))
    show("隨機函數的散度（均方根）：直接輸出", rms(raw))
    show("隨機函數的散度（均方根）：先輸出 A 再取旋度", rms(safe))

    # §8.1 換座標：用公式算，再和直角座標的結果比
    def frame(kind, q):
        """回傳 (直角座標位置, 三個單位向量排成的列, 三個放大倍率)。"""
        a, b, c = q
        if kind == "球":
            st, ct, sp, cp = np.sin(b), np.cos(b), np.sin(c), np.cos(c)
            return a * np.array([st * cp, st * sp, ct]), np.array([[st * cp, st * sp, ct], [ct * cp, ct * sp, -st], [-sp, cp, 0]]), np.array([1, a, a * st])
        return np.array([a * np.cos(b), a * np.sin(b), c]), np.array([[np.cos(b), np.sin(b), 0], [-np.sin(b), np.cos(b), 0], [0, 0, 1]]), np.array([1, a, 1])

    f3 = lambda p: np.sin(p[0]) * p[1] + p[2] ** 2 * p[0]
    F3 = lambda p: np.array([p[0] * p[1] + p[2], np.sin(p[1] * p[2]), p[0] ** 2 - p[2] ** 3 * p[1]])
    h3 = 1e-4
    D3 = lambda g, q, i: (g(q + h3 * np.eye(3)[i]) - g(q - h3 * np.eye(3)[i])) / (2 * h3)

    def by_formula(kind, F, q):
        H = lambda u: frame(kind, u)[2]
        comp = lambda u: frame(kind, u)[1] @ F(frame(kind, u)[0])
        h_ = H(q)
        dv_ = sum(D3(lambda u: H(u).prod() / H(u)[i] * comp(u)[i], q, i) for i in range(3)) / h_.prod()
        cu = [(D3(lambda u: H(u)[k] * comp(u)[k], q, j) - D3(lambda u: H(u)[j] * comp(u)[j], q, k)) / (h_[j] * h_[k]) for j, k in ((1, 2), (2, 0), (0, 1))]
        return dv_, np.array(cu)

    for kind in ("球", "圓柱"):
        err = [0.0, 0.0, 0.0, 0.0]
        for _ in range(50):
            q = np.array([r.uniform(0.5, 2), r.uniform(0.3, 2.8), r.uniform(-1, 1)])
            P, R3, h_ = frame(kind, q)
            g_ = np.array([D3(lambda u: f3(frame(kind, u)[0]), q, i) for i in range(3)]) / h_
            gc = np.array([D3(f3, P, i) for i in range(3)])
            lap = by_formula(kind, lambda p: np.array([np.cos(p[0]) * p[1] + p[2] ** 2, np.sin(p[0]), 2 * p[2] * p[0]]), q)[0]
            dv_, cu = by_formula(kind, F3, q)
            new = [abs(g_ - R3 @ gc).max(), abs(dv_ - div(F3, P)), abs(cu - R3 @ curl3(F3, P)).max(), abs(lap - (-np.sin(P[0]) * P[1] + 2 * P[0]))]
            err = [max(x, y) for x, y in zip(err, new)]
        show(f"{kind}座標：梯度、散度、旋度、Laplacian 與直角座標的最大差", err)
    q = np.array([1.3, 0.8, 0.5])
    naive = sum(D3(lambda u: (frame("球", u)[1] @ frame("球", u)[0])[i], q, i) / frame("球", q)[2][i] for i in range(3))
    show("(x,y,z) 的散度：正確公式、忘記放大倍率", by_formula("球", lambda p: p, q)[0], naive)
    # 球面均勻取點：正確做法與「緯度直接均勻」
    N_ = 400000
    good, wrong = np.arccos(r.uniform(-1, 1, N_)), r.uniform(0, np.pi, N_)
    polar = lambda a: float(np.mean(np.abs(np.cos(a)) > np.cos(np.pi / 6)))
    show("離兩極 30 度以內的比例：正確取點、θ 均勻、理論值", polar(good), polar(wrong), 1 - np.cos(np.pi / 6), 1 / 3)
    # n 維只和半徑有關的函數
    p5 = np.array([0.6, -0.4, 0.9, 0.3, 0.5])
    lapn = lambda g: sum((g(p5 + 1e-3 * e) - 2 * g(p5) + g(p5 - 1e-3 * e)) / 1e-6 for e in np.eye(5))
    nr = lambda p: float(np.sqrt(p @ p))
    show("5 維 Laplacian：1/r³、r²（公式 2n）", lapn(lambda p: nr(p) ** -3), lapn(lambda p: nr(p) ** 2))
    rs = np.linspace(0.01, 20, 200000)
    show("100 維高斯：半徑最可能的值、√99", rs[(99 * np.log(rs) - rs**2 / 2).argmax()], np.sqrt(99))

    # §8.3 微分形式：格子版的 d（邊減、面繞一圈），數洞
    def mesh(n, holes):
        """n×n 方格，挖掉 holes 列出的格子；回傳 d0（邊×點）、d1（面×邊）。"""
        V = lambda i, j: i * (n + 1) + j
        E = [(V(i, j), V(i + 1, j)) for i in range(n) for j in range(n + 1)] + [(V(i, j), V(i, j + 1)) for i in range(n + 1) for j in range(n)]
        idx = {e: k for k, e in enumerate(E)}
        d0 = np.zeros((len(E), (n + 1) ** 2))
        for k, (a, b) in enumerate(E):
            d0[k, a], d0[k, b] = -1, 1
        cells = [(i, j) for i in range(n) for j in range(n) if (i, j) not in holes]
        d1 = np.zeros((len(cells), len(E)))
        for k, (i, j) in enumerate(cells):
            a, b, c, d_ = V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)
            for e, s_ in (((a, b), 1), ((b, c), 1), ((d_, c), -1), ((a, d_), -1)):
                d1[k, idx[e]] = s_
        return d0, d1

    cnt, dd = [], 0.0
    for holes in ((), ((2, 2),), ((1, 1), (5, 4), (3, 6))):
        d0, d1 = mesh(8, holes)
        dd = max(dd, abs(d1 @ d0).max())
        cnt.append(d0.shape[0] - np.linalg.matrix_rank(d1) - np.linalg.matrix_rank(d0))
    show("格子上 d 做兩次的最大值", dd)
    show("旋度為 0 卻不是梯度的個數：0、1、3 個洞", cnt)
    # 電磁場的 2-形式：座標 (t,x,y,z)，F = E∧dt + B，檢查 dF=0
    def FF(p):
        t_, q = p[0], p[1:]
        # 由任意位能 (φ, A) 產生 E=-∇φ-∂A/∂t、B=∇×A
        A = lambda u: np.array([np.sin(u[2] * u[0]), u[1] ** 2 * u[3], np.cos(u[1] + u[0]) * u[2]])
        ph_ = lambda u: np.sin(u[1]) * u[2] + u[3] * u[0]
        k_ = 1e-3
        d_ = lambda g, i: (g(p + k_ * np.eye(4)[i]) - g(p - k_ * np.eye(4)[i])) / (2 * k_)
        dA = np.array([d_(A, i) for i in range(4)])
        E = -np.array([d_(ph_, i) for i in (1, 2, 3)]) - dA[0]
        B = np.array([dA[2][2] - dA[3][1], dA[3][0] - dA[1][2], dA[1][1] - dA[2][0]])
        M_ = np.zeros((4, 4))
        M_[1:, 0], M_[0, 1:] = E, -E
        M_[1, 2], M_[2, 3], M_[3, 1] = B[2], B[0], B[1]
        M_[2, 1], M_[3, 2], M_[1, 3] = -B[2], -B[0], -B[1]
        return M_
    p4 = np.array([0.3, 0.5, -0.4, 0.8])
    G = np.array([(FF(p4 + 1e-3 * e) - FF(p4 - 1e-3 * e)) / 2e-3 for e in np.eye(4)])
    show("四維電磁場 dF 的四個分量", [G[a, b, c] + G[b, c, a] + G[c, a, b] for a, b, c in ((1, 2, 3), (0, 1, 2), (0, 2, 3), (0, 3, 1))])
    # 排名：A−B=3、B−C=2、A−C=2
    d0 = np.array([[1.0, -1, 0], [0, 1, -1], [1, 0, -1]])
    y = np.array([3.0, 2, 2])
    sc = np.linalg.lstsq(d0, y, rcond=None)[0]
    show("三個模型的分數、能解釋的差距", sc, d0 @ sc)
    show("分數無法解釋的部分、占平方和的比例", y - d0 @ sc, ((y - d0 @ sc) ** 2).sum() / (y**2).sum())

    # 筆記寫的數字：名稱 → (數字, 容許誤差)
    note = {
        "上升最快的角度、速率；梯度的角度、長度": ([80.54, 12.17, 80.54, 12.17], 0.01),
        "往外噴：散度、旋度": ([2, 0], 1e-6),
        "繞圈：散度、旋度": ([0, 2], 1e-6),
        "直流：散度、旋度": ([0, -1], 1e-6),
        "有洞的漩渦：散度、旋度": ([0, 0], 1e-6),
        "剛體旋轉 ω=(1,2,3)：旋度": ([2, 4, 6], 1e-6),
        "旋度(梯度) 的大小": ([0], 1e-6),
        "散度(旋度)": ([0], 1e-6),
        "旋度公式與數值的差": ([0], 1e-6),
        "散度定理：穿出邊界、內部散度總和": ([14.92, 14.92], 0.005),
        "Green 定理：繞邊界一圈、內部旋度總和": ([7.854, 7.854], 0.001),
        "有洞的漩渦：圍住原點一圈（半徑 1、3）、不圍住": ([6.283, 6.283, 0], 0.001),
        "分解：梯度部分的旋度、剩下部分的散度、兩者內積（相對大小）": ([0, 0, 0], 1e-12),
        "對抗 100 步後的距離：直接更新、先試走一步": ([1.645, 0.608], 0.001),
        "理論值": ([1.645, 0.608], 0.001),
        "200 維、抽 1 次：平均、標準差（正確值）": ([201, 14, 201], 0.6),
        "200 維、抽 10 次：平均、標準差（正確值）": ([201, 4.5, 201], 0.6),
        "200 維、抽 100 次：平均、標準差（正確值）": ([201, 1.4, 201], 0.6),
        "點電荷 1/r²：球半徑 1、3、偏心但包住、沒包住": ([12.566, 12.566, 12.566, 0], 0.001),
        "改成 1/r³：球半徑 1、3": ([12.57, 4.19], 0.005),
        "由 μ0、ε0 算出的速度（公尺／秒）": ([299792458], 1),
        "平面波：div E、div B、curl E＋∂B/∂t、curl B－∂E/∂t 的大小": ([0, 0, 0, 0], 1e-9),
        "Yee 格子走 400 步：div B、div E 的相對大小": ([0, 0], 1e-13),
        "對照：隨機場的散度相對大小": ([2.4], 0.05),
        "脈衝走 300 個時間單位：移動的距離": ([300], 0.5),
        "隨機函數的散度（均方根）：直接輸出": ([4.8], 0.05),
        "隨機函數的散度（均方根）：先輸出 A 再取旋度": ([0], 1e-9),
        "球座標：梯度、散度、旋度、Laplacian 與直角座標的最大差": ([0, 0, 0, 0], 1e-5),
        "圓柱座標：梯度、散度、旋度、Laplacian 與直角座標的最大差": ([0, 0, 0, 0], 1e-5),
        "(x,y,z) 的散度：正確公式、忘記放大倍率": ([3, 1], 1e-5),
        "離兩極 30 度以內的比例：正確取點、θ 均勻、理論值": ([0.134, 0.333, 0.134, 0.333], 0.003),
        "5 維 Laplacian：1/r³、r²（公式 2n）": ([0, 10], 1e-4),
        "100 維高斯：半徑最可能的值、√99": ([9.95, 9.95], 0.001),
        "格子上 d 做兩次的最大值": ([0], 1e-12),
        "旋度為 0 卻不是梯度的個數：0、1、3 個洞": ([0, 1, 3], 0),
        "四維電磁場 dF 的四個分量": ([0, 0, 0, 0], 1e-8),
        "三個模型的分數、能解釋的差距": ([5 / 3, -1 / 3, -4 / 3, 2, 1, 3], 1e-9),
        "分數無法解釋的部分、占平方和的比例": ([1, 1, -1, 0.176], 0.001),
    }
    bad = [q for q, (v, tol) in note.items() if any(abs(a - b) > tol for a, b in zip(GOT[q], v))]
    print("與筆記不符：" + "、".join(bad) if bad else f"{len(note)} 項全部與筆記相符")
    raise SystemExit(bool(bad))
