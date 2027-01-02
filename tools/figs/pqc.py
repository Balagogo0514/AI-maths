"""畫「企業如何遷移到後量子密碼」的 2 張圖（AI-Cryptography.md §6.1）。數字來自搜尋摘要，出處見筆記。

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

# 各地時程：都指向 2035，差別在中間的關卡
f = F("ai-crypto-pqc-timeline.svg", 436)
f.panel(10, 412, "各地時程：終點多在 2035 年，差別在中間的關卡")
X = lambda year: 170 + (year - 2026) * 64
for year in range(2026, 2036):
    f.line(X(year), 78, X(year), 366, GRID)
    f.label(X(year), 68, str(year), 14, INK if year in (2030, 2035) else MUTED, bold=year in (2030, 2035))
rows = [("台灣金融業", [(2026, 2027, "盤點", BLUE), (2027, 2029, "試辦", ORANGE), (2029, 2035, "高風險系統優先，逐步擴大", AQUA)]),
        ("英國", [(2026, 2028, "盤點與計畫", BLUE), (2028, 2031, "最優先的系統", ORANGE), (2031, 2035, "全部完成", AQUA)]),
        ("歐盟", [(2026, 2030, "高風險、關鍵設施", ORANGE), (2030, 2035, "其餘盡量完成", AQUA)]),
        ("美國 NIST", [(2026, 2030, "RSA、ECC 仍可用", "#9aa0a6"), (2030, 2035, "不建議使用", ORANGE)])]
for i, (who, parts) in enumerate(rows):
    y = 92 + i * 70
    f.label(150, y + 28, who, 16, INK, "end", True)
    for a, b, t, c in parts:
        f.rect(X(a) + 1.5, y, X(b) - X(a) - 3, 44, c, 0.2, c)
        f.label((X(a) + X(b)) / 2, y + 28, t, 15 if b - a > 1 else 14)
f.label(X(2035), 384, "之後禁用", 14, RED, bold=True)
f.note(408, "刻度代表該年年底；起點畫在 2026 只是為了對齊。台灣的指引不是強制", False)
f.save()
