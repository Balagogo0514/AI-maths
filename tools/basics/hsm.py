"""硬體安全模組的小實驗（AI-Cryptography.md §6.7），用 SoftHSM 走真的 PKCS#11 介面。

SoftHSM 是用軟體模擬的 HSM：介面與權限規則相同，但沒有防拆，金鑰檔就在硬碟上，不能拿來保護真的金鑰。
權杖建在暫存目錄，跑完就刪。需要 softhsm2（apt）與 python-pkcs11、cryptography（pip）。

用法：python3 tools/basics/hsm.py      # 數字不符以非 0 結束
"""
import itertools
import os
import secrets
import shutil
import subprocess
import tempfile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

tmp = tempfile.mkdtemp()
os.mkdir(f"{tmp}/tokens")
with open(f"{tmp}/conf", "w") as h:
    h.write(f"directories.tokendir = {tmp}/tokens\nobjectstore.backend = file\nlog.level = ERROR\n")
os.environ["SOFTHSM2_CONF"] = f"{tmp}/conf"

import pkcs11  # noqa: E402  要先設好 SOFTHSM2_CONF
from pkcs11 import Attribute as A, KeyType, Mechanism as M  # noqa: E402
from pkcs11._pkcs11 import DecryptMixin  # noqa: E402

LIB = next(p for p in ("/usr/lib/softhsm/libsofthsm2.so", "/usr/local/lib/softhsm/libsofthsm2.so",
                       "/opt/homebrew/lib/softhsm/libsofthsm2.so") if os.path.exists(p))
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


def attempt(fn):
    """做得到回傳 True，被 HSM 拒絕回傳錯誤名稱。"""
    try:
        fn()
        return True
    except pkcs11.exceptions.PKCS11Error as e:
        # 0x68 是標準的 CKR_KEY_FUNCTION_NOT_PERMITTED，python-pkcs11 沒有替它取名
        return "KeyFunctionNotPermitted" if "0x68" in str(e) else type(e).__name__


def util(*args):
    subprocess.run(["softhsm2-util", *args], check=True, capture_output=True)


def valid(pub, m, s):
    try:
        pub.verify(s, m, padding.PKCS1v15(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False


try:
    util("--init-token", "--free", "--label", "demo", "--so-pin", "so-1234", "--pin", "app-1234")
    token = pkcs11.lib(LIB).get_token(token_label="demo")
    with token.open(rw=True, user_pin="app-1234") as s:
        pub, key = s.generate_keypair(KeyType.RSA, 2048, store=True, label="firmware",
                                      private_template={A.SENSITIVE: True, A.EXTRACTABLE: False, A.SIGN: True, A.DECRYPT: False, A.UNWRAP: False},
                                      public_template={A.ENCRYPT: True})
        outside = rsa.RSAPublicNumbers(int.from_bytes(pub[A.PUBLIC_EXPONENT], "big"),
                                       int.from_bytes(pub[A.MODULUS], "big")).public_key()
        print("1. 金鑰拿不出來，但可以用")
        check("讀取私鑰", attempt(lambda: key[A.PRIVATE_EXPONENT]), "AttributeSensitive")
        loose = s.generate_key(KeyType.AES, 256, template={A.SENSITIVE: False, A.EXTRACTABLE: True})
        check("對照：設成可匯出的金鑰，讀得到幾個位元組", len(loose[A.VALUE]), 32)
        good = key.sign(b"firmware v1", mechanism=M.SHA256_RSA_PKCS)
        check("請 HSM 簽章，在外面用公鑰驗證", valid(outside, b"firmware v1", good), True)
        box = pub.encrypt(b"hello", mechanism=M.RSA_PKCS)
        # python-pkcs11 看到金鑰不能解密，就不給 decrypt 方法；這裡硬加回去，讓請求真的送到 HSM 由它拒絕
        for n in ("decrypt", "_decrypt", "_DecryptMixin__decrypt_operation"):
            setattr(type(key), n, getattr(DecryptMixin, n))
        check("拿這把「只准簽章」的金鑰解密", attempt(lambda: key.decrypt(box, mechanism=M.RSA_PKCS)), "KeyFunctionNotPermitted")

        print("2. 信封加密：大檔案在外面加密，HSM 只處理那把小金鑰")
        master = s.generate_key(KeyType.AES, 256, template={A.SENSITIVE: True, A.EXTRACTABLE: False, A.ENCRYPT: True, A.DECRYPT: True})
        data, dek = os.urandom(10_000_000), AESGCM.generate_key(256)
        nonce, iv = os.urandom(12), os.urandom(16)
        blob, sealed = AESGCM(dek).encrypt(nonce, data, None), master.encrypt(dek, mechanism_param=iv)
        check("檔案大小, 送進 HSM 的位元組", (len(data), len(dek)), (10_000_000, 32))
        check("請 HSM 解開小金鑰，再解檔案", AESGCM(master.decrypt(sealed, mechanism_param=iv)).decrypt(nonce, blob, None) == data, True)

        print("3. 駭客控制了有權限的程式：偷不走，但借得到")
        evil = [b"malware %d" % i for i in range(20)]
        check("叫 HSM 替惡意檔案簽章，驗證通過", sum(valid(outside, m, key.sign(m, mechanism=M.SHA256_RSA_PKCS)) for m in evil), 20)

    print("4. 趕走駭客（換掉密碼）之後")
    with token.open(rw=True, user_pin="app-1234") as s:
        s.set_pin("app-1234", "new-5678")

    def old_login():
        with token.open(user_pin="app-1234"):
            pass
    check("用 HSM：駭客拿舊密碼登入", attempt(old_login), "PinIncorrect")
    file_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)     # 對照：金鑰存成檔案
    stolen = serialization.load_pem_private_key(file_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()), None)
    later = [b"later %d" % i for i in range(20)]
    check("金鑰存成檔案、已被複製：仍能偽造",
          sum(valid(file_key.public_key(), m, stolen.sign(m, padding.PKCS1v15(), hashes.SHA256())) for m in later), 20)
    with token.open(user_pin="new-5678") as s:
        k = s.get_key(label="firmware", object_class=pkcs11.ObjectClass.PRIVATE_KEY)
        check("正常程式用新密碼照常簽章", valid(outside, b"v2", k.sign(b"v2", mechanism=M.SHA256_RSA_PKCS)), True)
finally:
    shutil.rmtree(tmp)

print("5. 多人分權：5 個人中要 3 個人到場（Shamir 秘密分享）")
P = 2**521 - 1
secret = secrets.randbits(256)
coef = [secret, secrets.randbelow(P), secrets.randbelow(P)]
share = [(x, sum(c * x**i for i, c in enumerate(coef)) % P) for x in range(1, 6)]


def combine(pts):
    total = 0
    for i, (xi, yi) in enumerate(pts):
        num = den = 1
        for j, (xj, _) in enumerate(pts):
            if i != j:
                num, den = num * -xj % P, den * (xi - xj) % P
        total += yi * num * pow(den, -1, P)
    return total % P


for k, want in ((3, (10, 10)), (2, (0, 10))):
    groups = list(itertools.combinations(share, k))
    check(f"任意 {k} 人，（還原成功, 組合數）", (sum(combine(g) == secret for g in groups), len(groups)), want)

print("全部符合" if not bad else f"不符：{bad}")
raise SystemExit(bool(bad))
