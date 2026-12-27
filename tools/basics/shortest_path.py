# 重算 docs/Shortest-Path.md 標「已驗證」的敘述。只用 Python 標準庫；數字不符以非 0 結束。
import heapq, itertools, math, random, sys
INF = math.inf
bad = 0

def ck(name, got, want, tol=0):
    """got 與 want 可以是數字或同長度的數列。"""
    global bad
    g, w = (list(x) if isinstance(x, (list, tuple)) else [x] for x in (got, want))
    ok = len(g) == len(w) and all(a == b or abs(a - b) <= tol for a, b in zip(g, w))
    bad += not ok
    print('相符' if ok else '不符', name, '' if ok else f'算出 {g}，筆記寫 {w}')

# ── 演算法。圖的格式：{點: {鄰居: 成本}}
def dijkstra(G, s, t=None, h=lambda v: 0):
    """h=0 是 Dijkstra；給估計 h 就是 A*。回傳（距離, 前一點, 依序確定的點）。"""
    d, prev, order, done, q = {s: 0}, {}, [], set(), [(h(s), s)]
    while q:
        _, u = heapq.heappop(q)
        if u in done:
            continue
        done.add(u); order.append(u)
        if u == t:
            break
        for v, w in G.get(u, {}).items():
            if v not in done and d[u] + w < d.get(v, INF):
                d[v] = d[u] + w; prev[v] = u; heapq.heappush(q, (d[v] + h(v), v))
    return d, prev, order

def bellman_ford(G, s):
    """回傳（距離, 有沒有從 s 走得到的負循環）。"""
    V = set(G) | {v for u in G for v in G[u]}
    d = {v: INF for v in V}; d[s] = 0
    for _ in range(len(V) - 1):
        for u in G:
            for v, w in G[u].items():
                d[v] = min(d[v], d[u] + w)
    return d, any(d[u] + w < d[v] for u in G for v, w in G[u].items())

def brute(G, s, t):
    """窮舉所有不重複經過點的路徑。"""
    best, st = (INF, None), [(s, 0, [s])]
    while st:
        u, c, P = st.pop()
        if u == t:
            best = min(best, (c, P)); continue
        st += [(v, c + w, P + [v]) for v, w in G.get(u, {}).items() if v not in P]
    return best

def route(prev, t):
    P = [t]
    while t in prev:
        t = prev[t]; P.append(t)
    return P[::-1]

def greedy(G, s, t):
    """每步選眼前最便宜的邊；走進死路回傳無限大。"""
    u, c, seen = s, 0, {s}
    while u != t:
        q = [(w, v) for v, w in G[u].items() if v not in seen]
        if not q:
            return INF
        w, u = min(q); c += w; seen.add(u)
    return c

def held_karp(D):
    n = len(D); C = {(1 << k, k): D[0][k] for k in range(1, n)}
    for s in range(2, n):
        for sub in itertools.combinations(range(1, n), s):
            m = sum(1 << k for k in sub)
            for k in sub:
                C[m, k] = min(C[m ^ (1 << k), j] + D[j][k] for j in sub if j != k)
    return min(C[2**n - 2, k] + D[k][0] for k in range(1, n))

def rand_graph(r, n):
    return {i: {j: r.randint(1, 20) for j in range(n) if j != i and r.random() < .5} for i in range(n)}

def grid(n, seed, dens=.2):
    r = random.Random(seed); wall = {(x, y) for x in range(n) for y in range(n) if r.random() < dens} - {(0, 0), (n - 1, n - 1)}
    return {(x, y): {(x + a, y + b): 1 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < n and 0 <= y + b < n and (x + a, y + b) not in wall}
            for x in range(n) for y in range(n) if (x, y) not in wall}

def trellis(pi, A, B, O):
    """HMM 的格狀圖，邊的成本是 −log(機率)。"""
    K, T = len(pi), len(O); G = {'S': {(0, k): -math.log(pi[k] * B[k][O[0]]) for k in range(K)}}
    for i in range(1, T):
        for a in range(K):
            G[i - 1, a] = {(i, b): -math.log(A[a][b] * B[b][O[i]]) for b in range(K)}
    for a in range(K):
        G[T - 1, a] = {'T': 0}
    return G

