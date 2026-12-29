"""重算 docs/Algebra-Examples.md 新增圖表中的內容（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/algebra_figs.py
結果不符時以非 0 結束。Z[√2] 的元素 a+b√2 寫成 (a, b)。
"""
import sys
from math import gcd

BAD = 0


def check(name, got, want):
    global BAD
    BAD += got != want
    print("相符" if got == want else "不符", name, got, "" if got == want else f"筆記寫 {want}")


mul = lambda x, y: (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
N = lambda x: x[0] ** 2 - 2 * x[1] ** 2


def divides(d, x):
    """d 整除 x？用 x·共軛(d)/N(d)。"""
    u, v = mul(x, (d[0], -d[1]))
    return u % N(d) == 0 and v % N(d) == 0


# §1.2 單位：ε 的次方輪流落在 +1 與 -1 兩條曲線
p, P = (1, 0), []
for _ in range(7):
    P.append((p, N(p)))
    p = mul(p, (1, 1))
check("ε 的 0 到 6 次方與範數", P, [((1, 0), 1), ((1, 1), -1), ((3, 2), 1), ((7, 5), -1), ((17, 12), 1), ((41, 29), -1), ((99, 70), 1)])
box = [(a, b) for a in range(9) for b in range(7) if abs(N((a, b))) == 1]
check("8×6 範圍內的單位只有這四個", box, [(1, 0), (1, 1), (3, 2), (7, 5)])

# §1.3 質數的三種命運
primes = [p for p in range(2, 100) if all(p % d for d in range(2, p))]
fate = {p: len({x for x in range(p) if (x * x - 2) % p == 0}) for p in primes}
R = {r: [p for p in primes if p % 8 == r] for r in (1, 7, 3, 5)}
check("餘 1", R[1], [17, 41, 73, 89, 97])
check("餘 7", R[7], [7, 23, 31, 47, 71, 79])
check("餘 3", R[3], [3, 11, 19, 43, 59, 67, 83])
check("餘 5", R[5], [5, 13, 29, 37, 53, 61])
check("餘 1、7 都有兩個根，餘 3、5 都沒有", ({fate[p] for p in R[1] + R[7]}, {fate[p] for p in R[3] + R[5]}), ({2}, {0}))
rep = {p for p in primes for a in range(60) for b in range(60) if abs(N((a, b))) == p}
check("能寫成 ±(a²-2b²) 的質數", sorted(rep), sorted([2] + R[1] + R[7]))

# §1.5 理想是格子：陪集個數、欄空間與列空間
pts = [(a, b) for a in range(-14, 15) for b in range(-14, 15)]
check("a-3b 除以 7 餘 0 恰好是 (3+√2) 的倍數", all(divides((3, 1), x) == ((x[0] - 3 * x[1]) % 7 == 0) for x in pts), True)
check("(3,1) 與 (-1,2) 在理想裡且圍出面積 7", (divides((3, 1), (-1, 2)), 3 * 2 - 1 * -1), (True, 7))
check("a、b 都是偶數恰好是 (2) 的倍數", all(divides((2, 0), x) == (x[0] % 2 == x[1] % 2 == 0) for x in pts), True)
M = ((3, 2), (1, 3))  # ρ(3+√2)
col, row = [(M[0][j], M[1][j]) for j in (0, 1)], list(M)
check("ρ(3+√2) 的兩欄在理想裡嗎", [divides((3, 1), x) for x in col], [True, True])
check("ρ(3+√2) 的兩列在理想裡嗎", [divides((3, 1), x) for x in row], [False, False])

# §1.6 F9：1+t 的次方與 Frobenius
f9 = lambda x, y: tuple(v % 3 for v in mul(x, y))
x, W = (1, 0), []
for _ in range(8):
    W.append(x)
    x = f9(x, (1, 1))
check("1+t 的 0 到 7 次方", W, [(1, 0), (1, 1), (0, 2), (1, 2), (2, 0), (2, 2), (0, 1), (2, 1)])
check("第 8 次方回到 1", x, (1, 0))
cube = [W.index(f9(w, f9(w, w))) for w in W]
check("立方把第 k 個送到", cube, [0, 3, 6, 1, 4, 7, 2, 5])
check("立方等於把 t 換成 -t", all(W[cube[i]] == (w[0], -w[1] % 3) for i, w in enumerate(W)), True)

# §2.2 CRT 與 §2.3 乘法表
check("(x mod 4, x mod 3) 各不相同", len({(x % 4, x % 3) for x in range(12)}), 12)
check("加法與乘法都逐座標對得上", all(((x + y) % 12 % m, x * y % 12 % m) == ((x % m + y % m) % m, (x % m) * (y % m) % m) for x in range(12) for y in range(12) for m in (3, 4)), True)
T = [[i * j % 12 for j in range(12)] for i in range(12)]
check("乘法表中含 1 的列", [i for i in range(12) if 1 in T[i]], [1, 5, 7, 11])
check("第 1 到 11 欄中出現 0 的非零列", [i for i in range(1, 12) if 0 in T[i][1:]], [2, 3, 4, 6, 8, 9, 10])
check("恰好一種：非零元素不是單位就是零因子", all((gcd(i, 12) == 1) != (0 in T[i][1:]) for i in range(1, 12)), True)

# §2.4 k → 2^k mod 13
L = [pow(2, k, 13) for k in range(12)]
check("2^k mod 13", L, [1, 2, 4, 8, 3, 6, 12, 11, 9, 5, 10, 7])
check("加法變乘法", all(L[(i + j) % 12] == L[i] * L[j] % 13 for i in range(12) for j in range(12)), True)

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
