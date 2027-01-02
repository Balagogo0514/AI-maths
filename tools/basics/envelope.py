"""信封加密的小實驗（AI-Cryptography.md §6.8）：資料金鑰加密檔案，主金鑰只加密資料金鑰。

主金鑰在這裡只是程式裡的變數，用來代替 HSM 或 KMS；看的是兩層金鑰的關係，不是主金鑰的保護。
需要 cryptography、kyber-py，不到 1 秒。

用法：python3 tools/basics/envelope.py      # 數字不符以非 0 結束
"""
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from kyber_py.ml_kem import ML_KEM_768

bad = []
new_key = lambda: AESGCM.generate_key(256)


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


def seal(key, data, ctx=b""):
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, data, ctx)


def unseal(key, box, ctx=b""):
    """解得開回傳明文，驗證失敗回傳 None。"""
    try:
        return AESGCM(key).decrypt(box[:12], box[12:], ctx)
    except InvalidTag:
        return None


N, SIZE = 200, 100_000
files = [os.urandom(SIZE) for _ in range(N)]

print(f"1. {N} 個檔案，各 {SIZE:,} 位元組，一個檔案一把資料金鑰")
kek = new_key()
deks = [new_key() for _ in files]
store = [[seal(kek, d), seal(d, f)] for d, f in zip(deks, files)]
check("全部解得開", sum(unseal(unseal(kek, w), b) == f for (w, b), f in zip(store, files)), N)
check("主金鑰處理的位元組, 檔案總位元組", (sum(len(d) for d in deks), N * SIZE), (6400, 20_000_000))
check("每個檔案多存的位元組（加密的資料金鑰, 檔案本身的 nonce 與標籤）", (len(store[0][0]), len(store[0][1]) - SIZE), (60, 28))

print("2. 換主金鑰：只重新加密資料金鑰")
before, leaked, kek2 = [b for _, b in store], deks[7], new_key()
for row in store:
    row[0] = seal(kek2, unseal(kek, row[0]))
check("加密的檔案有變動的個數", sum(a != b for a, (_, b) in zip(before, store)), 0)
check("用新主金鑰全部解得開", sum(unseal(unseal(kek2, w), b) == f for (w, b), f in zip(store, files)), N)
check("舊主金鑰還解得開新的小信封", sum(unseal(kek, w) is not None for w, _ in store), 0)

print("3. 第 7 號的資料金鑰早已外洩")
opened = lambda key: [i for i, (_, b) in enumerate(store) if unseal(key, b) is not None]
check("換主金鑰之後，外洩的金鑰解得開哪些檔案", opened(leaked), [7])
d = new_key()
store[7] = [seal(kek2, d), seal(d, files[7])]
check("換資料金鑰並重新加密檔案之後", opened(leaked), [])
one = new_key()
shared = [seal(one, f) for f in files]
check("對照：全部共用一把資料金鑰，外洩後解得開幾個", sum(unseal(one, b) == f for b, f in zip(shared, files)), N)

print("4. 把 A 客戶的整包資料（信封加檔案）搬到 B 客戶的位置，各 20 次")
plain = bound = 0
for i in range(20):
    a, b, d = b"customer=A;file=%d" % i, b"customer=B;file=%d" % i, new_key()
    plain += unseal(unseal(kek2, seal(kek2, d)), seal(d, b"secret")) is not None
    bound += unseal(kek2, seal(kek2, d, a), b) is not None
check("沒有情境資訊，系統照樣解開", plain, 20)
check("有情境資訊，信封解得開", bound, 0)

print("5. 同一把金鑰重複使用 nonce")
k, nonce, m1, m2 = new_key(), os.urandom(12), b"transfer 100 to Alice", b"transfer 999 to Carol"
xor = lambda x, y: bytes(p ^ q for p, q in zip(x, y))
c1, c2 = (AESGCM(k).encrypt(nonce, m, None) for m in (m1, m2))
check("不需要金鑰，兩份密文 XOR 就等於兩份明文 XOR", xor(c1[:len(m1)], c2[:len(m2)]) == xor(m1, m2), True)
c3 = AESGCM(k).encrypt(os.urandom(12), m2, None)
check("對照：nonce 不同", xor(c1[:len(m1)], c3[:len(m2)]) == xor(m1, m2), False)

print("6. 小信封從 RSA 換成 ML-KEM，檔案不動")
oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
dek, big = new_key(), files[0]
body = seal(dek, big)
old = rsa_key.public_key().encrypt(dek, oaep)
ek, dk = ML_KEM_768.keygen()
shared_key, kem_ct = ML_KEM_768.encaps(ek)
new = (kem_ct, seal(shared_key, rsa_key.decrypt(old, oaep)))
check("小信封大小（RSA-2048, ML-KEM-768 加 AES-GCM）", (len(old), len(new[0]) + len(new[1])), (256, 1148))
check("用 ML-KEM 解開，檔案內容正確", unseal(unseal(ML_KEM_768.decaps(dk, new[0]), new[1]), body) == big, True)
check("事先被錄走的舊信封，仍可用 RSA 私鑰解開檔案", unseal(rsa_key.decrypt(old, oaep), body) == big, True)

print("全部符合" if not bad else f"不符：{bad}")
raise SystemExit(bool(bad))
