"""重算 AI-Cryptography.md §6.2（混合式金鑰交換）的數字。需要 kyber-py、cryptography，約 1 秒。

用法：python3 tools/basics/hybrid_kex.py      # 數字不符以非 0 結束

只示範流程：金鑰導出是簡化版，不是 TLS 1.3 完整的金鑰排程；kyber-py 是教學用的純 Python 實作，不可用於正式環境。
"""
import hashlib
import hmac
import os

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from kyber_py.ml_kem import ML_KEM_768


def kdf(s1, s2, transcript):
    """HKDF（SHA-256）：先把兩個祕密接起來萃取，再把握手紀錄混進去。"""
    prk = hmac.new(b"\0" * 32, s1 + s2, hashlib.sha256).digest()
    return hmac.new(prk, hashlib.sha256(transcript).digest() + b"\x01", hashlib.sha256).digest()


def client_hello():
    ek, dk = ML_KEM_768.keygen()
    x = X25519PrivateKey.generate()
    return (dk, x), ek + x.public_key().public_bytes_raw()


def server_hello(share):
    ek, xpub = share[:1184], share[1184:]
    s1, ct = ML_KEM_768.encaps(ek)
    y = X25519PrivateKey.generate()
    s2 = y.exchange(X25519PublicKey.from_public_bytes(xpub))
    return s1, s2, ct + y.public_key().public_bytes_raw()


def client_finish(priv, reply):
    dk, x = priv
    return ML_KEM_768.decaps(dk, reply[:1088]), x.exchange(X25519PublicKey.from_public_bytes(reply[1088:]))


bad = 0


def check(name, ok, show=""):
    global bad
    bad += not ok
    print("通過" if ok else "不符", name, show)


N = 50
same = tampered_differs = tampered_x_same = only_x = only_kem = both = 0
for _ in range(N):
    priv, hello = client_hello()
    s1, s2, reply = server_hello(hello)
    c1, c2 = client_finish(priv, reply)
    log = hello + reply
    K = kdf(s1, s2, log)
    same += K == kdf(c1, c2, log)
    # 攻擊者只知道其中一個祕密，另一個用猜的
    only_x += kdf(os.urandom(32), s2, log) == K
    only_kem += kdf(s1, os.urandom(32), log) == K
    both += kdf(s1, s2, log) == K
    # 竄改密文一個位元：ML-KEM 不報錯，而是回傳另一個祕密
    t = bytearray(reply)
    t[100] ^= 1
    t1, t2 = client_finish(priv, bytes(t))
    tampered_differs += t1 != s1 and len(t1) == 32
    tampered_x_same += t2 == s2

check("大小：瀏覽器送出", len(hello) == 1184 + 32 == 1216, len(hello))
check("大小：伺服器送出", len(reply) == 1088 + 32 == 1120, len(reply))
check("兩個祕密各 32 位元組", len(s1) == len(s2) == 32, len(s1 + s2))
check("雙方金鑰相同", same == N, f"{same}/{N}")
check("只破解 X25519，猜中金鑰", only_x == 0, f"{only_x}/{N}")
check("只破解 ML-KEM，猜中金鑰", only_kem == 0, f"{only_kem}/{N}")
check("兩個都破解，得到金鑰", both == N, f"{both}/{N}")
check("竄改密文：不報錯但祕密不同", tampered_differs == N and tampered_x_same == N, f"{tampered_differs}/{N}")

# 祕密只差一個位元，導出的金鑰平均差多少位元（256 個位置各試一次；固定輸入，結果可重現）
a, b = bytes(range(32)), bytes(range(32, 64))
base = int.from_bytes(kdf(a, b, b"log"), "big")
d = []
for i in range(256):
    m = bytearray(a)
    m[i // 8] ^= 1 << (i % 8)
    d.append(bin(base ^ int.from_bytes(kdf(bytes(m), b, b"log"), "big")).count("1"))
avg = sum(d) / 256
check("改一個位元，金鑰平均變動的位元數（共 256）", abs(avg - 128) < 2, f"{avg:.1f}，最少 {min(d)}，最多 {max(d)}")
check("流量倍數", 1216 / 32 == 38 and 1120 / 32 == 35, "38 與 35")
raise SystemExit(bad > 0)
