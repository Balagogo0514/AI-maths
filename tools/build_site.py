#!/usr/bin/env python3
"""把 docs/*.md 轉成共用樣式的靜態網頁（首頁索引 + 每篇一頁），輸出到 _site/。

用法：
    python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
    .venv/bin/python tools/build_site.py            # 輸出到 _site/
    .venv/bin/python tools/build_site.py --out /tmp/site

新增文件：把 .md 放進 docs/ 即可，會自動出現在首頁的「其他」分類；
想放進特定分類，編輯下方的 CATS。
"""
import argparse
import html
import pathlib
import re
import shutil

from markdown_it import MarkdownIt

REPO = pathlib.Path(__file__).resolve().parents[1]
SRC = REPO / "docs"
ASSETS = REPO / "tools" / "site"
GITHUB = "https://github.com/Balagogo0514/AI-maths"
GITHUB_DOCS = GITHUB + "/blob/master/docs/"
SITE_TITLE = "AI 數學筆記庫"
SITE_HEADING = "AI 數學筆記庫"

# 首頁分類：(分類名稱, [(檔名不含 .md, 一句話說明), ...])
CATS = [
    ('深度學習核心', [
        ('Activation-Function', 'Sigmoid、ReLU、GELU 等：非線性如何讓網路學到複雜函數'),
        ('Backpropagation', '以鏈式法則沿計算圖回傳梯度的機制'),
        ('Backpropagation-Chain-Rule', 'δ 的遞迴就是雅可比轉置乘下游梯度'),
        ('Gradient-Descent', 'LLM 的優化核心，與反向傳播、殘差連接的交互作用'),
        ('Convex-Optimization', '凸函數、梯度下降的收斂、加速、對偶與 KKT'),
        ('Loss-Function', 'MSE、交叉熵等：衡量預測與目標的差距並提供梯度'),
        ('KV-Cache', 'Scaled Dot-Product Attention（Q/K/V、√dₖ 縮放）、Multi-Head、三種 Attention 形式、位置編碼（S…'),
        ('LLM-Memory', '權重、KV cache、啟動值、訓練狀態四類資料'),
        ('Diffusion-Model', 'DDPM 前向/逆向數學、Score SDE、DDIM、CFG、LDM'),
        ('Flow-Matching', '學速度場把雜訊推成資料、路徑為什麼會彎、最佳傳輸配對、和擴散的換算'),
        ('Deep-Learning-History', '八個演化波次（1943–今）：感知機 → 反向傳播 → CNN → ResNet → Seq2Seq → Transformer → 大模型 → 多模態…'),
        ('Transformer', 'Encoder-Decoder 全局結構、殘差連接（Pre/Post-LN）、RMSNorm、FFN/SwiGLU、Scaling Law（Chinch…'),
        ('Chain-of-Thought', 'Few-shot CoT、Zero-shot CoT（17.7%→78.7%）、Self-Consistency（+17.9% GSM8K）、ToT、R…'),
        ('Percolation', '相變（p_c≈0.593、P∞∼(p−p_c)^β）、臨界指數、重整化群、SIR 模型、網路滲流（ER 圖）、自組織臨界性'),
    ]),
    ('機率與統計', [
        ('Bayes', '條件機率與後驗更新，及其在 AI 的應用'),
        ('Gaussian-distribution', '常態分布的定義、性質與證明'),
        ('Statistical-Inference', '標準誤、最大概似、信賴區間、p 值、樣本數與自助法'),
        ('Sampling-Variational', '蒙地卡羅、Metropolis、HMC、ELBO 與變分推論'),
        ('Learning-Theory', '為什麼看過一些例子就能答對沒看過的：PAC、VC 維、雙重下降'),
        ('Reinforcement-Learning', '拉霸機、Bellman 方程、Q 學習、策略梯度、PPO、獎勵塑形'),
        ('Entropy', '資訊量、交叉熵與 KL 散度的基礎'),
        ('Information-Theory', 'Shannon 熵、互資訊、KL 散度、無損壓縮定理、Shannon-Hartley 通道容量'),
        ('Markov-Chain', '狀態轉移與隱馬可夫模型'),
        ('Brownian-Motion', '隨機漫步的極限、二次變差、熱方程、Itô 積分'),
        ('Optimal-Transport', '搬土問題、加熵、Sinkhorn 演算法與收斂、softmax、mHC'),
        ('Boltzmann-Equation', '統計力學分布，連結能量與機率'),
    ]),
    ('微積分與分析', [
        ('Chain-Rule', '複合函數求導，反向傳播的數學根基'),
        ('Taylor', '以多項式逼近函數的推導與證明'),
        ('Logarithm', '定義、基本公式與證明'),
        ('Fourier-Series', '週期函數的頻率分解'),
        ('Cauchy-Equation', '函數方程與其解的結構'),
        ('Euler-Identity', 'e^{iπ}+1=0 的多種證明與收斂的數值'),
        ('Trigonometric-Functions', '定義、單位圓與在 AI 的作用'),
        ('Harmonic-Analysis', '傅立葉變換、FFT'),
        ('Hilbert-Space', '正交投影、Parseval、完備性'),
        ('PDE', '熱方程、波方程、拉普拉斯、Navier-Stokes'),
        ('Matrix-Jacobian', '多變數函數的導數：局部線性近似（誤差為二階小量）、極座標例子、梯度／一維／線性函數的特例、鏈式法則與前向／反向模式（反向傳播）、行列式與換元積分、機率密…'),
        ('Analytic-Continuation', '把解析函數唯一地擴張到更大區域：冪級數逐步重新展開（80 位精度驗證）、Γ 與 ζ 的延拓（ζ(−1)=−1/12 的真正意思）、ζ 的三種延拓（η、E…'),
        ('Numerical-ODE', '歐拉法、RK4、剛性與隱式方法、辛積分、CFL 條件'),
        ('Real-Analysis', '測度、Lebesgue 積分、收斂定理'),
        ('Complex-Analysis', '複可微與 Cauchy–Riemann 方程、複積分與 Cauchy 定理、Cauchy 積分公式（8 位小數吻合）、收斂半徑由複平面的奇點決定、留數算…'),
        ('Laplace-Transform', '與 Fourier 變換的關係（乘衰減因子再做 Fourier、虛軸上的取值）、收斂區域、極點位置決定時間響應（左半平面衰減、虛軸等幅、右半平面增長）…'),
    ]),
    ('線性代數與幾何', [
        ('Matrix', '向量運算的幾何意義與相對關係'),
        ('Matrix-Factorization', '特徵值、LU、QR、冪迭代、SVD 與 PCA'),
        ('Group-Theory', '對稱的數學：子群、商群、Sylow 定理，含群論在 AI 的應用'),
        ('Ring-Field-Module', '群、環、域、模的階層，理想、有限域與模的結構定理'),
        ('Galois-Theory', '伽羅瓦群、基本定理與五次方程不可解的證明'),
        ('Algebra-Examples', '用 Z[√2] 與 Z12 走一遍群、環、域、模與伽羅瓦群'),
        ('Riemannian-Geometry', '流形、度量、測地線與曲率'),
        ('Fractal', '自相似性、碎形維度、IFS、Mandelbrot 集合、分岔圖與費根鮑姆常數、混沌密碼學'),
        ('SVD', 'A=UΣVᵀ 的幾何直覺、最佳低秩近似與應用'),
    ]),
    ('數論與計算理論', [
        ('Prime-Theory', '唯一分解、質數定理、判定與分解、密碼學，含孿生質數與螺旋視覺化'),
        ('Zeta-Function', '定義與收斂、特殊值（ζ(2)=π²/6）、Euler 乘積（整數與質數的橋）與質數定理的關係、互質機率 6/π²、延拓與零點概觀、常見誤解（含示意圖）'),
        ('Riemann-Hypothesis', 'zeta 函數、零點與素數分布'),
        ('NP', 'P/NP、NP-complete 與 AI 的關係，含逐步範例'),
        ('Lean', '寫證明的程式語言：命題即型別、歸納法、保證的範圍'),
        ('Combinatorics', '排列組合與隔板法、Pascal 三角與二項式定理、Stirling 近似、容斥與錯排（→1/e）、Fibonacci 與 Catalan、鴿籠原理與 R…'),
        ('Generating-Functions', '把計數序列打包成冪級數：組合操作對應乘法／加法／1/(1−xᵏ)'),
        ('Graph-Theory', '圖與組合數學：圖的計數（同構類）、Cayley 公式與矩陣樹定理、握手引理與歐拉迴路、Hall 定理、著色、鄰接矩陣數步行、Turán／Ramsey、平…'),
        ('Shortest-Path', '最佳路徑怎麼算：Dijkstra、Bellman–Ford、A*、對偶、Viterbi，以及和旅行推銷員的差別'),
        ('Group-Theory-Cryptography', 'RSA、Diffie–Hellman、橢圓曲線的群結構，離散對數與 Pohlig–Hellman'),
        ('Elliptic-Curve-Cryptography', '曲線上的點加法、離散對數與簽章'),
        ('AI-Cryptography', 'AI 對密碼學的五種影響與對應建議'),
        ('Key-Management', '密碼敏捷性、HSM、信封加密、KMS、機密管理、零信任、通行金鑰、數位憑證與 TLS 1.3'),
        ('Factoring-Algorithms', '數域篩、二次篩法、Fermat、Lehman、Pollard rho 與 p−1、ECM、函數域篩'),
        ('Cycle-Detection', 'Floyd、Brent、Gosper、Nivasch、特徵點'),
        ('Quantum-Algorithms', 'Shor、量子傅立葉變換、相位估計、Grover、量子計數與格密碼'),
        ('Blockchain', 'SHA-256、ECDSA、Merkle Tree'),
        ('Collatz', '3n+1 問題（考拉茲／角谷／敘拉古猜想）：定義與別名、軌道與紀錄保持者、反向樹、隨機漂移模型（步數≈10.43 ln n）、為什麼這麼難、已知結果（C…'),
        ('Collatz-Connections', 'Collatz 第 3 章前半（§3.0–§3.12）：Syracuse 映射與等價陳述、2-進位／3-進位觀點、§3.0 特殊數列對照總表'),
        ('Collatz-Functions', 'Collatz 第 3 章後半（§3.13–§3.26）：與 Riemann zeta 及動力 zeta（含 ζ 零點檢查）、Dirichlet 級數…'),
        ('Game-Theory', 'Nash 均衡、囚徒困境、逆向歸納、Folk Theorem、Shapley Value、VCG 機制'),
    ]),
]

