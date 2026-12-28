"""圖論筆記的小規模檢查：計數、歐拉迴路、Hall、著色、平面圖、對偶、嵌入、環面、四色證明的骨架、色多項式、Tutte 多項式。
都是窮舉小圖或固定種子的抽樣，不是證明。
需要 numpy、scipy、sympy、mpmath、networkx。用法： python3 tools/basics/graphs.py [--json 輸出檔]
"""
import io, itertools, json, math, multiprocessing, os, random, sys
from collections import Counter
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import networkx as nx
import numpy as np
from networkx.generators.atlas import graph_atlas_g

bad = 0
out = {}
comb = itertools.combinations


def check(name, got, want):
    global bad
    ok = got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


planar = lambda G: nx.check_planarity(G)[0]
cube = lambda: nx.convert_node_labels_to_integers(nx.hypercube_graph(3))


def atlas():
    return [G for G in graph_atlas_g() if G.number_of_nodes()]


def colour(G, k, order=None, rng=None):
    """回溯找 k 著色；回傳著色或 None"""
    order = order or sorted(G, key=lambda v: -G.degree(v))
    col = {}

    def go():
        todo = [v for v in order if v not in col]
        if not todo:
            return True
        v = max(todo, key=lambda v: len({col[u] for u in G[v] if u in col}))
        cs = [c for c in range(k) if c not in {col.get(u) for u in G[v]}]
        if rng:
            rng.shuffle(cs)
        for c in cs:
            col[v] = c
            if go():
                return True
            del col[v]
        return False

    return col if go() else None


def chi(G):
    return next(k for k in range(1, len(G) + 1) if colour(G, k))


def faces(rot):
    """rot[v] 是鄰居繞一圈的順序；回傳每個面的有向邊"""
    pos = {v: {u: i for i, u in enumerate(r)} for v, r in rot.items()}
    seen, fs = set(), []
    for v, r in rot.items():
        for u in r:
            if (v, u) in seen:
                continue
            f, a, b = [], v, u
            while (a, b) not in seen:
                seen.add((a, b))
                f.append((a, b))
                a, b = b, rot[b][(pos[b][a] + 1) % len(rot[b])]
            fs.append(f)
    return fs


def embed(G):
    e = nx.check_planarity(G)[1]
    return {v: list(e.neighbors_cw_order(v)) if G.degree(v) else [] for v in G}


def dual(G):
    fs = faces(embed(G))
    at = {d: i for i, f in enumerate(fs) for d in f}
    return len(fs), [(at[u, v], at[v, u]) for u, v in G.edges()], fs


def apollo(n, r):
    G, f = nx.complete_graph(3), [(0, 1, 2)]
    for v in range(3, n):
        a, b, c = t = r.choice(f)
        f.remove(t)
        G.add_edges_from([(v, a), (v, b), (v, c)])
        f += [(a, b, v), (b, c, v), (a, c, v)]
    return G


def delaunay(n, seed):
    from scipy.spatial import ConvexHull, Delaunay
    P = np.random.default_rng(seed).random((n, 2))
    G = nx.Graph()
    for t in Delaunay(P).simplices:
        G.add_edges_from((int(a), int(b)) for a, b in comb(t, 2))
    return G, len(ConvexHull(P).vertices), P


def tutte_layout(G, outer):
    k = len(outer)
    A, B = np.eye(len(G)), np.zeros((len(G), 2))
    for v in G:
        if v in outer:
            t = math.pi / 2 + 2 * math.pi * outer.index(v) / k
            B[v] = math.cos(t), math.sin(t)
        else:
            for u in G[v]:
                A[v, u] = -1 / G.degree(v)
    return np.linalg.solve(A, B)


