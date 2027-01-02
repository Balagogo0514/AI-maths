"""把 docs/X.md 轉成一篇自成一體的網頁（公式由瀏覽器的 MathJax 排版，SVG 直接放進頁面）。只用標準庫。

用法：python3 tools/page/build.py --index 索引頁.html [--live 線上舊版.html] [--out 輸出目錄] X [Y …]
  --index  筆記庫索引頁存下來的 HTML；從裡面讀「檔名 → 標題、網址」，把站內連結換成網頁連結。網址不寫進 repo。
           不給就保留原本的 .md 連結，標題取自檔案的第一行。
  --live   同一篇目前的線上版（一次只能轉一篇時用）：沿用它的搜尋描述，並列出「線上有、新版沒有」的行，確認沒有蓋掉內容。
輸出：<目錄>/X.html，預設 _pages/（已加入 .gitignore）。接著用 preview.js 檢查。
"""
import argparse
import difflib
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.normpath(os.path.join(HERE, "..", "..", "docs"))
# 由左往右掃，先遇到誰就算誰：程式碼區塊、GitHub 專用的公式寫法 $`…`$、行內程式碼
CODE = re.compile(r"```.*?```|\$`([^`\n]+)`\$|`[^`\n]+`", re.S)
SEARCH = re.compile(r'<meta name="claude:search" content="([^"]*)">')


def read_index(path):
    """索引頁裡每一筆是 ["X.md","標題","描述","網址"]。"""
    row = re.compile(r'^\s*(\["[\w-]+\.md",.*\]),?\s*$', re.M)
    return {r[0]: (r[1], r[3] if len(r) > 3 else "") for r in (json.loads(m) for m in row.findall(open(path, encoding="utf8").read()))}


def source(name, pages):
    """Markdown → 頁面用的 Markdown 與圖。"""
    text = open(os.path.join(DOCS, name + ".md"), encoding="utf8").read()
    figs = []

    def figure(m):
        path = os.path.join(DOCS, m[2])
        figs.append({"alt": m[1], "svg": open(path, encoding="utf8").read()})
        return f"SVGFIGURE{len(figs) - 1}"

    def link(m):
        url = pages.get(m[1], ("", ""))[1]
        return f"]({url}{m[2] or ''})" if url else m[0]

    text = re.sub(r"!\[([^\n]*?)\]\((figures/[^)\s]+\.svg)\)", figure, text)
    text = re.sub(r"\]\((?:\./)?([\w-]+\.md)(#[^)]*)?\)", link, text)
    hold = []
    text = CODE.sub(lambda m: f"${m[1]}$" if m[1] else (hold.append(m[0]), f"\0{len(hold) - 1}\0")[1], text)
    text = re.sub(r"<i>(.*?)</i>", r"*\1*", text)  # 頁面的解析器不收 HTML
    text = re.sub("\0(\\d+)\0", lambda m: hold[int(m[1])], text)
    return text.replace("</script>", "<\\/script>"), figs


def build(name, pages, old=""):
    text, figs = source(name, pages)
    title = pages.get(name + ".md", ("",))[0] or re.sub(r"[（(].*", "", text.split("\n", 1)[0].lstrip("# ")).strip()
    found = SEARCH.search(old)
    data = {"TITLE": html.escape(title, False), "SEARCH": found[1] if found else html.escape(title) + "。", "FILE": name + ".md", "SOURCE": text.rstrip("\n"),
            "FIGURES": json.dumps(figs, ensure_ascii=False).replace("</", "<\\/")}
    page = open(os.path.join(HERE, "template.html"), encoding="utf8").read()
    return re.sub(r"\{\{(TITLE|SEARCH|FILE|SOURCE|FIGURES)\}\}", lambda m: data[m[1]], page)


def body(page):
    """頁面裡的 Markdown；圖換成說明文字，編號改變就不會被當成差異。"""
    alts = [f["alt"] for f in json.JSONDecoder().raw_decode(page.split("window._svgFigures=", 1)[1])[0]] if "window._svgFigures=" in page else []
    text = page.split('id="src">', 1)[1].split("</script>", 1)[0]
    return re.sub(r"SVGFIGURE(\d+)", lambda m: "圖：" + alts[int(m[1])], text).strip().split("\n")


def removed(old, new):
    return [x[2:] for x in difflib.ndiff(body(old), body(new)) if x[:2] == "- " and x[2:].strip()] if old != new else []


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="+")
    ap.add_argument("--index")
    ap.add_argument("--live")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "_pages"))
    a = ap.parse_args()
    if a.live and len(a.names) > 1:
        ap.error("--live 一次只能配一篇")
    pages = read_index(a.index) if a.index else {}
    old = open(a.live, encoding="utf8").read() if a.live else ""
    os.makedirs(a.out, exist_ok=True)
    for name in a.names:
        name = re.sub(r"\.md$", "", os.path.basename(name))
        page = build(name, pages, old)
        path = os.path.join(a.out, name + ".html")
        open(path, "w", encoding="utf8").write(page)
        left = sorted(set(re.findall(r"\]\(([\w-]+\.md)", page)))
        print(path, len(page), "沒有網址的連結：" + "、".join(left) if left else "")
        if old:
            gone = removed(old, page)
            print(f"  線上有、新版沒有的行：{len(gone)}")
            for g in gone:
                print("   ", g[:200])
