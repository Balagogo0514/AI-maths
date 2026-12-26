"""5 色清單定理（Thomassen）與 4 色清單的反例（圖論 §8.13）。只用標準庫，約 10–30 秒。

一、把歸納證明寫成演算法，在隨機三角剖分上執行，每點隨機發 5 色清單。
二、造一張 98 個頂點的平面圖：共用 4 色塗得出來，特製的 4 色清單塗不出來。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from tri import geo, rot, shuffle

sys.setrecursionlimit(100000)


# ---------- 一、歸納證明 ----------
def thomassen(R, lists, st):
    """R 是三角剖分（依序排好的鄰居），lists 是每點的 5 色清單；回傳塗色。"""
    L = [set(x) for x in lists]
    pos = [{v: i for i, v in enumerate(r)} for r in R]
    col = {}

    def between(v, a, b):
        """v 的鄰居裡，從 a 依序走到 b 之間的點（不含兩端）。"""
        r, i, out = R[v], pos[v][a], []
        while True:
            i = (i + 1) % len(r)
            if r[i] == b:
                return out
            out.append(r[i])

    def solve(C):
        """外圈 C：C[0]、C[1] 已塗好，其餘外圈清單至少 3 色，內部 5 色。"""
        if len(C) == 2:
            return
        k, v1, w = C[-1], C[0], C[-2]
        inside = between(k, v1, w)
        on = {v: i for i, v in enumerate(C)}
        for u in inside:
            if u in on:                                 # 有弦：切成兩半
                st['chord'] += 1
                i = on[u]
                solve(C[:i + 1] + [k])
                solve([k] + C[i:-1])
                return
        keep = sorted(L[k] - {col[v1]})
        assert len(keep) >= 2                           # 保留 2 色
        random.shuffle(keep)
        keep = keep[:2]
        for u in inside:
            L[u] -= set(keep)
            assert len(L[u]) >= 3                       # 5 - 2 = 3
        st['peel'] += 1
        solve(C[:-1] + inside[::-1])
        col[k] = next(c for c in keep if c != col[w])

    a, b = 0, R[0][0]
    c = R[a][(pos[a][b] + 1) % len(R[a])]
    for C in ([a, b, c], [a, c, b]):                    # 選內部在正確一側的方向
        if (len(between(C[2], C[0], C[1])) == len(R[C[2]]) - 2
                and len(between(C[0], C[1], C[2])) == len(R[C[0]]) - 2):
            break
    else:
        raise ValueError('外圈方向不對')
    col[C[0]] = random.choice(sorted(L[C[0]]))
    col[C[1]] = random.choice(sorted(L[C[1]] - {col[C[0]]}))
    solve(C)
    return col


def many(seed, count=1000):
    random.seed(seed)
    st = collections.Counter()
    for _ in range(count):
        N = geo(random.choice([2, 3, 4, 6]))
        shuffle(N, random.choice([0, 200, 3000, 10000]), random.choice([3, 4, 5]))
        R = rot(N)
        n = len(R)
        p = random.choice([5, 6, 7, 8, 12, 20])
        L = [set(random.sample(range(p), 5)) for _ in range(n)]
        c = thomassen(R, L, st)
        assert len(c) == n and all(c[v] in L[v] for v in range(n))
        assert all(c[v] != c[u] for v in range(n) for u in R[v])
        st['graphs'] += 1
        st['V'] += n
    return st


# ---------- 二、4 色清單的反例 ----------
def example():
    """回傳 (面的清單, 特製的 4 色清單)。a、b 相鄰，中間並排 12 個零件。"""
    L = {'a': {5, 6, 7, 8}, 'b': {5, 6, 7, 8}}
    faces, prev = [], None
    for i, (x, y) in enumerate(itertools.permutations([5, 6, 7, 8], 2)):
        u, v = f'u{i}', f'v{i}'
        L[u] = L[v] = {x, y, 1, 2}
        for pole, colour, cu, cv, t in (('a', x, 1, 2, 'p'), ('b', y, 2, 1, 'q')):
            w = [f'{t}{i}_{j}' for j in range(3)]
            L[w[0]], L[w[1]], L[w[2]] = {colour, cu, 3, 4}, {cu, cv, 3, 4}, {colour, cv, 3, 4}
            faces += [tuple(w), (pole, w[0], w[2]), (u, w[0], w[1]), (v, w[1], w[2]),
                      (pole, u, w[0]), (u, v, w[1]), (v, pole, w[2])]
        faces.append(('a', prev, 'b', u) if prev else ('a', 'b', u))
        prev = v
    faces.append(('a', prev, 'b'))
    return faces, L


def graph(faces):
    adj = collections.defaultdict(set)
    for f in faces:
        for p, q in zip(f, f[1:] + f[:1]):
            adj[p].add(q)
            adj[q].add(p)
    return adj


def is_sphere(faces, adj):
    """這些面剛好拼成球面（所以圖是平面圖）：邊各在兩面、頂點周圍是一圈、連通、V-E+F=2。"""
    count = collections.Counter(frozenset(e) for f in faces for e in zip(f, f[1:] + f[:1]))
    if set(count.values()) != {2}:
        return False
    for v in adj:                                       # v 周圍的面接成單一個圈
        link = collections.defaultdict(list)
        for f in faces:
            if v in f:
                i = f.index(v)
                p, q = f[i - 1], f[(i + 1) % len(f)]
                link[p].append(q)
                link[q].append(p)
        if set(map(len, link.values())) != {2} or len(reach(link, next(iter(link)))) != len(link):
            return False
    return (len(reach(adj, next(iter(adj)))) == len(adj)
            and len(adj) - len(count) + len(faces) == 2)


def reach(adj, s, block=()):
    seen, todo = {s}, [s]
    while todo:
        for y in adj[todo.pop()]:
            if y not in seen and y not in block:
                seen.add(y)
                todo.append(y)
    return seen


def fill(adj, L, col, todo):
    """窮舉（回溯）塗完 todo，每次挑可用顏色最少的點。"""
    if not todo:
        return True
    free = {v: L[v] - {col[y] for y in adj[v] if y in col} for v in todo}
    v = min(sorted(todo), key=lambda t: len(free[t]))
    return any(fill(adj, L, {**col, v: c}, todo - {v}) for c in free[v])


def colourable(adj, L):
    """固定 a、b 的顏色後，各零件互不相干，分開窮舉。"""
    parts, left = [], set(adj) - {'a', 'b'}
    while left:
        part = reach(adj, min(left), ('a', 'b'))
        parts.append(part)
        left -= part
    return any(all(fill(adj, L, {'a': x, 'b': y}, p) for p in parts)
               for x in L['a'] for y in L['b'] if x != y)


def one_part(adj, L):
    """第一個零件（a=5、b=6）全部 4^8 種組合逐一試，回傳 (組合數, 可行數)。"""
    vs = sorted(reach(adj, 'u0', ('a', 'b')))
    edges = [(p, q) for p in vs for q in adj[p] if p < q or q in 'ab']
    total = good = 0
    for t in itertools.product(*(sorted(L[v]) for v in vs)):
        c = dict(zip(vs, t), a=5, b=6)
        total += 1
        good += all(c[p] != c[q] for p, q in edges)
    return total, good


def small_example():
    """2 個點各連到 4 個點：共用 2 色可以，特製的 2 色清單不行。"""
    left, right = [(1, 2), (3, 4)], [(1, 3), (1, 4), (2, 3), (2, 4)]
    ok = [any(all(set(r) - set(t) for r in R) for t in itertools.product(*A))
          for A, R in (([(1, 2)] * 2, [(1, 2)] * 4), (left, right))]
    return ok


if __name__ == '__main__':
    with Pool(3) as p:
        st = sum(p.map(many, [1, 2, 3]), collections.Counter())
    faces, L = example()
    adj = graph(faces)
    random.seed(1)
    plus = sum(colourable(adj, {v: L[v] | {random.choice([c for c in range(1, 13) if c not in L[v]])}
                                for v in L}) for _ in range(1000))
    rand4 = sum(colourable(adj, {v: set(random.sample(range(1, 9), 4)) for v in L}) for _ in range(1000))
    bad = 0
    for name, got, want in (
            ('5 色清單全部塗完的圖', st['graphs'], 3000), ('頂點總數', st['V'], 481580),
            ('2 對 4 的小例子（共用 2 色，2 色清單）', small_example(), [True, False]),
            ('反例的頂點、邊', [len(adj), sum(map(len, adj.values())) // 2], [98, 277]),
            ('反例是平面圖', is_sphere(faces, adj), True),
            ('每張清單的顏色數', {len(L[v]) for v in adj}, {4}),
            ('共用 4 色塗得出來', colourable(adj, {v: {1, 2, 3, 4} for v in adj}), True),
            ('特製的 4 色清單塗得出來', colourable(adj, L), False),
            ('一個零件（組合數,可行數）', one_part(adj, L), (65536, 0)),
            ('每張清單再加一色：1,000 次中成功', plus, 1000),
            ('隨機的 4 色清單：1,000 次中成功', rand4, 1000)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)
