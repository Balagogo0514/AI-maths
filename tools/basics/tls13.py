"""TLS 1.3 交握的實驗（Key-Management.md §9）。

1. 自己寫的最小用戶端跟真的 OpenSSL 伺服器交握：算金鑰、解開憑證、驗簽名與 Finished，再送一筆資料。
2. 改動交握內容（中間人）會被哪一步發現。
3. 錄下流量，事後拿到憑證私鑰：TLS 1.2 的 RSA 做法解得開，TLS 1.3 解不開。
4. 各種設定要幾次來回；5. 重送 0-RTT 的第一則訊息（用 openssl 指令，只連本機）。

用法：python3 tools/basics/tls13.py      # 約 1 秒，需要 cryptography 與 openssl；結果不符以非 0 結束
自己寫的用戶端只求看懂流程，不能拿去連真的網站。
"""
import datetime as dt, hashlib, hmac, os, socket, ssl, subprocess, sys, tempfile, threading, time
from cryptography import x509
from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.x509.oid import NameOID

HOST = "bank.example"
DIR = tempfile.TemporaryDirectory()
bad = []


def check(name, got, want):
    print(f"  {name}：{got}" + ("" if got == want else f"　← 預期 {want}"))
    if got != want:
        bad.append(name)


def sha(b):
    return hashlib.sha256(b).digest()


def mac(k, m):
    return hmac.new(k, m, hashlib.sha256).digest()


def u16(n):
    return n.to_bytes(2, "big")


def vec(b, n=2):
    return len(b).to_bytes(n, "big") + b


def make_cert(key, name):
    n = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, HOST)])
    now = dt.datetime.now(dt.timezone.utc)
    c = (x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(key.public_key()).serial_number(1)
         .not_valid_before(now - dt.timedelta(1)).not_valid_after(now + dt.timedelta(9))
         .add_extension(x509.SubjectAlternativeName([x509.DNSName(HOST)]), False).sign(key, hashes.SHA256()))
    f = os.path.join(DIR.name, name)
    with open(f, "wb") as o:
        o.write(key.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()) + c.public_bytes(ser.Encoding.PEM))
    return f, c


def server_ctx(pem):
    s = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    s.load_cert_chain(pem)
    s.num_tickets = 0
    return s


# ---- TLS 1.3 的金鑰推導 ----
def expand(secret, label, ctx, n):
    info = u16(n) + vec(b"tls13 " + label, 1) + vec(ctx, 1)
    out, t, i = b"", b"", 1
    while len(out) < n:
        t = mac(secret, t + info + bytes([i]))
        out, i = out + t, i + 1
    return out[:n]


class Side:
    """一個方向的加密通道：每筆紀錄換一個 nonce。"""
    def __init__(self, secret):
        self.secret, self.key, self.iv, self.n = secret, AESGCM(expand(secret, b"key", b"", 16)), expand(secret, b"iv", b"", 12), 0

    def nonce(self):
        self.n += 1
        return (int.from_bytes(self.iv, "big") ^ (self.n - 1)).to_bytes(12, "big")

    def seal(self, data, kind):
        head = b"\x17\x03\x03" + u16(len(data) + 17)
        return head + self.key.encrypt(self.nonce(), data + bytes([kind]), head)

    def open(self, rec):
        p = self.key.decrypt(self.nonce(), rec[5:], rec[:5]).rstrip(b"\0")
        return p[-1], p[:-1]

    def finished(self, transcript):
        return mac(expand(self.secret, b"finished", b"", 32), sha(transcript))


def secrets(shared, upto_sh):
    early = mac(b"\0" * 32, b"\0" * 32)
    hs = mac(expand(early, b"derived", sha(b""), 32), shared)
    return hs, Side(expand(hs, b"c hs traffic", sha(upto_sh), 32)), Side(expand(hs, b"s hs traffic", sha(upto_sh), 32))


