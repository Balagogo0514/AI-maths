"""重算 docs/Group-Theory.md 新增圖表中的內容（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/group_figs.py [--json 檔名]
結果不符時以非 0 結束。全部是小群的窮舉，不是一般情形的證明。
"""
import json
import sys
from itertools import combinations, permutations, product
from math import gcd

BAD = 0
OUT = {}


def check(name, got, want):
    global BAD
    BAD += got != want
    print("相符" if got == want else "不符", name, got, "" if got == want else f"筆記寫 {want}")


def mul(a, b):
    """a·b：先做 b 再做 a。"""
    return tuple(a[i] for i in b)


def inv(a):
    r = [0] * len(a)
    for i, v in enumerate(a):
        r[v] = i
    return tuple(r)


def gen(S, n):
    G = {tuple(range(n))}
    new = set(G)
    while new:
        new = {mul(a, b) for a in new for b in S} - G
        G |= new
    return G


def order(a):
    e = tuple(range(len(a)))
    k, x = 1, a
    while x != e:
        x, k = mul(x, a), k + 1
    return k


# 正三角形：0 上、1 左、2 右；r 是逆時針 120°，s 固定上面
e, r, s = (0, 1, 2), (1, 2, 0), (0, 2, 1)
D3 = {"e": e, "r": r, "r²": mul(r, r), "s": s, "sr": mul(s, r), "sr²": mul(s, mul(r, r))}
N = {v: k for k, v in D3.items()}
check("六個操作剛好是三個角的全部排列", set(N) == set(permutations(range(3))), True)
check("srs = r⁻¹", mul(s, mul(r, s)) == inv(r), True)
check("rs 與 sr", [N[mul(r, s)], N[mul(s, r)]], ["sr²", "sr"])
T = [[N[mul(a, b)] for b in D3.values()] for a in D3.values()]
OUT["table"], OUT["names"] = T, list(D3)
check("乘法表每列每欄都是六個各一次", all(len(set(x)) == 6 for x in T + list(map(list, zip(*T)))), True)
check("不對稱的格子（ab≠ba）", sum(T[i][j] != T[j][i] for i in range(6) for j in range(6)), 18)

# 陪集
H = {0, 4, 8}
check("Z12 裡 {0,4,8} 的陪集", sorted({tuple(sorted((g + h) % 12 for h in H)) for g in range(12)}), [(0, 4, 8), (1, 5, 9), (2, 6, 10), (3, 7, 11)])
cos = lambda K, left: sorted({tuple(sorted((N[mul(g, h)] if left else N[mul(h, g)]) for h in K)) for g in N})
check("D3 對 {e,s} 的左陪集", cos((e, s), True), [("e", "s"), ("r", "sr²"), ("r²", "sr")])
check("D3 對 {e,s} 的右陪集", cos((e, s), False), [("e", "s"), ("r", "sr"), ("r²", "sr²")])
R = (e, r, mul(r, r))
check("D3 對旋轉子群：左右相同", cos(R, True) == cos(R, False), True)

# A4 的子群大小：每個子群都能由至多兩個元素生成（窮舉到三個元素確認）
sgn = lambda p: sum(p[i] > p[j] for i, j in combinations(range(len(p)), 2)) % 2
A4 = [p for p in permutations(range(4)) if not sgn(p)]
sub = {frozenset(gen(c, 4)) for k in (1, 2, 3) for c in combinations(A4, k)}
check("A4 的子群大小", sorted({len(x) for x in sub}), [1, 2, 3, 4, 12])

# 第一同構定理：k → k mod 4
check("k mod 4 保持加法", all(((a + b) % 12) % 4 == (a % 4 + b % 4) % 4 for a in range(12) for b in range(12)), True)
check("核", [k for k in range(12) if k % 4 == 0], [0, 4, 8])

# 輪換
sg = (2, 0, 1, 4, 3, 5)
check("(1 3 2)(4 5) 的階", order(sg), 6)
x, back = tuple(range(6)), []
for k in range(7):
    back.append([i + 1 for i in range(6) if x[i] == i])
    x = mul(x, sg)
check("第 k 次後回到原位的數", back, [[1, 2, 3, 4, 5, 6], [6], [4, 5, 6], [1, 2, 3, 6], [4, 5, 6], [6], [1, 2, 3, 4, 5, 6]])


# 項鍊
def orbits(n, c):
    X = set(product(range(c), repeat=n))
    out = []
    while X:
        x = min(X)
        o = {x[i:] + x[:i] for i in range(n)}
        out.append(sorted(o))
        X -= o
    return out


check("3 顆珠子 2 色的軌道大小", sorted(len(o) for o in orbits(3, 2)), [1, 1, 3, 3])
check("Burnside：n=3、2 色與 n=4、3 色", [sum(c ** gcd(k, n) for k in range(n)) // n for n, c in ((3, 2), (4, 3))], [4, 24])
check("直接數", [len(orbits(3, 2)), len(orbits(4, 3))], [4, 24])


# 可解：不斷取換位子群
def derived(G, n):
    return gen({mul(mul(a, b), mul(inv(a), inv(b))) for a in G for b in G}, n)


for n, want in ((3, [6, 3, 1]), (4, [24, 12, 4, 1]), (5, [120, 60, 60])):
    G = set(permutations(range(n)))
    L = [len(G)]
    while L[-1] > 1 and (len(L) < 2 or L[-1] != L[-2]):
        G = derived(G, n)
        L.append(len(G))
    check(f"S{n} 一層層取換位子群的大小", L, want)

if "--json" in sys.argv:
    with open(sys.argv[sys.argv.index("--json") + 1], "w") as fh:
        json.dump(OUT, fh, ensure_ascii=False)
print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
