"""平面圖的 3 著色（圖論 §8.14）。只用標準庫，約 1 分鐘。

一、5 到 10 個頂點的所有三角剖分：能 3 著色 ⟺ 每個頂點度數都是偶數。
二、隨機平面圖刪邊到沒有三角形，再加邊到恰好 3 個三角形：都能 3 著色。
三、13 個頂點的交叉零件：性質逐一檢查，再用它把圖的每個交叉換掉，看是否變成平面圖、答案是否不變。
"""
import collections
import itertools
import math
import random
import sys
from multiprocessing import Pool

from tri import geo, shuffle


# ---------- 3 著色求解 ----------
def three_colour(adj):
    """回傳塗色（已核對），不能塗就回傳 None。"""
    adj = {v: set(a) for v, a in adj.items()}
    deg = {v: len(a) for v, a in adj.items()}
    todo, gone = [v for v in adj if deg[v] < 3], []
    out = set(todo)
    while todo:                                         # 度數小於 3 的點最後再塗，一定有空色
        v = todo.pop()
        gone.append(v)
        for y in adj[v]:
            deg[y] -= 1
            if deg[y] < 3 and y not in out:
                out.add(y)
                todo.append(y)
    core = {v: adj[v] - out for v in adj if v not in out}
    col = quick(core)
    if col is None:
        col = cdcl(core)
    if col is None:
        return None
    for v in reversed(gone):
        col[v] = min({0, 1, 2} - {col[y] for y in adj[v] if y in col})
    assert len(col) == len(adj) and all(col[v] != col[y] for v in adj for y in adj[v])
    return col


def quick(adj):
    """回溯：每次挑可用顏色最少的點；超過步數就放棄（回傳 None 不代表不能塗）。"""
    limit = 3 * len(adj)
    free = {v: {0, 1, 2} for v in adj}
    col, trail = {}, []
    rank = {v: (-len(adj[v]), i) for i, v in enumerate(adj)}
    size = [set(), set(), set(), set(adj)]             # 還沒塗的點，依可用顏色數分組
    while len(col) < len(adj):
        limit -= 1
        if limit < 0:
            return None
        v = min(next(g for g in size if g), key=rank.__getitem__)
        choice = sorted(free[v])
        size[len(choice)].discard(v)
        while not choice:                               # 退回上一個還有別的選擇的點
            if not trail:
                return None
            size[len(free[v])].add(v)
            v, choice, cut = trail.pop()
            for y in cut:
                size[len(free[y])].discard(y)
                free[y].add(col[v])
                size[len(free[y])].add(y)
            del col[v]
        c = choice.pop(0)
        col[v] = c
        cut = [y for y in adj[v] if y not in col and c in free[y]]
        for y in cut:
            size[len(free[y])].discard(y)
            free[y].discard(c)
            size[len(free[y])].add(y)
        trail.append((v, choice, cut))
    return col