def records(b):
    out = []
    while b:
        n = 5 + int.from_bytes(b[3:5], "big")
        out.append(b[:n])
        b = b[n:]
    return out


def messages(b):
    out = {}
    while b:
        n = 4 + int.from_bytes(b[1:4], "big")
        out[b[0]] = b[:n]
        b = b[n:]
    return out


def point(key):
    return key.public_key().public_bytes(ser.Encoding.X962, ser.PublicFormat.UncompressedPoint)


def dh(key, pt):
    return key.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pt))


def client_hello(key, suites=b"\x13\x01"):
    e = lambda t, b: u16(t) + vec(b)
    ext = (e(0, vec(b"\0" + vec(HOST.encode()))) + e(10, vec(u16(23))) + e(13, vec(b"\x04\x03"))
           + e(43, vec(b"\x03\x04", 1)) + e(51, vec(u16(23) + vec(point(key)))))
    body = b"\x03\x03" + os.urandom(32) + b"\0" + vec(suites) + b"\x01\0" + vec(ext)
    return b"\x01" + vec(body, 3)


def server_share(sh):
    i = 4 + 2 + 32
    i += 1 + sh[i] + 3 + 2
    while i < len(sh):
        t, n = int.from_bytes(sh[i:i + 2], "big"), int.from_bytes(sh[i + 2:i + 4], "big")
        if t == 51:
            return sh[i + 8:i + 4 + n]
        i += 4 + n


def signature_ok(cert, transcript, cv):
    signed = b" " * 64 + b"TLS 1.3, server CertificateVerify\0" + sha(transcript)
    try:
        cert.public_key().verify(cv[8:], signed, ec.ECDSA(hashes.SHA256()))
        return True
    except InvalidSignature:
        return False


def mini_client(pem, tamper=None):
    """回傳交握的所有中間結果。tamper 可以在路上改掉送給伺服器的第一則訊息。"""
    a, b = ssl.MemoryBIO(), ssl.MemoryBIO()
    srv = server_ctx(pem).wrap_bio(a, b, server_side=True)
    me = ec.generate_private_key(ec.SECP256R1())
    ch = client_hello(me)
    sent = tamper(ch) if tamper else ch
    a.write(b"\x16\x03\x01" + vec(sent))
    try:
        srv.do_handshake()
    except ssl.SSLWantReadError:
        pass
    raw = b.read()
    rec = records(raw)
    sh = rec[0][5:]
    hs, c, s = secrets(dh(me, server_share(sh)), ch + sh)
    inner = b"".join(s.open(r)[1] for r in rec[1:] if r[0] == 23)
    m = messages(inner)
    ee, cert_msg, cv, fin = m[8], m[11], m[15], m[20]
    n = int.from_bytes(cert_msg[8:11], "big")
    cert = x509.load_der_x509_certificate(cert_msg[11:11 + n])
    t_cert = ch + sh + ee + cert_msg
    full = t_cert + cv + fin
    res = dict(me=me, ch=ch, sh=sh, raw=raw, cert=cert, cv=cv, rest=ee + cert_msg, kinds=list(m),
               sig=signature_ok(cert, t_cert, cv), fin=hmac.compare_digest(fin[4:], s.finished(t_cert + cv)))
    a.write(c.seal(b"\x14" + vec(c.finished(full), 3), 22))
    srv.do_handshake()
    master = mac(expand(hs, b"derived", sha(b""), 32), b"\0" * 32)
    app = Side(expand(master, b"c ap traffic", sha(full), 32))
    res["data"] = app.seal(b"GET /balance", 23)
    a.write(res["data"])
    res["got"] = srv.read(100)
    return res


def prf(secret, label, seed, n):
    seed, a, out = label + seed, label + seed, b""
    while len(out) < n:
        a = mac(secret, a)
        out += mac(secret, a + seed)
    return out[:n]