# ---------- 第一部分 ----------
def counting():
    iso, n5 = [], None
    for n in range(1, 6):
        pr = list(comb(range(n), 2))
        ix = {p: i for i, p in enumerate(pr)}
        perms = [[1 << ix[tuple(sorted((p[a], p[b])))] for a, b in pr] for p in itertools.permutations(range(n))]
        seen, c = set(), 0
        for m in range(1 << len(pr)):
            if m not in seen:
                c += 1
                on = [i for i in range(len(pr)) if m >> i & 1]
                seen.update(sum(p[i] for i in on) for p in perms)
        iso.append(c)
    check("頂點 1 到 5 的圖：不計編號的種數", iso, [1, 2, 4, 11, 34])
    T, K = [], []
    for n in (3, 4, 5, 6):
        t = [e for e in comb(list(comb(range(n), 2)), n - 1) if nx.is_connected(nx.Graph(list(e))) and len(nx.Graph(list(e))) == n]
        T.append(len(t))
        K.append(round(np.linalg.det(n * np.eye(n - 1) - 1)))
        if n == 4:
            out["trees"] = t
            check("4 個頂點的樹：路徑形、星形", [sum(max(dict(nx.Graph(list(e)).degree).values()) == d for e in t) for d in (2, 3)], [12, 4])
    check("樹的個數：窮舉、行列式", [T, K], [[3, 16, 125, 1296]] * 2)
    pr = list(comb(range(5), 2))
    hand = euler = agree = 0
    for m in range(1024):
        G = nx.Graph([e for i, e in enumerate(pr) if m >> i & 1])
        E = G.number_of_edges()
        hand += sum(d for _, d in G.degree()) == 2 * E
        cond = E == 0 or nx.is_connected(G) and all(d % 2 == 0 for _, d in G.degree())
        left = {frozenset(e) for e in G.edges()}

        def walk(v, s):
            if not left:
                return v == s
            for u in list(G[v]):
                e = frozenset((u, v))
                if e in left:
                    left.remove(e)
                    if walk(u, s):
                        return True
                    left.add(e)
            return False

        real = E == 0 or walk(next(iter(G)), next(iter(G)))
        agree += real == cond
        euler += real
    check("5 個頂點的 1024 個圖：度數和 = 2E、一筆畫判定相符、能一筆畫", [hand, agree, euler], [1024, 1024, 64])
    ok = c = 0
    for m in range(512):
        N = [{j for j in range(3) if m >> 3 * i + j & 1} for i in range(3)]
        pm = any(all(p[i] in N[i] for i in range(3)) for p in itertools.permutations(range(3)))
        hall = all(len(set().union(*[N[i] for i in s])) >= len(s) for k in (1, 2, 3) for s in comb(range(3), k))
        ok += pm == hall
        c += pm
    check("3+3 的 512 個二分圖：Hall 條件相符、能配成", [ok, c], [512, 247])
    cnt = lambda G, k: sum(all(c[u] != c[v] for u, v in G.edges()) for c in itertools.product(range(k), repeat=len(G)))
    check("塗法：5 邊形 3 色、K4 4 色", [cnt(nx.cycle_graph(5), 3), cnt(nx.complete_graph(4), 4)], [30, 24])
    A = lambda n: np.ones((n, n), int) - np.eye(n, dtype=int)
    P = np.linalg.matrix_power
    w = [(0, a, b, 1) for a in range(4) for b in range(4) if a != 0 and a != b and b != 1]
    check("K4 走 3 步從 0 到 1：窮舉、矩陣；K5 的三角形", [len(w), int(P(A(4), 3)[0, 1]), int(np.trace(P(A(5), 3))) // 6], [7, 7, 10])
    out["walks"] = w
    pr = {p: i for i, p in enumerate(comb(range(6), 2))}
    m = np.arange(1 << 15)
    free = np.ones(1 << 15, bool)
    for a, b, c in comb(range(6), 3):
        t = 1 << pr[a, b] | 1 << pr[b, c] | 1 << pr[a, c]
        free &= m & t != t
    e = sum(m >> i & 1 for i in range(15))
    top = m[free & (e == e[free].max())]
    k33 = all(nx.is_isomorphic(nx.Graph([p for p, i in pr.items() if x >> i & 1]), nx.complete_bipartite_graph(3, 3)) for x in top)
    check("6 個頂點沒有三角形：最多幾條邊、幾個、都是 K3,3", [int(e[free].max()), len(top), k33], [9, 10, True])


def small_planar():
    A = atlas()
    pl = [planar(G) for G in A]
    con = [nx.is_connected(G) for G in A]
    check("連通平面圖個數，頂點 1 到 7", [sum(p and c and len(G) == n for G, p, c in zip(A, pl, con)) for n in range(1, 8)], [1, 1, 2, 6, 20, 99, 646])
    n = ok = tri = m = ok2 = bip = 0
    for G, p, c in zip(A, pl, con):
        V, E = len(G), G.number_of_edges()
        if not p or not E:
            continue
        C = nx.number_connected_components(G)
        f = faces(embed(G))
        # 不連通時各塊的外面是同一個面；沒有邊的孤立點自己算一塊，沒有繞出面
        F = len(f) - sum(1 for q in nx.connected_components(G) if len(q) > 1) + 1
        m += 1
        ok2 += V - E + F == 1 + C
        if c and V > 2:
            n += 1
            ok += E <= 3 * V - 6 and min(d for _, d in G.degree()) <= 5 and sum(map(len, f)) == 2 * E and (E == 3 * V - 6) == all(len(q) == 3 for q in f)
            tri += E == 3 * V - 6
            if nx.is_bipartite(G):
                bip += 1
                ok -= E > 2 * V - 4
    check("連通平面圖：個數、E≤3V−6 等性質全成立、三角剖分、二分圖", [n, ok, tri, bip], [773, 773, 10, 66])
    check("至少一條邊的平面圖：V−E+F=1+C", [m, ok2], [1008, 1008])
    N = [G for G, p in zip(A, pl) if not p]
    check("不平面的圖：個數、最少幾條邊、連通且滿足 E≤3V−6 的", [len(N), min(G.number_of_edges() for G in N), sum(nx.is_connected(G) and G.number_of_edges() <= 3 * len(G) - 6 for G in N)], [237, 9, 176])
    ok = all(planar(nx.Graph([e for e in G.edges() if e != d])) for G in (nx.complete_graph(5), nx.complete_bipartite_graph(3, 3)) for d in G.edges())
    check("K5、K3,3 去掉任一邊就平面", ok, True)
    X = [chi(G) for G in A]
    a, b = ([sum(x == k and p == q for x, p in zip(X, pl)) for k in range(1, 8)] for q in (True, False))
    check("需要 1 到 7 色的平面圖", a, [7, 137, 626, 245, 0, 0, 0])
    check("　不平面的圖；不能 4 著色與可以的", [sum(b[4:]), sum(b[:4])], [66, 171])
    out["chi"] = [a, b]
    sol = [(p, q) for p in range(3, 400) for q in range(3, 400) if 2 * (p + q) > p * q]
    check("正多面體的 (p, q)", sol, [(3, 3), (3, 4), (3, 5), (4, 3), (5, 3)])
    S = [nx.tetrahedral_graph(), nx.octahedral_graph(), nx.icosahedral_graph(), cube(), nx.dodecahedral_graph()]
    check("　頂點、邊、面", [(len(G), G.number_of_edges(), len(faces(embed(G)))) for G in S], [(4, 6, 4), (6, 12, 8), (12, 30, 20), (8, 12, 6), (20, 30, 12)])
    for name, G in zip(("tetra", "octa", "icosa", "cube", "dodeca"), S):
        f = faces(embed(G))
        P = tutte_layout(G, [a for a, _ in f[0]])
        out[name] = dict(P=P.tolist(), E=list(G.edges()), F=[[a for a, _ in q] for q in f])


# ---------- 第二部分 ----------
def big():
    R = []
    for n, s in ((20, 1), (50, 2), (100, 3), (200, 4)):
        G, h, P = delaunay(n, s)
        H, order, dg = G.copy(), [], 0
        while len(H):
            v = min(H, key=H.degree)
            dg = max(dg, H.degree(v))
            order.append(v)
            H.remove_node(v)
        g = {}
        for v in order[::-1]:
            g[v] = next(c for c in range(9) if c not in {g.get(u) for u in G[v]})
        c = colour(G, 4)
        ok = c is not None and all(c[u] != c[v] for u, v in G.edges())
        R.append([n, G.number_of_edges(), 3 * n - 3 - h, dg, max(g.values()) + 1, ok, colour(G, 3) is not None if n <= 50 else None])
        if n == 50:
            out["delaunay"] = dict(P=P.tolist(), E=list(G.edges()), c=[c[v] for v in range(n)])
    check("Delaunay 圖：點、邊、公式、退化數、貪心色數、4 著色、3 著色", R, [[20, 46, 46, 3, 4, True, False], [50, 135, 135, 4, 5, True, False], [100, 287, 287, 4, 5, True, None], [200, 584, 584, 4, 5, True, None]])
    q = []
    for n in (8, 12, 16):
        G = apollo(n, random.Random(n))
        q.append([G.number_of_edges() == 3 * n - 6, colour(G, 3) is None, colour(G, 4) is not None])
    check("Apollonian：邊數 3V−6、不能 3 著色、能 4 著色", q, [[True] * 3] * 3)
    G = apollo(200, random.Random(0))
    check("　200 個頂點的邊、面", [G.number_of_edges(), len(faces(embed(G)))], [594, 396])


def duals():
    n = br = same = self_ = 0
    trees = cyc = tg = 0
    good = True
    for G in atlas():
        V, E = len(G), G.number_of_edges()
        if V < 2 or not nx.is_connected(G) or not planar(G):
            continue
        n += 1
        F, ed, fs = dual(G)
        D = nx.MultiGraph(ed)
        D.add_nodes_from(range(F))
        L = lambda M, k: nx.laplacian_matrix(nx.Graph((a, b, {"weight": c}) for (a, b), c in Counter(tuple(sorted(e)) for e in M if e[0] != e[1]).items()) if k > 1 else nx.empty_graph(1)).toarray()
        tau = lambda M, k: round(np.linalg.det(L(M, k)[1:, 1:])) if k > 1 else 1
        B = {frozenset(e) for e in nx.bridges(G)}
        loops = {frozenset(e) for e, (a, b) in zip(G.edges(), ed) if a == b}
        good &= B == loops and tau(G.edges(), V) == tau(ed, F) and all(D.degree(i) == len(f) for i, f in enumerate(fs))
        br += bool(B)
        if not B:
            Q = nx.Graph(D)
            good &= nx.is_bipartite(Q) == all(d % 2 == 0 for _, d in G.degree()) and colour(Q, 4) is not None
        self_ += V == F and nx.is_isomorphic(nx.MultiGraph(G), D)
        if 3 <= V <= 6 and E <= 11:
            tg += 1
            ge = list(G.edges())
            for s in comb(range(E), V - 1):
                if len(nx.Graph([ge[i] for i in s])) == V and nx.is_connected(nx.Graph([ge[i] for i in s])):
                    c = nx.MultiGraph([ed[i] for i in range(E) if i not in s])
                    c.add_nodes_from(range(F))
                    good &= nx.is_connected(c)
                    trees += 1
            if E <= 10:
                ix = {frozenset(e): i for i, e in enumerate(ge)}
                for c in nx.simple_cycles(G):
                    s = {ix[frozenset(e)] for e in zip(c, c[1:] + c[:1])}
                    H = nx.MultiGraph([ed[i] for i in range(E) if i not in s])
                    H.add_nodes_from(range(F))
                    good &= nx.number_connected_components(H) == 2
                    cyc += 1
    check("對偶：圖的個數、含橋的、自對偶的、所有對應都成立", [n, br, self_, good], [774, 385, 13, True])
    check("　列舉生成樹的圖、檢查的圈", [tg, cyc], [125, 798])
    iso = lambda G, H: nx.is_isomorphic(nx.Graph(dual(G)[1]), H)
    check("　立方體對八面體、十二面體對二十面體、W5 自對偶", [iso(cube(), nx.octahedral_graph()), iso(nx.dodecahedral_graph(), nx.icosahedral_graph()), iso(nx.wheel_graph(6), nx.wheel_graph(6))], [True] * 3)


def embeddings():
    def rots(G):
        for c in itertools.product(*[[(G_[0],) + p for p in itertools.permutations(G_[1:])] for G_ in (list(G[v]) for v in G)]):
            yield dict(zip(G, c))

    def genus(G):
        c = Counter((2 - len(G) + G.number_of_edges() - len(faces(r))) // 2 for r in rots(G))
        return [c[g] for g in range(4)]

    g = [genus(G) for G in (nx.complete_graph(4), nx.complete_bipartite_graph(3, 3), nx.complete_graph(5))]
    check("K4、K3,3、K5 的旋轉系統，依虧格 0 到 3", g, [[2, 14, 0, 0], [0, 40, 24, 0], [0, 462, 4974, 2340]])
    t3 = ok3 = t2 = more = diff = 0
    for G in atlas():
        V, E = len(G), G.number_of_edges()
        if not 4 <= V <= 6 or not nx.is_connected(G) or not planar(G) or min(d for _, d in G.degree()) < 2:
            continue
        k = nx.node_connectivity(G)
        if k < 2:
            continue
        z = [tuple(sorted(map(len, f))) for f in map(faces, rots(G)) if V - E + len(f) == 2]
        if k >= 3:
            t3 += 1
            ok3 += len(z) == 2 and len(set(z)) == 1
        else:
            t2 += 1
            more += len(z) > 2
            diff += len(set(z)) > 1
    check("三連通：個數、只有一對鏡像", [t3, ok3], [10, 10])
    check("兩連通：個數、嵌入多於一對、面大小會變", [t2, more, diff], [46, 29, 13])
    G = nx.Graph([(0, 1), (0, 4), (1, 2), (1, 3), (1, 4), (2, 3), (3, 4)])
    check("　例子的面大小", sorted({tuple(sorted(map(len, f))) for f in map(faces, rots(G)) if 5 - 7 + len(f) == 2}), [(3, 3, 3, 5), (3, 3, 4, 4)])


def straight():
    from networkx.algorithms.planar_drawing import combinatorial_embedding_to_pos
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    on = lambda a, b, c: side(a, b, c) == 0 and min(a[0], b[0]) <= c[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= c[1] <= max(a[1], b[1])
    sg = lambda x: (x > 0) - (x < 0)
    n = ok = 0
    for G in atlas():
        V = len(G)
        if V < 3 or not planar(G):
            continue
        n += 1
        P = combinatorial_embedding_to_pos(nx.check_planarity(G)[1])
        good = len(set(P.values())) == V and all(0 <= x <= 2 * V - 4 and 0 <= y <= V - 2 for x, y in P.values())
        for (a, b), (c, d) in comb(G.edges(), 2):
            A, B, C, D = P[a], P[b], P[c], P[d]
            if {a, b} & {c, d}:
                (o,) = {a, b} & {c, d}
                u, w = ({a, b} - {o}).pop(), ({c, d} - {o}).pop()
                good &= not on(P[o], P[u], P[w]) and not on(P[o], P[w], P[u])
            else:
                good &= not (sg(side(A, B, C)) * sg(side(A, B, D)) < 0 and sg(side(C, D, A)) * sg(side(C, D, B)) < 0 or on(A, B, C) or on(A, B, D) or on(C, D, A) or on(C, D, B))
        ok += good
    check("直線畫法（整數座標）：圖數、不交叉且在格點範圍內", [n, ok], [1012, 1012])
    r = random.Random(2)
    bad_ = 0
    for G in [apollo(m, r) for m in (10, 20, 30, 40, 60)] + [nx.dodecahedral_graph(), nx.icosahedral_graph(), cube()]:
        P = tutte_layout(G, [a for a, _ in faces(embed(G))[0]])
        for (a, b), (c, d) in comb(G.edges(), 2):
            if len({a, b, c, d}) == 4:
                bad_ += side(P[a], P[b], P[c]) * side(P[a], P[b], P[d]) < 0 and side(P[c], P[d], P[a]) * side(P[c], P[d], P[b]) < 0
    check("Tutte 嵌入 8 個圖的交叉數", bad_, 0)


def torus():
    rot = {i: [(i + d) % 7 for d in (1, 3, 2, 6, 4, 5)] for i in range(7)}
    f = faces(rot)
    at = {d: i for i, q in enumerate(f) for d in q}
    D = nx.Graph((at[u, v], at[v, u]) for u, v in nx.complete_graph(7).edges())
    check("K7 在環面上：面數、都是三角形、V−E+F、對偶是 Heawood 圖、不平面", [len(f), all(len(q) == 3 for q in f), 7 - 21 + len(f), nx.is_isomorphic(D, nx.heawood_graph()), not planar(D)], [14, True, 0, True, True])
    up = lambda a, b: -(-a // b)
    lo = [max(0, up(n * (n - 1) // 2 - 3 * n + 6, 6)) for n in range(3, 40)]
    check("K5 到 K10 的虧格下界、兩個公式到 39 都相等", [lo[2:8], lo == [up((n - 3) * (n - 4), 12) for n in range(3, 40)]], [[1, 1, 1, 2, 3, 4], True])
    ok = all(max(0, up(m * n - 2 * (m + n) + 4, 4)) == up((m - 2) * (n - 2), 4) for m in range(2, 20) for n in range(m, 20))
    q = faces({i: [(i + d) % 8 for d in (1, 3, 7, 5)] for i in range(8)})
    check("K_{m,n} 的兩個公式相等；K4,4 在環面上有 8 個四邊形", [ok, sorted(map(len, q)), nx.is_isomorphic(nx.Graph(e for f in q for e in f), nx.complete_bipartite_graph(4, 4))], [True, [4] * 8, True])
    check("Heawood 公式，g = 0 到 4", [int((7 + math.sqrt(1 + 48 * g)) // 2) for g in range(5)], [4, 7, 8, 9, 10])


# ---------- 第三部分 ----------
def skeleton():
    n = ok = 0
    T, low, q = Counter(), 99, True
    for G in atlas():
        V = len(G)
        if V < 3 or not planar(G):
            continue
        H = G.copy()
        for e in comb(G, 2):            # 加不進去的邊，之後也加不進去，所以掃一次就夠
            if not H.has_edge(*e):
                H.add_edge(*e)
                if not planar(H):
                    H.remove_edge(*e)
        n += 1
        ok += H.number_of_edges() == 3 * V - 6
        if G.number_of_edges() == 3 * V - 6:
            T[V] += 1
            q &= sum(6 - d for _, d in G.degree()) == 12
            if V > 3:
                low = min(low, sum(d <= 5 for _, d in G.degree()))
    check("平面圖都能加邊成三角剖分", [n, ok], [1012, 1012])
    check("　三角剖分個數（3 到 7 點）、度數 ≤5 至少幾個、電荷和都是 12", [[T[v] for v in range(3, 8)], low, q], [[1, 1, 1, 2, 5], 4, True])
    e3 = lambda G: colour(nx.line_graph(G), 3) is not None
    C = [nx.tetrahedral_graph(), cube(), nx.dodecahedral_graph(), nx.circular_ladder_graph(5)] + [nx.Graph(dual(apollo(m, random.Random(m)))[1]) for m in (8, 12, 16)]
    check("3 正則平面圖的邊都能 3 著色；Petersen 圖不行也不平面", [all(map(e3, C)), e3(nx.petersen_graph()), planar(nx.petersen_graph())], [True, False, False])


def kempe():
    rng = random.Random(5)

    def chain(G, col, s, a, b):
        seen, st = {s}, [s]
        while st:
            for y in G[st.pop()]:
                if y not in seen and col[y] in (a, b):
                    seen.add(y)
                    st.append(y)
        return seen

    def run(G, v, times):
        nb, H = embed(G)[v], G.copy()
        H.remove_node(v)
        t = one = both = 0
        for _ in range(times):
            order = sorted(H, key=lambda u: (-H.degree(u), rng.random()))
            col = colour(H, 4, order, rng)
            if len({col[u] for u in nb}) < 4:
                continue
            t += 1

            def frees(x, y):
                a, b = col[x], col[y]
                if a == b:
                    return False
                ch = chain(H, col, x, a, b)
                return len({(a + b - col[u]) if u in ch else col[u] for u in nb}) < 4

            p = [(nb[0], nb[2]), (nb[1], nb[3])] if len(nb) == 4 else list(comb(nb, 2))
            a = any(frees(x, y) for x, y in p)
            one += not a
            both += not (a or any(frees(y, x) for x, y in p))
        return t, one, both

    for deg, seeds, times in ((4, 6, 60), (5, 8, 40)):
        R = np.zeros(3, int)
        for s in range(1, seeds + 1):
            G = delaunay(40, s)[0]
            r = embed(G)
            for v in G:
                if G.degree(v) == deg and all(G.has_edge(r[v][i - 1], r[v][i]) for i in range(deg)):
                    R += run(G, v, times)
        check(f"度數 {deg}：著色數、只從一端對調都失敗、兩端都試仍失敗", R.tolist(), {4: [693, 0, 0], 5: [1563, 157, 157]}[deg])
        out[f"kempe{deg}"] = R.tolist()
    check("正二十面體", list(run(nx.icosahedral_graph(), 0, 400)), [200, 0, 0])


# ---------- 第四部分 ----------
def table(V, ed):
    """所有邊子集的 (秩, 個數)，一次加一條邊"""
    L = np.arange(V, dtype=np.int8)[None]
    r, c = np.zeros(1, int), np.zeros(1, int)
    for a, b in ed:
        x, y = L[:, a:a + 1], L[:, b:b + 1]
        M = np.where(L == y, x, L)
        r, c, L = np.concatenate([r, r + (x != y)[:, 0]]), np.concatenate([c, c + 1]), np.concatenate([L, M])
    return r, c


def coef(V, ed):
    r, c = table(V, ed)
    return dict(Counter(zip((r.max() - r).tolist(), (c - r).tolist())))


def standard(c):
    """由 (x−1)^a (y−1)^b 的係數換成 x^i y^j 的係數"""
    a, b = max(i for i, _ in c), max(j for _, j in c)
    M = np.zeros((a + 1, b + 1), int)
    for (i, j), n in c.items():
        for s in range(i + 1):
            for t in range(j + 1):
                M[s, t] += n * math.comb(i, s) * math.comb(j, t) * (-1) ** (i - s + j - t)
    return M


def parts(G):
    """a[j]：把頂點分成 j 個獨立集的方法數"""
    vs, a = list(G), Counter()

    def go(i, B):
        if i == len(vs):
            a[len(B)] += 1
            return
        for b in B:
            if not any(G.has_edge(vs[i], u) for u in b):
                b.append(vs[i])
                go(i + 1, B)
                b.pop()
        go(i + 1, B + [[vs[i]]])

    go(0, [])
    return a


fall = lambda k, j: math.prod(k - i for i in range(j))


def chromatic():
    import sympy
    from mpmath import mp, mpf, sqrt
    mp.dps = 40
    x = sympy.symbols("x")
    A = atlas()
    P = {id(G): parts(G) for G in A}
    val = lambda G, k: sum(c * fall(k, j) for j, c in P[id(G)].items())
    pl = [G for G in A if planar(G)]
    small = [G for G in A if len(G) <= 6]
    ok = all(val(G, k) == sympy.Poly(nx.chromatic_polynomial(G), x).eval(k) for G in small for k in (1, 2, 3, 4))
    check("塗法數與 networkx 的色多項式一致（圖數）", [len(small), ok], [208, True])
    check("平面圖 P(G,4)>0", [sum(val(G, 4) > 0 for G in pl), len(pl)], [1015, 1015])
    phi = (1 + sqrt(5)) / 2
    gap = lambda f, V: abs(f(phi + 2) - (phi + 2) * phi**(3 * V - 10) * f(phi + 1)**2) / abs(f(phi + 2))
    T = [G for G in pl if len(G) > 3 and G.number_of_edges() == 3 * len(G) - 6]
    check("黃金恆等式：三角剖分個數、誤差都小於 1e-35", [len(T), all(gap(lambda t: val(G, t), len(G)) < mpf(10)**-35 for G in T)], [9, True])
    check("　5 邊形不成立（相對差）", round(float(gap(lambda t: (t - 1)**5 - (t - 1), 5)), 1), 28.9)
    n = ok = 0
    for G in pl:
        E, V = G.number_of_edges(), len(G)
        if V <= 5 and E <= 9:
            n += 1
            ed = list(G.edges())
            ok += abs(val(G, -1)) == sum(nx.is_directed_acyclic_graph(nx.DiGraph([e if m >> i & 1 else e[::-1] for i, e in enumerate(ed)])) for m in range(1 << E))
    check("P(G,−1) 是無圈定向的個數：圖數、相符", [n, ok], [51, 51])
    n = ok = 0
    for G in A:
        E, V = G.number_of_edges(), len(G)
        if V > 1:
            n += 1
            q = sum((np.pad(np.poly(range(j)), (V - j, 0)) * m for j, m in P[id(G)].items()), np.zeros(V + 1))
            ok += round(q[2]) == math.comb(E, 2) - sum(nx.triangles(G).values()) // 3
    check("k^(n−2) 的係數：圖數、相符", [n, ok], [1251, 1251])
    n = ok = 0
    for G in pl:
        E = G.number_of_edges()
        if len(G) < 2 or E > 8 or not nx.is_connected(G):
            continue
        n += 1
        F, ed, _ = dual(G)
        for k in (2, 3, 4):
            v = np.array(list(itertools.product(range(1, k), repeat=E)))
            b = np.zeros((len(v), F), int)
            for i, (s, t) in enumerate(ed):
                b[:, s] += v[:, i]
                b[:, t] -= v[:, i]
            ok += k * int((b % k == 0).all(1).sum()) == val(G, k)
    check("P(G,k) = k 乘對偶圖的流的個數：圖數、相符次數", [n, ok], [199, 597])
    a = b = c = n = 0
    seen = {}
    for G in pl:
        if not G.number_of_edges():
            continue
        n += 1
        key = tuple(sorted(P[id(G)].items()))
        if key not in seen:
            q = sympy.Poly(sum(m * sympy.prod([x - i for i in range(j)]) for j, m in key), x)
            for z in (0, 1):
                while q.eval(z) == 0:
                    q = q.quo(sympy.Poly(x - z, x))
            three = sympy.Rational(3) + sympy.Rational(1, 10**12)
            seen[key] = [int(q.count_roots(*r)) for r in ((-10**9, 0), (0, 1), (three, 10**9))] if q.degree() else [0] * 3
        u = seen[key]
        a, b, c = a + (u[0] > 0), b + (u[1] > 0), c + (u[2] > 0)
    check("根的位置：圖數、有負根、(0,1) 有根、大於 3 有根", [n, a, b, c], [1008, 0, 0, 0])


def tutte():
    pl = [G for G in atlas() if len(G) > 1 and nx.is_connected(G) and planar(G)]
    n = ok = lo = mu = 0
    for G in pl:
        E = G.number_of_edges()
        if E > 12:
            continue
        n += 1
        F, ed, _ = dual(G)
        c = coef(len(G), list(G.edges()))
        ok += {(b, a): m for (a, b), m in c.items()} == coef(F, ed) and max(a for a, _ in c) == len(G) - 1 and max(b for _, b in c) == F - 1
        lo += any(a == b for a, b in ed)
        mu += len({frozenset(e) for e in ed}) < E
    check("對偶把 x、y 對調：圖數、相符、對偶含自環、含平行邊", [n, ok, lo, mu], [702, 702, 381, 645])
    n = ok = 0
    for G in pl:
        E, V = G.number_of_edges(), len(G)
        if E > 9:
            continue
        n += 1
        ed = list(G.edges())
        r, k = table(V, ed)
        c = coef(V, ed)
        T = lambda x, y: sum(m * (x - 1)**a * (y - 1)**b for (a, b), m in c.items())
        ac = sc = 0
        full = (1 << V) - 1
        for m in range(1 << E):
            o, i = [0] * V, [0] * V
            for j, (u, v) in enumerate(ed):
                if m >> j & 1:
                    u, v = v, u
                o[u] |= 1 << v
                i[v] |= 1 << u
            left = full                 # 一直拿掉沒有入邊的點
            while True:
                s = [v for v in range(V) if left >> v & 1 and not i[v] & left]
                if not s:
                    break
                left &= ~sum(1 << v for v in s)
            ac += left == 0

            def reach(N):
                g = 1
                while True:
                    h = g
                    for v in range(V):
                        if g >> v & 1:
                            h |= N[v]
                    if h == g:
                        return g == full
                    g = h

            sc += reach(o) and reach(i)
        p = parts(G)
        ok += [T(1, 1), T(2, 1), T(1, 2), T(2, 2), T(2, 0), T(0, 2)] == [int((r[k == V - 1] == V - 1).sum()), int((r == k).sum()), int((r == V - 1).sum()), 2**E, ac, sc] and all((-1)**(V - 1) * q * T(1 - q, 0) == sum(m * fall(q, j) for j, m in p.items()) for q in range(2, 6))
    check("特殊值與直接計數一致：圖數、相符", [n, ok], [326, 326])
    n = ok = 0
    for G in pl:
        E, V = G.number_of_edges(), len(G)
        if E > 8 or V > 6:
            continue
        n += 1
        c = coef(V, list(G.edges()))
        for q in (2, 3):
            C = np.array(list(itertools.product(range(q), repeat=V)))
            for v in (1, 3):
                Z = sum(m * q**(a + 1) * v**(b + V - 1 - a) for (a, b), m in c.items())
                ok += Z == int(np.prod([1 + v * (C[:, a] == C[:, b]) for a, b in G.edges()], axis=0).sum())
    check("Potts 模型：圖數、相符次數", [n, ok], [88, 352])
    M = {name: standard(coef(len(G), list(G.edges()))) for name, G in (("K4", nx.complete_graph(4)), ("cube", cube()), ("octa", nx.octahedral_graph()))}
    check("K4 的係數（列是 x 的次方，欄是 y 的次方）", M["K4"].tolist(), [[0, 2, 3, 1], [2, 4, 0, 0], [3, 0, 0, 0], [1, 0, 0, 0]])
    t = lambda m, x, y: int(sum(m[i, j] * x**i * y**j for i in range(m.shape[0]) for j in range(m.shape[1])))
    check("　T(1,1)、T(2,1)、T(1,2)、T(2,2)、T(2,0)、T(0,2)", [t(M["K4"], *p) for p in ((1, 1), (2, 1), (1, 2), (2, 2), (2, 0), (0, 2))], [16, 38, 38, 64, 24, 24])
    check("立方體與八面體：係數表互為轉置、無圈定向與強連通定向", [bool((M["cube"] == M["octa"].T).all()), t(M["cube"], 2, 0), t(M["octa"], 0, 2)], [True, 1862, 1862])
    out["tutte"] = {k: v.tolist() for k, v in M.items()}
    sym = lambda G: (lambda c: {(b, a): m for (a, b), m in c.items()} == c)(coef(len(G), list(G.edges())))
    check("輪圖 W3 到 W7 對稱；C5、K2,3 不對稱", [all(sym(nx.wheel_graph(n)) for n in range(4, 9)), sym(nx.cycle_graph(5)), sym(nx.complete_bipartite_graph(2, 3))], [True, False, False])


PARTS = [(counting, small_planar, torus), (big, duals, embeddings), (skeleton, straight, kempe), (chromatic,), (tutte,)]


def part(k):
    f = io.StringIO()
    with redirect_stdout(f):
        for g in PARTS[k]:
            g()
    return f.getvalue(), bad, out


if __name__ == "__main__":
    data, wrong = {}, 0
    with multiprocessing.get_context("spawn").Pool(min(4, os.cpu_count()), maxtasksperchild=1) as p:
        for text, b, o in p.imap(part, range(len(PARTS)), chunksize=1):
            print(text, end="", flush=True)
            wrong += b
            data.update(o)
    if "--json" in sys.argv:
        json.dump(data, open(sys.argv[sys.argv.index("--json") + 1], "w"), default=int)
    print("全部相符" if not wrong else f"{wrong} 項不符")
    sys.exit(bool(wrong))