def seq_prob(s, pi, A, B, O):
    return pi[s[0]] * B[s[0]][O[0]] * math.prod(A[s[i - 1]][s[i]] * B[s[i]][O[i]] for i in range(1, len(O)))

# ── §2、§3 的例子
d, p, order = dijkstra({'A': {'B': 4, 'C': 1}, 'C': {'B': 2, 'D': 6}, 'B': {'D': 3}, 'D': {}}, 'A')
ck('§2 例子：距離、順序與路徑', [d[v] for v in 'ABCD'] + order + route(p, 'D'), [0, 3, 1, 6, *'ACBD', *'ACBD'])
N = {'A': {'B': 2, 'C': 3}, 'C': {'B': -2}, 'B': {'D': 1}, 'D': {}}
ck('§3 負成本：Dijkstra 3、Bellman–Ford 2、窮舉 2', [dijkstra(N, 'A')[0]['D'], bellman_ford(N, 'A')[0]['D'], brute(N, 'A', 'D')[0]], [3, 2, 2])
r = random.Random(0); ok = 0
for _ in range(1000):
    H = rand_graph(r, 7); ok += dijkstra(H, 0)[0].get(6, INF) == bellman_ford(H, 0)[0][6] == brute(H, 0, 6)[0]
ck('§2.2 三種方法一致的張數', ok, 1000)

# ── §5 A*
s, t = (0, 0), (59, 59); m = lambda v: abs(v[0] - 59) + abs(v[1] - 59); R = []; cons = same = 0
for sd in range(20):
    g = grid(60, sd); a = dijkstra(g, s, t)
    if t not in a[0]:
        continue
    b, c = dijkstra(g, s, t, m), dijkstra(g, s, t, lambda v: 5 * m(v))
    R.append([x for q in (a, b, c) for x in (len(q[2]), q[0][t])])
    cons += all(m(u) <= w + m(v) for u in g for v, w in g[u].items())
    same += dijkstra({u: {v: w + m(v) - m(u) for v, w in g[u].items()} for u in g}, s, t)[0][t] == b[0][t] + m(t) - m(s)
ck('§5 圖中那張地圖', R[0], [2880, 118, 2169, 118, 167, 144]); ck('§5 地圖張數', len(R), 18)
ck('§5 平均', [sum(x) / len(R) for x in zip(*R)], [2881, 118, 1838, 118, 161, 137.8], .5)
ck('§5 A* 同長、放大 5 倍全部變長', [sum(x[1] == x[3] for x in R), sum(x[5] > x[1] for x in R)], [18, 18])
ck('§5 估計一致、改成本後長度只差常數', [cons, same], [18, 18])

# ── §7 對偶、§6 Johnson（以下沿用同一串亂數，順序不可調換）
r = random.Random(1); n = ok = over = 0
for _ in range(500):
    H = rand_graph(r, 8); d = dijkstra(H, 0)[0]
    if len(d) < 8:
        continue
    n += 1; ok += all(d[v] - d[u] <= w for u in H for v, w in H[u].items())
    phi = dijkstra({i: {j: H[i][j] * r.random() for j in H[i]} for i in H}, 0)[0]; over += phi[7] - phi[0] > d[7]
ck('§7 張數、d 合格的張數、超過最短長度的次數', [n, ok, over], [475, 475, 0])
n = ok = 0
while n < 300:
    p = [r.randint(-10, 10) for _ in range(7)]
    H = {i: {j: r.randint(0, 12) + p[i] - p[j] for j in range(7) if j != i and r.random() < .5} for i in range(7)}
    h, neg = bellman_ford({**H, 's': {i: 0 for i in range(7)}}, 's')
    if not any(w < 0 for i in H for w in H[i].values()):
        continue
    W = {i: {j: w + h[i] - h[j] for j, w in H[i].items()} for i in H}; d, true = dijkstra(W, 0)[0], bellman_ford(H, 0)[0]
    n += 1; ok += not neg and all(w >= 0 for i in W for w in W[i].values()) and all(d.get(j, INF) - h[0] + h[j] == true[j] for j in range(7))
ck('§6 Johnson 正確的張數', ok, 300)

