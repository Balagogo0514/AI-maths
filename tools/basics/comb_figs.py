"""重算 docs/Combinatorics.md 後來新增六張圖的數字（只用標準庫，約 1 秒）。

用法：python3 tools/basics/comb_figs.py
數字不符時以非 0 結束。都是小規模的窮舉，數值相符不等於證明。
"""
import sys
from itertools import combinations, permutations, product
from math import comb, prod

BAD = 0


def check(name, got, want):
    global BAD
    ok = got == want
    BAD += not ok
    print("相符" if ok else "不符", name, got, "" if ok else f"筆記寫 {want}")


# §3 走格子：往右 4、往上 3，每個路口有幾種走法
GRID = {(0, 0): 1}
for x, y in product(range(5), range(4)):
    if x or y:
        GRID[x, y] = GRID.get((x - 1, y), 0) + GRID.get((x, y - 1), 0)
walks = [w for w in product("RU", repeat=7) if w.count("U") == 3]
check("走到右上角：逐格相加、窮舉、C(7,3)", (GRID[4, 3], len(walks), comb(7, 3)), (35, 35, 35))
check("每個路口都等於組合數", all(v == comb(x + y, x) for (x, y), v in GRID.items()), True)
MID = [(GRID[4 - k, k], comb(3, 3 - k)) for k in range(4)]
check("走 4 步時在哪個路口：前半 × 後半", MID, [(1, 1), (4, 3), (6, 3), (4, 1)])
check("加起來（Vandermonde）", sum(a * b for a, b in MID), 35)

# §4 容斥：3 封信的 6 種放法，每一種被算了幾次
PERM = list(permutations((1, 2, 3)))
FIX = [sum(v == i + 1 for i, v in enumerate(p)) for p in PERM]
check("每種放法放對幾封", FIX, [3, 1, 1, 0, 0, 1])
check("各項總和", [sum(comb(m, k) for m in FIX) for k in range(4)], [6, 6, 3, 1])
check("每種放法最後被算幾次（只有全錯的是 1）", [sum((-1) ** k * comb(m, k) for k in range(4)) for m in FIX], [0, 0, 0, 1, 1, 0])
check("放對 m 封時，淨次數（m = 0 到 8）", [sum((-1) ** k * comb(m, k) for k in range(m + 1)) for m in range(9)], [1] + [0] * 8)


# §5.1 Catalan：不合法的括號，反射後變成「終點在 −2」的路
def bad_at(w):
    h = 0
    for i, s in enumerate(w):
        h += s
        if h < 0:
            return i
    return None


def reflect(w):
    i = bad_at(w)
    return w[: i + 1] + tuple(-s for s in w[i + 1:])


for n in range(1, 8):
    paths = [w for w in product((1, -1), repeat=2 * n) if sum(w) == 0]
    bad = [w for w in paths if bad_at(w) is not None]
    end = {w for w in product((1, -1), repeat=2 * n) if sum(w) == -2}
    ok = {reflect(w) for w in bad} == end and len(bad) == len(end) == comb(2 * n, n + 1)
    good = len(paths) - len(bad)
    if n == 3:
        check("n=3：全部、不合法、合法", (len(paths), len(bad), good), (20, 15, 5))
    BAD += not (ok and good == comb(2 * n, n) // (n + 1))
check("n=1 到 7：反射是一一對應，且差等於 Catalan 數", BAD, 0)
SHOW = (1, -1, -1, 1, 1, -1)  # ( ) ) ( ( )
check("圖中的例子：第幾步出錯、反射後", (bad_at(SHOW) + 1, reflect(SHOW)), (3, (1, -1, -1, -1, -1, 1)))

# §6.1 1 到 12 依「除到變奇數」分成 6 串
CH = {}
for v in range(1, 13):
    o = v
    while o % 2 == 0:
        o //= 2
    CH.setdefault(o, []).append(v)
check("6 串", CH, {1: [1, 2, 4, 8], 3: [3, 6, 12], 5: [5, 10], 7: [7], 9: [9], 11: [11]})
check("同一串裡，小的整除大的", all(b % a == 0 for c in CH.values() for a, b in combinations(c, 2)), True)
check("取 7 個，每一種都有兩個在同一串", all(len({next(o for o in CH if v in CH[o]) for v in s}) < 7 for s in combinations(range(1, 13), 7)), True)

# §6.2 23 個人有幾對
check("23 人的對數", comb(23, 2), 253)
P23 = 1 - prod((365 - i) / 365 for i in range(23))
check("精確機率、把 253 對當成互不影響的估計", (round(P23, 4), round(1 - (364 / 365) ** 253, 4)), (0.5073, 0.5005))
check("平均有幾對同一天", round(253 / 365, 3), 0.693)
check("和我同一天要一半機會，需要幾個別人", next(n for n in range(1, 999) if 1 - (364 / 365) ** n >= 0.5), 253)

# §6.3 為什麼 6 個人一定有：甲的 5 條線至少 3 條同色
check("5 條線塗兩色，多的那色至少幾條", min(max(c.count(0), c.count(1)) for c in product((0, 1), repeat=5)), 3)
check("甲連到乙丙丁同色時，三人之間 8 種塗法都有同色三角形",
      sum(1 for c in product((0, 1), repeat=3) if 0 in c or len(set(c)) == 1), 8)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
