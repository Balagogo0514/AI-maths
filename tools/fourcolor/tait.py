"""Tait 等價的實測（圖論 §8.9）。只用標準庫，約 5 秒。

區域 4 著色與邊 3 著色分開窮舉，再檢查是否一一對應。圖用三角剖分表示：
頂點 = 對偶圖的區域，三角形 = 對偶圖的頂點，所以「每個三角形三邊不同色」就是對偶圖的邊 3 著色。
平面上全部對應；環面上只有很少一部分能轉成區域 4 著色。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from surface import euler
from threecolor import graph
from tri import shuffle
from vizing import second_class


def plane(n, k):
    """從 K4 開始，隨機把新頂點放進三角形，再翻邊。"""
    N = [{1: 2, 2: 3, 3: 1}, {0: 3, 3: 2, 2: 0}, {0: 1, 1: 3, 3: 0}, {0: 2, 2: 1, 1: 0}]
    while len(N) < n:
        a = random.randrange(len(N))
        b = random.choice(list(N[a]))
        c, v = N[a][b], len(N)
        N[a][b], N[a][v] = v, c
        N[b][c], N[b][v] = v, a
        N[c][a], N[c][v] = v, b
        N.append({a: b, b: c, c: a})
    shuffle(N, k, 3)
    return N


def torus(n, k):
    step = [1, 3, 2, -1, -3, -2]
    N = [{(v + step[i]) % n: (v + step[(i + 1) % 6]) % n for i in range(6)} for v in range(n)]
    shuffle(N, k, 3)
    return N


def regions(N):
    """窮舉區域 4 著色（顏色 0 到 3，區域 0 固定為 0）。"""
    n, order, col = len(N), [0], {0: 0}
    while len(order) < n:
        order.append(max((v for v in range(n) if v not in order), key=lambda v: sum(y in N[v] for y in order)))

    def go(i):
        if i == n:
            yield tuple(col[v] for v in range(n))
            return
        v = order[i]
        used = {col[y] for y in N[v] if y in col}
        for c in range(4):
            if c not in used:
                col[v] = c
                yield from go(i + 1)
                del col[v]
    return list(go(1))


def triangles(N):
    return sorted({tuple(sorted((a, b, c))) for a in range(len(N)) for b, c in N[a].items()})


def sides(N):
    """窮舉邊 3 著色（顏色 1、2、3），不用到區域的顏色。"""
    F = [[(a, b), (a, c), (b, c)] for a, b, c in triangles(N)]
    order, known = [F.pop(0)], set()
    while F:
        known |= set(order[-1])
        f = max(F, key=lambda f: sum(e in known for e in f))
        F.remove(f)
        order.append(f)
    col = {}

    def go(i):
        if i == len(order):
            yield dict(col)
            return
        new = [e for e in order[i] if e not in col]
        used = {col[e] for e in order[i] if e in col}
        if len(used) < 3 - len(new):
            return
        for p in itertools.permutations({1, 2, 3} - used):
            col.update(zip(new, p))
            yield from go(i + 1)
            for e in new:
                del col[e]
    return list(go(0))


def walk(N, col):
    """從區域 0 出發，跨過一條邊就 XOR 它的顏色；走不同的路結果不同就回傳 None。"""
    x, queue = {0: 0}, [0]
    for a in queue:
        for b in N[a]:
            t = x[a] ^ col[min(a, b), max(a, b)]
            if b not in x:
                x[b] = t
                queue.append(b)
            elif x[b] != t:
                return None
    return tuple(x[v] for v in range(len(N)))


def job(args):
    kind, n, seed, count = args
    random.seed(seed * 1000 + n + (kind is torus) * 500)
    st = collections.Counter()
    for _ in range(count):
        N = kind(n, random.choice([0, 20, 200]))
        assert euler(N) == (0 if kind is torus else 2)
        V, E = regions(N), sides(N)
        good = [w for w in (walk(N, c) for c in E) if w]
        assert len(set(good)) == len(good) and set(good) == set(V)      # 能轉的與區域著色一一對應
        st['graphs'] += 1
        st['edge'] += len(E)
        st['region'] += len(V)
        st['no_region'] += not V
        st['no_edge'] += not E
    return kind.__name__, st


def main():
    by = collections.defaultdict(collections.Counter)
    jobs = [(k, n, s, 25) for k, ns in ((plane, (6, 8, 10, 12)), (torus, (7, 8, 9, 10))) for n in ns for s in range(8)]
    with Pool() as p:
        for k, st in p.imap_unordered(job, jobs):
            by[k] += st
    K7 = torus(7, 0)
    E = sides(K7)
    half = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (0, 4), (4, 1)]     # K4 的一條邊中間多一點
    bridge = graph(half + [(a + 5, b + 5) for a, b in half] + [(4, 9)])
    show = lambda k: [by[k][x] for x in ('graphs', 'edge', 'region', 'no_region', 'no_edge')]
    bad = 0
    for name, got, want in (
            ('平面（張數, 邊著色, 能轉成區域著色, 區域塗不完的張數, 邊塗不完的張數）', show('plane'), [800, 8940, 8940, 0, 0]),
            ('環面（同上）', show('torus'), [800, 67596, 462, 725, 0]),
            ('K7 環面圖（邊著色, 能轉的, 區域著色）', [len(E), sum(walk(K7, c) is not None for c in E), len(regions(K7))], [48, 0, 0]),
            ('有橋的 3 正則圖（頂點, 度數, 邊塗不完）', [len(bridge), {len(s) for s in bridge.values()}, second_class(bridge)],
             [10, {3}, True])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
