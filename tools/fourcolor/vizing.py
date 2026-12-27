"""Vizing 定理的實測（圖論 §5.2）。只用標準庫，約 5–20 秒。

一、把證明（扇形、換色鏈）寫成演算法，證明裡的每一步都檢查。
二、2 到 7 個頂點的所有連通圖：哪些需要 Δ+1 色，以及有沒有過滿子圖。
三、隨機正則圖、完全圖與 Petersen 圖。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from brooks import reach, regular
from grotzsch import key, same
from threecolor import cdcl, graph


def edges(G):
    return sorted((a, b) for a in G for b in G[a] if a < b)


def overfull(G, D, verts):
    """verts 是奇數個頂點：每色最多 len(verts)//2 條邊，邊數超過就塗不完。"""
    return sum(len(G[v] & set(verts)) for v in verts) // 2 > D * (len(verts) // 2)


def second_class(G):
    """Δ 色不夠就回傳 True。過滿直接用邊數判斷；其餘對「邊」的圖求 Δ 著色。"""
    D = max(map(len, G.values()))
    if overfull(G, D, sorted(G)):
        return True
    if D <= 2:                                          # 路與圈：只有奇圈要 3 色
        return any(len(c) % 2 and all(len(G[x]) == 2 for x in c) for c in (reach(G, v) for v in G))
    E = edges(G)
    return cdcl({e: {f for f in E if f != e and set(e) & set(f)} for e in E}, D) is None


def vizing(G, D, order, st):
    """依 order 一條一條塗，只用 D+1 色。at[v][顏色] = 那條邊的另一端。"""
    at = {v: {} for v in G}
    col = {}

    def put(a, b, c):
        assert c not in at[a] and c not in at[b]
        col[frozenset((a, b))] = c
        at[a][c], at[b][c] = b, a

    def take(a, b):
        c = col.pop(frozenset((a, b)))
        del at[a][c], at[b][c]
        return c

    def free(v):
        return next(c for c in range(D + 1) if c not in at[v])

    def is_fan(u, fan):
        return all(col[frozenset((u, y))] not in at[x] for x, y in zip(fan, fan[1:]))

    for u, v in order:
        fan = [v]
        while True:
            w = next((at[u][c] for c in range(D + 1)
                      if c not in at[fan[-1]] and c in at[u] and at[u][c] not in fan), None)
            if w is None:
                break
            fan.append(w)
        c, d = free(u), free(fan[-1])
        if d not in at[u]:
            st['direct'] += 1
        else:
            j = fan.index(at[u][d])                     # 扇形不能再加，所以 u 的 d 色邊就在扇形裡
            assert j >= 1 and d not in at[fan[j - 1]]
            path, x = [u], d
            while x in at[path[-1]]:
                path.append(at[path[-1]][x])
                x = c if x == d else d
            assert not (fan[j - 1] in path and fan[-1] in path)
            old = [(a, b, take(a, b)) for a, b in zip(path, path[1:])]
            for a, b, q in old:
                put(a, b, c if q == d else d)
            if fan[j - 1] in path:                      # 情形二：整個扇形仍有效
                st['whole'] += 1
            else:                                       # 情形一：只留到 v_{j-1}
                st['prefix'] += 1
                fan = fan[:j]
        assert is_fan(u, fan) and d not in at[u] and d not in at[fan[-1]]
        for x, y in zip(fan, fan[1:]):
            put(u, x, take(u, y))
        put(u, fan[-1], d)
    return col


def proper(G, col, D):
    return (len(col) == len(edges(G)) and all(0 <= c <= D for c in col.values())
            and all(len({col[frozenset((v, y))] for y in G[v]}) == len(G[v]) for v in G))


def small(top=7):
    """回傳 (每種頂點數的 (連通圖, 第二類), 演算法成功數, 含過滿子圖的第二類, 塗邊的三種情形)。"""
    level, rows, good, over, st = [{0: set()}], [], 0, 0, collections.Counter()
    for n in range(1, top):
        box = collections.defaultdict(list)
        for G in level:
            for r in range(n + 1):
                for s in itertools.combinations(range(n), r):
                    H = {v: G[v] | ({n} if v in s else set()) for v in G}
                    H[n] = set(s)
                    if n == top - 1 and len(reach(H, 0)) <= n:
                        continue
                    b = box[key(H)]
                    if not any(same(H, K) for K in b):
                        b.append(H)
        level = [G for b in box.values() for G in b]
        conn = [G for G in level if len(reach(G, 0)) == n + 1]
        two = 0
        for G in conn:
            D = max(map(len, G.values()))
            good += proper(G, vizing(G, D, edges(G), st), D)
            if second_class(G):
                two += 1
                over += any(overfull(G, D, s) for q in range(3, n + 2, 2) for s in itertools.combinations(G, q))
        rows.append((len(conn), two))
    return rows, good, over, [st[k] for k in ('direct', 'prefix', 'whole')]


def randoms(job):
    d, n, s = job
    r = random.Random(10000 * d + 10 * n + s)
    st = collections.Counter()
    for _ in range(50):
        G = regular(n, d, r)
        E = edges(G)
        r.shuffle(E)
        st['two'] += second_class(G)
        st['ok'] += proper(G, vizing(G, d, E, st), d)
    return d, n, st


def main():
    petersen = graph([(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
                     + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
    kinds = [(3, 10), (3, 16), (3, 30), (4, 10), (4, 15), (4, 16), (5, 16), (6, 15)]
    with Pool() as p:
        r_small = p.apply_async(small)
        by = collections.defaultdict(collections.Counter)
        for d, n, st in p.imap_unordered(randoms, [(d, n, s) for d, n in kinds for s in range(10)]):
            by[d, n] += st
        rows, good, over, cases = r_small.get()
    every = sum(by.values(), collections.Counter())
    bad = 0
    for name, got, want in (
            ('2 到 7 個頂點（連通圖, 第二類）', rows, [(1, 0), (2, 1), (6, 0), (21, 4), (112, 3), (853, 32)]),
            ('連通圖：演算法成功', good, 995),
            ('第二類裡含過滿子圖的', over, 40),
            ('小圖塗邊（直接旋轉, 換色後留前段, 換色後整個扇形）', cases, [8429, 2086, 149]),
            ('隨機正則圖：演算法成功', every['ok'], 4000),
            ('隨機正則圖的第二類（各 500 張）', [by[k]['two'] for k in kinds], [1, 5, 0, 0, 500, 0, 0, 500]),
            ('完全圖 K2 到 K9 是第二類的', [n for n in range(2, 10) if second_class({i: set(range(n)) - {i} for i in range(n)})],
             [3, 5, 7, 9]),
            ('Petersen 圖（邊數, 過滿, 第二類）', [len(edges(petersen)), overfull(petersen, 3, sorted(petersen)), second_class(petersen)],
             [15, False, True])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    print('     隨機圖塗邊的三種情形', [every[k] for k in ('direct', 'prefix', 'whole')])
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
