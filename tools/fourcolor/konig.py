"""Kőnig 定理的實測（圖論 §5.3）。只用標準庫，約 5 秒。

一、二分圖的邊用 Δ 色塗完：證明寫成演算法，檢查換色路走不到 u。
二、最大配對 = 最小覆蓋：照證明造出覆蓋，再和窮舉比對。
三、對照：非二分圖；以及 K_{n,n} 的邊著色（拉丁方陣）的個數。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from brooks import reach
from grotzsch import key, same
from vizing import second_class


def colour(E, D, st):
    """E 是 (左, 右) 的清單，可以有重邊；回傳每條邊的顏色，只用 D 色。"""
    at, col = collections.defaultdict(dict), {}            # at[頂點][顏色] = 邊的編號
    for i, (u, v) in enumerate(E):
        u, v = ('L', u), ('R', v)
        fu = [c for c in range(D) if c not in at[u]]
        fv = [c for c in range(D) if c not in at[v]]
        both = set(fu) & set(fv)
        if both:
            c = min(both)
            st['direct'] += 1
        else:
            a, b = fu[0], fv[0]
            path, x, q = [], v, a
            while q in at[x]:
                j = at[x][q]
                path.append(j)
                x = ('L', E[j][0]) if x[0] == 'R' else ('R', E[j][1])
                assert x != u and (x[0] == 'L') == (q == a)    # 走到左邊一定是用 a 色
                q = b if q == a else a
            for j in path:
                for w in (('L', E[j][0]), ('R', E[j][1])):
                    del at[w][col[j]]
            for j in path:
                col[j] = b if col[j] == a else a
                for w in (('L', E[j][0]), ('R', E[j][1])):
                    at[w][col[j]] = j
            c = a
            st['flip'] += 1
            st['long'] = max(st['long'], len(path))
        assert c not in at[u] and c not in at[v]
        col[i] = c
        at[u][c] = at[v][c] = i
    return col


def proper(E, col, D):
    ends = [(s, e[s], col[i]) for i, e in enumerate(E) for s in (0, 1)]
    return len(set(ends)) == len(ends) and set(col.values()) <= set(range(D))


def two_sides(G):
    s = {0: 0}
    for v in reach(G, 0):
        for y in G[v]:
            if s.setdefault(y, 1 - s[v]) == s[v]:
                return None
    return s


def cover_from_matching(G, L):
    """最大配對，加上證明裡的覆蓋：左邊不在 Z 的點、右邊在 Z 的點。"""
    m = {}

    def go(v, seen):
        for y in sorted(G[v] - seen):
            if y in seen:
                continue
            seen.add(y)
            if y not in m or go(m[y], seen):
                m[y] = v
                return True
        return False
    for v in L:
        go(v, set())
    Z = [v for v in L if v not in m.values()]
    for v in Z:
        for y in G[v] if v in L else ():                # 左邊的點走任意邊；右邊的點只走配對邊
            if y not in Z:
                Z.append(y)
                if m[y] not in Z:                          # 右邊的點一定有配對，否則配對還能加大
                    Z.append(m[y])
    return len(m), {v for v in L if v not in Z} | {y for y in Z if y not in L}


def is_cover(G, s):
    return all(a in s or b in s for a in G for b in G[a])


def min_cover(G):
    return next(k for k in range(len(G)) for s in itertools.combinations(G, k) if is_cover(G, s))


def max_matching(G):
    def go(vs):
        if not vs:
            return 0
        rest = vs[1:]
        return max([go(rest)] + [1 + go([x for x in rest if x != y]) for y in rest if y in G[vs[0]]])
    return go(sorted(G))


def connected(top, bip):
    """2 到 top 個頂點的連通圖（bip：只要二分圖）；每次加的頂點都有鄰居。"""
    level = [{0: set()}]
    for n in range(1, top):
        box = collections.defaultdict(list)
        for G in level:
            q = two_sides(G) if bip else None
            for r in range(1, n + 1):
                for s in itertools.combinations(range(n), r):
                    if bip and len({q[x] for x in s}) > 1:
                        continue
                    H = {v: G[v] | ({n} if v in s else set()) for v in G}
                    H[n] = set(s)
                    b = box[key(H)]
                    if not any(same(H, K) for K in b):
                        b.append(H)
        level = [G for b in box.values() for G in b]
        yield from level


def bipartite():
    st = collections.Counter()
    for G in connected(8, True):
        s = two_sides(G)
        L = [v for v in G if s[v] == 0]
        E = [(v, y) for v in L for y in sorted(G[v])]
        D = max(map(len, G.values()))
        st['graphs'] += 1
        st['edge'] += proper(E, colour(E, D, st), D)
        size, K = cover_from_matching(G, L)
        st['cover'] += is_cover(G, K) and size == len(K) == min_cover(G) == max_matching(G)
    return [st[k] for k in ('graphs', 'edge', 'cover')]


def others():
    G = [G for G in connected(6, False) if two_sides(G) is None]
    return [len(G), sum(max_matching(g) < min_cover(g) for g in G), sum(second_class(g) for g in G)]


def randoms(seed):
    r = random.Random(seed)
    st = collections.Counter()
    for _ in range(100):
        n, d = r.choice([10, 20, 40]), r.choice([3, 4, 5, 8])
        E = [(i, y) for _ in range(d) for i, y in enumerate(r.sample(range(n), n))]
        r.shuffle(E)
        col = colour(E, d, st)
        st['graphs'] += 1
        st['multi'] += len(set(E)) < len(E)
        st['perfect'] += proper(E, col, d) and all(k == n for k in collections.Counter(col.values()).values())
    return st


def latin(n):
    P = list(itertools.permutations(range(n)))

    def go(rows):
        if len(rows) == n:
            return 1
        return sum(go(rows + [p]) for p in P if all(x != y for q in rows for x, y in zip(p, q)))
    return go([])


def main():
    with Pool() as p:
        a, b, c = p.apply_async(bipartite), p.apply_async(others), p.map_async(randoms, range(20))
        small, non, parts = a.get(), b.get(), c.get()
    st = sum(parts, collections.Counter())
    bad = 0
    for name, got, want in (
            ('2 到 8 個頂點的連通二分圖（張數, Δ 色塗完, 配對 = 覆蓋）', small, [253, 253, 253]),
            ('3 到 6 個頂點的連通非二分圖（張數, 配對 < 覆蓋, 要 Δ+1 色）', non, [115, 52, 8]),
            ('隨機 d 正則二分圖（張數, 拆成 d 個完美配對, 含重邊）', [st[k] for k in ('graphs', 'perfect', 'multi')], [2000, 2000, 1973]),
            ('n = 2, 3, 4 的拉丁方陣', [latin(n) for n in (2, 3, 4)], [2, 12, 576])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    print('     隨機圖塗邊（直接, 換色, 最長的換色路）', st['direct'], st['flip'], max(x['long'] for x in parts))
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
