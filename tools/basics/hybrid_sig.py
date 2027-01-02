"""重算 AI-Cryptography.md §6.4（混合式簽章）的數字。需要 dilithium-py、cryptography，約 3 秒。

用法：python3 tools/basics/hybrid_sig.py [testvectors.json]      # 數字不符以非 0 結束

格式照 RFC 10073 的 id-MLDSA65-Ed25519-SHA512。給了官方測試資料（github.com/lamps-wg/draft-composite-sigs 的
src/testvectors.json）就多驗證一次。dilithium-py 是教學用的純 Python 實作，不可用於正式環境。
"""
import base64
import hashlib
import json
import os
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from dilithium_py.ml_dsa import ML_DSA_65

PREFIX, LABEL = b"CompositeAlgorithmSignatures2025", b"COMPSIG-MLDSA65-Ed25519-SHA512"


def ed_ok(pk, m, s):
    try:
        pk.verify(s, m)
        return True
    except InvalidSignature:
        return False


def tagged(m, ctx=b""):
    """M' = Prefix || Label || len(ctx) || ctx || SHA512(M)"""
    return PREFIX + LABEL + bytes([len(ctx)]) + ctx + hashlib.sha512(m).digest()


def sign(ed, sk, m):
    return ML_DSA_65.sign(sk, tagged(m), ctx=LABEL), ed.sign(tagged(m))


def parts(edpk, pk, m, sig, ctx=b""):
    t = tagged(m, ctx)
    return ML_DSA_65.verify(pk, t, sig[0], ctx=LABEL), ed_ok(edpk, t, sig[1])


bad = 0


def check(name, ok, show=""):
    global bad
    bad += not ok
    print("通過" if ok else "不符", name, show)


N = 20
c = dict.fromkeys(["正常", "改內容", "只偽造Ed_且", "只偽造Ed_或", "只偽造ML_且", "只偽造ML_或", "拆Ed_無標記", "拆Ed_有標記", "拆Ed_有標記但直接拿M'驗", "拆ML_拿M'驗"], 0)
for i in range(N):
    ed = Ed25519PrivateKey.generate()
    edpk = ed.public_key()
    pk, sk = ML_DSA_65.keygen()
    m, fake = b"pay 100 #%d" % i, b"pay 999 #%d" % i
    sig = sign(ed, sk, m)
    c["正常"] += all(parts(edpk, pk, m, sig))
    c["改內容"] += any(parts(edpk, pk, fake, sig))
    # 攻擊者破解了其中一種（有那把私鑰），另一種只能放隨機位元組
    f1 = (os.urandom(3309), ed.sign(tagged(fake)))
    f2 = (ML_DSA_65.sign(sk, tagged(fake), ctx=LABEL), os.urandom(64))
    for k, f in (("只偽造Ed", f1), ("只偽造ML", f2)):
        r = parts(edpk, pk, fake, f)
        c[k + "_且"] += all(r)
        c[k + "_或"] += any(r)
    # 拆下其中一半，拿去給只認單一簽章的舊系統
    c["拆Ed_無標記"] += ed_ok(edpk, m, ed.sign(m))  # 直接對原文各簽一次的做法
    c["拆Ed_有標記"] += ed_ok(edpk, m, sig[1])
    c["拆Ed_有標記但直接拿M'驗"] += ed_ok(edpk, tagged(m), sig[1])
    c["拆ML_拿M'驗"] += ML_DSA_65.verify(pk, tagged(m), sig[0])

want = dict(zip(c, (N, 0, 0, N, 0, N, N, 0, N, 0)))
for k in c:
    check(k, c[k] == want[k], f"{c[k]}/{N}")
check("簽章大小", (len(sig[0]), len(sig[1])) == (3309, 64), f"{3309 + 64}，{3373 / 64:.1f} 倍，Ed25519 只多 {64 / 3309:.1%}")
check("公鑰大小", (len(pk), len(edpk.public_bytes_raw())) == (1952, 32), f"{1952 + 32}，{1984 / 32:.0f} 倍")
if len(sys.argv) > 1:
    b64 = base64.b64decode
    d = json.load(open(sys.argv[1]), strict=False)
    t = next(x for x in d["tests"] if x["tcId"] == "id-MLDSA65-Ed25519-SHA512")
    pk, m = b64(t["pk"]), b64(d["m"])
    ek = Ed25519PublicKey.from_public_bytes(pk[1952:])
    for name, key, ctx in (("官方測試資料", "s", b""), ("官方測試資料（有 ctx）", "sWithContext", b64(d["ctx"]))):
        sg = b64(t[key])
        check(name, all(parts(ek, pk[:1952], m, (sg[:3309], sg[3309:]), ctx)) and not any(parts(ek, pk[:1952], m + b"x", (sg[:3309], sg[3309:]), ctx)))
raise SystemExit(bad > 0)