def openssl_pair(srv, cli, send=b""):
    """兩端都是 OpenSSL。回傳（用戶端能送資料前的來回次數, 用戶端送出的每一批, 伺服器送出的每一批）。"""
    ci, co, si, so = (ssl.MemoryBIO() for _ in range(4))
    c, s = cli.wrap_bio(ci, co, server_hostname=HOST), srv.wrap_bio(si, so, server_side=True)
    up, down, trips = [], [], 0
    while True:
        try:
            c.do_handshake()
            break
        except ssl.SSLWantReadError:
            pass
        up.append(co.read())
        si.write(up[-1])
        try:
            s.do_handshake()
        except ssl.SSLWantReadError:
            pass
        down.append(so.read())
        ci.write(down[-1])
        trips += 1
    if send:
        c.write(send)
    up.append(co.read())
    return trips, up, down


def client_ctx(version):
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    c.check_hostname, c.verify_mode = False, ssl.CERT_NONE      # 這裡只看流程與金鑰，憑證檢查在 pki.py
    c.minimum_version = c.maximum_version = version
    return c


def early_data(pem, protect):
    """先連一次拿到票，再用 0-RTT 送資料；錄下第一批位元組，原封不動重送。回傳伺服器收到幾次。"""
    with socket.socket() as x:
        x.bind(("127.0.0.1", 0))
        port = x.getsockname()[1]
    srv = subprocess.Popen(["openssl", "s_server", "-accept", f"127.0.0.1:{port}", "-tls1_3", "-cert", pem, "-early_data",
                            *([] if protect else ["-no_anti_replay"])], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = []
    threading.Thread(target=lambda: [log.append(x) for x in iter(lambda: os.read(srv.stdout.fileno(), 65536), b"")], daemon=True).start()
    sess, msg = os.path.join(DIR.name, f"s{port}"), os.path.join(DIR.name, "msg")
    with open(msg, "wb") as o:
        o.write(b"PAY 100 TO BOB")
    count = lambda: b"".join(log).count(b"PAY 100 TO BOB")

    def wait(f, t=3):
        end = time.time() + t
        while time.time() < end and not f():
            time.sleep(0.02)

    def s_client(target, *extra, until):
        p = subprocess.Popen(["openssl", "s_client", "-connect", f"127.0.0.1:{target}", "-tls1_3", *extra],
                             stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wait(until)
        p.stdin.close()
        p.wait(5)
    try:
        wait(lambda: b"ACCEPT" in b"".join(log))
        s_client(port, "-sess_out", sess, until=lambda: os.path.exists(sess) and os.path.getsize(sess) > 0)
        lis, first = socket.create_server(("127.0.0.1", 0)), []

        def relay():
            c, _ = lis.accept()
            up = socket.create_connection(("127.0.0.1", port))

            def back():
                try:
                    while d := up.recv(65536):
                        c.sendall(d)
                except OSError:
                    pass
            threading.Thread(target=back, daemon=True).start()
            try:
                while d := c.recv(65536):
                    if not count():
                        first.append(d)
                    up.sendall(d)
            except OSError:
                pass
            up.close()
        threading.Thread(target=relay, daemon=True).start()
        s_client(lis.getsockname()[1], "-sess_in", sess, "-early_data", msg, until=lambda: count() >= 1)
        one = count()
        with socket.create_connection(("127.0.0.1", port)) as r:
            r.sendall(b"".join(first))
            wait(lambda: count() > one, 0.7)
        return one, count()
    finally:
        srv.kill()
        srv.wait()


def main():
    eckey = ec.generate_private_key(ec.SECP256R1())
    pem, cert = make_cert(eckey, "ec.pem")
    der = cert.public_bytes(ser.Encoding.DER)

    print("1. 自己寫的最小用戶端，跟 OpenSSL 伺服器交握")
    r = mini_client(pem)
    check("伺服器加密送來的訊息（8 擴充、11 憑證、15 簽名、20 Finished）", r["kinds"], [8, 11, 15, 20])
    check("憑證的簽名驗過", r["sig"], True)
    check("Finished 驗過", r["fin"], True)
    check("伺服器收到資料", r["got"].decode(), "GET /balance")
    check("線路上看得到網域（ClientHello 的 SNI）", HOST.encode() in r["ch"], True)
    check("線路上看得到憑證", der in r["raw"], False)

    print("2. 中間人改動內容")
    try:
        mini_client(pem, lambda ch: ch[:6] + os.urandom(32) + ch[38:])
        out = "沒發現"
    except InvalidTag:
        out = "解不開，中斷"
    check("偷改第一則訊息的隨機數", out, "解不開，中斷")
    evil = ec.generate_private_key(ec.SECP256R1())
    forged = r["sh"].replace(server_share(r["sh"]), point(evil))
    hs1, hs2 = dh(evil, point(r["me"])), dh(r["me"], server_share(forged))
    check("換掉伺服器的臨時公鑰後，中間人與用戶端算出同一把金鑰", hs1 == hs2, True)
    check("但轉送來的真網站簽名還驗得過", signature_ok(r["cert"], r["ch"] + forged + r["rest"], r["cv"]), False)

    print("3. 錄下流量，之後拿到憑證的私鑰")
    rk = rsa.generate_private_key(65537, 2048)
    rpem, _ = make_cert(rk, "rsa.pem")
    s12, c12 = server_ctx(rpem), client_ctx(ssl.TLSVersion.TLSv1_2)
    for x in (s12, c12):
        x.set_ciphers("AES128-GCM-SHA256:@SECLEVEL=0")
    _, up, down = openssl_pair(s12, c12, b"GET /balance")
    hand = b"".join(x[5:] for x in records(up[0]) + records(down[0]) + records(up[1])[:1])
    cr, sr = records(up[0])[0][11:43], records(down[0])[0][11:43]
    cke = records(up[1])[0][5:]
    pms = rk.decrypt(cke[6:], padding.PKCS1v15())
    master = prf(pms, b"extended master secret", sha(hand), 48)
    kb = prf(master, b"key expansion", sr + cr, 40)
    rec = records(up[-1])[-1]
    plain = AESGCM(kb[:16]).decrypt(kb[32:36] + rec[5:13], rec[13:], (1).to_bytes(8, "big") + rec[:3] + u16(len(rec) - 5 - 24))
    check("TLS 1.2 的 RSA 做法，只靠錄影與私鑰解出", plain.decode(), "GET /balance")
    try:
        _, _, s = secrets(dh(eckey, point(r["me"])), r["ch"] + r["sh"])
        s.open([x for x in records(r["raw"]) if x[0] == 23][0])
        out = "解開了"
    except InvalidTag:
        out = "解不開"
    check("TLS 1.3，拿憑證私鑰代替臨時私鑰去算", out, "解不開")

    print("4. 送資料前要幾次來回")
    d12 = client_ctx(ssl.TLSVersion.TLSv1_2)
    check("TLS 1.2（臨時金鑰）", openssl_pair(server_ctx(pem), d12)[0], 2)
    check("TLS 1.3", openssl_pair(server_ctx(pem), client_ctx(ssl.TLSVersion.TLSv1_3))[0], 1)
    odd = server_ctx(pem)
    odd.set_ecdh_curve("secp521r1")
    check("TLS 1.3，但伺服器只收用戶端沒猜到的曲線", openssl_pair(odd, client_ctx(ssl.TLSVersion.TLSv1_3))[0], 2)

    print("5. 0-RTT 的第一批位元組原封不動重送（伺服器執行「付 100 給 Bob」的次數：重送前, 重送後）")
    with_out = [None, None]
    ts = [threading.Thread(target=lambda i=i: with_out.__setitem__(i, early_data(pem, bool(i)))) for i in (0, 1)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    check("沒有防重送", with_out[0], (1, 2))
    check("OpenSSL 預設的防重送", with_out[1], (1, 1))

    print("不符：" + "、".join(bad) if bad else "全部符合")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
