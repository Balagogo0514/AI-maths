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
    }
    bad = [q for q, (v, tol) in note.items() if any(abs(a - b) > tol for a, b in zip(GOT[q], v))]
    print("與筆記不符：" + "、".join(bad) if bad else f"{len(note)} 項全部與筆記相符")
    raise SystemExit(bool(bad))