def cdcl(adj, k=3):
    """小型 SAT 求解器（衝突子句學習）；回傳 k 著色，或 None 表示確定不能塗。"""
    ix = {v: i for i, v in enumerate(adj)}
    clauses = [[2 * (k * i + c) for c in range(k)] for i in ix.values()]    # 文字 2x 為真、2x+1 為假
    clauses += [[2 * (k * ix[a] + c) + 1, 2 * (k * ix[b] + c) + 1]
                for a in adj for b in adj[a] if ix[a] < ix[b] for c in range(k)]
    n = k * len(ix)
    watch = [[] for _ in range(2 * n)]
    for c in clauses:
        watch[c[0]].append(c)
        watch[c[1]].append(c)
    val, level, why = [None] * (2 * n), [0] * n, [None] * n
    trail, starts, act, bump, head, since, pause = [], [], [0.0] * n, 1.0, 0, 0, 50

    def put(x, reason):
        val[x], val[x ^ 1] = True, False
        level[x >> 1], why[x >> 1] = len(starts), reason
        trail.append(x)

    tri = next(((a, b, c) for a in adj for b in adj[a] for c in adj[a] & adj[b]), ())
    for c, v in enumerate(tri):                         # 顏色可以互換，所以先固定一個三角形
        put(2 * (k * ix[v] + c), None)

    while True:
        bad = None
        while head < len(trail) and bad is None:        # 單元傳播
            f = trail[head] ^ 1
            head += 1
            keep, ws = [], watch[f]
            for h, c in enumerate(ws):
                if c[0] == f:
                    c[0], c[1] = c[1], c[0]
                if val[c[0]]:
                    keep.append(c)
                    continue
                for j in range(2, len(c)):
                    if val[c[j]] is not False:
                        c[1], c[j] = c[j], c[1]
                        watch[c[1]].append(c)
                        break
                else:
                    keep.append(c)
                    if val[c[0]] is False:
                        bad = c
                        keep += ws[h + 1:]
                        break
                    put(c[0], c)
            watch[f] = keep
        if bad is None:
            if since > pause and starts:                # 定期重新開始，保留學到的子句
                for x in trail[starts[0]:]:
                    val[x] = val[x ^ 1] = None
                del trail[starts[0]:], starts[:]
                head, since, pause = len(trail), 0, pause * 1.2
            free = [x for x in range(n) if val[2 * x] is None]
            if not free:
                return {v: next(c for c in range(k) if val[2 * (k * i + c)]) for v, i in ix.items()}
            x = max(free, key=act.__getitem__)
            starts.append(len(trail))
            put(2 * x, None)
            continue
        if not starts:
            return None
        seen, learnt, count, i, c, p = set(), [], 0, len(trail) - 1, bad, None
        while True:                                     # 第一個唯一蘊含點
            for q in c:
                x = q >> 1
                if q != p and x not in seen and level[x] > 0:
                    seen.add(x)
                    act[x] += bump
                    if level[x] == len(starts):
                        count += 1
                    else:
                        learnt.append(q)
            while trail[i] >> 1 not in seen:
                i -= 1
            p, i, count = trail[i], i - 1, count - 1
            if count == 0:
                break
            c = why[p >> 1]
        since += 1
        bump *= 1.05
        if bump > 1e100:
            act = [a * 1e-100 for a in act]
            bump *= 1e-100
        learnt.sort(key=lambda q: -level[q >> 1])
        back = level[learnt[0] >> 1] if learnt else 0
        for x in trail[starts[back]:]:
            val[x] = val[x ^ 1] = None
        del trail[starts[back]:], starts[back:]
        head = len(trail)
        new = [p ^ 1] + learnt
        if learnt:
            watch[new[0]].append(new)
            watch[new[1]].append(new)
        put(new[0], new)


# ---------- 一、所有小三角剖分 ----------
def canon(N):
    """同構（含鏡射）的標準形。"""
    best = None
    top = max(map(len, N))
    for M in (N, [{y: x for x, y in d.items()} for d in N]):
        for a in range(len(M)):
            if len(M[a]) != top:
                continue
            for b in M[a]:
                num, queue, code = {a: 0}, [(a, b)], []
                for v, s in queue:
                    y = s
                    while True:
                        if y not in num:
                            num[y] = len(num)
                            queue.append((y, v))
                        code.append(num[y])
                        y = M[v][y]
                        if y == s:
                            break
                    code.append(-1)
                if best is None or code < best:
                    best = code
    return tuple(best)


def decode(code):
    N, r = [], []
    for c in code:
        if c < 0:
            N.append(dict(zip(r, r[1:] + r[:1])))
            r = []
        else:
            r.append(c)
    return N


def flips(N):
    for a in range(len(N)):
        for b in N[a]:
            c, d = N[a][b], N[b][a]
            if a < b and len(N[a]) > 3 and len(N[b]) > 3 and c != d and d not in N[c]:
                M = [dict(x) for x in N]
                M[a][d], M[b][c] = c, d
                del M[a][b], M[b][a]
                M[c][a], M[c][d], M[d][b], M[d][c] = d, b, c, a
                yield M


def small(n):
    """n 個頂點的所有三角剖分：從雙錐開始，不斷翻邊。回傳 {(全偶, 可塗): 個數}。"""
    r = list(range(2, n))
    N = [dict(zip(r, r[1:] + r[:1])), dict(zip(r[1:] + r[:1], r))]
    N += [{0: r[i - 1], r[i - 1]: 1, 1: r[(i + 1) % len(r)], r[(i + 1) % len(r)]: 0} for i in range(len(r))]
    seen = {canon(N)}
    todo = list(seen)
    while todo:
        for M in flips(decode(todo.pop())):
            c = canon(M)
            if c not in seen:
                seen.add(c)
                todo.append(c)
    st = collections.Counter()
    for c in seen:
        N = decode(c)
        assert sum(map(len, N)) == 2 * (3 * n - 6)
        st[all(len(x) % 2 == 0 for x in N), three_colour(dict(enumerate(N))) is not None] += 1
    return st