# 這個筆記庫沒有手工設計的頁面；若要沿用手工 HTML，來源放在 tools/site/<名稱>.src.html 並加進這個集合。
CUSTOM_PAGES = set()

HEAD_COMMON = (
    '<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="claude:viewport-fit-sides" content="cover">\n'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Noto+Sans+TC:wght@400;500;700&display=swap">\n'
    '<link rel="stylesheet" href="style.css">\n'
)

# CommonMark 在「粗體結尾為標點、後面緊接中文字」時不認結尾標記（GitHub 同樣如此）。
# 只處理程式碼區塊以外的行：先換成私有標記，轉換後再還原成 <strong>。
CJK_PAIR = re.compile(
    r"\*\*(?=[^\s*|　-〿＀-￯)\]])"
    r"([^*|\n]*?[　-〿＀-￯)\]」』】》”’])\*\*"
    r"(?=[一-鿿぀-ヿ])"
)


def clean_heading(t: str) -> str:
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    return re.sub(r"[`*_]", "", t).strip()


def discover(cats):
    """把 docs/ 裡沒列在 CATS 的 .md 自動放進「其他」分類。"""
    known = {s for _, items in cats for s, _ in items}
    extra = []
    for p in sorted(SRC.glob("*.md")):
        if p.stem in known:
            continue
        desc = ""
        for line in p.read_text(encoding="utf-8").split("\n")[1:]:
            line = line.strip()
            if line and not line.startswith(("#", ">", "|", "-", "`", "!")):
                desc = clean_heading(line)[:60]
                break
        extra.append((p.stem, desc))
    return cats + ([("其他", extra)] if extra else [])


