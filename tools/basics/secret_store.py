"""機密管理服務的小實驗（AI-Cryptography.md §6.10）：Git 歷史、輪替方式、外洩後還能用多久。

密碼都是隨機產生的假資料；Git 倉庫建在暫存目錄，跑完就刪。時間是模擬的。只用標準庫，需要 git，不到 1 秒。

用法：python3 tools/basics/secret_store.py      # 數字不符以非 0 結束
"""
import os
import random
import secrets
import subprocess
import tempfile

random.seed(610)
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


print("1. 密碼寫進 Git，再刪掉")
with tempfile.TemporaryDirectory() as d:
    env = {"PATH": os.environ["PATH"], "HOME": d, "GIT_CONFIG_NOSYSTEM": "1"}
    git = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=demo", "-c", "user.email=demo@example.com", *a],
                                    check=True, capture_output=True, text=True, env=env).stdout
    fake = "fake-" + secrets.token_hex(12)
    path = os.path.join(d, "config.ini")
    git("init", "-q")
    for text, msg in ((f"password={fake}\n", "add config"), ("password=ENV\n", "remove password")):
        with open(path, "w") as h:
            h.write(text)
        git("add", "config.ini")
        git("commit", "-qm", msg)
    with open(path) as h:
        check("現在的檔案裡還有嗎", fake in h.read(), False)
    check("歷史紀錄裡還有嗎", fake in git("log", "-p"), True)


print("2. 輪替：10 個程式，每分鐘各登入一次，密碼快取 5 分鐘，第 60 分鐘輪替")


def rotate(two_accounts, retry):
    """回傳輪替造成的登入失敗次數（總數 1,200）。"""
    db = {"A": "a0", "B": "b0"}                       # 資料庫裡目前有效的密碼
    store = ("A", "a0")
    cache = [(store, -random.randrange(5)) for _ in range(10)]
    fail = 0
    for t in range(120):
        if t == 60:
            if two_accounts:
                db["B"] = "b1"                        # 換掉沒人在用的 B，再把機密指向 B；A 仍有效
                store = ("B", "b1")
            else:
                db["A"] = "a1"                        # 直接換掉大家正在用的密碼
                store = ("A", "a1")
        for i, (cred, since) in enumerate(cache):
            if t - since >= 5:
                cred, since = store, t
            ok = db[cred[0]] == cred[1]
            if not ok and retry:                      # 登入失敗就立刻重領一次
                cred, since = store, t
                ok = db[cred[0]] == cred[1]
            fail += not ok
            cache[i] = (cred, since)
    return fail


direct = rotate(False, False)
print(f"  直接換密碼，登入失敗：{direct} 次")
check("直接換密碼會造成失敗", 0 < direct <= 40, True)
check("直接換密碼，但失敗時立刻重領", rotate(False, True), 0)
check("兩組帳號輪流換", rotate(True, False), 0)

print("3. 一組密碼外洩後，還能用多久（隨機時間外洩 100,000 次；假設 365 天內都沒人發現）")
T = 100_000
for name, life in (("固定密碼", None), ("每 30 天輪替", 30 * 24), ("兩組帳號輪流，每 30 天換一組", None), ("動態機密，1 小時失效", 1)):
    if name.startswith("兩組"):
        left = [60 * 24 - random.random() * 30 * 24 for _ in range(T)]   # 用 30 天、再閒置 30 天才換掉
    else:
        left = [life * random.random() if life else 365 * 24 for _ in range(T)]
    mean, top = sum(left) / T, max(left)
    unit = (lambda h: f"{h * 60:.0f} 分鐘") if top <= 1 else (lambda h: f"{h / 24:.0f} 天")
    check(name + "，平均, 最長", (unit(mean), unit(top)),
          {"固定密碼": ("365 天", "365 天"), "每 30 天輪替": ("15 天", "30 天"),
           "兩組帳號輪流，每 30 天換一組": ("45 天", "60 天"), "動態機密，1 小時失效": ("30 分鐘", "60 分鐘")}[name])

print("4. 有一組密碼出現在外面，查得出是誰外洩的嗎（100 個程式）")
apps = [f"app-{i}" for i in range(100)]
one = secrets.token_hex(8)
check("共用一組密碼，可能的來源數", sum(p == one for p in {a: one for a in apps}.values()), 100)
issued = {a: secrets.token_hex(8) for a in apps}
check("動態機密，可能的來源數", sum(p == issued["app-42"] for p in issued.values()), 1)

print("全部符合" if not bad else f"不符：{bad}")
raise SystemExit(bool(bad))
