"""Birkhoff–von Neumann 定理的實測（圖論 §5.5）。只用標準庫，約 5 秒。

一、把雙隨機矩陣拆成排列矩陣的加權和，全部用整數或精確分數，每一步都檢查，拆完再加回去比對。
二、分配問題：雙隨機矩陣的總分不會超過最好的排列。
三、Sinkhorn：輪流把列、行正規化；溫度越低，越接近最好的排列。
"""
import collections
import itertools
import math
import random
import sys
from fractions import Fraction
from multiprocessing import Pool


def matching(M):
    """只用大於 0 的位置找完美配對；回傳每一列配到哪一行。"""
    n, owner = len(M), {}

    def go(i, seen):
        for j in range(n):
            if M[i][j] > 0 and j not in seen:
                seen.add(j)
                if j not in owner or go(owner[j], seen):
                    owner[j] = i
                    return True
        return False
    assert all(go(i, set()) for i in range(n))
    return tuple(sorted(range(n), key=lambda j: owner[j]))


def split(M):
    """每次減去一個排列矩陣的倍數，回傳 [(權重, 排列)]。"""
    M, out = [list(r) for r in M], []
    while any(map(any, M)):
        assert len({sum(r) for r in M} | {sum(c) for c in zip(*M)}) == 1
        p = matching(M)
        w = min(M[i][j] for i, j in enumerate(p))
        zeros = sum(x == 0 for r in M for x in r)
        for i, j in enumerate(p):
            M[i][j] -= w
        assert w > 0 and all(x >= 0 for r in M for x in r) and sum(x == 0 for r in M for x in r) > zeros
        out.append((w, p))
    return out


def join(parts, n):
    M = [[0] * n for _ in range(n)]
    for w, p in parts:
        for i, j in enumerate(p):
            M[i][j] += w
    return M


def matrices(n, s):
    """所有 n x n 非負整數矩陣，每列每行總和都是 s。"""
    rows = [r + (s - sum(r),) for r in itertools.product(range(s + 1), repeat=n - 1) if sum(r) <= s]

    def go(done, left):
        if len(done) == n - 1:
            yield done + [left]
            return
        for r in rows:
            rest = tuple(a - b for a, b in zip(left, r))
            if min(rest) >= 0:
                yield from go(done + [r], rest)
    return go([], (s,) * n)


def every(job):
    n, s = job
    count = 0
    for M in matrices(n, s):
        parts = split(M)
        assert join(parts, n) == [list(r) for r in M] and len(parts) <= (n - 1) ** 2 + 1
        count += 1
    return n, count


def randoms(job):
    n, seed = job
    r = random.Random(100 * n + seed)
    most = best_ok = 0
    for _ in range(40):
        W = [r.randint(1, 1000) for _ in range(r.choice([2, n, n * n, 3 * n * n]))]
        M = join([(Fraction(w, sum(W)), r.sample(range(n), n)) for w in W], n)
        parts = split(M)
        assert join(parts, n) == M and sum(w for w, _ in parts) == 1 and len(parts) <= (n - 1) ** 2 + 1
        most = max(most, len(parts))
        if n <= 6:
            C = [[r.randint(-50, 50) for _ in range(n)] for _ in range(n)]
            total = sum(C[i][j] * M[i][j] for i in range(n) for j in range(n))
            best_ok += total <= max(sum(C[i][j] for i, j in enumerate(p)) for p in itertools.permutations(range(n)))
    return n, 40, most, best_ok


def sinkhorn(A, tol):
    """輪流正規化，直到每列總和與 1 的差小於 tol；回傳 (矩陣, 輪數)。"""
    for t in itertools.count(1):
        A = [[x / sum(r) for x in r] for r in A]
        cols = [sum(c) for c in zip(*A)]
        A = [[x / c for x, c in zip(r, cols)] for r in A]
        if max(abs(sum(r) - 1) for r in A) < tol:
            return A, t


def heat(C, tau):
    return sinkhorn([[math.exp((x - max(r)) / tau) for x in r] for r in C], 1e-6)[0]


def best(C):
    return max(itertools.permutations(range(len(C))), key=lambda p: sum(C[i][j] for i, j in enumerate(p)))


def soft(seed):
    r = random.Random(seed)
    turns, share = [], collections.Counter()
    for _ in range(25):
        turns.append(sinkhorn([[r.random() + .01 for _ in range(5)] for _ in range(5)], 1e-10)[1])
        C = [[r.random() for _ in range(5)] for _ in range(5)]
        p = best(C)
        for tau in (1, .3, .1):
            P = heat(C, tau)
            share[tau] += sum(P[i][j] for i, j in enumerate(p)) / 5
    return turns, share


def main():
    sizes = (3, 4, 5, 6, 8, 10)
    with Pool() as p:
        a = p.map_async(every, [(4, s) for s in (4, 3, 2, 1)] + [(3, s) for s in range(8, 0, -1)], 1)
        b = p.map_async(randoms, [(n, s) for n in sizes for s in range(5)], 1)
        c = p.map_async(soft, range(8), 1)
        whole, rnd, sk = a.get(), b.get(), c.get()
    turns = [t for x, _ in sk for t in x]
    share = sum((s for _, s in sk), collections.Counter())
    bad = 0
    for name, got, want in (
            ('整數矩陣全部拆解（3 x 3, 4 x 4）', [sum(k for m, k in whole if m == n) for n in (3, 4)], [2540, 12461]),
            ('隨機雙隨機矩陣拆解', sum(x[1] for x in rnd), 1200),
            ('最多用到幾個排列矩陣，n = 3, 4, 5, 6, 8, 10', [max(x[2] for x in rnd if x[0] == n) for n in sizes],
             [(n - 1) ** 2 + 1 for n in sizes]),
            ('總分不超過最好的排列（n <= 6）', sum(x[3] for x in rnd), 800),
            ('Sinkhorn 輪數（最少, 最多）', [min(turns), max(turns)], [8, 24]),
            ('落在最好排列上的比重 %，溫度 1, 0.3, 0.1', [round(share[t] / 2) for t in (1, .3, .1)], [26, 39, 61])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    sys.exit(bad > 0)


if __name__ == '__main__':
    main()
