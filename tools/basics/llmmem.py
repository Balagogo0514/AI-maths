"""LLM 記憶體筆記的數字與模擬：容量與頻寬的算術、MoE、專家並行、Router、負載平衡、Expert Choice、共享與細粒度專家、
輔助損失、容量因子、丟棄。硬體規格是記憶中的假設；路由分布都是玩具，不是真實模型。
需要 numpy。用法： python3 tools/basics/llmmem.py [--json 輸出檔]
"""
import io, json, math, multiprocessing, os, sys
from contextlib import redirect_stdout
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

bad = 0
out = {}
E, K = 8, 2
SKEW = 1 / np.arange(1, E + 1) ** .8
SKEW /= SKEW.sum()
UNI = np.ones(E) / E
MILD = np.array([1.5, 1.5, 1, 1, 1, 1, .5, .5]) / 8
EXPERT = 3 * 4096 * 14336       # 一個專家的參數（SwiGLU，三個矩陣）


def check(name, got, want):
    global bad
    ok = got == want
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


def near(name, got, note, tol):
    """有隨機誤差的模擬：與筆記相差在 tol 以內就算相符"""
    global bad
    ok = bool(np.all(np.abs(np.array(got) - np.array(note)) <= tol))
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, rd(got, 2), f"（筆記 {note}，容許 {tol}）")


rd = lambda v, k=2: [round(float(x), k) for x in v]
softmax = lambda l: (lambda z: z / z.sum(-1, keepdims=True))(np.exp(l - l.max(-1, keepdims=True)))


def route(p, T, r, k=K):
    """依分布 p 不重複抽 k 個專家（Gumbel），附兩個專家的權重"""
    g = np.log(p) - np.log(-np.log(r.random((T, len(p)))))
    top = np.argsort(-g, 1)[:, :k]
    return top, softmax(np.take_along_axis(g, top, 1))


def keep(top, w, C, priority):
    """每個專家只收 C 個：先到先得，或權重大的先收"""
    m = np.zeros(top.shape, bool)
    for e in range(E):
        i = np.argwhere(top == e)
        o = np.argsort(-w[i[:, 0], i[:, 1]], kind="stable") if priority else np.arange(len(i))
        i = i[o[:C]]
        m[i[:, 0], i[:, 1]] = True
    return m


