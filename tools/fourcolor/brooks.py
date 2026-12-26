"""Brooks 定理的實測（圖論 §5.1）。只用標準庫，約 5–20 秒。

一、7 個頂點以下的所有連通圖：需要 Δ+1 色的只有完全圖與奇圈。
二、把證明寫成演算法：四種情形都用 Δ 色塗完。
三、照論證去找同色的兩個鄰居 a、b，檢查每次都符合要求。
四、對照：隨機順序的貪心法多常用到 Δ+1 色；Δ = 8 時需要 8 色、卻沒有 K8 的圖。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from grotzsch import key, same
from threecolor import cdcl, graph


def chromatic(G):
    if not any(G.values()):
        return 1
    side = {}
    for s in G:                                         # 2 色：看是不是二分圖
        for v in reach(G, s):
            side.setdefault(v, 1 - next((side[y] for y in G[v] if y in side), 1))
    if all(side[v] != side[y] for v in G for y in G[v]):
        return 2
    return next(k for k in range(3, len(G) + 1) if cdcl(G, k) is not None)


def reach(G, s, ban=()):
    """從 s 出發、不經過 ban，依距離排好的頂點。"""
    seen, order = {s, *ban}, [s]
    for v in order:
        for y in sorted(G[v]):
            if y not in seen:
                seen.add(y)
                order.append(y)
    return order


def greedy(G, order, col=None):
    col = dict(col or {})
    for v in order:
        used = {col[y] for y in G[v] if y in col}
        col[v] = next(c for c in itertools.count() if c not in used)
    return col


def is_exception(G):
    n = len(G)
    return all(len(G[v]) == n - 1 for v in G) or n % 2 == 1 and all(len(G[v]) == 2 for v in G)


def brooks(G, D, st):
    """連通圖、度數至多 D（D >= 3）、不是 K_{D+1}：回傳 D 著色。"""
    low = next((v for v in G if len(G[v]) < D), None)
    if low is not None:                                 # 情形一：有度數不滿 D 的點，最後才塗它
        st['low'] += 1
        return greedy(G, reach(G, low)[::-1])
    for v in G:                                         # 情形二：有割點，分開塗再對齊顏色
        rest = set(G) - {v}
        if len(reach(G, min(rest), (v,))) < len(rest):
            st['cut'] += 1
            col = {}
            while rest:
                part = set(reach(G, min(rest), (v,)))
                rest -= part
                c = brooks({x: G[x] & (part | {v}) for x in part | {v}}, D, collections.Counter())
                swap = {c[v]: 0, 0: c[v]}
                col.update({x: swap.get(k, k) for x, k in c.items()})
            return col
    for v in G:                                         # 情形三：v 的兩個不相鄰的鄰居先塗同色
        for a, b in itertools.combinations(sorted(G[v]), 2):
            if b not in G[a]:
                order = reach(G, v, (a, b))
                if len(order) == len(G) - 2:
                    st['pair'] += 1
                    return greedy(G, order[::-1], {a: 0, b: 0})
    raise AssertionError('找不到 a、b')


def proper(G, col, D):
    return len(col) == len(G) and all(0 <= col[v] < D and col[v] != col[y] for v in G for y in G[v])


def all_small(top=7):
    """逐一加頂點列出所有圖；回傳 (各頂點數的連通圖個數, 例外, 演算法成功數, 例外以外的張數)。"""
    level, counts, odd, done, need = [{0: set()}], [1], [], 0, 0
    st = collections.Counter()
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
        counts.append(len(conn))
        for G in conn:
            D = max(map(len, G.values()))
            if chromatic(G) > D:
                odd.append((n + 1, D))
                assert is_exception(G)
            else:
                assert not is_exception(G)
                if D >= 3:
                    need += 1
                    done += proper(G, brooks(G, D, st), D)
    return counts, sorted(odd), done, need


def regular(n, d, r):
    """隨機 d 正則圖（配對後用交換邊去掉重邊與自環）。"""
    while True:
        P = [v for v in range(n) for _ in range(d)]
        r.shuffle(P)
        E = [tuple(P[i:i + 2]) for i in range(0, n * d, 2)]
        for _ in range(200):
            seen, bad = set(), []
            for i, (a, b) in enumerate(E):
                e = (min(a, b), max(a, b))
                if a == b or e in seen:
                    bad.append(i)
                seen.add(e)
            if not bad:
                G = graph(E, range(n))
                if len(reach(G, 0)) == n:
                    return G
                break
            for i in bad:
                j = r.randrange(len(E))
                (a, b), (c, e) = E[i], E[j]
                E[i], E[j] = (a, e), (c, b)


def glue(A, B, d, r):
    """兩張 d 正則圖各拿掉一條邊：偶數 d 有時用一個新頂點接起來（割點），否則交叉接兩條邊。"""
    n = len(A)
    H = {v: set(s) for v, s in A.items()}
    H.update({v + n: {y + n for y in s} for v, s in B.items()})
    ends = []
    for G, o in ((A, 0), (B, n)):
        a = r.choice(sorted(G))
        b = r.choice(sorted(G[a]))
        ends.append((a + o, b + o))
        H[a + o].discard(b + o)
        H[b + o].discard(a + o)
    (a, b), (c, e) = ends
    if d == 4 and r.random() < .5:
        z = 2 * n if len(B) == n else n + len(B)
        H[z] = {a, b, c, e}
        for x in (a, b, c, e):
            H[x].add(z)
    else:
        for x, y in ((a, c), (b, e)):
            H[x].add(y)
            H[y].add(x)
    return H


def big(job):
    d, seed, count = job
    r = random.Random(100 * d + seed)
    st = collections.Counter()
    for i in range(count):
        n = r.choice([20, 30, 40])
        G = regular(n, d, r)
        if i % 3 == 1:
            G = glue(G, regular(n, d, r), d, r)
        if i % 3 == 2:                                  # 拿掉一條邊：不再正則
            a = r.choice(sorted(G))
            b = r.choice(sorted(G[a]))
            G[a].discard(b)
            G[b].discard(a)
            if len(reach(G, 0)) < len(G):
                continue
        if len(reach(G, 0)) < len(G):
            continue
        st['graphs'] += 1
        st['ok'] += proper(G, brooks(G, d, st), d)
        order = sorted(G)
        r.shuffle(order)
        st['greedy'] += max(greedy(G, order).values()) == d
    return d, st


def clique(G):
    def go(k, cand):
        return max([k] + [go(k + 1, [w for w in cand if w > v and w in G[v]]) for v in cand])
    return go(0, sorted(G))


def connected(G, ban=()):
    rest = [v for v in G if v not in ban]
    return len(reach(G, rest[0], ban)) == len(rest)


def no_cut(G, ban=()):
    return connected(G, ban) and all(connected(G, (*ban, v)) for v in G if v not in ban)


def end_blocks(G, x):
    """拿掉 x 後的末端塊（不含割點本身）。"""
    cuts, out = [c for c in sorted(G) if c != x and not connected(G, (x, c))], []
    for c in cuts:
        rest = set(G) - {x, c}
        while rest:
            part = set(reach(G, min(rest), (x, c)))
            rest -= part
            if not part & set(cuts):
                out.append(part)
    return out


def find_pair(G, x):
    """照論證找 (v, a, b)；回傳它們與用到哪一種情形。"""
    if no_cut(G, (x,)):
        b = next(z for y in G[x] for z in G[y] if z != x and z not in G[x])
        return min(G[x] & G[b]), x, b, 'two'
    ends = end_blocks(G, x)
    other = next(p for p in ends if not p & ends[0])
    return x, min(ends[0] & G[x]), min(other & G[x]), 'cut'


def argument(d):
    """150 張 d 正則圖：對沒有割點的圖，每個頂點 x 都找一次。"""
    st = collections.Counter()
    for s in range(150):
        r = random.Random(10 * s + d)
        G = regular(r.choice([10, 12, 16]), d, r)
        if s % 2:
            G = glue(G, regular(10, d, r), d, r)
        if not connected(G) or not no_cut(G):
            continue
        st['graphs'] += 1
        for x in sorted(G):
            v, a, b, kind = find_pair(G, x)
            assert b not in G[a] and {a, b} <= G[v] and connected(G, (a, b))
            st[kind] += 1
    return st


def main():
    # C5 的每個點換成三角形，相鄰的點全部相連
    V = [(i, j) for i in range(5) for j in range(3)]
    five = graph([(a, b) for a, b in itertools.combinations(V, 2) if (a[0] - b[0]) % 5 in (0, 1, 4)])
    with Pool() as p:
        r_small = p.apply_async(all_small)
        r_big = p.map_async(big, [(d, s, 300) for d in (3, 4, 5, 6) for s in range(5)], 1)
        r_arg = p.map_async(argument, (5, 4, 3), 1)
        counts, odd, done, need = r_small.get()
        by = collections.defaultdict(collections.Counter)
        for d, st in r_big.get():
            by[d] += st
        arg = sum(r_arg.get(), collections.Counter())
    bad = 0
    for name, got, want in (
            ('1 到 7 個頂點的連通圖', counts, [1, 1, 2, 6, 21, 112, 853]),
            ('需要 Δ+1 色的（頂點, Δ）：完全圖與奇圈', odd,
             [(2, 1), (3, 2), (4, 3), (5, 2), (5, 4), (6, 5), (7, 2), (7, 6)]),
            ('其餘 Δ >= 3 的小圖：演算法成功', [done, need], [980, 980]),
            ('隨機圖：演算法成功', [sum(by[d][k] for d in by) for k in ('ok', 'graphs')], [6000, 6000]),
            ('隨機順序用到 Δ+1 色，Δ = 3 到 6（各 1,500 張）', [by[d]['greedy'] for d in (3, 4, 5, 6)], [929, 158, 12, 0]),
            ('照論證找 a、b（沒有割點的圖, 次數）', [arg['graphs'], arg['two'] + arg['cut']], [408, 6930]),
            ('Δ = 8 的例子（頂點, 度數, 色數, 最大完全子圖）',
             [len(five), {len(s) for s in five.values()}, chromatic(five), clique(five)], [15, {8}, 8, 6])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    print('     找 a、b 的兩種情形', arg['two'], arg['cut'])
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
