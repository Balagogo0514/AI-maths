"""小型金鑰管理服務（KMS）的實驗（AI-Cryptography.md §6.9）。

自己寫的教學版：權限、情境資訊、版本輪替、停用與延後刪除、稽核紀錄。只在記憶體裡跑，主金鑰沒有 HSM 保護，
也不是任何一家雲端的實作；時間是模擬的。需要 cryptography，不到 1 秒。

用法：python3 tools/basics/kms.py      # 數字不符以非 0 結束
"""
import os
import random
from collections import Counter

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

random.seed(69)
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


class KMS:
    def __init__(self):
        self.keys, self.log, self.day = {}, [], 0

    def create(self, key, policy):
        self.keys[key] = {"versions": [AESGCM.generate_key(256)], "state": "啟用", "policy": policy, "until": None}

    def call(self, who, action, key, data=b"", ctx=b""):
        """每次呼叫都先查權限，不論成敗都寫紀錄。回傳 (結果, 原因)。"""
        k = self.keys[key]
        if k["until"] is not None and self.day >= k["until"]:
            k["versions"], k["state"] = [], "已刪除"
        out, why = None, "成功"
        if action not in k["policy"].get(who, ()):
            why = "沒有權限"
        elif k["state"] == "已刪除":
            why = "已刪除"
        elif action in ("encrypt", "decrypt") and k["state"] != "啟用":
            why = k["state"]
        elif action == "encrypt":
            v, nonce = len(k["versions"]) - 1, os.urandom(12)
            out = bytes([v]) + nonce + AESGCM(k["versions"][v]).encrypt(nonce, data, ctx)
        elif action == "decrypt":
            try:
                out = AESGCM(k["versions"][data[0]]).decrypt(data[1:13], data[13:], ctx)
            except InvalidTag:
                why = "密文或情境資訊不符"
        elif action == "rotate":
            k["versions"].append(AESGCM.generate_key(256))
        elif action == "disable":
            k["state"] = "停用"
        elif action == "enable":
            k["state"], k["until"] = "啟用", None
        elif action == "delete":
            k["state"], k["until"] = "等待刪除", self.day + 30
        self.log.append((self.day, who, action, key, ctx, why))
        return out, why


kms = KMS()
kms.create("orders", {"寫入程式": {"encrypt"}, "報表程式": {"decrypt"}, "管理員": {"rotate", "disable", "enable", "delete"}})
dek = AESGCM.generate_key(256)
ctx = b"customer=A"
wrapped, _ = kms.call("寫入程式", "encrypt", "orders", dek, ctx)

print("1. 權限分開：各自只做得到自己的事")
for who in ("寫入程式", "報表程式", "管理員", "外人"):
    got, why = kms.call(who, "decrypt", "orders", wrapped, ctx)
    check(f"{who}請求解密", why, "成功" if who == "報表程式" else "沒有權限")
    assert (got == dek) == (who == "報表程式")
check("報表程式拿錯客戶編號", kms.call("報表程式", "decrypt", "orders", wrapped, b"customer=B")[1], "密文或情境資訊不符")
check("報表程式想刪除金鑰", kms.call("報表程式", "delete", "orders")[1], "沒有權限")
check("稽核紀錄筆數, 其中被拒絕的", (len(kms.log), sum(r[-1] != "成功" for r in kms.log)), (7, 5))

print("2. 輪替：新資料用新版本，舊資料照樣解得開")
kms.call("管理員", "rotate", "orders")
newer, _ = kms.call("寫入程式", "encrypt", "orders", dek, ctx)
check("舊、新密文的版本", (wrapped[0], newer[0]), (0, 1))
check("兩份都解得開", [kms.call("報表程式", "decrypt", "orders", w, ctx)[0] == dek for w in (wrapped, newer)], [True, True])

print("3. 停用與刪除")
ask = lambda: kms.call("報表程式", "decrypt", "orders", wrapped, ctx)[1]
kms.call("管理員", "disable", "orders")
check("停用後", ask(), "停用")
kms.call("管理員", "enable", "orders")
check("重新啟用後", ask(), "成功")
kms.call("管理員", "delete", "orders")
kms.day = 29
check("排定刪除，第 29 天", ask(), "等待刪除")
kms.call("管理員", "enable", "orders")
check("第 29 天反悔，取消刪除", ask(), "成功")
kms.call("管理員", "delete", "orders")
kms.day += 30
check("再排定一次，滿 30 天", ask(), "已刪除")
check("這時才反悔，想取消刪除", kms.call("管理員", "enable", "orders")[1], "已刪除")

print("4. 借用擋不住，但看得到：報表程式平常每小時約 10 次，第 20 小時起被入侵")


def day_with_thief(extra):
    """第 20 小時起，駭客每小時多解密 extra 次。回傳（成功次數, 超過上限的小時, 平常最多, 入侵後各小時）。"""
    k = KMS()
    k.create("orders", {"寫入程式": {"encrypt"}, "報表程式": {"decrypt"}})
    boxes = [k.call("寫入程式", "encrypt", "orders", os.urandom(32), b"%d" % i)[0] for i in range(1000)]
    ok = 0
    for k.day in range(24):
        for i in random.sample(range(1000), random.randint(7, 13)):
            k.call("報表程式", "decrypt", "orders", boxes[i], b"%d" % i)
        for i in random.sample(range(1000), extra if k.day >= 20 else 0):
            ok += k.call("報表程式", "decrypt", "orders", boxes[i], b"%d" % i)[0] is not None
    per = Counter(row[0] for row in k.log if row[2] == "decrypt")
    top = max(per[h] for h in range(12))             # 用前 12 小時當基準，上限訂 3 倍
    return ok, [h for h in range(24) if per[h] > 3 * top], top, [per[h] for h in range(20, 24)]


for name, extra, hours in (("大量搬", 500, [20, 21, 22, 23]), ("慢慢偷", 10, [])):
    ok, alarm, top, after = day_with_thief(extra)
    print(f"  {name}：平常每小時最多 {top} 次，入侵後 {min(after)} 到 {max(after)} 次")
    check(f"{name}，駭客的請求成功次數", ok, 4 * extra)
    check(f"{name}，超過平常上限 3 倍的小時", alarm, hours)

print("5. 快取資料金鑰：讀取 10,000 次，共 100 個檔案，平均每秒 10 次")
reads = [random.randrange(100) for _ in range(10_000)]
calls = {}
for ttl in (0, 60, 300):
    have, n = {}, 0
    for i, f in enumerate(reads):
        t = i / 10
        if ttl == 0 or t - have.get(f, -1e9) >= ttl:
            n += 1
            have[f] = t
    calls[ttl] = n
    print(f"  明文最多留 {ttl} 秒：呼叫 KMS {n:,} 次（{n / 100:.0f}%）")
check("快取越久，呼叫越少", calls[0] == 10_000 and calls[60] < 2000 and calls[300] < 500, True)

print("全部符合" if not bad else f"不符：{bad}")
raise SystemExit(bool(bad))