def sizes():
    W, kv = 140e9, 2 * 80 * 8 * 128 * 2
    bw = dict(HBM=3.35e12, NVLink=900e9, DRAM=400e9, PCIe=64e9, SSD=14e9)
    check("每 token 的 KV（bytes）、64 個 KV 頭時", [kv, kv * 8], [327680, 2621440])
    check("讀 140 GB：HBM、NVLink、DRAM、PCIe、SSD（秒）", rd([W / b for b in bw.values()], 3), [0.042, 0.156, 0.35, 2.188, 10.0])
    M = 1e6 * kv
    check("讀一百萬 token 的 KV：8 張 HBM、1 張、DRAM、PCIe、SSD（秒）", rd([M / (8 * bw["HBM"])] + [M / bw[b] for b in ("HBM", "DRAM", "PCIe", "SSD")], 3), [0.012, 0.098, 0.819, 5.12, 23.406])
    check("8 張卡：剩給 KV 的 GB、token 數（萬）、8192 token 的請求數", [500, round(500e9 / kv / 1e4), int(500e9 / kv / 8192)], [500, 153, 186])
    c = ((1, 8192), (32, 8192), (64, 8192), (32, 32768), (1, 10**6))
    check("　每步讀 KV（毫秒），讀權重是 5.2", rd([a * b * kv / 26.8e12 * 1e3 for a, b in c], 1), [0.1, 3.2, 6.4, 12.8, 12.2])
    check("　KV 追上權重的 token 數（萬）", round(W / kv / 1e4, 1), 42.7)
    check("單請求每秒 token 上限：8B 一張、70B 八張、int4 八張", [round(3.35e12 / 16e9), round(26.8e12 / 140e9), round(26.8e12 / 35e9)], [209, 191, 766])
    check("可並行請求（預留 10%）：4096、8192、32768、131072", [int((576e9 - W) / (t * kv)) for t in (4096, 8192, 32768, 131072)], [324, 162, 40, 10])
    check("訓練狀態 70B×16 B（TB），切 8、64、128、512 張（GB）", [70e9 * 16 / 1e12] + rd([1120 / n for n in (8, 64, 128, 512)]), [1.12, 140.0, 17.5, 8.75, 2.19])
    s, b, h, a = 4096, 1, 8192, 64
    check("啟動值 80 層（GB）：線性項、注意力分數項、只存每層輸入", rd([80 * 34 * s * b * h / 1e9, 80 * 5 * a * s * s * b / 1e9, 80 * 2 * s * b * h / 1e9], 1), [91.3, 429.5, 5.4])
    # MoE（Mixtral 類設定）
    rest = 32 * (4096 * (4096 + 2048 + 4096) + 4096 * 8 + 2 * 4096) + 2 * 32000 * 4096
    tot, act = 32 * 8 * EXPERT + rest, 32 * 2 * EXPERT + rest
    check("MoE 總參數、啟用參數（十億）、專家占比（%）、啟用比例（%）", rd([tot / 1e9, act / 1e9, 100 * 32 * 8 * EXPERT / tot, 100 * act / tot], 1), [46.7, 12.9, 96.6, 27.6])
    B = (1, 2, 4, 8, 16, 32)
    t = [8 * (1 - .75**b) for b in B]
    check("批次 1 到 32：碰到的專家數", rd(t, 1), [2.0, 3.5, 5.5, 7.2, 7.9, 8.0])
    check("　每步讀的權重（GB）", rd([(32 * x * EXPERT + rest) * 2 / 1e9 for x in t], 1), [25.8, 42.7, 64.9, 84.4, 92.5, 93.4])
    r = np.random.default_rng(0)
    sim = [np.mean([len(np.unique(route(UNI, b, r)[0])) for _ in range(2000)]) for b in B]
    check("　2000 次模擬與公式的差距都小於 0.05", bool(max(abs(np.array(sim) - t)) < .05), True)
    check("專家並行 1、2、4、8 張：每張的權重（GB）", rd([(32 * 8 * EXPERT / n + rest) * 2 / 1e9 for n in (1, 2, 4, 8)], 1), [93.4, 48.3, 25.8, 14.5])
    a2a = lambda k, n=8: 2 * k * 4096 * 2 * (n - 1) / n
    check("　每 token 每層的通訊（bytes），2、4、8、16 張", [a2a(2, n) for n in (2, 4, 8, 16)], [16384.0, 24576.0, 28672.0, 30720.0])
    check("　一個專家（MB）、改搬權重才划算的 token 數", [round(EXPERT * 2 / 1e6), EXPERT * 2 // 16384], [352, 21504])
    check("Router 占總參數、占專家計算量（%）", [round(100 * 32 * 32768 / tot, 4), round(100 * 65536 / (2 * 2 * EXPERT), 3)], [0.0022, 0.009])


def imbalance():
    r = np.random.default_rng(0)
    R = []
    for p, T in ((UNI, 64), (UNI, 1024), (UNI, 8192), (MILD, 1024), (SKEW, 1024), (SKEW, 8192)):
        L = np.array([np.bincount(route(p, T, r)[0].ravel(), minlength=E) for _ in range(300)]) / (T * K / E)
        R.append([L.max(1).mean(), 100 * np.maximum(L - 1.25, 0).sum(1).mean() / E])
        if p is SKEW and T == 1024:
            out["loads"] = L.mean(0).tolist()
            for cf in (1, 1.25, 1.5, 2, 3):
                out.setdefault("cf", []).append([cf, float(100 * np.maximum(L - cf, 0).sum(1).mean() / E), float(100 * np.minimum(L, cf).sum(1).mean() / E / cf)])
        if p is UNI and T == 1024:
            out["cfu"] = [float(100 * np.maximum(L - c, 0).sum(1).mean() / E) for c in (1, 1.25, 1.5, 2, 3)]
            out["one"] = L[0].tolist()
    out["imb"] = R
    check("最忙÷平均：均勻 64、1024、8192，輕度 1024，較重 1024、8192", rd([a for a, _ in R]), [1.34, 1.08, 1.03, 1.49, 2.21, 2.2])
    near("　上限 1.25 倍時丟棄（%）", [b for _, b in R], [1.4, 0.0, 0.0, 5.1, 14.2, 14.2], .15)
    near("較重偏斜，容量 1、1.25、1.5、2、3 倍：丟棄（%）", [a[1] for a in out["cf"]], [21.4, 14.2, 8.9, 2.6, 0.0], .15)
    near("　空間用到（%）", [a[2] for a in out["cf"]], [78.6, 68.6, 60.7, 48.7, 33.3], .15)
    check("　均勻路由：丟棄（%）", rd(out["cfu"], 1), [2.2, 0.0, 0.0, 0.0, 0.0])
    # 均勻路由下每個專家收到的數量是二項分布 Bin(T, k/E)，丟棄比例可以直接算
    def lost(T, cf):
        C = math.ceil(cf * T * K / E)
        q = [math.exp(math.lgamma(T + 1) - math.lgamma(l + 1) - math.lgamma(T - l + 1) + l * math.log(.25) + (T - l) * math.log(.75)) for l in range(T + 1)]
        return 100 * E * sum((l - C) * q[l] for l in range(C + 1, T + 1)) / (T * K)

    want = {16: [16.9, 7.6, 2.9, 0.2], 64: [8.6, 1.4, 0.1, 0.0], 256: [4.3, 0.0, 0.0, 0.0], 1024: [2.2, 0.0, 0.0, 0.0], 4096: [1.1, 0.0, 0.0, 0.0]}
    D = [lost(T, 1.25) for T in want]
    for T, v in want.items():
        check(f"均勻路由，每步 {T} 個 token，容量 1、1.25、1.5、2 倍：丟棄（%）", rd([lost(T, c) for c in (1, 1.25, 1.5, 2)], 1), v)
    s = 100 * np.mean([np.maximum(np.bincount(route(UNI, 16, r)[0].ravel(), minlength=E) - 5, 0).sum() for _ in range(20000)]) / 32
    near("　模擬兩萬次，16 個 token、1.25 倍", [s], [7.6], .15)
    check("完全平衡至少要改送的比例（%）：輕度、較重", rd([100 * np.maximum(p - 1 / E, 0).sum() for p in (MILD, SKEW)], 1), [12.5, 24.0])
    out["small"] = D


def router():
    r = np.random.default_rng(0)
    W, x = r.normal(size=(16, E)), r.normal(size=16)
    l = x @ W
    X = r.normal(size=(E, 16, 16)) * .2

    def f(l):
        i = np.argsort(-l)[:K]
        w = softmax(l[i])
        return i, w, sum(a * (X[j] @ x) for j, a in zip(i, w))

    i, w, y = f(l)
    o = np.argsort(-l)
    check("單一例子：選中的專家與權重", [sorted((i + 1).tolist()), rd(w, 3)], [[2, 5], [0.892, 0.108]])
    d = lambda j: float(abs(f(l + 1e-3 * np.eye(E)[j])[2] - y).max())
    check("　分數加 0.001，輸出變動：沒選中的、選中的", [d(o[-1]), float(f"{d(o[0]):.1e}")], [0.0, 1.8e-4])
    check("　第 2、3 名差距，第 3 名是", [round(float(l[o[1]] - l[o[2]]), 3), int(o[2] + 1)], [0.029, 3])
    out["router"] = l.tolist()
    H = {}
    for bal in (False, True):
        r = np.random.default_rng(0)
        q, c, b, h = np.ones(E), np.zeros(E), np.zeros(E), []
        for t in range(4000):
            j = np.argmax(np.log(q) + b + r.normal(size=E) * .1)
            c[j] += 1
            q[j] += .01
            if bal:
                b -= .005 * (np.eye(E)[j] - 1 / E)
            if t % 40 == 39:
                h.append(c.max() / (t + 1))
        H[int(bal)] = h
    check("用得多就變強的玩具，4000 步後最常用的專家占比（%）：不平衡、有平衡", [round(100 * H[0][-1]), round(float(100 * H[1][-1]), 1)], [98, 12.6])
    out["collapse"] = H
    # 輔助損失的梯度
    r = np.random.default_rng(0)
    l = r.normal(size=E) * .8 + r.normal(size=(4096, E))
    P = softmax(l)
    f = np.bincount(np.argsort(-l, 1)[:, :K].ravel(), minlength=E) / 4096 / K
    g = (E / 4096 * P * (f - (P * f).sum(1, keepdims=True))).sum(0)
    A = lambda b: E * (f * softmax(l + b).mean(0)).sum()
    fd = [(A(1e-5 * e) - A(-1e-5 * e)) / 2e-5 for e in np.eye(E)]
    check("輔助損失：各專家實際占比", rd(f, 3), [0.09, 0.065, 0.149, 0.088, 0.037, 0.115, 0.253, 0.203])
    check("　梯度（正的會被壓低）", rd(g, 3), [-0.043, -0.05, -0.0, -0.043, -0.051, -0.029, 0.153, 0.064])
    check("　與數值微分相差小於 1e-9", bool(abs(g - fd).max() < 1e-9), True)
    out["aux"] = dict(f=f.tolist(), g=g.tolist())
    # E·Σ f·P 的下界只在 f=P 時成立
    q = r.dirichlet(np.ones(E), size=100000)
    check("f=P 時，十萬組隨機分布的 E·Σp² 都不小於 1", bool((E * (q**2).sum(1)).min() >= 1), True)
    # 兩個專家：六成 token 勉強選甲（0.51），四成 token 非常確定選乙（1.0）
    P = np.array([[.51, .49]] * 6 + [[0., 1.]] * 4)
    f = np.bincount(P.argmax(1), minlength=2) / 10
    check("　f 與 P 不同時的反例：f、P 的平均、E·Σ f·P", [rd(f), rd(P.mean(0), 3), round(float(2 * (f * P.mean(0)).sum()), 3)], [[0.6, 0.4], [0.306, 0.694], 0.922])


def aux():
    r = np.random.default_rng(0)
    T, d = 8000, 16
    c = r.normal(size=(E, d))
    c *= 2.5 / np.linalg.norm(c, axis=1, keepdims=True)
    y = r.choice(E, size=T, p=SKEW)
    X = c[y] + r.normal(size=(T, d))
    O = np.eye(E)[y]
    R, H = [], {}
    for a in (0, .1, .3, 1, 3, 10, 30):
        W, h = np.zeros((d, E)), []
        for s in range(801):
            P = softmax(X @ W)
            f = np.bincount(P.argmax(1), minlength=E) / T
            h.append(f.max() * E)
            if s < 800:
                W -= X.T @ ((P - O) / T + a * E / T * P * (f - (P * f).sum(1, keepdims=True)))
        R.append([a, float((P.argmax(1) == y).mean()), float(h[-1]), float(min(h[-200:])), float(max(h[-200:]))])
        H[a] = [float(v) for v in h]
    check("輔助損失係數 0 到 30：選對的比例", rd([v[1] for v in R], 3), [0.825, 0.824, 0.821, 0.799, 0.74, 0.757, 0.716])
    check("　最忙÷平均", rd([v[2] for v in R]), [2.5, 2.46, 2.37, 2.05, 1.54, 1.79, 1.59])
    check("　最後 200 步的最忙÷平均：最小", rd([v[3] for v in R], 1), [2.5, 2.5, 2.4, 2.0, 1.5, 1.1, 1.1])
    check("　　最大", rd([v[4] for v in R], 1), [2.5, 2.5, 2.4, 2.0, 1.5, 1.9, 1.6])
    out["alpha"] = R
    out["hist"] = {k: H[k][-60:] for k in (1, 10, 30)}


def choice():
    r = np.random.default_rng(0)
    T, C = 1024, 256

    def ec(S, C):
        m = np.zeros(S.shape, bool)
        for e in range(S.shape[1]):
            m[np.argsort(-S[:, e])[:C], e] = True
        return m

    b = np.log(np.array([.309, .178, .13, .1, .08, .07, .06, .06]) * 8)
    mx, H = [], []
    for v in (0 * b, b):
        S = r.normal(size=(T, E)) + v
        L = np.bincount(np.argsort(-S, 1)[:, :K].ravel(), minlength=E) / C
        mx.append(L.max())
        n = ec(S, C).sum(1)
        H.append([100 * float((n == j).mean()) for j in range(7)])
    check("token 選專家，最忙÷平均：均勻、偏斜", rd(mx), [1.08, 2.56])
    check("專家選 token，均勻：拿到 0、1、2、3 個以上的 token（%）", rd(H[0][:3] + [sum(H[0][3:])], 1), [10.0, 28.1, 28.2, 33.7])
    check("　偏斜", rd(H[1][:3] + [sum(H[1][3:])], 1), [9.5, 26.6, 31.5, 32.4])
    S = r.normal(size=(T, E))
    S2 = S.copy()
    S2[-1] += 5
    a, c = ec(S, C), ec(S2, C)
    t = lambda S: np.sort(np.argsort(-S, 1)[:, :K], 1)
    check("只改最後一個 token，別人被影響的個數：專家選、token 選", [int((a[:-1] != c[:-1]).any(1).sum()), int((t(S)[:-1] != t(S2)[:-1]).any(1).sum())], [6, 0])
    check("　前 512 個 token 裡，因後面的 token 而改變的", int((ec(S[:512], 128) != a[:512]).any(1).sum()), 36)
    out["ec"] = dict(H=H, mx=mx, L=L.tolist())


def shared():
    r = np.random.default_rng(0)
    d = 64
    lr = lambda a: r.normal(size=(d, a)) @ r.normal(size=(a, d))
    A, B = lr(6), [lr(2) for _ in range(E)]

    def err(M, k):
        s = np.linalg.svd(M, compute_uv=False)
        return math.sqrt((s[k:] ** 2).sum() / (s**2).sum())

    check("共同部分秩 6、專屬部分秩 2：各專家只給秩 2、6、8 的誤差", rd([np.mean([err(A + b, k) for b in B]) for k in (2, 6, 8)], 3), [0.738, 0.331, 0.0])
    check("　參數：各存一份、共同部分只存一份", [E * 8 * 2 * d, 6 * 2 * d + E * 2 * 2 * d], [8192, 2816])
    g = lambda n: 32 * n * EXPERT * 2 / 1e9
    Bs = (1, 4, 8, 32, 128)
    check("每步讀的專家（GB），批次 1、4、8、32、128：8 選 2", rd([g(8 * (1 - .75**b)) for b in Bs], 1), [22.5, 61.7, 81.2, 90.2, 90.2])
    check("　1 個共享加 7 選 1", rd([g(1 + 7 * (1 - (6 / 7) ** b)) for b in Bs], 1), [22.5, 47.6, 67.2, 89.6, 90.2])
    check("　8 張卡每張的專家（GB）：前者、後者", rd([g(1), g(7) / 8 + g(1)]), [11.27, 21.14])
    M = (1, 2, 4, 8)
    check("每個專家切成 1、2、4、8 份：組合數", [math.comb(8 * m, 2 * m) for m in M], [28, 1820, 10518300, 488526937079580])
    gp = [8 * (1 - math.comb(7 * m, 2 * m) / math.comb(8 * m, 2 * m)) for m in M]
    check("　通訊（bytes）：不合併", [28672 * m for m in M], [28672, 57344, 114688, 229376])
    check("　　同一張卡合併", [round(2 * 4096 * 2 * v * 7 / 8) for v in gp], [28672, 51610, 80798, 104910])
    q = []
    for m in M:
        q.append(np.mean([np.bincount(route(np.ones(8 * m) / 8 / m, 256, r, 2 * m)[0].ravel() // m, minlength=8).max() / 64 / m for _ in range(400)]))
    check("　每步 256 個 token，最忙的卡÷平均", rd(q), [1.17, 1.12, 1.08, 1.06])
    n = np.argsort(r.random((100000, 64)), 1)[:, :8]
    V = []
    for b in (16, 8, 4, 2, 1):
        s = np.sort(n // b, 1)
        V.append(b * (1 + (np.diff(s, axis=1) > 0).sum(1)).mean())
    near("64 個技能需要 8 個，專家大小 16、8、4、2、1：被迫啟用", V, [58.6, 43.5, 27.0, 15.1, 8.0], .15)


def dropping():
    T, C, N = 1024, 320, 200
    r = np.random.default_rng(1)
    S, mass, both, any_, err = np.zeros((2, 8)), np.zeros(2), np.zeros(2), np.zeros(2), np.zeros(2)
    We = r.normal(size=(E, 32, 32)) / math.sqrt(32)
    perm, repl = np.zeros(2), np.zeros(2)
    for _ in range(N):
        top, w = route(SKEW, T, r)
        X = r.normal(size=(T, 32))
        Y = np.stack([np.einsum('tij,tj->ti', We[top[:, j]], X) * w[:, j:j + 1] for j in range(K)], 1)
        o = np.concatenate([np.arange(s * 128, s * 128 + 128) for s in r.permutation(8)])
        t2, w2 = top.copy(), w.copy()
        t2[:128], w2[:128] = route(SKEW, 128, r)
        for p in (0, 1):
            k = keep(top, w, C, p)
            S[p] += 100 * (~k).reshape(8, -1).mean(1) / N
            mass[p] += 100 * (w * ~k).sum() / T / N
            both[p] += 100 * (~k).all(1).mean() / N
            any_[p] += 100 * (~k).any(1).mean() / N
            err[p] += np.linalg.norm((Y * ~k[:, :, None]).sum(1)) / np.linalg.norm(Y.sum(1)) / N
            k2 = np.empty_like(k)
            k2[o] = keep(top[o], w[o], C, p)
            perm[p] += 100 * (k != k2).any(1).mean() / N
            repl[p] += 100 * (k[128:] != keep(t2, w2, C, p)[128:]).any(1).mean() / N
    near("先到先得，第 1 到 8 條序列的丟棄（%）", S[0], [0, 0, 0, 0, 12.3, 27.7, 29.8, 43.5], 1)
    near("　權重大的先收", S[1], [14.1, 14.3, 14.4, 14.1, 14.1, 14.2, 14.1, 14.0], .5)
    near("　至少丟一個專家的 token（%）", any_, [26.6, 28.5], .5)
    near("輸出誤差：先到先得、權重優先", err, [.397, .206], .02)
    near("打亂順序後改變的 token（%）", perm, [32.8, 0], 1.5)
    near("換掉一條序列，其他 token 改變（%）", repl, [1.4, 1.2], .3)
    near("損失的權重（%）：先到先得、權重優先", mass, [15.1, 7.5], .3)
    near("　兩個專家都沒拿到（%）", both, [1.89, 0], .15)
    out["seq"] = S.tolist()


PARTS = [(aux,), (dropping,), (imbalance, router), (sizes, choice, shared)]


def part(k):
    f = io.StringIO()
    with redirect_stdout(f):
        for g in PARTS[k]:
            g()
    return f.getvalue(), bad, out


if __name__ == "__main__":
    data, wrong = {}, 0
    with multiprocessing.get_context("spawn").Pool(min(4, os.cpu_count()), maxtasksperchild=1) as p:
        for text, b, o in p.imap(part, range(4), chunksize=1):
            print(text, end="")
            wrong += b
            data.update(o)
    if "--json" in sys.argv:
        json.dump(data, open(sys.argv[sys.argv.index("--json") + 1], "w"), default=float)
    print("全部相符" if not wrong else f"{wrong} 項不符")
    sys.exit(bool(wrong))
