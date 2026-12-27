"""Galvin 定理的實測（圖論 §5.4）。只用標準庫，約 5 秒。

一、證明寫成演算法：Δ 色邊著色定出偏好，每輪取一色、求穩定配對、塗色。每一步都檢查。
二、K_{3,3} 的所有清單（每邊 3 色、選自 4 色）；小二分圖與 K_{n,n} 的隨機清單；有重邊的正則二分圖。
三、對照：依序直接塗的失敗率；頂點清單著色 K_{2,4} 每點 2 色會失敗。
"""
import collections
import itertools
import random
import sys
from multiprocessing import Pool

from konig import colour, connected, proper, two_sides


def stable(E, c, S):
    """邊集 S 上的穩定配對：左邊的點喜歡 c 小的，右邊的點喜歡 c 大的。"""
    todo = collections.defaultdict(list)
    for e in sorted(S, key=lambda e: -c[e]):
        todo[E[e][0]].append(e)                         # 從尾端取出，c 小的先提
    hold, free = {}, list(todo)
    while free:
        u = free.pop()
        if not todo[u]:
            continue
        e = todo[u].pop()
        v = E[e][1]
        old = hold.get(v)
        if old is None or c[e] > c[old]:
            hold[v] = e
            e = old
        if e is not None:
            free.append(E[e][0])
    return set(hold.values())


def beats(E, c, f, e):
    """e 和 f 共用一點，而且那一點比較喜歡 f。"""
    return E[e][0] == E[f][0] and c[f] < c[e] or E[e][1] == E[f][1] and c[f] > c[e]


def galvin(E, D, lists, c):
    """每條邊從自己的清單（至少 D 色）選一色；c 是一個 D 色邊著色。"""
    left, col = set(range(len(E))), {}
    room = {e: set(lists[e]) for e in left}

    def out(e):                                         # 還沒塗、比 e 優先的鄰邊數
        return sum(beats(E, c, f, e) for f in left if f != e)

    assert all(out(e) <= D - 1 for e in left)
    while left:
        q = min(min(room[e]) for e in left)             # 任取一色
        S = {e for e in left if q in room[e]}
        M = stable(E, c, S)
        assert len({E[e][0] for e in M}) == len({E[e][1] for e in M}) == len(M)
        assert all(any(beats(E, c, f, e) for f in M) for e in S - M)
        for e in M:
            col[e] = q
        left -= M
        for e in S - M:
            room[e].discard(q)
            assert len(room[e]) > out(e)                # 少一色，也至少少一個「比它優先」的鄰邊
    return col


def ok(E, lists, col):
    return proper(E, col, 1 + max(col.values())) and all(col[e] in lists[e] for e in range(len(E)))


def knn(n):
    E = [(i, j) for i in range(n) for j in range(n)]
    return E, {e: (i + j) % n for e, (i, j) in enumerate(E)}


def k33(second):
    """K_{3,3}：顏色可以互換，第一條邊的清單固定；第二條分四份，其餘 7 條各有 4 種清單。"""
    E, c = knn(3)
    T = list(itertools.combinations(range(4), 3))
    good = 0
    for rest in itertools.product(T, repeat=7):
        lists = (T[0], T[second]) + rest
        good += ok(E, lists, galvin(E, 3, lists, c))
    return good


def greedy(E, lists, r):
    order, col = list(range(len(E))), {}
    r.shuffle(order)
    for e in order:
        used = {col[f] for f in col if E[f][0] == E[e][0] or E[f][1] == E[e][1]}
        can = [q for q in lists[e] if q not in used]
        if not can:
            return False
        col[e] = r.choice(can)
    return True


def square(job):
    n, seed = job
    r = random.Random(100 * n + seed)
    E, c = knn(n)
    st = collections.Counter()
    for _ in range(100):
        top = r.choice([n + 1, 2 * n, 4 * n])
        lists = [r.sample(range(top), n) for _ in E]
        st['n'] += 1
        st['ok'] += ok(E, lists, galvin(E, n, lists, c))
        st['greedy'] += greedy(E, lists, r)
    return n, st


def small(_):
    r, st = random.Random(5), collections.Counter()
    for G in connected(8, True):
        s = two_sides(G)
        E = [(v, y) for v in G if s[v] == 0 for y in sorted(G[v])]
        D = max(map(len, G.values()))
        c = colour(E, D, collections.Counter())
        for _ in range(20):
            lists = [r.sample(range(r.choice([D + 1, 2 * D])), D) for _ in E]
            st['n'] += 1
            st['ok'] += ok(E, lists, galvin(E, D, lists, c))
    return st


def vertex_lists(a, b, k, top):
    """K_{a,b} 每個頂點 k 色清單（選自 top 色）：有幾種清單塗不完。"""
    T = list(itertools.combinations(range(top), k))
    bad = 0
    for L in itertools.product(T, repeat=a + b):
        bad += not any(all(set(L[a + j]) - set(p) for j in range(b)) for p in itertools.product(*L[:a]))
    return bad, len(T) ** (a + b)


def multi(seed):
    """隨機的 d 正則二分圖，幾乎都有重邊。"""
    r, st = random.Random(seed), collections.Counter()
    for _ in range(100):
        n, d = r.choice([3, 5, 10]), r.choice([3, 4, 5])
        E = [(i, y) for _ in range(d) for i, y in enumerate(r.sample(range(n), n))]
        lists = [r.sample(range(r.choice([d + 1, 2 * d])), d) for _ in E]
        st['n'] += 1
        st['multi'] += len(set(E)) < len(E)
        st['ok'] += ok(E, lists, galvin(E, d, lists, colour(E, d, collections.Counter())))
    return st


def main():
    sizes = (3, 4, 5, 6, 8)
    with Pool() as p:
        r_all = p.map_async(k33, range(4), 1)
        r_square = p.map_async(square, [(n, s) for n in sizes for s in range(5)], 1)
        r_small = p.apply_async(small, (0,))
        r_vertex = p.apply_async(vertex_lists, (2, 4, 2, 4))
        r_multi = p.map_async(multi, range(5), 1)
        by = collections.defaultdict(collections.Counter)
        for n, st in r_square.get():
            by[n] += st
        every, sm, vertex, mu = sum(r_all.get()), r_small.get(), r_vertex.get(), sum(r_multi.get(), collections.Counter())
    bad = 0
    for name, got, want in (
            ('K_{3,3} 的所有清單（第一條邊固定）', [every, 4 ** 8], [65536, 65536]),
            ('連通二分圖的隨機清單（組數, 成功）', [sm['n'], sm['ok']], [5060, 5060]),
            ('n x n 方格的隨機清單（組數, 成功）', [sum(by[n][k] for n in sizes) for k in ('n', 'ok')], [2500, 2500]),
            ('隨機順序直接挑的失敗數，n = 3, 4, 5, 6, 8（各 500 組）', [by[n]['n'] - by[n]['greedy'] for n in sizes],
             [103, 178, 198, 207, 198]),
            ('正則二分圖（組數, 成功, 含重邊）', [mu['n'], mu['ok'], mu['multi']], [500, 500, 495]),
            ('K_{2,4} 頂點 2 色清單（塗不完, 全部）', list(vertex), [144, 46656])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
