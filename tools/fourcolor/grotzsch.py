"""Grötzsch 定理短證明的逐步實測（圖論 §8.14）。只用標準庫，約半分鐘。

一、4-臨界圖的邊數下界 (5n-2)/3（Kostochka–Yancey 定理，這裡只抽查，不是證明）。
二、沒有三角形的平面圖：每個 4 邊形的面，至少有一條對角線可以合併而不產生三角形；
    並用「合併」寫成 3 著色演算法，每一步都用 Euler 公式確認仍是平面圖。
三、對照：Grötzsch 圖不是平面圖，它的 4 圈都不能合併。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from threecolor import graph, mycielski, three_colour
from tri import geo, rot, shuffle


# ---------- 一、4-臨界圖 ----------
def can(adj):
    return three_colour(adj) is not None


def without(adj, a, b):
    H = {v: set(s) for v, s in adj.items()}
    H[a].discard(b)
    H[b].discard(a)
    return H


def edges(adj):
    return [(a, b) for a in sorted(adj) for b in sorted(adj[a]) if a < b]


def is_critical(adj):
    return min(map(len, adj.values())) >= 3 and not can(adj) and all(can(without(adj, *e)) for e in edges(adj))


def key(adj):
    return tuple(sorted((len(adj[v]), tuple(sorted(len(adj[y]) for y in adj[v]))) for v in adj))


def same(G, H):
    """G、H 是否同構（回溯）。"""
    def go(i, m):
        if i == len(G):
            return True
        return any(go(i + 1, {**m, i: w}) for w in H if w not in m.values() and len(H[w]) == len(G[i])
                   and all((j in G[i]) == (m[j] in H[w]) for j in range(i)))
    return go(0, {})


def small_critical():
    """7 個頂點以下的所有 4-臨界圖：逐一加頂點列出所有圖。回傳 {(頂點, 邊): 個數}。"""
    def distinct(graphs):
        box = collections.defaultdict(list)
        for G in graphs:
            b = box[key(G)]
            if not any(same(G, H) for H in b):
                b.append(G)
        return [G for b in box.values() for G in b]

    def grow(level, n):
        for G in level:
            for r in range(n + 1):
                for s in itertools.combinations(range(n), r):
                    H = {v: G[v] | ({n} if v in s else set()) for v in G}
                    H[n] = set(s)
                    yield H
    level, st, sizes = [{0: set()}], collections.Counter(), []
    for n in range(1, 7):
        last = n == 6
        level = distinct(H for H in grow(level, n) if not last or is_critical(H))
        sizes.append(len(level))
        for G in level:
            if last or is_critical(G):
                st[n + 1, len(edges(G))] += 1
    return dict(st), sizes[:-1]


def random_critical(job):
    """從隨機圖一直刪邊，直到再刪就能 3 著色。"""
    seed, count = job
    random.seed(seed)
    st = collections.Counter()
    for _ in range(count):
        n = random.randint(8, 22)
        G = graph(random.sample(list(itertools.combinations(range(n), 2)), int(2.5 * n)), range(n))
        if can(G):
            continue
        E = edges(G)
        random.shuffle(E)
        for e in E:
            H = without(G, *e)
            if not can(H):
                G = H
        G = {v: s for v, s in G.items() if s}
        n, m = len(G), len(edges(G))
        st['graphs'] += 1
        st['bad'] += 3 * m < 5 * n - 2
        st['max', n] += 1
    return st


# ---------- 二、合併對角兩點 ----------
def faces(R):
    """R[v] 是依方向排好的鄰居；回傳所有的面（頂點序列）。"""
    nxt = {(r[i - 1], v): (v, r[i]) for v, r in R.items() for i in range(len(r))}
    left, out = dict.fromkeys(nxt), []
    while left:
        s = e = next(iter(left))
        f = []
        while True:
            del left[e]
            f.append(e[1])
            e = nxt[e]
            if e == s:
                break
        out.append(f)
    return out


def components(R):
    seen, c = set(), 0
    for v in R:
        if v not in seen:
            c += 1
            todo = [v]
            seen.add(v)
            while todo:
                for y in R[todo.pop()]:
                    if y not in seen:
                        seen.add(y)
                        todo.append(y)
    return c


def makes_triangle(adj, x, z):
    """合併 x、z 會不會產生三角形：有沒有路 x-a-b-z。"""
    return any(b in adj[a] for a in adj[x] for b in adj[z])


def merge(R, x, y, z, u):
    """在面 x,y,z,u 的內部把 z 併入 x，保持平面。"""
    def from_corner(v, first):                          # 從這個面的角開始繞一圈
        i = R[v].index(first)
        return R[v][i:] + R[v][:i]
    Lx, Lz = from_corner(x, y), from_corner(z, u)
    assert Lx[-1] == u and Lz[-1] == y
    common = set(Lx) & set(Lz)
    H = {v: r for v, r in R.items() if v != z}
    for w in Lz:                                        # 重複的邊只留一條
        H[w] = [q for q in R[w] if q != z] if w in common else [x if q == z else q for q in R[w]]
    H[x] = Lx + [w for w in Lz if w not in common]
    return H


def solve(R, st, first=True):
    """3 著色：拿掉度數小於 3 的點；有 4 邊形的面就合併；沒有才交給一般求解器。"""
    R, gone = {v: list(r) for v, r in R.items()}, []
    todo = [v for v in R if len(R[v]) < 3]
    while todo:
        v = todo.pop()
        if v in R:
            nb = R.pop(v)
            gone.append((v, nb))
            for y in nb:
                R[y].remove(v)
                if len(R[y]) < 3:
                    todo.append(y)
    col = {}
    if R:
        F, adj = faces(R), {v: set(r) for v, r in R.items()}
        n, m = len(R), sum(map(len, R.values())) // 2
        assert n - m + len(F) == 2 * components(R)      # 仍是平面圖
        assert min(map(len, F)) >= 4                    # 仍沒有三角形的面
        Q = [f for f in F if len(f) == 4]
        good = [[not makes_triangle(adj, f[0], f[2]), not makes_triangle(adj, f[1], f[3])] for f in Q]
        assert all(map(any, good))                      # 證明的情形一
        if first:
            st['faces'] += len(Q)
            st['one'] += sum(sum(g) == 1 for g in good)
        if Q:
            i = random.randrange(len(Q))
            x, y, z, u = Q[i] if good[i][0] else Q[i][1:] + Q[i][:1]
            st['merge'] += 1
            col = solve(merge(R, x, y, z, u), st, False)
            col[z] = col[x]
        else:
            assert 3 * m <= 5 * n - 10                  # 證明的情形二
            st['no4'] += 1
            col = three_colour(adj)
    for v, nb in reversed(gone):
        col[v] = min({0, 1, 2} - {col[y] for y in nb})
    return col


def planar(job):
    seed, count = job
    random.seed(seed)
    st = collections.Counter()
    for _ in range(count):
        N = geo(random.choice([2, 3, 4]))
        shuffle(N, random.choice([0, 200, 3000]), random.choice([3, 4, 5]))
        E = [(a, b) for a in range(len(N)) for b in N[a] if a < b]
        random.shuffle(E)
        H = {v: set() for v in range(len(N))}
        for a, b in E:
            if not H[a] & H[b]:
                H[a].add(b)
                H[b].add(a)
        col = solve({v: [y for y in r if y in H[v]] for v, r in enumerate(rot(N))}, st)
        assert len(col) == len(H) and all(col[a] != col[b] for a in H for b in H[a])
        st['graphs'] += 1
    return st


def dodecahedron():
    """正十二面體：二十面體（geo(1)）的每個面換成一個頂點，依序排好鄰居。"""
    N = geo(1)
    if len(N) != 12:
        raise ValueError('geo(1) 不是二十面體')
    name = {}
    for a in range(12):
        for b in N[a]:
            name[a, b] = frozenset((a, b, N[a][b]))
    R = {}
    for a in range(12):
        for b in N[a]:
            c = N[a][b]
            R[name[a, b]] = [name[p, q] for p, q in ((b, a), (c, b), (a, c))]
    return R


# ---------- 三、對照 ----------
def four_cycles(adj):
    """每個 4 圈有幾條對角線可以合併。"""
    st = collections.Counter()
    for x, z in itertools.combinations(sorted(adj), 2):
        for y, u in itertools.combinations(sorted(adj[x] & adj[z]), 2):
            if x < y:                                   # 每個 4 圈只算一次
                st[(not makes_triangle(adj, x, z)) + (not makes_triangle(adj, y, u))] += 1
    return dict(st)


if __name__ == '__main__':
    with Pool() as p:
        r_small = p.apply_async(small_critical)
        r_rand = p.map_async(random_critical, [(s, 200) for s in range(1, 36)], 1)
        r_plan = p.map_async(planar, [(s, 200) for s in range(1, 41)], 1)
        crit, sizes = r_small.get()
        c = sum(r_rand.get(), collections.Counter())
        f = sum(r_plan.get(), collections.Counter())
    D = dodecahedron()
    st = collections.Counter()
    col = solve(D, st)
    ok = len(col) == 20 and all(col[v] != col[y] for v in D for y in D[v])
    bad = 0
    for name, got, want in (
            ('2 到 6 個頂點的圖（同構類）', sizes, [2, 4, 11, 34, 156]),
            ('7 個頂點以下的 4-臨界圖（頂點, 邊）', crit, {(4, 6): 1, (6, 10): 1, (7, 11): 1, (7, 12): 1}),
            ('隨機取出的 4-臨界圖', c['graphs'], 6838),
            ('其中最多的頂點數', max(k[1] for k in c if k[0] == 'max'), 20),
            ('違反邊數下界的', c['bad'], 0),
            ('無三角形平面圖：塗完的張數', f['graphs'], 8000),
            ('4 邊形的面（每個都有對角線可合併）', f['faces'], 219064),
            ('其中只有一條可以的', f['one'], 198),
            ('正十二面體（面數, 沒有 4 邊形的面, 塗完）', (len(faces(D)), st['no4'], ok), (12, 1, True)),
            ('Grötzsch 圖的 4 圈 {可合併的對角線數: 個數}',
             four_cycles(mycielski(mycielski({0: {1}, 1: {0}}))), {0: 10})):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    print('     合併次數', f['merge'], '，碰到沒有 4 邊形的面', f['no4'])
    sys.exit(bad > 0)
