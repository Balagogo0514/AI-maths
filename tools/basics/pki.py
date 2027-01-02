"""數位憑證與 PKI 的實驗（Key-Management.md §8）。憑證、簽名與 TLS 連線都是真的（OpenSSL），連線在記憶體裡完成，不開網路埠。

1. 一條三層的信任鏈，逐項弄壞一個條件，看連線成不成功。
2. 關掉檢查、另一家受信任的 CA 亂發、憑證被撤銷，各會怎樣。
3. 內部 CA 加上網域限制；憑證透明度的公開日誌（雜湊樹）。
4. 有效期縮短後，一年要換幾次、金鑰外洩後平均還能用多久。

用法：python3 tools/basics/pki.py      # 約 1 秒，需要 cryptography；結果不符以非 0 結束
"""
import datetime as dt, hashlib, os, random, ssl, sys, tempfile
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

NOW = dt.datetime.now(dt.timezone.utc)
DAY = dt.timedelta(days=1)
TMP = tempfile.TemporaryDirectory()
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


def name(cn):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def issue(cn, signer=None, ca=False, start=-1, days=90, permit=None):
    """發一張憑證，回傳（憑證, 私鑰）。signer 是上一層的（憑證, 私鑰）；沒有就自己簽自己。"""
    key = ec.generate_private_key(ec.SECP256R1())
    up, upkey = signer or (None, key)
    b = (x509.CertificateBuilder().subject_name(name(cn)).issuer_name(up.subject if up else name(cn))
         .public_key(key.public_key()).serial_number(x509.random_serial_number())
         .not_valid_before(NOW + start * DAY).not_valid_after(NOW + (start + days) * DAY)
         .add_extension(x509.BasicConstraints(ca, None), True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(upkey.public_key()), False)
         .add_extension(x509.KeyUsage(not ca, False, False, False, False, ca, ca, False, False), True))
    if not ca:
        b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(cn)]), False)
    if permit:
        b = b.add_extension(x509.NameConstraints([x509.DNSName(permit)], None), True)
    return b.sign(upkey, hashes.SHA256()), key


def pem(c):
    return c.public_bytes(ser.Encoding.PEM)


def connect(chain, key, roots, host="bank.example", verify=True, crl=None):
    """真的做一次 TLS 握手，回傳「成功」或 OpenSSL 給的拒絕原因。"""
    f = os.path.join(TMP.name, "server.pem")
    with open(f, "wb") as o:
        o.write(key.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()) + b"".join(map(pem, chain)))
    srv = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    try:
        srv.load_cert_chain(f)
    except ssl.SSLError as e:
        return "私鑰與憑證不符" if "MISMATCH" in str(e) else str(e)
    cli = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    cli.load_verify_locations(cadata=b"".join(map(pem, roots)).decode())
    if crl:
        p = os.path.join(TMP.name, "crl.pem")
        with open(p, "wb") as o:
            o.write(crl.public_bytes(ser.Encoding.PEM))
        cli.load_verify_locations(p)
        cli.verify_flags |= ssl.VERIFY_CRL_CHECK_LEAF
    if not verify:
        cli.check_hostname, cli.verify_mode = False, ssl.CERT_NONE
    a, b = ssl.MemoryBIO(), ssl.MemoryBIO()
    c, s = cli.wrap_bio(a, b, server_hostname=host), srv.wrap_bio(b, a, server_side=True)
    done = set()
    for _ in range(10):
        for side in (c, s):
            if side not in done:
                try:
                    side.do_handshake()
                    done.add(side)
                except ssl.SSLWantReadError:
                    pass
                except ssl.SSLCertVerificationError as e:
                    return e.verify_message
        if len(done) == 2:
            return "成功"
    return "沒有完成"


def h(b):
    return hashlib.sha256(b).digest()


def tree(leaves):
    """雜湊樹的每一層（憑證數取 2 的次方，省去補齊的細節）。"""
    level = [[h(b"\0" + x) for x in leaves]]
    while len(level[-1]) > 1:
        v = level[-1]
        level.append([h(b"\1" + v[i] + v[i + 1]) for i in range(0, len(v), 2)])
    return level


def included(leaf, i, proof, root):
    x = h(b"\0" + leaf)
    for p in proof:
        x = h(b"\1" + (p + x if i & 1 else x + p))
        i >>= 1
    return x == root