# ---------- 二、三角形很少的平面圖 ----------
def few(job):
    seed, count = job
    random.seed(seed)
    st = collections.Counter()
    for _ in range(count):
        N = geo(random.choice([2, 3, 4, 6]))
        shuffle(N, random.choice([0, 200, 3000, 10000]), random.choice([3, 4, 5]))
        E = [(a, b) for a in range(len(N)) for b in N[a] if a < b]
        random.shuffle(E)
        H, rest, k = {v: set() for v in range(len(N))}, [], 0
        for a, b in E:                                  # 不產生三角形才加
            if H[a] & H[b]:
                rest.append((a, b))
            else:
                H[a].add(b)
                H[b].add(a)
        st['none'] += three_colour(H) is not None
        for a, b in rest:                               # 加到恰好 3 個三角形
            new = len(H[a] & H[b])
            if k + new <= 3:
                k += new
                H[a].add(b)
                H[b].add(a)
            if k == 3:
                break
        st['three'] += k == 3 and three_colour(H) is not None
        st['graphs'] += 1
    return st


# ---------- 三、交叉零件 ----------
def gadget(t, corner):
    """中心 c；A0..A3 一圈；Bi 在 Ai 外；四角 corner[i] 連到 Ai、Bi、B(i-1)。"""
    A, B = [(t, 'A', i) for i in range(4)], [(t, 'B', i) for i in range(4)]
    E = []
    for i in range(4):
        E += [((t, 'c'), A[i]), (A[i], A[(i + 1) % 4]), (A[i], B[i]),
              (corner[i], A[i]), (corner[i], B[i]), (corner[i], B[i - 1])]
    return E


def graph(E, V=()):
    adj = {v: set() for v in V}
    for a, b in E:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    return adj


def gadget_patterns():
    """四角的顏色哪些能延伸到整個零件：全部塗法窮舉。"""
    adj = graph(gadget('g', 'NESW'))
    order = sorted(adj, key=str)
    good = set()

    def go(i, col):
        if i == len(order):
            good.add(tuple(col[x] for x in 'NESW'))
            return
        for c in range(3):
            if all(col.get(y) != c for y in adj[order[i]]):
                go(i + 1, {**col, order[i]: c})
    go(0, {})
    return len(adj), sum(map(len, adj.values())) // 2, good


def planarize(E, P):
    """直線畫法（座標 P）裡的每個交叉換成零件；回傳新圖、座標、交叉數。"""
    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    on, X = {e: [] for e in E}, 0
    for e, f in itertools.combinations(E, 2):
        a, b, c, d = P[e[0]], P[e[1]], P[f[0]], P[f[1]]
        if not set(e) & set(f) and side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
            # 角 0、2 給 e 的進、出；角 1、3 給 f 的進、出
            on[e].append((side(c, d, a) / (side(c, d, a) - side(c, d, b)), X, 0))
            on[f].append((side(a, b, c) / (side(a, b, c) - side(a, b, d)), X, 1))
            X += 1
    corner = [[None] * 4 for _ in range(X)]
    Q, new = dict(P), []
    for e in E:
        (x0, y0), (x1, y1) = P[e[0]], P[e[1]]
        line = sorted(on[e])
        cur = e[0]
        for j, (t, x, i) in enumerate(line):
            nxt = (x, 'O', i + 2)                       # 出口角放在到下一個交叉的中點
            m = (t + (line[j + 1][0] if j + 1 < len(line) else 1)) / 2
            Q[nxt] = (x0 + m * (x1 - x0), y0 + m * (y1 - y0))
            corner[x][i], corner[x][i + 2] = cur, nxt
            if i == 0:
                Q[x, 'c'] = (x0 + t * (x1 - x0), y0 + t * (y1 - y0))
            cur = nxt
        new.append((cur, e[1]))
    for x in range(X):
        new += gadget(x, corner[x])
        c = Q[x, 'c']
        D, size = [], []
        for i in range(4):
            dx, dy = Q[corner[x][i]][0] - c[0], Q[corner[x][i]][1] - c[1]
            r = math.hypot(dx, dy)
            size.append(r)
            D.append((dx / r, dy / r))
        eps = min(size) / 100                           # 零件縮到比附近的空隙小很多
        for i in range(4):
            u, v = D[i], D[(i + 1) % 4]
            for name, s, t in (('A', .35, .075), ('B', .47, .47)):
                Q[x, name, i] = tuple(c[k] + eps * (s * u[k] + t * v[k]) for k in (0, 1))
    return graph(new, P), Q, X


def is_planar_drawing(adj, Q):
    """每個頂點的鄰居依角度排好，沿著面走一遍數面數；連通且 V-E+F=2 就證明是平面圖。"""
    nxt = {}
    for v in adj:
        r = sorted(adj[v], key=lambda y: math.atan2(Q[y][1] - Q[v][1], Q[y][0] - Q[v][0]))
        for a, b in zip(r, r[1:] + r[:1]):
            nxt[a, v] = (v, b)
    left, F = set(nxt), 0
    while left:
        F += 1
        s = e = next(iter(left))
        while True:
            left.discard(e)
            e = nxt[e]
            if e == s:
                break
    seen, todo, C, isolated = set(), [], 0, 0
    for v in adj:
        if v not in seen:
            C += 1
            isolated += not adj[v]
            seen.add(v)
            todo.append(v)
            while todo:
                for y in adj[todo.pop()]:
                    if y not in seen:
                        seen.add(y)
                        todo.append(y)
    # 每個連通塊各自數面：非孤立塊 V-E+F=2，孤立點沒有走到面
    return len(adj) - len(nxt) // 2 + F == 2 * C - isolated


