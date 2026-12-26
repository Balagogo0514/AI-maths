"""五色定理的證明寫成演算法並實測（圖論 §8.13）。不需要 Coq，約 10–30 秒。

一直拿掉度數最小的頂點（平面圖保證至多 5），再反過來一個個放回去塗色。
只有「5 個鄰居剛好 5 種顏色」要用 Kempe 鏈對調。
同時檢查兩對鏈是否同時連通：平面圖上不可能，不要求平面的圖上會發生。
"""
import collections
import random
import sys
from multiprocessing import Pool

from tri import geo, rot, shuffle


def chain(adj, col, s, pair):
    """從 s 出發，只走 pair 這兩種顏色，能到的頂點。"""
    seen, todo = {s}, [s]
    while todo:
        x = todo.pop()
        for y in adj[x]:
            if col.get(y) in pair and y not in seen:
                seen.add(y)
                todo.append(y)
    return seen


def five_colour(R, st):
    n = len(R)
    adj = [set(r) for r in R]
    deg = [len(r) for r in R]
    alive, removed = set(range(n)), []
    bucket = collections.defaultdict(set)
    for v in alive:
        bucket[deg[v]].add(v)
    while alive:
        d = next(k for k in range(n) if bucket[k])
        assert d <= 5                                   # 平面圖一定有度數至多 5 的頂點
        v = random.choice(sorted(bucket[d]))
        bucket[d].discard(v)
        alive.discard(v)
        removed.append(v)
        for y in adj[v]:
            if y in alive:
                bucket[deg[y]].discard(y)
                deg[y] -= 1
                bucket[deg[y]].add(y)
    col = {}
    for v in reversed(removed):
        nb = [y for y in R[v] if y in col]              # 依順序排好的鄰居
        used = {col[y] for y in nb}
        if len(used) < 5:
            col[v] = random.choice(sorted(set(range(5)) - used))
            continue
        st['full'] += 1
        v1, v2, v3, v4, _ = nb
        c1 = chain(adj, col, v1, (col[v1], col[v3]))
        c2 = chain(adj, col, v2, (col[v2], col[v4]))
        st['both'] += v3 in c1 and v4 in c2             # 證明說這不可能
        if v3 not in c1:
            st['first'] += 1
            flip, pair, free = c1, (col[v1], col[v3]), col[v1]
        else:
            st['second'] += 1
            flip, pair, free = c2, (col[v2], col[v4]), col[v2]
        for x in flip:
            col[x] = sum(pair) - col[x]
        assert all(col[y] != free for y in nb)
        col[v] = free
    assert all(col[a] != col[b] for a in range(n) for b in adj[a])
    st['graphs'] += 1
    st['V'] += n


def planar(seed, count=1500):
    random.seed(seed)
    st = collections.Counter()
    for _ in range(count):
        N = geo(random.choice([2, 3, 4, 6, 8]))
        shuffle(N, random.choice([0, 200, 3000, 10000]), random.choice([3, 4, 5]))
        five_colour(rot(N), st)
    return st


def not_planar(count=20000, n=40, edges=100):
    """不要求平面的對照組：兩對鏈同時連通的次數。"""
    random.seed(5)
    both = 0
    for _ in range(count):
        adj = [set() for _ in range(n)]
        col = {i: i % 5 for i in range(n)}
        while sum(map(len, adj)) < 2 * edges:
            a, b = random.sample(range(n), 2)
            if col[a] != col[b]:
                adj[a].add(b)
                adj[b].add(a)
        both += 2 in chain(adj, col, 0, (0, 2)) and 3 in chain(adj, col, 1, (1, 3))
    return both


if __name__ == '__main__':
    with Pool(3) as p:
        r = p.apply_async(not_planar)
        s = sum(p.map(planar, [1, 2, 3]), collections.Counter())
        both = r.get()
    bad = 0
    for name, got, want in (('全部用 5 色塗完的圖', s['graphs'], 4500), ('頂點總數', s['V'], 1181120),
                            ('5 個鄰居 5 種顏色', s['full'], 568), ('第一對就成功', s['first'], 543),
                            ('改用第二對', s['second'], 25), ('兩對同時被擋', s['both'], 0),
                            ('不要求平面：20,000 張中兩對同時連通', both, 2210)):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)
