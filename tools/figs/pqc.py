"""畫「企業如何遷移到後量子密碼」、混合式金鑰交換、RSA 該不該改 ECC、混合式簽章、後量子憑證、密碼敏捷性、硬體安全模組、信封加密、金鑰管理服務、機密管理服務、零信任架構、通行金鑰、數位憑證、TLS 1.3 交握的 15 張圖（前 6 張在 AI-Cryptography.md §6.1 到 §6.5，後 9 張在 Key-Management.md §1 到 §9）。

§6.1 的數字來自搜尋摘要，出處見筆記；§6.2、§6.4、§6.5 與 Key-Management.md 各節由 tools/basics/ 的 hybrid_kex.py、hybrid_sig.py、mtc.py、agility.py、hsm.py、envelope.py、kms.py、secret_store.py、zero_trust.py、passkey.js、pki.py、tls13.py 算過。

用法：python3 tools/figs/pqc.py                   # 寫進 docs/figures/
      FIG_OUT=/tmp/x python3 tools/figs/pqc.py   # 先寫到別處比對
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from figlib import *

# 計畫很多，換好的很少
f = F("ai-crypto-pqc-gap.svg", 334)
f.panel(10, 310, "計畫很多，換好的很少（受訪企業的比例）")
for i, (name, v, c) in enumerate([("規劃、測試或導入中", 87, BLUE), ("做過量子風險評估", 50, BLUE),
                                  ("有計畫與密碼清冊", 44, BLUE), ("大部分憑證已換好", 7, RED)]):
    y = 58 + i * 54
    f.label(218, y + 24, name, 16, INK, "end", c == RED)
    f.rect(232, y, 500, 34, "#eeeeee")
    f.rect(232, y, v * 5, 34, c)
    f.label(232 + v * 5 + 10, y + 23, f"{v}%", 17, c if c == RED else INK, "start", True)
f.note(294, "DigiCert 2026 年的調查：美、英、澳 1,001 位 IT 與資安決策者", False)
f.save()

# 各地時程：美國在 2026-12-30 大幅提前
f = F("ai-crypto-pqc-timeline.svg", 506)
f.panel(10, 482, "各地時程：多半訂在 2035 年，美國大幅提前")
X = lambda year: 170 + (year - 2026) * 64
for year in range(2026, 2036):
    f.line(X(year), 78, X(year), 436, GRID)
    f.label(X(year), 68, str(year), 14, MUTED)
rows = [("台灣金融業", [(2026, 2027, "盤點", BLUE), (2027, 2029, "試辦", ORANGE), (2029, 2035, "高風險系統優先，逐步擴大", AQUA)]),
        ("英國", [(2026, 2028, "盤點與計畫", BLUE), (2028, 2031, "最優先的系統", ORANGE), (2031, 2035, "全部完成", AQUA)]),
        ("歐盟", [(2026, 2030, "高風險、關鍵設施", ORANGE), (2030, 2035, "其餘盡量完成", AQUA)]),
        ("美國 P-256 等", [(2026, 2027, "不建議", ORANGE), (2027, 2035, "禁用", RED)]),
        ("美國 RSA、P-384", [(2026, 2028, "仍可用", "#9aa0a6"), (2028, 2032, "不建議", ORANGE), (2032, 2035, "禁用（規劃）", RED)])]
for i, (who, parts) in enumerate(rows):
    y = 92 + i * 70
    f.label(150, y + 28, who, 16, INK, "end", True)
    for a, b, t, c in parts:
        f.rect(X(a) + 1.5, y, X(b) - X(a) - 3, 44, c, 0.2, c)
        f.label((X(a) + X(b)) / 2, y + 28, t, 15 if b - a > 1 else 14)
f.note(470, "刻度代表該年年底；起點畫在 2026 只是為了對齊。台灣的指引不是強制", False)
f.save()

# 混合式金鑰交換：上半是流程，下半是為什麼要兩個都破解（§6.2）
f = F("ai-crypto-hybrid-kex.svg", 690)
f.panel(10, 394, "同時做兩次交換，再混成一把金鑰")
L, R = 150, 670
for x, who in ((L, "瀏覽器"), (R, "伺服器")):
    f.rect(x - 70, 48, 140, 36, "#eeeeee")
    f.label(x, 72, who, 17, bold=True)
    f.line(x, 84, x, 300, "#bbbbbb", 1.5, "5 5")
def send(y, a, b, kem, size):
    f.label(410, y - 46, size, 14, MUTED)
    f.rect(232, y - 38, 226, 28, PURPLE, 0.15, PURPLE)
    f.label(345, y - 19, kem, 14)
    f.rect(464, y - 38, 124, 28, BLUE, 0.15, BLUE)
    f.label(526, y - 19, "X25519 公鑰", 14)
    f.arrow(a, y, b, y, INK)
send(158, L + 6, R - 6, "ML-KEM 公鑰", "1184 + 32 = 1216 位元組")
send(262, R - 6, L + 6, "ML-KEM 密文（包著祕密）", "1088 + 32 = 1120 位元組")
for x in (L, R):
    f.rect(x - 118, 300, 112, 34, PURPLE, 0.15, PURPLE)
    f.label(x - 62, 323, "ML-KEM 祕密", 15)
    f.rect(x + 6, 300, 112, 34, BLUE, 0.15, BLUE)
    f.label(x + 62, 323, "X25519 祕密", 15)
    f.arrow(x, 340, x, 360, INK)
    f.rect(x - 60, 362, 120, 32, AQUA, 0.25, AQUA)
    f.label(x, 384, "同一把金鑰", 16, bold=True)
f.label(410, 323, "雙方各自得到兩個祕密", 15, MUTED)
f.label(410, 384, "接起來，打散成金鑰", 15, MUTED)
f.panel(416, 262, "攻擊者要兩個都破解")
for i, (who, k, x, res) in enumerate([("有量子電腦", 1, 0, 1), ("ML-KEM 被找到弱點", 0, 1, 1), ("兩件事都發生", 0, 0, 0)]):
    y = 458 + i * 58
    f.label(210, y + 26, who, 16, INK, "end", True)
    for left, name, ok in ((230, "ML-KEM", k), (400, "X25519", x)):
        c = AQUA if ok else RED
        f.rect(left, y, 156, 40, c, 0.15, c)
        f.label(left + 78, y + 26, name + ("：守住" if ok else "：破解"), 15, INK if ok else RED)
    f.arrow(566, y + 20, 602, y + 20, INK)
    c = AQUA if res else RED
    f.rect(612, y, 156, 40, c, 0.3 if res else 0.9, c)
    f.label(690, y + 26, "金鑰安全" if res else "金鑰外洩", 16, INK if res else "#ffffff", bold=True)
f.note(656, "只守住一個就夠：缺了一半，打散後的金鑰猜不出來", False)
f.save()

# RSA 該不該全面改成 ECC：上半是要換幾次，下半是依用途決定（§6.3）
f = F("ai-crypto-rsa-to-ecc.svg", 612)
f.panel(10, 246, "全面改成 ECC，之後還得再換一次")
def step(x, y, w, t, c, op=0.18):
    f.rect(x, y, w, 44, c, op, c)
    f.label(x + w / 2, y + 28, t, 16, bold=True)
def hop(x1, x2, y, t):
    f.arrow(x1, y, x2, y, INK)
    f.label((x1 + x2) / 2, y - 10, t, 14, MUTED)
f.label(40, 72, "先換成 ECC", 16, INK, "start", True)
step(40, 84, 130, "RSA", RED)
hop(178, 332, 106, "第一次遷移")
step(340, 84, 130, "ECC", RED)
hop(478, 632, 106, "第二次遷移")
step(640, 84, 140, "後量子", AQUA)
f.label(40, 162, "直接換", 16, INK, "start", True)
step(40, 174, 130, "RSA", RED)
hop(178, 632, 196, "只遷移一次（過渡期可用混合式）")
step(640, 174, 140, "後量子", AQUA)
f.label(410, 242, "紅色：量子電腦能破解　　綠色：目前沒有已知的有效攻擊", 14, MUTED)
f.panel(268, 332, "不同用途，做法不同")
for i, (use, todo, c) in enumerate([("RSA-1024、舊填充方式", "現在就淘汰", RED), ("長期機密的加密", "優先改用後量子或混合式", ORANGE),
                                    ("連線的金鑰交換", "改成 X25519 + ML-KEM", ORANGE), ("網站憑證", "不必急著換，別選 P-256", BLUE),
                                    ("正常運作的 RSA-2048 以上", "盤點、排進計畫，不急著換 ECC", "#9aa0a6")]):
    y = 306 + i * 56
    f.label(330, y + 28, use, 16, INK, "end")
    f.arrow(344, y + 22, 384, y + 22, MUTED)
    f.rect(396, y, 380, 44, c, 0.16, c)
    f.label(586, y + 28, todo, 16, bold=True)
f.save()

# 混合式簽章：上半是流程，下半是「且」與「或」的差別（§6.4）
f = F("ai-crypto-hybrid-sig.svg", 604)
f.panel(10, 286, "同一份文件簽兩次，兩個都驗過才接受")
def cell(x, y, w, t, c, op=0.16, h=44, bold=False, size=16):
    f.rect(x, y, w, h, c, op, c)
    f.label(x + w / 2, y + h / 2 + 6, t, size, bold=bold)
cell(30, 132, 90, "文件", "#9aa0a6")
f.arrow(124, 154, 152, 154, INK)
cell(156, 132, 116, "加上標記", ORANGE)
for y, c, a, b in ((74, PURPLE, "ML-DSA 簽章", "ML-DSA 驗證"), (190, BLUE, "Ed25519 簽章", "Ed25519 驗證")):
    f.arrow(276, 154, 316, y + 22, INK)
    cell(320, y, 138, a, c)
    f.arrow(462, y + 22, 492, y + 22, INK)
    cell(496, y, 138, b, c)
    f.arrow(638, y + 22, 676, 154 + (-8 if y < 154 else 8), INK)
cell(680, 124, 110, "兩個都對", AQUA, 0.3, 60, True)
f.label(214, 200, "「這是混合式簽章」", 14, MUTED)
f.label(389, 262, "3309 + 64 = 3373 位元組", 14, MUTED)
f.label(735, 208, "才接受", 15, MUTED)
f.panel(308, 284, "只破解其中一種，騙得過嗎？（各試 20 次）")
f.label(480, 362, "兩個都要對", 16, INK, bold=True)
f.label(680, 362, "一個對就好（錯誤寫法）", 16, INK, bold=True)
for i, who in enumerate(("破解 Ed25519（量子電腦）", "破解 ML-DSA（找到弱點）")):
    y = 380 + i * 64
    f.label(350, y + 30, who, 16, INK, "end")
    cell(390, y, 180, "0 次成功", AQUA, 0.2, 48, True)
    cell(590, y, 180, "20 次全成功", RED, 0.2, 48, True)
f.note(540, "寫成「一個對就好」，攻擊者只要挑比較弱的那個破解")
f.note(566, "反而比只用一種簽章更不安全")
f.save()

# 後量子憑證：上半是大小，下半是雜湊樹（§6.5）
f = F("ai-crypto-pq-cert.svg", 690)
f.panel(10, 226, "連一次網站，要送多少憑證資料（位元組）")
for i, (name, v, c) in enumerate([("現在（P-256）", 448, "#9aa0a6"), ("直接換成 ML-DSA-44", 14724, RED), ("整批只簽一次（雜湊樹）", 4468, AQUA)]):
    y = 56 + i * 56
    f.label(250, y + 24, name, 16, INK, "end")
    f.rect(264, y, v / 14724 * 440, 34, c, 0.85)
    f.label(274 + v / 14724 * 440, y + 23, f"{v:,}", 16, INK, "start", True)
f.panel(248, 430, "網站只要附上橘色的雜湊，瀏覽器就能自己算到樹根")
ys = [610, 524, 438, 340]
pos = [[(75 + i * 95.7, ys[0]) for i in range(8)]]
for k in range(3):
    p = pos[-1]
    pos.append([((p[i][0] + p[i + 1][0]) / 2, ys[k + 1]) for i in range(0, len(p), 2)])
path, sib = {(0, 2), (1, 1), (2, 0), (3, 0)}, {(0, 3), (1, 0), (2, 1)}
for k in range(3):
    for i, (x, y) in enumerate(pos[k]):
        a, b = pos[k + 1][i // 2]
        on = (k, i) in path
        f.line(x, y - 20, a, b + 20, BLUE if on else "#bbbbbb", 3 if on else 1.5)
for k, row in enumerate(pos):
    for i, (x, y) in enumerate(row):
        w = 190 if k == 3 else 78
        c = BLUE if (k, i) in path else ORANGE if (k, i) in sib else "#9aa0a6"
        t = "樹根：機構只簽這個" if k == 3 else "我的網站" if (k, i) == (0, 2) else "附上" if (k, i) in sib else "憑證" if k == 0 else "雜湊"
        f.rect(x - w / 2, y - 20, w, 40, "#ffffff")
        f.rect(x - w / 2, y - 20, w, 40, c, 0.25, c)
        f.label(x, y + 6, t, 16 if k == 3 else 15, INK, "middle", c != "#9aa0a6")
f.note(658, "8 張憑證附 3 個雜湊；540 萬張也只要 23 個（736 位元組）")
f.save()

# 密碼敏捷性：上半是更換順序，下半是標籤能不能信（Key-Management.md §1）
f = F("ai-crypto-agility.svg", 664)
f.panel(10, 356, "換演算法的順序：先看得懂，再開始用")
for i, t in enumerate(("第 1 階段", "第 2 階段", "第 3 階段")):
    f.label(270 + i * 212, 68, t, 15, MUTED)
for y, who, c, parts in ((84, "正確", AQUA, (("驗證端學會新的", "失敗 0%"), ("簽章端改用新的", "失敗 0%"), ("停止接受舊的", "失敗 0%"))),
                         (212, "順序反了", RED, (("簽章端改用新的", "失敗 54%"), ("驗證端學會新的", "失敗 46%"), ("停止接受舊的", "失敗 0%")))):
    f.label(150, y + 48, who, 17, INK, "end", True)
    for i, (t, r) in enumerate(parts):
        x, k = 170 + i * 212, RED if r not in ("失敗 0%",) else AQUA
        cell(x, y, 192, t, BLUE, 0.14, 44)
        cell(x, y + 48, 192, r, k, 0.22, 44, True)
        if i < 2:
            f.arrow(x + 194, y + 22, x + 210, y + 22, INK)
f.note(338, "12 個服務逐一升級，每升級一個就互傳一次訊息；每階段 1,584 次")
f.panel(378, 272, "資料上的標籤可以查表，不能當命令（各偽造 20 次）")
f.label(480, 432, "標籤說什麼就照做", 16, INK, bold=True)
f.label(680, 432, "由自己的政策決定", 16, INK, bold=True)
for i, who in enumerate(("標籤改成「不簽章」", "標籤改成 HMAC，公鑰當密鑰")):
    y = 450 + i * 64
    f.label(370, y + 30, who, 16, INK, "end")
    cell(390, y, 180, "20 次全被騙", RED, 0.2, 48, True)
    cell(590, y, 180, "0 次被騙", AQUA, 0.2, 48, True)
f.note(614, "攻擊者沒有私鑰，只有大家都拿得到的公鑰")
f.save()

# 硬體安全模組：上半是簽一次章的過程，下半是擋得住與擋不住什麼（Key-Management.md §2）
f = F("ai-crypto-hsm.svg", 690)
f.panel(10, 316, "簽一次章：金鑰從頭到尾留在裡面")
cell(40, 110, 150, "應用程式", "#9aa0a6", 0.16, 150, True, 17)
f.rect(430, 62, 346, 214, BLUE, 0.06, BLUE)
f.label(603, 88, "硬體安全模組", 17, INK, bold=True)
cell(450, 106, 180, "1 檢查權限", ORANGE, 0.16, 50)
cell(450, 196, 180, "2 在內部簽章", AQUA, 0.2, 50)
cell(660, 151, 98, "金鑰", PURPLE, 0.25, 50, True)
f.arrow(540, 158, 540, 194, INK)
f.arrow(708, 203, 634, 221, INK)
f.arrow(194, 131, 446, 131, INK)
f.label(310, 120, "文件雜湊＋金鑰代號", 15)
f.arrow(446, 221, 194, 221, INK)
f.label(310, 210, "只送回簽章", 15)
f.note(306, "要金鑰本身：拒絕　　拿簽章專用的金鑰去解密：拒絕")
f.panel(338, 338, "伺服器被入侵時，差在哪裡？")
f.label(470, 394, "金鑰存成檔案", 16, INK, bold=True)
f.label(680, 394, "金鑰放在 HSM", 16, INK, bold=True)
for i, (who, a, b, c) in enumerate((("把金鑰複製帶走", "帶得走", "拿不走", AQUA),
                                    ("入侵期間簽惡意檔案", "簽得成", "20 次全簽成", RED),
                                    ("換掉密碼後，繼續偽造", "20 次全成功", "登入不了", AQUA))):
    y = 412 + i * 64
    f.label(350, y + 30, who, 16, INK, "end")
    cell(372, y, 196, a, RED, 0.2, 48, True)
    cell(582, y, 196, b, c, 0.2, 48, True)
f.note(634, "HSM 擋得住「偷走」，擋不住「借用」")
f.note(658, "所以還要限制用量、監控異常，重要的簽章加上人工核准", False)
f.save()

# 信封加密：上半是兩層金鑰，下半是換哪一把才有用（Key-Management.md §3）
f = F("ai-crypto-envelope.svg", 690)
f.panel(10, 322, "兩層金鑰：資料金鑰鎖檔案，主金鑰只鎖資料金鑰")
f.rect(40, 62, 200, 106, BLUE, 0.06, BLUE)
f.label(140, 86, "HSM 或 KMS", 15, MUTED)
cell(60, 102, 160, "主金鑰", PURPLE, 0.25, 48, True)
cell(330, 102, 160, "資料金鑰", ORANGE, 0.25, 48, True)
cell(60, 222, 160, "檔案", "#9aa0a6", 0.16, 48)
f.arrow(224, 126, 326, 126, PURPLE)
f.label(284, 114, "加密", 15)
f.label(410, 90, "每個檔案一把", 14, MUTED)
f.rect(576, 62, 206, 224, "#9aa0a6", 0.06, "#9aa0a6")
f.label(679, 86, "存在一起", 15, MUTED)
cell(594, 102, 170, "加密的資料金鑰", PURPLE, 0.16, 48)
cell(594, 222, 170, "加密的檔案", ORANGE, 0.16, 48)
f.arrow(494, 126, 590, 126, PURPLE)
f.arrow(224, 246, 590, 246, ORANGE)
f.line(410, 152, 410, 240, ORANGE, 2)
f.label(424, 200, "加密檔案", 15, INK, "start")
f.note(312, "20 MB 的檔案，送進主金鑰的只有 6,400 位元組（200 把）", False)
f.panel(344, 332, "一把資料金鑰外洩了，駭客能打開幾個檔案？（共 200 個）")
for i, (who, n, t, c) in enumerate((("全部檔案共用一把資料金鑰", 200, "200 個", RED), ("一個檔案一把資料金鑰", 1, "1 個", ORANGE),
                                    ("……然後只換主金鑰", 1, "還是 1 個", ORANGE), ("……換資料金鑰，檔案重新加密", 0, "0 個", AQUA))):
    y = 392 + i * 56
    f.label(326, y + 24, who, 16, INK, "end")
    w = max(n * 1.7, 4 if n else 0)
    if w:
        f.rect(342, y, w, 36, c, 0.85)
    f.label(352 + w, y + 24, t, 16, INK, "start", True)
f.note(638, "換主金鑰很便宜，但救不了已經外洩的資料金鑰")
f.save()

# 金鑰管理服務：上半是一次解密的過程，下半是借用時看不看得出來（Key-Management.md §4）
f = F("ai-crypto-kms.svg", 640)
f.panel(10, 322, "請 KMS 解開一把資料金鑰")
cell(36, 112, 130, "程式", "#9aa0a6", 0.16, 120, True, 17)
f.rect(326, 56, 456, 232, BLUE, 0.06, BLUE)
f.label(554, 82, "金鑰管理服務 KMS", 17, INK, bold=True)
cell(344, 102, 120, "你是誰？", ORANGE, 0.16, 50)
cell(494, 102, 120, "准不准？", ORANGE, 0.16, 50)
cell(644, 102, 120, "HSM 解開", PURPLE, 0.25, 50, True)
f.arrow(468, 127, 490, 127, INK)
f.arrow(618, 127, 640, 127, INK)
f.arrow(170, 127, 340, 127, INK)
f.label(248, 96, "加密的資料金鑰", 15)
f.label(248, 116, "＋情境資訊", 15)
f.line(704, 156, 704, 196, INK, 2)
f.line(705, 196, 340, 196, INK, 2)
f.arrow(340, 196, 170, 196, INK)
f.label(248, 186, "資料金鑰", 15)
cell(344, 222, 420, "稽核紀錄：誰、何時、哪把金鑰、成功或拒絕", "#9aa0a6", 0.16, 48)
f.note(314, "沒有權限、情境資訊不符：拒絕，而且一樣留下紀錄", False)
f.panel(344, 282, "程式被入侵後，每小時解密次數看得出來嗎？")
f.line(300 + 39 * 0.5, 384, 300 + 39 * 0.5, 548, RED, 2, "5 4")
f.label(328, 396, "警報線 39 次", 14, RED, "start")
for i, (who, n, t, c) in enumerate((("平常", 13, "最多 13 次", "#9aa0a6"), ("駭客大量搬", 513, "最多 513 次，發出警報", RED), ("駭客慢慢偷", 22, "最多 22 次，沒有警報", ORANGE))):
    y = 410 + i * 48
    f.label(286, y + 23, who, 16, INK, "end")
    f.rect(300, y, n * 0.5, 34, c, 0.85)
    f.label((342 if n < 400 else 300 + n * 0.5 + 10), y + 23, t, 16, INK, "start", True)
f.note(578, "兩種情況駭客的請求都全部成功：權限檢查擋不住借用")
f.note(604, "警報只抓得到大量搬，所以權限還是要給得少", False)
f.save()

# 機密管理服務：上半是領一次密碼的過程，下半是外洩後還能用多久（Key-Management.md §5）
f = F("ai-crypto-secret-store.svg", 650)
f.panel(10, 288, "程式執行時才來領密碼")
cell(30, 62, 180, "執行環境", "#9aa0a6", 0.16, 48)
cell(30, 172, 180, "程式", BLUE, 0.16, 60, True, 17)
cell(330, 172, 200, "機密管理服務", PURPLE, 0.25, 60, True, 17)
cell(642, 172, 140, "資料庫", AQUA, 0.2, 60, True, 17)
cell(330, 62, 200, "KMS 保管主金鑰", "#9aa0a6", 0.16, 48)
f.arrow(120, 114, 120, 168, INK)
f.label(132, 146, "替程式擔保身分", 15, INK, "start")
f.arrow(214, 188, 326, 188, INK)
f.label(270, 178, "我是誰", 15)
f.arrow(326, 216, 214, 216, INK)
f.label(270, 238, "密碼原文", 15, RED, bold=True)
f.arrow(430, 168, 430, 114, INK)
f.label(442, 146, "解開", 15, INK, "start")
f.line(120, 236, 120, 262, INK, 2)
f.line(119, 262, 713, 262, INK, 2)
f.arrow(712, 262, 712, 236, INK)
f.label(590, 254, "用密碼登入", 15)
f.note(284, "和 KMS 不同：程式拿得到原文，所以被入侵時也帶得走", False)
f.panel(310, 326, "密碼外洩後還能用多久？（平均，假設都沒人發現）")
for i, (who, d, t, c) in enumerate((("固定密碼", 365, "一年後還能用", RED), ("兩組帳號輪流，每 30 天換", 45, "45 天", ORANGE),
                                    ("同一組，每 30 天換", 15, "15 天", ORANGE), ("動態機密，1 小時失效", 0.5 / 24, "30 分鐘", AQUA))):
    y = 356 + i * 54
    f.label(300, y + 24, who, 16, INK, "end")
    w = max(d * 0.9, 3)
    f.rect(316, y, w, 36, c, 0.85)
    f.label(326 + w, y + 24, t, 16, INK, "start", True)
f.note(598, "輪流換不會斷線，但舊密碼會多活一輪；動態機密最短")
f.save()

# 零信任架構：上半是一次存取的過程，下半是權限給多少的差別（Key-Management.md §6）
f = F("ai-crypto-zero-trust.svg", 690)
f.panel(10, 318, "每次存取都先問過：准不准？")
cell(30, 206, 130, "員工與電腦", "#9aa0a6", 0.16, 60, True)
cell(300, 206, 170, "執行點：閘道", BLUE, 0.16, 60, True)
cell(632, 206, 150, "財務系統", AQUA, 0.2, 60, True)
f.rect(240, 58, 542, 72, ORANGE, 0.08, ORANGE)
f.label(300, 100, "決策點", 17, INK, bold=True)
for i, t in enumerate(("身分", "裝置", "情境", "資源")):
    cell(362 + i * 103, 72, 94, t, ORANGE, 0.2, 44)
f.arrow(164, 236, 296, 236, INK)
f.label(230, 226, "想開財務系統", 15)
f.arrow(360, 202, 360, 134, INK)
f.label(348, 174, "准不准？", 15, INK, "end")
f.arrow(410, 134, 410, 202, INK)
f.label(422, 174, "准，只限這個應用、短時間", 15, INK, "start")
f.arrow(474, 236, 628, 236, INK)
f.label(551, 226, "放行", 15)
f.note(300, "在公司內網也一樣要問；每次都留下紀錄，情況改變可以中途切斷", False)
f.panel(340, 336, "一台電腦被入侵，平均賠上幾個應用？（共 40 個）")
for i, (who, n, t, c) in enumerate((("傳統內網", 10.4, "10.4 個", RED), ("零信任", 3, "3 個", AQUA), ("傳統內網", 24, "24 個", RED), ("零信任", 20, "20 個", ORANGE))):
    y = 384 + i * 52 + (i // 2) * 18
    f.label(292, y + 24, who, 16, INK, "end")
    f.rect(308, y, n * 14, 36, c, 0.85)
    f.label(318 + n * 14, y + 24, t, 16, INK, "start", True)
f.label(200, 434, "權限 3 個", 16, INK, "end", True)
f.label(200, 556, "權限 20 個", 16, INK, "end", True)
f.note(636, "權限給太寬，零信任就沒剩多少好處")
f.note(660, "假設每個應用有 20% 機率存在「連得到就能入侵」的漏洞", False)
f.save()

# 通行金鑰：上半是登入一次的過程，下半是釣魚網站騙不騙得走（Key-Management.md §7）
f = F("key-passkey.svg", 680)
f.panel(10, 300, "登入一次：私鑰留在裝置，只送出簽名")
cell(40, 106, 130, "你", "#9aa0a6", 0.16, 56, True)
cell(310, 82, 190, "", BLUE, 0.16, 106)
f.label(405, 116, "手機或電腦", 17)
cell(355, 140, 100, "私鑰", PURPLE, 0.3, 38, True)
cell(640, 82, 140, "", AQUA, 0.2, 106)
f.label(710, 116, "網站", 17)
cell(665, 140, 90, "公鑰", PURPLE, 0.16, 38)
f.arrow(174, 134, 306, 134, INK)
f.label(240, 124, "指紋解鎖", 15)
f.arrow(636, 104, 504, 104, INK)
f.label(570, 94, "隨機數", 15)
f.arrow(504, 160, 636, 160, INK)
f.label(570, 150, "簽名", 15, INK, bold=True)
f.label(410, 226, "簽的內容：隨機數 ＋ 目前的網域（由瀏覽器填入，不是人填的）", 16, INK, bold=True)
f.note(258, "指紋資料不會傳給網站；網站被駭，也只外洩公鑰")
f.note(286, "隨機數每次都換，舊的簽名重送沒有用", False)
f.panel(322, 344, "釣魚網站即時轉送，騙得走嗎？")
for i, (who, t, c) in enumerate((("密碼加驗證碼", "20 次全被騙走", RED), ("假網站冒用真網域", "瀏覽器拒絕，20/20", AQUA),
                                 ("假網站用自己的網域", "找不到金鑰，簽不了", AQUA), ("騙你在假網站另外註冊一把", "真網站發現網域不符", AQUA))):
    y = 366 + i * 60
    f.label(360, y + 29, who, 16, INK, "end")
    f.arrow(374, y + 23, 414, y + 23, MUTED)
    cell(426, y, 300, t, c, 0.2, 46, True)
f.label(34, 518, "通行金鑰", 16, INK, "start", True)
f.line(118, 436, 118, 590, AQUA, 3)
f.note(630, "檢查網域的是瀏覽器，所以人看不出假網址也沒關係")
f.save()

# 數位憑證與 PKI：上半是信任鏈，下半是逐項弄壞條件的結果（Key-Management.md §8）
f = F("key-pki.svg", 720)
f.panel(10, 296, "信任鏈：每一張都由上一層簽名")
for x, w, t, c, where in ((40, 190, "根憑證", PURPLE, "預先裝在你的裝置裡"), (310, 190, "中繼憑證", BLUE, "網站連線時附上"), (580, 200, "網站憑證", AQUA, "網站連線時附上")):
    cell(x, 74, w, t, c, 0.18, 62, True)
    f.label(x + w / 2, 162, where, 15)
f.arrow(234, 105, 306, 105, INK)
f.label(270, 95, "簽名", 15, INK, bold=True)
f.arrow(504, 105, 576, 105, INK)
f.label(540, 95, "簽名", 15, INK, bold=True)
f.label(410, 206, "網站憑證的內容：網域 ＋ 網站的公鑰 ＋ 有效期間", 16, INK, bold=True)
f.note(240, "瀏覽器一路往上驗簽名，接到信任的根才算數")
f.note(272, "網站還要用自己的私鑰簽名，證明憑證不是抄來的", False)
f.panel(318, 392, "故意弄壞一個條件，連得上嗎？（真的 TLS 連線）")
for x, head, c, items in ((40, "擋下來", AQUA, ("網域不符", "憑證過期", "駭客自己簽的", "只有憑證、沒有私鑰")),
                          (430, "照樣連上", RED, ("程式關掉檢查", "另一家受信任的機構亂發", "已撤銷，但沒有人去查"))):
    f.label(x + 175, 374, head, 17, INK, bold=True)
    for i, t in enumerate(items):
        cell(x, 390 + i * 60, 350, t, c, 0.18, 46, False, 16)
f.note(662, "亂發的憑證要靠公開日誌才會被發現；撤銷不可靠，所以有效期越縮越短")
f.save()

# TLS 1.3 交握：上半是一次來回的訊息，下半是錄下流量後能不能解開（Key-Management.md §9）
f = F("key-tls13.svg", 760)
f.panel(10, 448, "一次來回：交換臨時公鑰之後，全部加密")
cell(40, 52, 130, "瀏覽器", BLUE, 0.18, 42, True)
cell(650, 52, 130, "網站", AQUA, 0.2, 42, True)
f.line(105, 98, 105, 400, MUTED, 1.5)
f.line(715, 98, 715, 400, MUTED, 1.5)
f.rect(112, 196, 596, 204, PURPLE, 0.1)
for y, t, right, b in ((130, "網域、支援的演算法、臨時公鑰", True, False), (176, "選定的演算法、臨時公鑰", False, False),
                       (252, "憑證", False, False), (298, "簽名：用憑證的私鑰，簽前面所有訊息", False, True), (344, "Finished：前面所有訊息的驗證碼", False, False),
                       (388, "Finished，接著就能送資料", True, False)):
    f.label(410, y - 9, t, 15, INK, bold=b)
    f.arrow(*((109, y, 711, y) if right else (711, y, 109, y)), INK)
f.label(410, 218, "從這裡開始加密（旁人看不到憑證）", 15, PURPLE, bold=True)
f.note(430, "中間人換掉臨時公鑰，簽名就驗不過")
f.panel(470, 280, "錄下流量，幾年後才偷到憑證的私鑰")
for y, who, how, t, c in ((510, "TLS 1.2 的 RSA 做法", "私鑰直接用來傳送金鑰", "舊內容全部解開", RED), (596, "TLS 1.3", "私鑰只簽名，臨時金鑰用完就丟", "解不開", AQUA)):
    f.label(230, y + 24, who, 17, INK, bold=True)
    f.label(230, y + 50, how, 15, MUTED)
    f.arrow(400, y + 32, 450, y + 32, MUTED)
    cell(464, y, 280, t, c, 0.2, 64, True)
f.note(716, "這叫前向保密：今天的私鑰外洩，不會連累以前的連線")
f.save()