def mycielski(adj):
    n = len(adj)
    E = [(a, b) for a in adj for b in adj[a]]
    return graph(E + [(a + n, b) for a, b in E] + [(2 * n, i + n) for i in range(n)], range(2 * n + 1))


def replace(adj):
    """頂點隨機放在圓上，換掉全部交叉；回傳 (交叉數, 新頂點數, 是平面圖, 之前可塗, 之後可塗)。"""
    P = {}
    for v in adj:
        t = random.random() * 6.283
        P[v] = (math.cos(t), math.sin(t))
    H, Q, X = planarize([(a, b) for a in adj for b in adj[a] if a < b], P)
    return X, len(H), is_planar_drawing(H, Q), three_colour(adj) is not None, three_colour(H) is not None


def famous():
    random.seed(1)
    k = lambda n: graph(itertools.combinations(range(n), 2), range(n))
    petersen = graph([(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
                     + [(i + 5, (i + 2) % 5 + 5) for i in range(5)], range(10))
    return [replace(g) for g in (k(4), k(5), graph(itertools.product(range(3), range(3, 6)), range(6)),
                                 petersen, mycielski(mycielski(k(2))))]


def many(job):
    """隨機圖：回傳 (全部變平面, 答案不變, 原本可塗) 的次數。"""
    seed, count = job
    random.seed(seed)
    st = collections.Counter()
    for _ in range(count):
        n = random.randint(6, 10)
        E = random.sample(list(itertools.combinations(range(n), 2)), min(n * (n - 1) // 2, int(n * random.uniform(1.8, 2.5))))
        _, _, planar, before, after = replace(graph(E, range(n)))
        st['planar'] += planar
        st['same'] += before == after
        st['yes'] += before
        st['graphs'] += 1
    return st


if __name__ == '__main__':
    with Pool() as p:
        r_small = p.map_async(small, range(10, 4, -1), 1)
        r_few = p.map_async(few, [(s, 737) for s in range(1, 12)] + [(12, 738)], 1)
        r_many = p.map_async(many, [(s, 50) for s in range(1, 13)], 1)
        r_famous = p.apply_async(famous)
        by_n = [dict(c) for c in r_small.get()][::-1]
        s = sum(map(collections.Counter, by_n), collections.Counter())
        f = sum(r_few.get(), collections.Counter())
        m = sum(r_many.get(), collections.Counter())
        fam = r_famous.get()
    K4 = {i: {0, 1, 2, 3} - {i} for i in range(4)}
    G = mycielski(mycielski({0: {1}, 1: {0}}))
    bad = 0
    for name, got, want in (
            ('三角剖分個數，5 到 10 個頂點', [sum(c.values()) for c in by_n], [1, 2, 5, 14, 50, 233]),
            ('度數全偶且可塗、其餘且不可塗', [s[True, True], s[False, False]], [5, 300]),
            ('違反偶數判準的', s[True, False] + s[False, True], 0),
            ('隨機平面圖張數', f['graphs'], 8845), ('沒有三角形：可塗', f['none'], 8845),
            ('恰好 3 個三角形：可塗', f['three'], 8845), ('K4 可塗', three_colour(K4) is not None, False),
            ('Grötzsch 圖（頂點, 三角形, 可塗）',
             [len(G), sum(len(G[a] & G[b]) for a in G for b in G[a]) // 6, three_colour(G) is not None], [11, 0, False]),
            ('交叉零件的頂點、邊', gadget_patterns()[:2], (13, 24)),
            ('零件只允許對角同色，共 9 種', gadget_patterns()[2], {(a, b, a, b) for a in range(3) for b in range(3)}),
            ('K5（交叉, 頂點, 平面, 前, 後）', fam[1], (5, 60, True, False, False)),
            ('K3,3', fam[2], (5, 61, True, True, True)), ('Petersen 圖', fam[3], (25, 285, True, True, True)),
            ('Grötzsch 圖', fam[4], (37, 418, True, False, False)),
            ('隨機圖（張數, 變平面, 答案不變）', [m['graphs'], m['planar'], m['same']], [600, 600, 600])):
        bad += got != want
        print('OK  ' if got == want else 'DIFF', name, got, '' if got == want else f'（筆記：{want}）')
    print('     隨機圖中原本可塗的', m['yes'])
    sys.exit(bad > 0)
