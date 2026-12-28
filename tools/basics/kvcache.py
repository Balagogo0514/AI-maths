"""KV Cache 筆記的數字與小實驗：容量、分頁、前綴重用、批次排程、超長上下文、分塊 softmax。
模型與 GPU 規格是假設；請求長度與權重都是玩具，不是真實系統。
需要 numpy。用法： python3 tools/basics/kvcache.py [--json 輸出檔]
"""
import json, math, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np

bad = 0
out = {}
KV = 2 * 80 * 8 * 128 * 2       # 每個 token 的 K/V（bytes）：80 層、8 個 KV 頭、每頭 128 維、2 bytes


def check(name, got, want, tol=0):
    global bad
    ok = got == want if not tol else bool(np.all(np.abs(np.array(got) - np.array(want)) <= tol))
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


rd = lambda v, k=2: [round(float(x), k) for x in v]


def memory():
    n = (2000, 8000, 32000, 131072)
    check("每個 token 的 K/V（bytes）", KV, 327680)
    check("一個請求（GB）：GQA", rd([KV * t / 1e9 for t in n]), [0.66, 2.62, 10.49, 42.95])
    check("　MHA", rd([KV * 8 * t / 1e9 for t in n]), [5.24, 20.97, 83.89, 343.6])
    check("　GQA 加 FP8", rd([KV / 2 * t / 1e9 for t in n]), [0.33, 1.31, 5.24, 21.47])
    check("500 GB 同時可放的請求數", [int(500e9 // (KV * t)) for t in n], [762, 190, 47, 11])
    check("滑動視窗、共享前綴的相對大小", rd([4096 / 32000, 2800 / 16800], 3), [0.128, 0.167])
    check("8 個請求共用 2000 個 token（GB）：不共享、共享", rd([16800 * KV / 1e9, 2800 * KV / 1e9]), [5.51, 0.92])
    check("　prefill 省下（%）", round(100 * 2000 / 2100), 95)
    check("4 條 beam 的 block：不共享、共享", [4 * math.ceil(130 / 16), 100 // 16 + 4 * math.ceil((130 - 96) / 16)], [36, 18])


def paging():
    r = np.random.default_rng(0)
    g = lambda m, s, hi: np.clip(r.lognormal(m, s, 20000), 1, hi).astype(int)
    L = np.minimum(g(5.45, .9, 1536) + g(4.52, .8, 512), 2048)
    check("平均總長", round(L.mean()), 458, 3)
    check("連續預留的使用率（%）、放得下幾個", [round(float(100 * L.mean() / 2048), 1), 16000 // 2048], [22.4, 7], .5)
    W, N = [], []
    for b in (1, 16, 128, 256):
        k = np.ceil(L / b)
        W.append(100 * (1 - L.sum() / (k * b).sum()))
        N.append(k.mean())
    check("block 1、16、128、256：浪費（%）", rd(W, 1), [0, 1.6, 12.2, 21.5], .3)
    check("　每個請求幾個 block", rd(N, 1), [458, 29.1, 4.1, 2.3], 3)
    check("　block 16 時放得下幾個請求", int(1000 / N[1]), 34)
    out["paging"] = dict(W=W, N=N, L=L[:9].tolist())
    d = [2, 8, 3, 2, 5, 2, 6, 2]
    check("靜態批次的輪數", sum(max(d[i:i + 4]) for i in (0, 4)), 14)
    q, slot, rounds, log = list(enumerate(d)), [None] * 4, 0, []
    while q or any(slot):
        for i in range(4):
            if not slot[i] and q:
                slot[i] = list(q.pop(0))
        log.append([s[0] if s else -1 for s in slot])
        for i in range(4):
            if slot[i]:
                slot[i][1] -= 1
                slot[i] = slot[i] if slot[i][1] else None
        rounds += 1
    check("連續批次的輪數、兩者的使用率（%）", [rounds, round(3000 / 56), round(3000 / 36)], [9, 54, 83])
    out["slots"] = log


def softmax(s):
    e = np.exp(s - s.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def prefix():
    r = np.random.default_rng(0)
    d = 16
    W = [[r.normal(size=(d, d)) / 4 for _ in range(5)] for _ in range(2)]

    def run(X, causal=True):
        ks = []
        for q, k, v, a, b in W:
            K, V = X @ k, X @ v
            s = X @ q @ K.T / 4
            if causal:
                s = np.where(np.tril(np.ones(s.shape)) > 0, s, -np.inf)
            ks.append(np.concatenate([K, V], 1))
            X = X + softmax(s) @ V
            X = X + np.tanh(X @ a) @ b
        return ks

    P, A, B = (r.normal(size=(n, d)) for n in (40, 15, 25))
    gap = lambda x, y, n: [float(abs(u[:n] - v[:n]).max()) for u, v in zip(x, y)]
    g = gap(run(np.vstack([P, A])), run(np.vstack([P, B])), 40)
    check("後面接不同內容，前 40 個 token 的 K/V 差距小於 1e-14（兩層）", max(g) < 1e-14, True)
    Q = P.copy()
    Q[19] = r.normal(size=d)
    a, b = run(P), run(Q)
    D = [abs(u - v).max(1) for u, v in zip(a, b)]
    check("只改第 20 個 token：前面 19 個都不變", max(D[0][:19].max(), D[1][:19].max()) < 1e-14, True)
    check("　第 1 層只有第 20 個變；第 2 層從第 20 個起全部都變，至少差", [int((D[0] > 1e-14).sum()), round(float(D[1][19:].min()), 3)], [1, 0.011])
    g = gap(run(np.vstack([P, A]), False), run(np.vstack([P, B]), False), 40)
    check("　拿掉 causal mask：第 1、2 層前綴的差距", rd(g), [0.0, 0.83])
    out["change"] = D[1].tolist()
    # 分頁不改變結果；block 指錯就會讀到別人的內容
    d, b = 8, 4
    pool = np.full((6, b, 2, d), np.nan)
    req = {}
    for name, n, table in (("A", 11, [0, 3, 5]), ("B", 7, [1, 2])):
        kv = r.normal(size=(n, 2, d))
        for i in range(n):
            pool[table[i // b], i % b] = kv[i]
        req[name] = (kv, n, table, r.normal(size=d))
    att = lambda q, kv: softmax(kv[:, 0] @ q / math.sqrt(d)) @ kv[:, 1]
    read = lambda t, n: pool[t].reshape(-1, 2, d)[:n]
    e = max(abs(att(q, read(t, n)) - att(q, kv)).max() for kv, n, t, q in req.values())
    check("分頁讀取與連續存放的差距小於 1e-14", bool(e < 1e-14), True)
    kv, n, t, q = req["B"]
    check("　B 指到 A 的 block，輸出差", round(float(abs(att(q, read([0, 3], n)) - att(q, kv)).max()), 2), 1.39)


def long():
    n = 1e6
    lin, att = 2 * 70e9 * n, 80 * 2 * n * n * 8192
    check("一百萬 token 的 K/V（GB）：GQA、FP8、MHA", rd([KV * n / 1e9, KV * n / 2e9, 8 * KV * n / 1e9], 1), [327.7, 163.8, 2621.4])
    check("　至少幾張 80 GB 的卡：GQA、FP8", [math.ceil(KV * n / 80e9), math.ceil(KV * n / 160e9)], [5, 3])
    check("　prefill：attention、線性層（1e17 FLOPs）、倍數", rd([att / 1e17, lin / 1e17, att / lin], 1), [13.1, 1.4, 9.4])
    t = (lin + att) / (990e12 * .4) / 60
    check("　prefill 時間（分鐘）：1 張、8 張", rd([t, t / 8], 1), [61.1, 7.6])
    check("　每步讀 K/V（毫秒）：1 張、8 張", rd([KV * n / 3.35e9, KV * n / 3.35e9 / 8], 1), [97.8, 12.2])
    check("分數矩陣（GB，每頭每層）：3.3 萬、13 萬、100 萬", rd([2 * k * k / 1e9 for k in (32768, 131072, 1e6)], 1), [2.1, 34.4, 2000.0])
    check("decode 一列分數（MB）、一個 KV 頭的 K/V（MB）、倍數", [2.0, 2 * 2 * 128 * n / 1e6, 2 * 128], [2.0, 512.0, 256])
    check("GPT-2 small：注意力矩陣、一層 K/V（MB）", rd([12 * 1024**2 * 4 / 1e6, 2 * 12 * 1024 * 64 * 4 / 1e6], 1), [50.3, 6.3])


def tiled():
    r = np.random.default_rng(1)
    n, d, b = 512, 64, 64
    Q, K, V = (r.normal(size=(n, d)) for _ in range(3))
    M = np.tril(np.ones((n, n))) > 0
    ref = softmax(np.where(M, Q @ K.T / 8, -np.inf)) @ V
    O, m, l = np.zeros((n, d)), np.full(n, -np.inf), np.zeros(n)
    for j in range(0, n, b):            # 一次只算 64 欄，從不存完整的 n×n
        s = np.where(M[:, j:j + b], Q @ K[j:j + b].T / 8, -np.inf)
        z = np.maximum(m, s.max(1))
        z0 = np.where(np.isinf(z), 0, z)
        p, c = np.exp(s - z0[:, None]), np.exp(m - z0)
        O, l, m = O * c[:, None] + p @ V[j:j + b], l * c + p.sum(1), z
    check("分塊的 causal attention 與標準做法差距小於 1e-14", bool(abs(O / l[:, None] - ref).max() < 1e-14), True)
    q, K, V = r.normal(size=d), r.normal(size=(4096, d)), r.normal(size=(4096, d))
    P = []
    for k, v in zip(np.split(K, 8), np.split(V, 8)):
        s = k @ q / 8
        e = np.exp(s - s.max())
        P.append((s.max(), e.sum(), e @ v))
    z = max(p[0] for p in P)
    w = [math.exp(p[0] - z) for p in P]
    one = sum(a * p[2] for a, p in zip(w, P)) / sum(a * p[1] for a, p in zip(w, P))
    m, l, o = P[0]
    for a, c, v in P[1:]:
        z = max(m, a)
        l, o, m = l * math.exp(m - z) + c * math.exp(a - z), o * math.exp(m - z) + v * math.exp(a - z), z
    full = softmax(K @ q / 8) @ V
    check("切成 8 段再合併（一次合併、逐段累加）差距小於 1e-14", bool(max(abs(one - full).max(), abs(o / l - full).max()) < 1e-14), True)


if __name__ == "__main__":
    for f in (memory, paging, prefix, long, tiled):
        f()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), default=float)
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