def make_md() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    md.renderer.rules["table_open"] = lambda tokens, idx, options, env: '<div class="scroll"><table>\n'
    md.renderer.rules["table_close"] = lambda tokens, idx, options, env: "</table></div>\n"
    return md


class Site:
    def __init__(self, out: pathlib.Path):
        self.out = out
        self.cats = discover(CATS)
        self.order = [s for _, items in self.cats for s, _ in items]
        self.cat_of = {s: c for c, items in self.cats for s, _ in items}
        self.desc = {s: d for _, items in self.cats for s, d in items}
        self.titles = {}
        self.stats = {}
        for slug in self.order:
            text = (SRC / f"{slug}.md").read_text(encoding="utf-8")
            m = re.search(r"^# (.+)$", text, flags=re.M)
            self.titles[slug] = clean_heading(m.group(1)) if m else slug

    # ---- Markdown -> HTML ----
    def render(self, slug):
        text = (SRC / f"{slug}.md").read_text(encoding="utf-8")
        mer, maths = [], []

        def sub_mer(m):
            mer.append(m.group(1))
            return f"\n\nMERMAIDPH{len(mer) - 1}\n\n"

        text = re.sub(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", sub_mer, text, flags=re.S | re.M)

        # 數學式：程式碼區塊與行內程式碼原樣保留；$$…$$ 與 $…$ 先換成佔位字串，轉換後再還原給 MathJax。
        math_pat = re.compile(r"(^```.*?^```[ \t]*$|`[^`\n]+`)|(\$\$.+?\$\$)|(\$[^\n$]+?\$)", re.S | re.M)

        def protect(m):
            if m.group(1):
                return m.group(0)
            if m.group(2):
                maths.append(("display", m.group(2)[2:-2].strip()))
                return f"\n\nMATHPH{len(maths) - 1}X\n\n"
            maths.append(("inline", m.group(3)[1:-1]))
            return f"MATHPH{len(maths) - 1}X"

        text = math_pat.sub(protect, text)

        out_lines, in_fence = [], False
        for line in text.split("\n"):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
            out_lines.append(line if in_fence else CJK_PAIR.sub("\\1", line))
        text = "\n".join(out_lines)

        md = make_md()
        tokens = md.parse(text)
        title, toc, out_tokens, n, i = None, [], [], 0, 0
        used_ids = {}
        while i < len(tokens):
            t = tokens[i]
            if t.type == "heading_open":
                level = int(t.tag[1])
                inline = tokens[i + 1]
                # GitHub 風格的標題錨點（與 GitHub、tools/build.js 一致），讓筆記間的 X.md#錨點 連結在網頁版也能跳到對應章節。
                # h1 雖然不輸出，仍要參與重複計數，才會與 GitHub 的 -1、-2 後綴一致。
                gh_text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", inline.content)
                gh_base = re.sub(r"[^\w\- ]", "", re.sub(r"[`*]", "", gh_text).strip().lower()).replace(" ", "-")
                gh_k = used_ids.get(gh_base, 0)
                used_ids[gh_base] = gh_k + 1
                gh_id = gh_base if gh_k == 0 else f"{gh_base}-{gh_k}"
                if level == 1 and title is None:
                    title = clean_heading(inline.content)
                    i += 3  # 略過 h1 的 open / inline / close，標題改由頁首顯示
                    continue
                n += 1
                # 標題含數學式（MATHPH 佔位）時，無法算出與 GitHub 相同的錨點，退回流水號。
                sid = gh_id if gh_base and "mathph" not in gh_base else f"sec-{n}"
                t.attrSet("id", sid)
                if level in (2, 3):
                    toc.append((level, sid, clean_heading(inline.content)))
            out_tokens.append(t)
            i += 1
        body = md.renderer.render(out_tokens, md.options, {})

        for k, code in enumerate(mer):
            body = body.replace(f"<p>MERMAIDPH{k}</p>", f'<pre class="mermaid">{html.escape(code.rstrip())}</pre>')
        for k, (kind, tex) in enumerate(maths):
            esc = html.escape(tex, quote=False)
            if kind == "display":
                body = body.replace(f"<p>MATHPH{k}X</p>", f'<div class="math">$${esc}$$</div>')
            body = body.replace(f"MATHPH{k}X", f"${esc}$")
            toc = [(lvl, sid, txt.replace(f"MATHPH{k}X", f"${tex}$")) for lvl, sid, txt in toc]
        body = body.replace("", "<strong>").replace("", "</strong>")
        # 單獨一行的圖片包進可捲動容器：手機上圖保持可讀的最小寬度，超出時只在圖片區塊內捲動
        body = re.sub(r"<p>(<img [^>]*>)</p>", r'<div class="figwrap">\1</div>', body)

        def fix_link(m):
            name, frag = m.group(1), m.group(2) or ""
            return f'href="{name}.html{frag}"' if name in self.order else m.group(0)

        body = re.sub(r'href="(?:docs/)?([A-Za-z0-9._-]+)\.md(#[^"]*)?"', fix_link, body)
        return title or slug, toc, body, bool(maths), text.count("\n") + 1

    # ---- 頁面 ----
    @staticmethod
    def toc_html(toc, cls):
        items = "".join(f'<li class="l{lvl}"><a href="#{sid}">{html.escape(txt)}</a></li>' for lvl, sid, txt in toc)
        return f'<nav class="toc {cls}" aria-label="目錄"><ul>{items}</ul></nav>'

    def page(self, slug):
        title, toc, body, has_math, lines = self.render(slug)
        idx = self.order.index(slug)
        prev = self.order[idx - 1] if idx > 0 else None
        nxt = self.order[idx + 1] if idx < len(self.order) - 1 else None

        def pager_link(s, label):
            if not s:
                return "<span></span>"
            return f'<a href="{s}.html"><small>{label}</small>{html.escape(self.titles[s])}</a>'

        h2 = sum(1 for lvl, _, _ in toc if lvl == 2)
        doc = f"""<!doctype html>
<html lang="zh-Hant">
<head>
{HEAD_COMMON}<title>{html.escape(title)}</title>
</head>
<body>
<div class="topbar"><a href="index.html">← 首頁</a><a href="{GITHUB_DOCS}{slug}.md" target="_blank" rel="noopener">在 GitHub 看原始檔</a></div>
<div class="layout">
  {self.toc_html(toc, "side")}
  <main class="doc">
    <details class="toc-m"><summary>目錄（{h2} 節）</summary>{self.toc_html(toc, "mob")}</details>
    <header class="doc-head">
      <div class="kicker">{html.escape(self.cat_of[slug])}</div>
      <h1>{html.escape(title)}</h1>
      <div class="meta">{html.escape(self.desc[slug])}</div>
    </header>
    {body}
    <div class="pager">{pager_link(prev, "上一篇")}{pager_link(nxt, "下一篇")}</div>
  </main>
</div>
{SPY}
{MATH if has_math else ""}
</body>
</html>
"""
        (self.out / f"{slug}.html").write_text(doc, encoding="utf-8")
        return title, h2, lines

    def custom_page(self, slug):
        """沿用手工設計的 HTML：補上完整檔頭與返回首頁連結。"""
        src = (ASSETS / f"{slug}.src.html").read_text(encoding="utf-8")
        head, rest = src.split("<main>", 1)
        reset = (
            "<style>\n:root { padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px); color-scheme: light; }\n"
            "html { color-scheme: light; }\n.backlink { font-size: 14px; color: var(--muted); text-decoration: none; }\n"
            ".backlink:hover { color: var(--accent); }\n</style>\n"
        )
        page_html = (
            '<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            + head + reset
            + '</head>\n<body style="margin:0">\n<main>\n<a class="backlink" href="index.html">← 首頁</a>\n'
            + rest.replace("</main>", "</main>\n</body>\n</html>\n", 1)
        )
        (self.out / f"{slug}.html").write_text(page_html, encoding="utf-8")

    def index(self):
        cards = []
        for cat, items in self.cats:
            cs = []
            for slug, desc in items:
                t, h2, lines = self.stats[slug]
                cs.append(
                    f'<a class="card" href="{slug}.html"><b>{html.escape(t)}</b>'
                    f'<span>{html.escape(desc)}</span><small>{h2} 節 · {lines} 行</small></a>'
                )
            cards.append(f'<section class="cat"><h2>{html.escape(cat)}</h2><div class="grid">{"".join(cs)}</div></section>')
        idx = f"""<title>{SITE_TITLE}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Noto+Sans+TC:wght@400;500;700&display=swap">
<link rel="stylesheet" href="style.css">
<div class="hub">
  <header>
    <div class="kicker">AI-maths</div>
    <h1>{SITE_HEADING}</h1>
    <p class="lede">AI 所需數學的中文筆記集，涵蓋深度學習核心、機率統計、微積分與分析、線性代數與幾何，以及數論與計算理論，數學式與圖示多半附有程式驗證的數值例子。共 {len(self.order)} 篇，點卡片開啟。</p>
  </header>
  {"".join(cards)}
  <footer>內容來源：GitHub repo <a href="{GITHUB}" target="_blank" rel="noopener">Balagogo0514/AI-maths</a> 的 docs/。頁面為轉換版，原始 Markdown 以 repo 為準。</footer>
</div>
"""
        (self.out / "index.html").write_text(idx, encoding="utf-8")

    def build(self):
        self.out.mkdir(parents=True, exist_ok=True)
        shutil.copy(ASSETS / "style.css", self.out / "style.css")
        figures = SRC / "figures"  # 筆記內以相對路徑 figures/xxx.svg 引用的圖片
        if figures.is_dir():
            shutil.copytree(figures, self.out / "figures", dirs_exist_ok=True)
        for slug in self.order:
            if slug in CUSTOM_PAGES and (ASSETS / f"{slug}.src.html").exists():
                title, toc, _, _, lines = self.render(slug)
                self.stats[slug] = (title, sum(1 for lvl, _, _ in toc if lvl == 2), lines)
                self.custom_page(slug)
            else:
                self.stats[slug] = self.page(slug)
        self.index()
        for slug in self.order:
            p = self.out / f"{slug}.html"
            print(f"{slug:26s} {p.stat().st_size // 1024:5d} KB  {self.stats[slug][1]:3d} 節  {self.stats[slug][2]:5d} 行")
        print("OK ->", self.out)


SPY = """<script>
(function () {
  var links = [].slice.call(document.querySelectorAll('.toc a'));
  var heads = [].slice.call(document.querySelectorAll('.doc h2[id], .doc h3[id]'));
  if (!('IntersectionObserver' in window) || !heads.length) return;
  var map = {}, current = null;
  links.forEach(function (a) { var id = a.getAttribute('href').slice(1); (map[id] = map[id] || []).push(a); });
  function set(id) {
    if (current === id) return; current = id;
    links.forEach(function (a) { a.classList.remove('on'); });
    (map[id] || []).forEach(function (a) { a.classList.add('on'); });
    var box = document.querySelector('.toc.side'), el = box && box.querySelector('a.on');
    if (box && el && box.offsetParent) {
      var r = el.getBoundingClientRect(), b = box.getBoundingClientRect();
      if (r.top < b.top + 8 || r.bottom > b.bottom - 8) box.scrollTop += r.top - b.top - 60;
    }
  }
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) set(e.target.id); }); }, { rootMargin: '0px 0px -75% 0px' });
  heads.forEach(function (h) { io.observe(h); });
})();
</script>"""

MATH = """<script>
window.MathJax = { tex: { inlineMath: [['$', '$']], displayMath: [['$$', '$$']], processEscapes: true },
  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }, svg: { fontCache: 'global' } };
</script>
<script async src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.js"></script>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="docs/*.md -> 靜態網頁")
    ap.add_argument("--out", default=str(REPO / "_site"), help="輸出目錄（預設 _site/）")
    args = ap.parse_args()
    Site(pathlib.Path(args.out)).build()
