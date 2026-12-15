# tools/：把 docs/ 轉成網頁

`build_site.py` 把 `docs/*.md` 轉成共用樣式的靜態網頁：一個首頁索引加每篇一頁，含章節目錄導覽、深淺色主題與手機版面。與 [AI-models](https://github.com/Balagogo0514/AI-models) 筆記庫使用同一套做法，差別在於這裡的筆記大量使用數學式，所以數學式改由 MathJax 渲染。

## 使用

```bash
python3 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build_site.py            # 輸出到 _site/
.venv/bin/python tools/build_site.py --out /tmp/site   # 指定輸出目錄
```

輸出是純靜態檔案（`index.html`、每篇的 `.html`、`style.css`、`figures/`），可直接用瀏覽器開 `_site/index.html`，或放到任何靜態網站主機。`_site/` 與 `.venv/` 已加入 `.gitignore`，不會被提交。

## 目錄

| 檔案 | 說明 |
|---|---|
| `build_site.py` | 轉換腳本（Python） |
| `requirements.txt` | 依賴（`markdown-it-py`，CommonMark 規則，與 GitHub 的巢狀清單判定一致） |
| `site/style.css` | 共用樣式，色彩全用 token，淺色／深色各一組 |
| `build.js` | 另一個舊腳本（Node），把單一篇筆記轉成自成一體的單頁 HTML，用於發佈成 Artifact；與 `build_site.py` 互不相干 |

## 新增文件

把 `.md` 放進 `docs/`，重跑腳本即可。沒有列在 `build_site.py` 的 `CATS` 裡的文件，會自動放進首頁的「其他」分類，說明取自檔案開頭的第一段文字。想放進特定分類或自訂一句話說明，編輯 `CATS`；分類與 `README.md` 的分類相同。

## 轉換細節

- 標題（`#`）改由頁首顯示，內文從第一個 `##` 開始；`##`、`###` 組成目錄。
- 表格包在可橫向捲動的容器裡，手機上不會撐寬頁面。
- ` ```mermaid ` 區塊輸出為 `<pre class="mermaid">`，由支援 Mermaid 的檢視環境渲染；不支援時顯示為原始碼文字。
- **數學式**：`$…$`（行內）與 `$$…$$`（獨立一段）先換成佔位字串，避免 Markdown 把 `_`、`*` 當成強調符號，轉換後再還原，由頁面載入的 MathJax 3（cdnjs 上的 `tex-svg.js`）渲染。程式碼區塊與行內程式碼裡的 `$` 不當作數學式。載入失敗時顯示原始 LaTeX。
- 「粗體結尾為標點、後面緊接中文字」時，CommonMark（含 GitHub）不認結尾的 `**`，會把星號原樣露出來；本腳本在轉換前處理這種情況，頁面上會顯示成正確的粗體。
- 文件之間的相對連結（`X.md`）會轉成 `X.html`。
- 標題的 `id` 用 GitHub 風格的 slug（小寫、去掉標點、空格改 `-`、重複時加 `-1`、`-2`），與 GitHub 上的錨點一致，所以 `X.md#錨點` 轉成 `X.html#錨點` 後可跳到對應章節；標題含數學式時無法算出相同的錨點，退回 `sec-N` 流水號。
- 圖片放在 `docs/figures/`，筆記內以 `figures/xxx.svg` 相對路徑引用；建置時整個資料夾會複製到輸出的 `figures/`。

## 筆記間的參考寫法

筆記提到另一份筆記時，**一律用可點的連結**，不要只寫反引號文字：

- 有章節號：`` [`Fractal.md` §8.6](Fractal.md#86-標題的-slug) ``；沒有章節號就連到檔案本身：`` [`Fractal.md`](Fractal.md) ``。連結文字保留原本的檔名與章節號。
- **章節號要先對上目標檔裡真的存在的標題**（例如 `## 8.` 或 `### 8.6`），再用該標題算錨點。
- **錨點**用 GitHub 的標題 slug：轉小寫、去掉標點（保留中文、英數、`-`、`_`）、空格改 `-`；同一頁有重複標題時第二個起加 `-1`、`-2`。標題含 `$…$` 數學式或行內程式碼時，錨點可能與 GitHub 不同，改連到檔案本身、不加錨點。
- **檢查方法**：用 npm 的 `github-slugger` 重算每個標題的錨點，確認所有 `](X.md#…)` 的目標檔存在、錨點找得到；另外確認「把連結拿掉後的文字」與改動前完全相同（只包連結，不改內容）。
- 同一份筆記內的章節參考（例如「見 §6.5」）不要求加連結。
- 若把某份筆記另外發布成獨立網頁（`tools/build.js`），`.md` 連結**不會自動改寫**，在其他網址下點了會失效，發布前要改成該頁面的網址；這張對應表不放進倉庫。

## 注意事項

- **頁面是轉換版**，原始 Markdown 以 repo 為準。
- 網頁載入 Google Fonts（Noto Sans TC、JetBrains Mono）與 cdnjs 上的 MathJax；離線時退回系統字型，數學式顯示為原始 LaTeX。
- 我在建置環境裡驗證了頁面結構（48 篇都產生、沒有殘留佔位字串、章節數與 Markdown 的 `##` 數一致），但那個環境連不上 cdnjs，所以 MathJax 在瀏覽器裡實際渲染的結果沒有在那裡親眼確認。
