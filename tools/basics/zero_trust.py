"""零信任架構的小實驗（AI-Cryptography.md §6.11）。

1. 雙向 TLS：在本機開真的 TLS 伺服器，用不同的用戶端憑證連線。
2. 決策點：同一個帳號，在不同裝置與情況下准不准。
3. 一台電腦被入侵後，碰得到幾個應用（模擬；人數、應用數、漏洞機率都是假設）。
4. 帳號停用後，多久才真的進不來（模擬）。
需要 cryptography，不到 1 秒。

用法：python3 tools/basics/zero_trust.py      # 數字不符以非 0 結束
"""
import datetime as dt
import os
import random
import socket
import ssl
import tempfile
import threading

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

random.seed(611)
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


print("1. 服務之間的雙向 TLS")
now = dt.datetime.now(dt.timezone.utc)
name = lambda s: x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, s)])


def ca(cn):
    k = ec.generate_private_key(ec.SECP384R1())
    c = (x509.CertificateBuilder().subject_name(name(cn)).issuer_name(name(cn)).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(days=1)).not_valid_after(now + dt.timedelta(days=1))
         .add_extension(x509.BasicConstraints(True, None), True)
         .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(k.public_key()), False).sign(k, hashes.SHA384()))
    return k, c


def issue(issuer, cn, start, end):
    """發一張憑證，憑證與私鑰寫成同一個檔案，回傳路徑。"""
    k = ec.generate_private_key(ec.SECP384R1())
    c = (x509.CertificateBuilder().subject_name(name(cn)).issuer_name(issuer[1].subject).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now + dt.timedelta(minutes=start)).not_valid_after(now + dt.timedelta(minutes=end))
         .add_extension(x509.SubjectAlternativeName([x509.DNSName(cn)]), False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer[0].public_key()), False).sign(issuer[0], hashes.SHA384()))
    path = os.path.join(tmp.name, f"{len(os.listdir(tmp.name))}.pem")
    with open(path, "wb") as h:
        h.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
                + c.public_bytes(serialization.Encoding.PEM))
    return path


def serve(listener, ctx, allowed):
    while True:
        try:
            raw, _ = listener.accept()
        except OSError:
            return
        try:
            raw.settimeout(5)
            with ctx.wrap_socket(raw, server_side=True) as t:
                who = dict(x[0] for x in t.getpeercert()["subject"])["commonName"]
                t.sendall(b"ok" if who in allowed else b"no")     # 先驗身分，再看權限
        except OSError:                                           # 含 ssl.SSLError：握手被拒絕
            raw.close()


def connect(port, trust, cert):
    c = ssl.create_default_context(cadata=trust)
    if cert:
        c.load_cert_chain(cert)
    try:
        with socket.create_connection(("127.0.0.1", port), 5) as s, c.wrap_socket(s, server_hostname="orders") as t:
            return {b"ok": "成功", b"no": "身分對，但沒有權限"}.get(t.recv(2), "連線被拒絕")
    except OSError:
        return "連線被拒絕"


with tempfile.TemporaryDirectory() as d:
    class tmp:
        name = d
    root, fake = ca("company CA"), ca("company CA")               # 同名但不是同一把金鑰
    trust = root[1].public_bytes(serialization.Encoding.PEM).decode()
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH, cadata=trust)
    ctx.load_cert_chain(issue(root, "orders", -5, 60))
    ctx.verify_mode = ssl.CERT_REQUIRED
    with socket.create_server(("127.0.0.1", 0)) as listener:
        threading.Thread(target=serve, args=(listener, ctx, {"billing"}), daemon=True).start()
        port = listener.getsockname()[1]
        for who, cert, want in (("帳務服務，憑證有效 1 小時", issue(root, "billing", -5, 60), "成功"),
                                ("帳務服務，憑證已過期", issue(root, "billing", -65, -5), "連線被拒絕"),
                                ("同在內網，但沒有憑證", None, "連線被拒絕"),
                                ("自己做的假機構簽的憑證", issue(fake, "billing", -5, 60), "連線被拒絕"),
                                ("行銷服務，憑證有效", issue(root, "marketing", -5, 60), "身分對，但沒有權限")):
            check(who, connect(port, trust, cert), want)

print("2. 決策點：財務人員開財務系統")


def decide(user, app):
    if app not in user["apps"]:
        return "拒絕"
    if not user["mfa"] or not user["managed"]:
        return "拒絕"
    return "再驗證一次" if user["odd"] else "准許"


base = {"apps": {"財務"}, "mfa": True, "managed": True, "odd": False}
for what, change, app, want in (("公司電腦、多因素驗證", {}, "財務", "准許"), ("同一個人，開人資系統", {}, "人資", "拒絕"),
                                ("密碼對，但沒過多因素驗證", {"mfa": False}, "財務", "拒絕"),
                                ("帳號對，但用不明電腦", {"managed": False}, "財務", "拒絕"),
                                ("半夜從沒去過的國家登入", {"odd": True}, "財務", "再驗證一次")):
    check(what, decide({**base, **change}, app), want)

print("3. 一台電腦被入侵後，碰得到幾個應用（共 40 個，兩種架構、相同權限；模擬 20,000 次）")
T, APPS, HOLE = 20_000, 40, 0.2                # 假設每個應用有 20% 機率存在「連得到就能入侵」的漏洞


def spread(reach, granted):
    """reach：網路連得到幾個；granted：帳號有權限的幾個。回傳平均被入侵的應用數。"""
    return sum(granted + sum(random.random() < HOLE for _ in range(reach - granted)) for _ in range(T)) / T


for granted in (3, 20):
    old, new = spread(APPS, granted), spread(granted, granted)
    print(f"  帳號有 {granted} 個應用的權限：傳統內網平均淪陷 {old:.1f} 個，零信任 {new:.1f} 個，少了 {1 - new / old:.0%}")
    want = granted + (APPS - granted) * HOLE
    check(f"    接近理論值 {granted} + {APPS - granted} × 0.2 = {want:.1f}", abs(old - want) < 0.1, True)

print("4. 帳號停用後，多久才真的進不來（登入時間隨機，模擬 100,000 次）")
for k, minutes, want in (("登入一次有效 8 小時", 480, 240), ("每 5 分鐘重新檢查", 5, 2.5)):
    left = [minutes * random.random() for _ in range(100_000)]
    avg = sum(left) / len(left)
    print(f"  {k}：平均 {avg:.1f} 分鐘，最長 {minutes} 分鐘")
    check("    接近理論值", abs(avg / want - 1) < 0.02, True)

print("全部符合" if not bad else f"不符：{bad}")
raise SystemExit(bool(bad))
