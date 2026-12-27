# 重算 docs/Taylor.md、Logarithm.md、Chain-Rule.md、Cauchy-Equation.md 標「已驗證」的敘述。只用 Python 標準庫；數字不符以非 0 結束。
import math, cmath, random, sys
from fractions import Fraction as Q
bad = 0
def ck(name, got, want, tol=0):
    global bad
    g, w = (list(x) if isinstance(x, (list, tuple)) else [x] for x in (got, want))
    ok = len(g) == len(w) and all(a == b or abs(a - b) <= tol for a, b in zip(g, w)); bad += not ok
    print('相符' if ok else '不符', name, '' if ok else f'算出 {g}，筆記寫 {w}')
r = random.Random(0); F = math.factorial
# ── 泰勒
ps = lambda x, n: sum((-1)**k * x**(2*k + 1) / F(2*k + 1) for k in range(n // 2 + 1))
ck('泰勒 §6.2 sin 0.1 與 P1、P3、P5', [math.sin(.1), ps(.1, 1), ps(.1, 3), ps(.1, 5)], [.0998334166, .1, .0998333333, .0998334167], 6e-11)
n = 0
for _ in range(2000):
    x, k = r.uniform(-6, 6), r.randint(0, 25)
    e = abs(math.exp(x) - math.fsum(x**j / F(j) for j in range(k + 1))); s = abs(math.sin(x) - math.fsum((0, 1, 0, -1)[j % 4] * x**j / F(j) for j in range(k + 1)))
    n += e <= math.exp(max(x, 0)) * abs(x)**(k+1) / F(k+1) + 1e-12 and s <= abs(x)**(k+1) / F(k+1) + 1e-12
ck('泰勒 §7.4 誤差不超過上界的次數', n, 2000)
ck('泰勒 §7.4 x=10：第 10、20、40 項之後的誤差 / e^10', [abs(math.exp(10) - math.fsum(10**j / F(j) for j in range(k + 1))) / math.exp(10) for k in (10, 20, 40)], [.41696, .00159, 0], 5e-5)
g = lambda x, n: sum((-1)**k * x**(2*k) for k in range(n // 2 + 1)); f = lambda x: 1 / (1 + x*x)
ck('泰勒 §6.3 1/(1+x²) 在 0.5 的誤差（n=4,8,16）', [abs(g(.5, k) - f(.5)) for k in (4, 8, 16)], [.0125, .00078, .000003], 5e-5)
ck('泰勒 §6.3 在 1.2 的誤差（n=4,8,16）', [abs(g(1.2, k) - f(1.2)) for k in (4, 8, 16)], [1.22, 2.54, 10.91], .005)
ck('泰勒 §6.3 e^(-1/x²) 在 0.5 與 0.1', [math.exp(-4), math.exp(-100) * 1e44], [.018, 3.7], .05)
t = s = 1.0
for k in range(1, 200): t *= -20 / k; s += t
ck('泰勒 §7.5 直接加 e^-20（×1e-9）', [s * 1e9, math.exp(-20) * 1e9, 1 / math.fsum(20.0**j / F(j) for j in range(100)) * 1e9], [6.15, 2.06, 2.06], .01)
ck('泰勒 §7.5 最大的一項（千萬）', 20.0**20 / F(20) / 1e7, 4.3, .05)
# ── 對數
n = 0
for _ in range(1000):
    a, b, M, N = (r.uniform(.1, 9) for _ in range(4)); p = r.uniform(-5, 5)
    if abs(a - 1) < .01 or abs(b - 1) < .01: n += 1; continue
    L = lambda x, a=a: math.log(x) / math.log(a)
    n += all(abs(z) < 1e-9 * (1 + 1 / abs(math.log(a))**2) for z in (L(M*N) - L(M) - L(N), L(M/N) - L(M) + L(N), L(M**p) - p*L(M), L(M) - math.log(M, b) / math.log(a, b), a**L(M) - M))
ck('對數 五條公式各 1,000 組', n, 1000)
ck('對數 §10.3 導數 1/(x ln a)', max(abs((math.log(x + 1e-6, a) - math.log(x - 1e-6, a)) / 2e-6 - 1 / (x * math.log(a))) for x in (.5, 1, 3) for a in (2, 10, .5)), 0, 1e-7)
p = 1.0
for _ in range(1000): p *= .1
ck('對數 §10.4 連乘 1,000 次 0.1、取對數相加', [p, sum(math.log(.1) for _ in range(1000))], [0, -2302.585], 1e-3)
ck('對數 §10.4 log(e^-1000+e^-1001)', [math.exp(-1000) + math.exp(-1001), -1000 + math.log(1 + math.exp(-1))], [0, -999.687], 5e-4)
ck('對數 §12.4 log(x²) 在 x=-3', [math.log((-3)**2), 2 * math.log(3)], [2.197, 2.197], 5e-4)
ck('對數 §12.1 M=N=2 剛好相等', math.log(4) - 2 * math.log(2), 0, 1e-15)
# ── 鏈式法則
D = lambda f, x, h=1e-5: (f(x + h) - f(x - h)) / 2 / h
ck('鏈式 §5 30x(3x²+1)^4', [D(lambda x: (3*x*x + 1)**5, x) / (30*x*(3*x*x + 1)**4) for x in (.5, 1, -1.3)], [1, 1, 1], 1e-7)
g = lambda x: x*x * math.sin(1/x) if x else 0.0
ck('鏈式 §4.1 Δg=0 的點趨近 0', [max(abs(g(1 / (k * math.pi))) for k in range(1, 2000)), g(1e-7) / 1e-7], [0, 0], 1e-6)
ck('鏈式 §5.1 數線上的數字', [1.6**2 - 1.5**2, (1.6**4 - 1.5**4) / 9, D(lambda x: x**4 / 9, 1.5)], [.31, .166, 1.5], 5e-4)
ck('鏈式 §5.1 Δx=0.01、0.001 的比值', [((1.5 + h)**4 - 1.5**4) / 9 / h for h in (.01, .001)], [1.515, 1.5015], 1e-4)
ck('鏈式 §5.2 x² sin x 在 1', [2 * math.sin(1), math.cos(1), D(lambda x: x*x * math.sin(x), 1)], [1.683, .540, 2.223], 5e-4)
def D2(f, x, h=1e-3): return (f(x + h) - 2*f(x) + f(x - h)) / h / h
ck('鏈式 §5.3 sin(x²) 的二階導數在 1', [D2(lambda x: math.sin(x*x), 1), -4 * math.sin(1) + 2 * math.cos(1), -4 * math.sin(1)], [-2.285, -2.285, -3.366], 1e-3)
# ── 柯西：在 Q(√2) 上 f(p+q√2)=p−q√2
R2 = math.sqrt(2); val = lambda z: float(z[0]) + float(z[1]) * R2; fx = lambda z: float(z[0]) - float(z[1]) * R2
rq = lambda: (Q(r.randint(-50, 50), r.randint(1, 20)), Q(r.randint(-50, 50), r.randint(1, 20)))
def conj(z): return (z[0], -z[1])
n = 0
for _ in range(1000):
    a, b, q = rq(), rq(), Q(r.randint(-9, 9), r.randint(1, 9))
    n += conj((a[0]+b[0], a[1]+b[1])) == tuple(u+v for u, v in zip(conj(a), conj(b))) and conj((q*a[0], q*a[1])) == tuple(q*u for u in conj(a))
ck('柯西 §5.1 可加且對有理數倍線性', n, 1000)
ck('柯西 §5.1 99−70√2 與它的函數值', [99 - 70*R2, 99 + 70*R2], [.00505, 197.995], 5e-4)
def near(x, y, N=10000):
    """找 (p,q) 有理，使 p+q√2≈x、p−q√2≈y。"""
    return Q(round((x + y) / 2 * N), N), Q(round((x - y) / 2 / R2 * N), N)
e = 0
for _ in range(1000):
    x, y = r.uniform(-5, 5), r.uniform(-5, 5); z = near(x, y); e = max(e, abs(val(z) - x), abs(fx(z) - y))
ck('柯西 §5.1 圖形逼近平面上 1,000 個隨機點', e, 0, 2e-4)
ck('柯西 §10.2 恆為 0 或處處為正：f(x)=f(x/2)²', max(abs(math.exp(c*x) - math.exp(c*x/2)**2) for c in (-1, 2) for x in (-1, .5)), 0, 1e-12)
w = lambda z: cmath.exp(-1 / z**4) if z else 0
ck('柯西 §10.5 沿兩軸趨近 0', [abs(w(.1)), abs(w(.1j))], [0, 0], 1e-300)
ck('柯西 §10.5 沿 45° 方向：r=0.5、0.4', [abs(w(a * cmath.exp(1j * math.pi / 4))) / u for a, u in ((.5, 1e6), (.4, 1e16))], [8.9, 9.2], .05)
ck('柯西 §10.6 y=0 與 y=x²（x≥0）都滿足 y\'=2√|y|', max(abs(D(lambda x: x*x, x) - 2 * math.sqrt(x*x)) for x in (.1, 1, 3)), 0, 1e-8)
def I(a, b, n=20000):
    """∫dx/x，用 x=±e^t 換元後的梯形法。"""
    s = 1 if a > 0 else -1; u, v = math.log(abs(a)), math.log(abs(b)); h = (v - u) / n; return math.fsum(h * (s*math.exp(u + (i + .5)*h)) / (s*math.exp(u + (i + .5)*h)) for i in range(n))
ck('柯西 §10.7 ∫_{-1}^{2} dx/x：對稱、不對稱', [I(-1, -1e-6) + I(1e-6, 2), I(-1, -1e-6) + I(2e-6, 2)], [.693, 0], 5e-4)
print('全部相符' if not bad else f'{bad} 項不符'); sys.exit(bad > 0)