# ── §8 Viterbi
M = ([.6, .4], [[.7, .3], [.4, .6]], [[.9, .1], [.2, .8]], [0, 0, 1, 1, 0]); d, p, _ = dijkstra(trellis(*M), 'S', 'T')
ck('§8 天氣序列（0 晴 1 雨）', [v[1] for v in route(p, 'T')[1:-1]], [0, 0, 1, 1, 0]); ck('§8 機率', math.exp(-d['T']), .0141, 5e-5)
ok = 0
for _ in range(500):
    f = lambda n: (lambda x: [a / sum(x) for a in x])([r.random() + .05 for _ in range(n)])
    M = (f(3), [f(3) for _ in range(3)], [f(4) for _ in range(3)], [r.randrange(4) for _ in range(6)])
    ok += abs(math.exp(-dijkstra(trellis(*M), 'S', 'T')[0]['T']) - max(seq_prob(q, *M) for q in itertools.product(range(3), repeat=6))) < 1e-12
ck('§8 與窮舉一致的模型數', ok, 500)

# ── §4 套利
X = {'USD': {'EUR': .9}, 'EUR': {'JPY': 170}, 'JPY': {'USD': .0067}}; lg = lambda k: {a: {b: -math.log(x * k) for b, x in q.items()} for a, q in X.items()}
ck('§4 繞一圈的倍數', math.prod(x for q in X.values() for x in q.values()), 1.0251, 5e-5)
ck('§4 有負循環；每次多收 1% 就沒有', [bellman_ford(lg(1), 'USD')[1], bellman_ford(lg(.99), 'USD')[1]], [True, False])

# ── §9 旅行推銷員與隨機
ok = 0; gr = []
for _ in range(100):
    P = [(r.random(), r.random()) for _ in range(8)]; D = [[math.dist(a, b) for b in P] for a in P]
    best = min(sum(D[a][c] for a, c in zip((0,) + q, q + (0,))) for q in itertools.permutations(range(1, 8))); ok += abs(held_karp(D) - best) < 1e-12
    u, left, c = 0, set(range(1, 8)), 0
    while left:
        v = min(left, key=lambda j: D[u][j]); c += D[u][v]; left.remove(v); u = v
    gr.append((c + D[u][0]) / best)
ck('§9.1 Held–Karp 正確、最近城市剛好最佳', [ok, sum(x < 1 + 1e-9 for x in gr)], [100, 17]); ck('§9.1 最近城市平均倍數', sum(gr) / 100, 1.087, 5e-4)
ck('§9.1 環路數', [math.factorial(9) // 2, math.factorial(14) / 2 / 1e8, math.factorial(19) / 2 / 1e16], [181440, 436, 6], .2)
ck('§9.1 動態規劃（萬、萬、百萬）', [100 * 2**10 / 1e4, 225 * 2**15 / 1e4, 400 * 2**20 / 1e6], [10, 737, 420], .6)
x = 0
for _ in range(200):
    x = 1 + .5 * (2 + x)
ck('§9.2 捷徑的期望時間', x, 4, 1e-12)

# ── §3 檢查次數、§1 貪心
for n in (100, 400, 1600):
    H = {i: {} for i in range(n)}
    for i in range(n):
        for _ in range(5):
            H[i][r.randrange(n)] = r.randint(1, 100)
    look = sum(len(H[u]) for u in dijkstra(H, 0)[0]); full = (n - 1) * sum(map(len, H.values()))
ck('§3 1,600 點：檢查邊的次數', [look / 100, full / 1e5], [79, 128], 1)
n = eq = dead = 0; ratio = []
for _ in range(1000):
    H = rand_graph(r, 7); best = dijkstra(H, 0)[0].get(6)
    if best is None:
        continue
    c = greedy(H, 0, 6); n += 1; eq += c == best; dead += c == INF
    if c < INF:
        ratio.append(c / best)
ck('§1 貪心：組數', n, 971); ck('§1 貪心：最佳 %、死路 %', [100 * eq / n, 100 * dead / n], [36, 25], .5); ck('§1 貪心：平均倍數', sum(ratio) / len(ratio), 1.87, 5e-3)
print('全部相符' if not bad else f'{bad} 項不符'); sys.exit(bad > 0)