def main():
    root = issue("Root A", ca=True, days=3650)
    mid = issue("Intermediate A", root, ca=True, days=1000)
    bank = issue("bank.example", mid)
    other = issue("Root B", ca=True, days=3650)
    trust = [root[0], other[0]]

    print("1. 一次弄壞一個條件")
    check("一切正常", connect([bank[0], mid[0]], bank[1], trust), "成功")
    check("忘了附上中繼憑證", connect([bank[0]], bank[1], trust), "unable to get local issuer certificate")
    evil = issue("evil.example", mid)
    check("別的網域的合法憑證", connect([evil[0], mid[0]], evil[1], trust)[:17], "Hostname mismatch")
    old = issue("bank.example", mid, start=-100, days=90)
    check("過期", connect([old[0], mid[0]], old[1], trust), "certificate has expired")
    selfmade = issue("bank.example")
    check("駭客自己簽的", connect([selfmade[0]], selfmade[1], trust), "self-signed certificate")
    check("拿銀行的憑證，但沒有私鑰", connect([bank[0], mid[0]], evil[1], trust), "私鑰與憑證不符")
    check("網站憑證自己拿來發憑證", (lambda x: connect([x[0], evil[0], mid[0]], x[1], trust))(issue("bank.example", evil)), "invalid CA certificate")

    print("2. 檢查擋不住的情況")
    check("程式關掉檢查，駭客自己簽的", connect([selfmade[0]], selfmade[1], trust, verify=False), "成功")
    rogue = issue("bank.example", other)
    check("另一家受信任的 CA 被入侵，亂發銀行的憑證", connect([rogue[0]], rogue[1], trust), "成功")
    crl = (x509.CertificateRevocationListBuilder().issuer_name(mid[0].subject).last_update(NOW - DAY).next_update(NOW + 7 * DAY)
           .add_revoked_certificate(x509.RevokedCertificateBuilder().serial_number(bank[0].serial_number).revocation_date(NOW - DAY).build())
           .sign(mid[1], hashes.SHA256()))
    check("憑證已撤銷，但用戶端沒有查", connect([bank[0], mid[0]], bank[1], trust), "成功")
    check("憑證已撤銷，用戶端有查撤銷清單", connect([bank[0], mid[0]], bank[1], trust, crl=crl), "certificate revoked")

    print("3. 縮小與發現損害")
    for label, permit, want in (("沒有限制的內部 CA", None, "成功"), ("只准發 corp.internal 的內部 CA", "corp.internal", "permitted subtree violation")):
        inner = issue("Corp CA", ca=True, days=3650, permit=permit)
        x = issue("bank.example", inner)
        check(f"{label}，私鑰外洩後冒充銀行", connect([x[0]], x[1], trust + [inner[0]]), want)
        if permit:
            y = issue("db.corp.internal", inner)
            check("同一個 CA 發內部服務", connect([y[0]], y[1], trust + [inner[0]], host="db.corp.internal"), "成功")
    log = [issue(f"site{i}.example", mid)[0] for i in range(1022)] + [bank[0], rogue[0]]
    random.Random(1).shuffle(log)
    der = [c.public_bytes(ser.Encoding.DER) for c in log]
    lv = tree(der)
    mine = {bank[0].serial_number}
    alarm = [i for i, c in enumerate(log) if c.subject == name("bank.example") and c.serial_number not in mine]
    check("公開日誌 1024 張，銀行找到不是自己申請的", len(alarm), 1)
    i, proof, j = alarm[0], [], alarm[0]
    for v in lv[:-1]:
        proof.append(v[j ^ 1])
        j >>= 1
    check("證明這張在日誌裡，只要幾個雜湊", len(proof), 10)
    check("證明成立", included(der[i], i, proof, lv[-1][0]), True)
    der2 = list(der)
    der2[i] = der[0] if i else der[1]
    check("日誌偷偷抽換這張，樹根不變", tree(der2)[-1][0] == lv[-1][0], False)

    print("4. 有效期的影響（私鑰在有效期內隨機一天外洩、沒有撤銷，模擬 20 萬次）")
    rng = random.Random(2)
    for d, want in ((398, (1, 199)), (200, (2, 100)), (100, (4, 50)), (47, (8, 23.5))):
        left = sum(d * (1 - rng.random()) for _ in range(200000)) / 200000
        got = (-(-365 // d), round(left * 2) / 2)
        check(f"有效 {d} 天：（一年至少幾張, 外洩後平均還能用幾天）", got, want)
    print("不符：" + "、".join(bad) if bad else "全部符合")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
