"""畫密碼學筆記的 6 張圖（需要 numpy，約 1 秒）。也是新圖的範例：一張圖一個重點，字級 14 以上。

用法：python3 tools/figs/crypto.py                   # 寫進 docs/figures/
      FIG_OUT=/tmp/x python3 tools/figs/crypto.py   # 先寫到別處比對
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from figlib import *

GREEN = AQUA

# 安全強度（整數分解 §6.36）
f = F("grp-strength.svg", 402)
f.panel(10, 378, "安全強度：每多 1 位元，工作量加倍")
f.label(100, 72, "強度", 15, MUTED, "end")
f.label(120, 72, "每秒 10¹⁸ 步，要多久", 15, MUTED, "start")
for i, (k, time, who, c) in enumerate([(56, "0.07 秒", "舊的 DES", RED), (64, "18 秒", "RSA-512", RED), (80, "14 天", "RSA-1024", ORANGE),
                                       (112, "1.6 億年", "RSA-2048", BLUE), (128, "11 兆年", "AES-128、P-256、RSA-3072", GREEN)]):
    y = 90 + i * 50
    f.label(100, y + 25, f"{k} 位元", 16, INK, "end", True)
    f.rect(120, y, k * 3, 36, c, 0.8)
    f.label(132, y + 24, time, 16, "#fff", "start", True)
    f.label(134 + k * 3, y + 24, who, 16, c, "start", True)
f.note(366, "長條只畫位元數；時間每多 10 位元就變成約一千倍")
f.save()

# 2019 到 2026 年的資源估計（量子演算法 §6.22），兩軸都是對數
f = F("grp-shor-estimates.svg", 544)
f.panel(10, 520, "分解 RSA-2048 的估計：量子位元數與時間")
x0, y0, W, H = 100, 58, 670, 370
f.rect(x0, y0, W, H, "#ffffff", 1, "#ddd")
X = lambda hours: x0 + (math.log10(hours) + 0.25) / 3.95 * W
Y = lambda qubits: y0 + H - (math.log10(qubits) - 4) / 3.6 * H
for h, n in ((1, "1 小時"), (24, "1 天"), (168, "1 週"), (720, "1 個月"), (4320, "半年")):
    f.line(X(h), y0, X(h), y0 + H, GRID, 1.4)
    f.label(X(h), y0 + H + 22, n, 14)
for q, n in ((1e4, "1 萬"), (1e5, "10 萬"), (1e6, "100 萬"), (1e7, "1000 萬")):
    f.line(x0, Y(q), x0 + W, Y(q), GRID, 1.4)
    f.label(x0 - 8, Y(q) + 5, n, 14, INK, "end")
same = 6.7e6 * 24  # 位元 × 小時
f.path([(X(h), Y(same / h)) for h in (4.2, 4700)], MUTED, 2.5, "8 6")
f.label(X(620), Y(same / 620) - 52, "虛線：位元 × 時間不變", 14, MUTED, "start")
for h, q, name, text, c, dx, dy, side in [
        (8, 2e7, "2019", "2000 萬，8 小時", ORANGE, 22, -14, "start"), (168, 1e6, "2025", "100 萬，1 週", ORANGE, 16, -24, "start"),
        (720, 1e5, "2026-02", "10 萬，1 個月", BLUE, -14, 4, "end"), (97 * 24, 1.02e5, "2026-03 原子", "10 萬，97 天", GREEN, 4, -36, "middle"),
        (3.14 * 24, 22593, "2026-10 貓態", "2.3 萬，3 天", RED, 14, 0, "start"), (1.25, 611000, "2026-10 貓態（快）", "61 萬，1.25 小時", RED, 10, 32, "start")]:
    f.circ(X(h), Y(q), 9, c, c)
    f.label(X(h) + dx, Y(q) + dy, name, 15, c, side, True)
    f.label(X(h) + dx, Y(q) + dy + 19, text, 14, INK, side)
f.note(482, "往左下才是真的變省；沿著虛線移動，只是用時間換位元")
f.note(508, "紅點假設硬體完全沒有位元翻轉錯誤，不能和其他點直接比", False)
f.save()

# RSA 的時間軸（質數理論 §13.1）
f = F("prime-rsa-history.svg", 546)
f.panel(10, 522, "RSA 的興起與交棒")
rows = [("1973", "Cocks 先想出來，但被列為機密", MUTED), ("1976", "Diffie–Hellman 提出公鑰的想法", BLUE), ("1977", "RSA 公開：能加密，也能簽章", RED),
        ("1985", "橢圓曲線密碼提出", GREEN), ("1995", "瀏覽器的 SSL 2.0 只用 RSA 換金鑰", RED), ("1997", "英國公開 1973 年的祕密", MUTED),
        ("2000", "RSA 的美國專利到期", RED), ("2004", "橢圓曲線開始廣泛使用", GREEN), ("2018", "TLS 1.3 不再用 RSA 傳金鑰", ORANGE), ("2026", "新憑證仍約一半用 RSA", RED)]
f.line(200, 68, 200, 68 + 45 * (len(rows) - 1), "#cbd5e1", 4)
for i, (year, text, c) in enumerate(rows):
    y = 68 + i * 45
    f.circ(200, y, 9, c, c)
    f.label(178, y + 6, year, 18, c, "end", True)
    f.label(226, y + 6, text, 17, INK, "start")
f.note(510, "紅：RSA　綠：橢圓曲線　藍：公鑰的起點")
f.save()

# 變形總覽（橢圓曲線 §5.1）
f = F("ecc-variants.svg", 540)
f.panel(10, 516, "橢圓曲線密碼的三類變形")
f.rect(250, 54, 320, 46, INK, 0.08, r=8)
f.label(410, 83, "已知 P 和 dP，求不出 d", 17, bold=True)
for x, c, name, items in [(30, BLUE, "換用途", ["ECDH：換金鑰", "ECIES：加密", "ECDSA：簽章", "EdDSA：簽章", "Schnorr：簽章"]),
                          (290, GREEN, "換寫法", ["Weierstrass", "Koblitz 型", "Montgomery", "扭曲 Edwards"]),
                          (550, PURPLE, "換結構", ["配對曲線", "超橢圓曲線", "同源密碼"])]:
    f.arrow(410, 100, x + 120, 136, c, 2.6, 11)
    f.rect(x, 138, 240, 44, c, 0.16, r=8)
    f.label(x + 120, 166, name, 19, c, bold=True)
    for i, t in enumerate(items):
        k = ORANGE if t == "同源密碼" else c
        f.rect(x + 14, 194 + i * 48, 212, 40, k, 0.08, k, 6)
        f.label(x + 120, 220 + i * 48, t)
f.label(670, 358, "同源的難題不同，", 14, ORANGE)
f.label(670, 378, "目標是抗量子", 14, ORANGE)
f.note(476, "除了同源密碼，其餘都會被 Shor 演算法破解")
f.note(504, "換寫法只影響速度與安全實作，不會變得抗量子", False)
f.save()

# 同一條曲線的三種寫法（橢圓曲線 §5.1）：x²+y² = 1-3x²y²
f = F("ecc-forms.svg", 422)
f.panel(10, 398, "同一條曲線的三種寫法")


def add(P, Q):
    k = 3 * P[0] * Q[0] * P[1] * Q[1]
    return (P[0] * Q[1] + P[1] * Q[0]) / (1 - k), (P[1] * Q[1] - P[0] * Q[0]) / (1 + k)


P = (math.sqrt((1 - 0.16) / (1 + 3 * 0.16)), 0.4)
ed = [P, add(P, P), add(add(P, P), P)]
mont = [((1 + y) / (1 - y), (1 + y) / (1 - y) / x) for x, y in ed]
for i, (name, eq, xr, yr, pts) in enumerate([("Weierstrass", "y² = x³ + 2x/3 + 7/27", (-0.8, 3.2), (-4.6, 4.6), [(u - 1 / 3, v) for u, v in mont]),
                                             ("Montgomery", "v² = u³ − u² + u", (-0.8, 3.2), (-4.6, 4.6), mont),
                                             ("Edwards", "x² + y² = 1 − 3x²y²", (-1.35, 1.35), (-1.35, 1.35), ed)]):
    left = 28 + i * 262
    p = Plot(f, left, 60, 240, 240, xr, yr)
    f.rect(left, 60, 240, 240, "#ffffff", 1, "#ddd")
    f.line(left, p.Y(0), left + 240, p.Y(0), "#ccc", 1.4)
    f.line(p.X(0), 300, p.X(0), 60, "#ccc", 1.4)
    if i < 2:
        curve = []
        for v in np.linspace(-4.59, 4.59, 300):
            r = np.roots([1, -1, 1, -v * v])
            u = float(r[abs(r.imag) < 1e-7].real[0]) - (1 / 3 if i == 0 else 0)
            if u < 3.2:
                curve.append((p.X(u), p.Y(v)))
    else:
        t = np.linspace(0, 2 * math.pi, 400)
        k = np.maximum(3 * (np.cos(t) * np.sin(t))**2, 1e-9)
        r = np.sqrt((np.sqrt(1 + 4 * k) - 1) / (2 * k))
        curve = [(p.X(a), p.Y(b)) for a, b in zip(r * np.cos(t), r * np.sin(t))]
    f.path(curve, BLUE)
    for (a, b), c, n in zip(pts, (RED, ORANGE, GREEN), ("P", "2P", "3P")):
        f.circ(p.X(a), p.Y(b), 7, c, c)
        dx, dy, side = (12, 5, "start") if i == 2 and n != "2P" else (-12, 5, "end") if i == 2 or n == "3P" else (-10, -8, "end")
        f.label(p.X(a) + dx, p.Y(b) + dy, n, 17, c, side, True)
    f.label(left + 120, 326, name, 17, bold=True)
    f.label(left + 120, 350, eq, 15)
f.note(386, "形狀不同，但同色的點互相對應，加法結果也一致")
f.save()

# 為什麼 RSA、ECC 會垮，AES 只受小傷（量子演算法 §6.24）
f = F("grp-shor-vs-grover.svg", 660)
f.panel(10, 300, "差別在於：有沒有週期可抓")
xs = range(1, 25)
for i, (name, v, c, cap, who) in enumerate([("7 的 x 次方，除以 15 的餘數", [pow(7, x, 15) for x in xs], RED, "每 4 步重複一次", "RSA、ECC 屬於這一種"),
                                            ("把 x 打散後的值（SHA-256）", [hashlib.sha256(bytes([x])).digest()[0] >> 4 for x in xs], BLUE, "看不出重複", "AES 屬於這一種")]):
    left = 40 + i * 390
    f.rect(left, 72, 350, 170, "#ffffff", 1, "#ddd")
    pts = [(left + 16 + k * 318 / 23, 230 - a * 146 / 15) for k, a in enumerate(v)]
    f.poly(pts, c, 2, 0.35)
    for a, b in pts:
        f.circ(a, b, 3.75, c, c)
    f.label(left + 175, 62, name, 15, c, bold=True)
    f.label(left + 175, 266, cap, bold=True)
    f.label(left + 175, 290, who, 15, MUTED)
f.panel(322, 328, "量子電腦出現前後的安全強度（位元）")
for i, (name, now, then, t) in enumerate([("RSA-2048", 112, 0, "Shor：幾乎歸零"), ("ECC P-256", 128, 0, "Shor：幾乎歸零"), ("AES-128", 128, 64, "Grover：約 64"), ("AES-256", 256, 128, "Grover：約 128")]):
    y, c, w = 370 + i * 58, GREEN if then else RED, max(then * 1.7, 3)
    f.label(140, y + 27, name, 16, INK, "end", True)
    f.rect(154, y, now * 1.7, 18, "#9aa0a6")
    f.label(160 + now * 1.7, y + 14, f"現在 {now}", 14, MUTED, "start")
    f.rect(154, y + 22, w, 18, c, r=4 if then else 0)
    f.label(160 + w, y + 36, t, 14, c, "start", True)
f.note(622, "AES-128 的 64 位元必須一步接一步做，實際攻擊困難得多")
f.save()
