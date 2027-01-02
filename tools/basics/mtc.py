"""重算 AI-Cryptography.md §6.5（後量子憑證）的數字：一般憑證鏈的大小、雜湊樹的包含證明。只用標準庫，約 1 秒。

用法：python3 tools/basics/mtc.py      # 數字不符以非 0 結束

雜湊方式同憑證透明度的樹（葉子前加 0x00、節點前加 0x01）；只示範證明，不含 Merkle Tree Certificates 草案的憑證格式與共同簽章。
"""
import hashlib
from math import ceil, log2

H = lambda b: hashlib.sha256(b).digest()
leaf = lambda d: H(b"\0" + d)
node = lambda a, b: H(b"\1" + a + b)


def build(items):
    """每層兩兩合併；落單的直接升上去。"""
    levels = [[leaf(x) for x in items]]
    while len(levels[-1]) > 1:
        p = levels[-1]
        levels.append([node(p[i], p[i + 1]) if i + 1 < len(p) else p[i] for i in range(0, len(p), 2)])
    return levels


def prove(levels, i):
    out = []
    for p in levels[:-1]:
        j = i ^ 1
        if j < len(p):
            out.append((j < i, p[j]))
        i //= 2
    return out


def verify(item, proof, root):
    h = leaf(item)
    for left, s in proof:
        h = node(s, h) if left else node(h, s)
    return h == root


bad = 0


def check(name, ok, show=""):
    global bad
    bad += not ok
    print("通過" if ok else "不符", name, show)


old, new = 5 * 64 + 2 * 64, 5 * 2420 + 2 * 1312
check("5 個簽章加 2 把公鑰", (old, new) == (448, 14724), f"P-256 {old}，ML-DSA-44 {new}，{new / old:.0f} 倍")

n = 100_000
certs = [b"site%d.example|key%d" % (i, i) for i in range(n)]
tree = build(certs)
root = tree[-1][0]
idx = range(0, n, 499)
proofs = {i: prove(tree, i) for i in idx}
size = max(len(p) for p in proofs.values())
check("10 萬張憑證：證明的雜湊數", size == ceil(log2(n)) == 17, f"{size} 個，{size * 32} 位元組")
check("抽查的憑證都驗過", all(verify(certs[i], proofs[i], root) for i in idx), f"{len(idx)} 張")
check("偽造的憑證驗不過", not any(verify(b"evil.example|key", proofs[i], root) for i in idx))
check("改過內容的憑證驗不過", not any(verify(certs[i] + b"x", proofs[i], root) for i in idx))

k = ceil(log2(5_400_000))
check("540 萬張：證明大小", (k, k * 32) == (23, 736), f"{k} 個雜湊，{k * 32} 位元組")
total = 736 + 1312 + 2420
check("連同網站公鑰與連線簽章", total == 4468, f"{total}，約為 14724 的 {total / new:.0%}")
raise SystemExit(bad > 0)
