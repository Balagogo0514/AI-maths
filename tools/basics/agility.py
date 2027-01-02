"""密碼敏捷性的三個小實驗（AI-Cryptography.md §6.6）。

1. 換演算法的順序：先升級驗證端，或先升級簽章端，各有多少訊息驗證失敗。
2. 盲信資料上的標籤：竄改標籤能不能騙過驗證；改由自己的政策決定時又如何。
3. 協商降級：中間人刪掉強選項；有沒有把協商過程納入簽章的差別。

真的簽章用 Ed25519（舊）與 ML-DSA-65（新）。需要 cryptography、dilithium-py。
用法：python3 tools/basics/agility.py
"""
import hashlib
import hmac
import random

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa
from dilithium_py.ml_dsa import ML_DSA_65

random.seed(66)
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


# ---------- 抽象層：呼叫的人只說「簽」與「驗」，演算法由登記表決定 ----------
ed = ed25519.Ed25519PrivateKey.generate()
pq_pub, pq_key = ML_DSA_65.keygen()


def ed_verify(m, s):
    try:
        ed.public_key().verify(s, m)
        return True
    except InvalidSignature:
        return False


ALGS = {"old": (ed.sign, ed_verify),
        "new": (lambda m: ML_DSA_65.sign(pq_key, m), lambda m, s: ML_DSA_65.verify(pq_pub, m, s))}


def sign(alg, m):
    return alg, ALGS[alg][0](alg.encode() + b"|" + m)      # 標籤也一起簽


def verify(accept, m, token):
    alg, s = token
    return alg in accept and ALGS[alg][1](alg.encode() + b"|" + m, s)   # 先看政策，再驗


# ---------- 1. 換演算法的順序 ----------
N = 12
TOKENS = {a: sign(a, b"order 66") for a in ALGS}
RESULT = {(a, acc): verify(acc, b"order 66", TOKENS[a])
          for a in ALGS for acc in (("old",), ("old", "new"), ("new",))}


def rollout(steps):
    """12 個服務彼此傳訊，每次升級一個服務；回傳每個階段（失敗數, 總數）。"""
    signer, accept, out = ["old"] * N, [("old",)] * N, []
    for what in steps:
        fail = total = 0
        for i in range(N):
            if what == "verify":
                accept[i] = ("old", "new")
            elif what == "sign":
                signer[i] = "new"
            else:
                accept[i] = ("new",)
            for a in range(N):
                for b in range(N):
                    if a != b:
                        total += 1
                        fail += not RESULT[signer[a], accept[b]]
        out.append((fail, total))
    return out


print("1. 12 個服務逐一升級，每升級一個就讓所有服務互傳一次訊息")
good = rollout(["verify", "sign", "drop"])
wrong = rollout(["sign", "verify", "drop"])
check("先升級驗證端，各階段失敗數", good, [(0, 1584)] * 3)
check("先升級簽章端，各階段失敗數", wrong, [(858, 1584), (726, 1584), (0, 1584)])
check("先升級簽章端，前兩階段合計", (sum(x for x, _ in wrong[:2]), 3168), (1584, 3168))
check("簽章大小（舊, 新）", tuple(len(TOKENS[a][1]) for a in ("old", "new")), (64, 3309))

# ---------- 2. 盲信標籤 ----------
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
pem = key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)


def check_sig(alg, m, s):
    if alg == "none":
        return True
    if alg == "HMAC":
        return hmac.compare_digest(hmac.new(pem, m, hashlib.sha256).digest(), s)
    try:
        key.public_key().verify(s, m, padding.PKCS1v15(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False


naive = lambda alg, m, s: check_sig(alg, m, s)                     # 標籤說什麼就照做
policy = lambda alg, m, s: alg == "RSA" and check_sig("RSA", m, s)  # 這把金鑰只准用 RSA

print("2. 驗證端只有 RSA 公鑰（公鑰大家都拿得到），攻擊者沒有私鑰，各試 20 次")
real = b"user=alice"
s = key.sign(real, padding.PKCS1v15(), hashes.SHA256())
check("正常訊息（盲信標籤, 依政策）", (naive("RSA", real, s), policy("RSA", real, s)), (True, True))
for name, forge in (("標籤改成「不簽章」", lambda m: ("none", m, b"")),
                    ("標籤改成 HMAC，拿公鑰當密鑰", lambda m: ("HMAC", m, hmac.new(pem, m, hashlib.sha256).digest()))):
    t = [forge(b"user=admin%d" % i) for i in range(20)]
    check(f"{name}（盲信標籤, 依政策）", (sum(naive(*x) for x in t), sum(policy(*x) for x in t)), (20, 0))

# ---------- 3. 協商降級 ----------
STRENGTH = {"weak": 0, "old": 1, "new": 2}


def handshake(client, server, attacker, bind):
    """回傳最後選用的演算法；None 表示發現被動手腳，中止連線。"""
    seen = [a for a in client if a == "weak"] if attacker else list(client)
    common = [a for a in seen if a in server]
    if not common:
        return None
    pick = max(common, key=STRENGTH.get)
    note = lambda offer: (",".join(offer) + ">" + pick).encode()
    sig = ed.sign(note(seen) if bind else pick.encode())          # 伺服器簽「我看到的選單」
    return pick if ed_verify(note(client) if bind else pick.encode(), sig) else None


print("3. 雙方都支援新演算法，但還留著弱的；中間人把選單刪到只剩弱的")
full, strict = ["weak", "old", "new"], ["old", "new"]
check("沒有攻擊", handshake(full, full, False, False), "new")
check("有攻擊，選單沒有納入簽章", handshake(full, full, True, False), "weak")
check("有攻擊，選單納入簽章", handshake(full, full, True, True), None)
check("有攻擊，伺服器已停用弱的", handshake(full, strict, True, False), None)

print("全部符合" if not bad else f"不符：{bad}")
raise SystemExit(bool(bad))
