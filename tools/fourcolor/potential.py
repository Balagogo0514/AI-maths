"""Kostochka–Yancey 定理的實測（圖論 §8.14）。只用標準庫，約 10–30 秒。

一、Ore 合成造出的圖都是臨界圖，邊數剛好等於下界（k = 4、5、6）。
二、n = 4 以及 6 到 26：都有剛好達到下界 ceil((5n-2)/3) 的 4-臨界圖。
三、位能 5|R| - 3E(R)：4-臨界圖的每個真子集，位能都比整張圖至少高 3。
四、直接執行推導：塗好 R、同色壓成一點、取出臨界圖、換回 R。
定理本身是引用，這裡只是抽查，不是證明。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from grotzsch import can, edges, is_critical, without
from threecolor import cdcl, graph, three_colour


def colourable(adj, k):
    """能不能 k 著色；能的話再核對一次塗色。"""
    col = cdcl(adj, k)
    assert col is None or all(col[v] != col[y] for v in adj for y in adj[v])
    return col is not None


def complete(k):
    return {i: set(range(k)) - {i} for i in range(k)}


def ore(A, B, r):
    """Ore 合成：A 拿掉一條邊 xy，B 的一點 z 拆成兩半，分別黏到 x、y。"""
    x, y = r.choice(edges(A))
    z = r.choice(sorted(B))
    nb = sorted(B[z])
    r.shuffle(nb)
    cut = r.randint(1, len(nb) - 1)
    new = {v: len(A) + i for i, v in enumerate(v for v in sorted(B) if v != z)}
    H = without(A, x, y)
    for v in new:
        H[new[v]] = {new[w] for w in B[v] if w != z}
    for p, half in ((x, nb[:cut]), (y, nb[cut:])):
        for w in half:
            H[p].add(new[w])
            H[new[w]].add(p)
    return H


def random_ore(k, parts, r):
    P = [complete(k) for _ in range(parts)]
    while len(P) > 1:
        a = P.pop(r.randrange(len(P)))
        b = P.pop(r.randrange(len(P)))
        P.append(ore(a, b, r))
    return P[0]


def critical_part(G, r):
    """一直刪邊，直到再刪就能 3 著色；去掉孤立點。"""
    E = edges(G)
    r.shuffle(E)
    for e in E:
        H = without(G, *e)
        if not can(H):
            G = H
    return {v: s for v, s in G.items() if s}


def random_critical(n, m, r):
    while True:
        G = graph(r.sample(list(itertools.combinations(range(n), 2)), m), range(n))
        if not can(G):
            return critical_part(G, r)


# ---------- 一、二：下界 ----------
def ore_check(job):
    """回傳 (張數, 是臨界圖, 邊數剛好等於下界)。"""
    k, parts = job
    r = random.Random(100 * k + parts)
    st = [0, 0, 0]
    for _ in range(25):
        G = random_ore(k, parts, r)
        n, E = len(G), edges(G)
        st[0] += 1
        st[1] += not colourable(G, k - 1) and all(colourable(without(G, *e), k - 1) for e in E)
        st[2] += 2 * (k - 1) * len(E) == (k + 1) * (k - 2) * n - k * (k - 3)
    return k, st


def tight(top=26):
    """從 4、6、8 個頂點的三張圖出發，一直和 K4 合成；回傳達到下界的 n。"""
    r = random.Random(1)
    wheel = graph([(i, (i + 1) % 5) for i in range(5)] + [(i, 5) for i in range(5)])
    while True:                                         # 8 個頂點、13 條邊：隨機搜尋
        eight = random_critical(8, 15, r)
        if len(eight) == 8 and len(edges(eight)) == 13:
            break
    good = []
    for G in (complete(4), wheel, eight):
        while len(G) <= top:
            if is_critical(G) and len(edges(G)) == -((2 - 5 * len(G)) // 3):
                good.append(len(G))
            G = ore(G, complete(4), r)
    return sorted(good)


# ---------- 三：位能差距 ----------
def rho(G, R):
    return 5 * len(R) - 3 * sum(a in R and b in R for a, b in edges(G))


def gap(G):
    """所有真子集（不是空的）的最小位能，減去整張圖的位能。"""
    V = sorted(G)
    n = len(V)
    bit = {v: 1 << i for i, v in enumerate(V)}
    nb = [sum(bit[w] for w in G[v]) for v in V]
    p = [0] * (1 << n)
    for m in range(1, 1 << n):
        low = m & -m
        p[m] = p[m ^ low] + 5 - 3 * bin(nb[low.bit_length() - 1] & m).count('1')
    return min(p[1:-1]) - p[-1]


def gap_ore(seed):
    r = random.Random(seed)
    return [gap(random_ore(4, parts, r)) for parts in (2, 3, 4) for _ in range(5)]


def gap_random(seed):
    r = random.Random(seed)
    out = []
    while len(out) < 15:
        n = r.randint(8, 17)
        G = random_critical(n, int(2.5 * n), r)
        if len(G) <= 14:
            out.append(gap(G))
    return out


# ---------- 四：推導的每一步 ----------
def steps(seed, count=125):
    """回傳 (次數, 換回後剛好是整張圖的次數)。"""
    r = random.Random(seed)
    whole = done = 0
    while done < count:
        G = random_ore(4, r.randint(2, 4), r) if done % 2 else random_critical(12, 32, r)
        if len(G) < 5:
            continue
        V = sorted(G)
        R = set(r.sample(V, r.randint(4, len(V) - 1)))
        col = three_colour({v: G[v] & R for v in V if v in R})
        assert col is not None                          # 1. 真子圖能 3 著色
        t = max(V) + 1                                  # 三角形是 t、t+1、t+2
        f = {v: t + col[v] if v in R else v for v in V}
        H = graph([(f[a], f[b]) for a, b in edges(G) if f[a] != f[b]] + [(t, t + 1), (t, t + 2), (t + 1, t + 2)])
        assert not can(H)                               # 2. 壓完仍不能 3 著色
        W = critical_part(H, r)
        assert len(W) < len(V) or len(R) < 4
        assert rho(W, set(W)) <= 2                      # 3. 更小的臨界圖，位能至多 2
        assert any(v >= t for v in W)                   # 4. 一定用到三角形的點
        N = {v for v in W if v < t} | R
        assert rho(G, N) <= rho(G, R) - 3
        done += 1
        whole += N == set(V)
    return done, whole


if __name__ == '__main__':
    with Pool() as p:
        a = p.map_async(ore_check, [(k, t) for k in (6, 5, 4) for t in range(7, 0, -1)], 1)
        b = p.apply_async(tight)
        c = p.map_async(gap_ore, range(1, 41), 1)
        d = p.map_async(gap_random, range(1, 41), 1)
        e = p.map_async(steps, range(1, 41), 1)
        by_k = collections.defaultdict(lambda: [0, 0, 0])
        for k, st in a.get():
            by_k[k] = [x + y for x, y in zip(by_k[k], st)]
        ns, c, d, e = b.get(), sum(c.get(), []), sum(d.get(), []), e.get()
    bad = 0
    for name, got, want in (
            *((f'k={k} 的 Ore 圖（張數, 臨界, 剛好等於下界）', by_k[k], [175] * 3) for k in (4, 5, 6)),
            ('達到下界的 n', ns, [4, *range(6, 27)]),
            ('位能差距，Ore 圖（張數, 最小, 剛好是 3）', (len(c), min(c), c.count(3)), (600, 3, 600)),
            ('位能差距，隨機取出（張數, 最小, 剛好是 3）', (len(d), min(d), d.count(3)), (600, 3, 446)),
            ('推導的每一步都成立（次數）', sum(x for x, _ in e), 5000)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    print('     其中換回後剛好是整張圖', sum(y for _, y in e))
    sys.exit(bad > 0)
