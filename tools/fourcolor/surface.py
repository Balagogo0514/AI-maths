"""曲面著色的實測（圖論 §8.8）。只用標準庫，約 10–30 秒。

一、Heawood 數和完全圖的虧格公式吻合（只是算術）。
二、列出 K4、K6、K7 所有「每個面都是三角形」的畫法，看是哪一種曲面。
三、隨機的環面三角剖分：真正需要幾種顏色。
"""
import collections
import itertools
import math
import random
import sys
from multiprocessing import Pool

from threecolor import cdcl
from tri import shuffle


def heawood(c):
    """Euler 示性數 c 的曲面，Heawood 公式給的顏色數。"""
    return (7 + math.isqrt(49 - 24 * c)) // 2


def arithmetic(top=20000):
    """公式和 K_n 的虧格公式不吻合的次數（可定向、不可定向；不含 K7 的例外）。"""
    bad = [0, 0]
    for i, (c, d) in enumerate(((lambda g: 2 - 2 * g, 12), (lambda g: 2 - g, 6))):
        need = lambda n: -(-(n - 3) * (n - 4) // d)
        for g in range(1, top + 1):
            h = heawood(c(g))
            bad[i] += not need(h) <= g < need(h + 1)
    return bad


def triangular(n):
    """K_n 的所有三角形畫法：每條邊恰在兩個三角形，每點周圍的三角形接成一圈。"""
    E, out = list(itertools.combinations(range(n), 2)), set()

    def one_ring(T, v):
        link = collections.defaultdict(list)
        for t in T:
            if v in t:
                a, b = (x for x in t if x != v)
                link[a].append(b)
                link[b].append(a)
        start = cur = next(iter(link))
        prev, k = None, 0
        while True:
            nxt = link[cur][0] if link[cur][0] != prev else link[cur][1]
            prev, cur, k = cur, nxt, k + 1
            if cur == start:
                return k == n - 1

    def go(T, count):
        e = next((e for e in E if count[e] < 2), None)
        if e is None:
            if all(one_ring(T, v) for v in range(n)):
                out.add(frozenset(T))
            return
        last = max((t for t in T if set(e) <= set(t)), default=(-1,))
        for w in range(n):
            t = tuple(sorted((*e, w)))
            if w in e or t in T or t < last:            # 同一條邊的兩個三角形依序選
                continue
            sides = list(itertools.combinations(t, 2))
            if all(count[s] < 2 for s in sides):
                go(T + [t], count + collections.Counter(sides))
    go([], collections.Counter())
    return out


def orientable(T):
    """能不能把所有三角形定成一致的方向。"""
    T = list(T)
    sign, todo = {T[0]: 1}, [T[0]]

    def d(t, e):                                        # t = (x<y<z)，依 x→y→z→x 走時 e 的方向
        return -1 if e == (t[0], t[2]) else 1
    while todo:
        t = todo.pop()
        for e in itertools.combinations(t, 2):
            u = next(x for x in T if x != t and set(e) <= set(x))
            s = -sign[t] * d(t, e) * d(u, e)
            if u not in sign:
                sign[u] = s
                todo.append(u)
            elif sign[u] != s:
                return False
    return True


def drawings(n):
    A = triangular(n)
    return n, len(A), sorted({n - n * (n - 1) // 2 + len(T) for T in A}), sum(map(orientable, A))


def euler(N):
    nxt = {(a, b): (b, N[b][a]) for a in range(len(N)) for b in N[a]}
    seen, F = set(), 0
    for e in nxt:
        if e not in seen:
            F += 1
            while e not in seen:
                seen.add(e)
                e = nxt[e]
    return len(N) - len(nxt) // 2 + F


def has_k7(G):
    def go(k, cand):
        return k == 7 or any(go(k + 1, [w for w in cand if w > v and w in G[v]]) for v in cand)
    return go(0, sorted(G))


def torus(job):
    """n 個頂點的環面三角剖分：從規則的三角格開始隨機翻邊。"""
    n, seed, count = job
    random.seed(1000 * n + seed)
    st = collections.Counter()
    step = [1, 3, 2, -1, -3, -2]
    for _ in range(count):
        N = [{(v + step[i]) % n: (v + step[(i + 1) % 6]) % n for i in range(6)} for v in range(n)]
        shuffle(N, random.choice([0, 5, 20, 100, 1000]), random.choice([3, 4]))
        assert euler(N) == 0
        G = {v: set(N[v]) for v in range(n)}
        k = next(k for k in range(3, 9) if cdcl(G, k) is not None)
        st[k] += 1
        st['k7'] += k == 7 and has_k7(G)
    return n, st


if __name__ == '__main__':
    with Pool() as p:
        r_draw = p.map_async(drawings, (7, 6, 4), 1)
        r_tor = p.map_async(torus, [(n, s, 1000) for n in (80, 40, 20, 10) for s in range(10)], 1)
        draw, tor = {d[0]: d[1:] for d in r_draw.get()}, collections.defaultdict(collections.Counter)
        for n, st in r_tor.get():
            tor[n] += st
    rows = {n: [tor[n][k] for k in range(3, 8)] for n in (10, 20, 40, 80)}
    WANT = {10: [0, 1014, 7785, 1141, 60], 20: [0, 5312, 4651, 36, 1],
            40: [0, 7478, 2518, 4, 0], 80: [0, 8595, 1405, 0, 0]}
    bad = 0
    for name, got, want in (
            ('公式和完全圖的虧格不吻合（可定向, 不可定向）', arithmetic(), [0, 0]),
            ('K4 的三角形畫法（個數, 示性數, 可定向）', draw[4], (1, [2], 1)),
            ('K6 的三角形畫法', draw[6], (12, [1], 0)),
            ('K7 的三角形畫法', draw[7], (120, [0], 120)),
            *((f'環面，{n} 個頂點：需要 3 到 7 色的張數', rows[n], WANT[n]) for n in rows),
            ('需要 7 色的都含有 K7', [sum(tor[n][7] for n in rows), sum(tor[n]['k7'] for n in rows)], [61, 61])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)
