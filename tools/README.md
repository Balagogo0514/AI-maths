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
| `page/` | 把一篇筆記轉成自成一體的單頁網頁並檢查，用於更新 Artifact（見下方「單頁網頁」） |
| `figs/` | 畫圖的腳本：`crypto.py` 畫密碼學的 6 張，`pqc.py` 畫後量子遷移、混合式金鑰交換、RSA 改 ECC、混合式簽章、後量子憑證、密碼敏捷性、硬體安全模組、信封加密、金鑰管理服務、機密管理服務、零信任架構、通行金鑰、數位憑證、TLS 1.3 交握的 15 張（見下方「畫新圖」） |
| `build.js` | 已由 `page/build.py` 取代；另一個舊腳本（Node），把單一篇筆記轉成自成一體的單頁 HTML，用於發佈成 Artifact；與 `build_site.py` 互不相干 |

## 單頁網頁（tools/page/）

```bash
python3 tools/page/build.py --index 索引頁.html docs/*.md                      # 輸出到 _pages/，全部約 0.3 秒
python3 tools/page/build.py --index 索引頁.html --live 線上舊版.html NP         # 只轉一篇，並列出線上有、新版沒有的行
NODE_PATH=$(npm root -g) node tools/page/preview.js _pages/*.html              # 檢查，79 篇約 35 秒
NODE_PATH=$(npm root -g) node tools/page/preview.js _pages/NP.html --shot np.png --at 基本定義  # 截圖，捲到標題含「基本定義」的小節
```

| 檔案 | 作用 |
|---|---|
| `page/build.py` | 圖直接放進頁面、站內的 `X.md#錨點` 換成網頁連結、`` $`…`$ `` 換回一般公式。只用標準庫 |
| `page/template.html` | 頁面外框：樣式、深淺色、在瀏覽器排版公式的程式 |
| `page/preview.js` | 開瀏覽器檢查公式失敗數、圖數、漏出的 `**` 或佔位字、頁內錨點、手機寬度會不會左右捲動。需要全域 playwright 與 `tools/check` 的 npm 依賴 |

- **網頁的網址不存在這個公開的 repo**。`--index` 要給筆記庫索引頁存下來的 HTML，腳本從裡面讀出每篇的標題與網址；不給的話，站內連結維持 `.md`。
- 更新線上網頁前一定要加 `--live`：沿用原本的搜尋描述，並確認列出來的行都是這次故意改掉的。上傳本身不在腳本裡。

## 畫新圖（tools/figlib.py、tools/figs/）

`tools/figs/crypto.py` 畫密碼學筆記的 6 張圖，也是新圖的範例。新圖的原則：一張圖一個重點、字級 14 以上、少字。先用 `FIG_OUT=/tmp/x` 輸出到別處看過，再寫進 `docs/figures/`。

這支腳本是事後重寫的：3 張與已提交的圖逐像素相同，另外 3 張（`ecc-forms`、`grp-shor-estimates`、`grp-shor-vs-grover`）只差座標捨入、曲線取樣點數、標題字級，內容一致，所以沒有覆蓋已提交的圖。更早的圖沒有畫圖腳本，只有 `tools/basics/` 等處重算數字的腳本。

## 發佈前檢查（tools/check/）

新增或修改筆記後，先跑一次：

```bash
bash tools/check/run.sh        # 第一次會自動 npm install
```

| 檔案 | 作用 |
|---|---|
| `check/math.js` | 用 MathJax 逐條渲染所有 `$…$`、`$$…$$`，印出失敗的公式；`node tools/check/math.js docs/X.md` 只查單一檔案 |
| `check/math4.mjs` | 用 GitHub 採用的 MathJax 4 再渲染一次。第 4 版把 `\text{}` 裡的 `#`、`&`、`_`、`^` 當錯誤，`%` 當註解（百分號會悄悄消失），第 3 版不會，所以兩版都要查 |
| `check/links.mjs` | 檢查所有站內連結 `](X.md#錨點)`：目標檔存在、錨點用 `github-slugger` 重算後也存在 |
| `check/linkify.py` | 把文字參考 `` `X.md` §N.M `` 轉成可點連結；不加參數是乾跑（理想結果為「改動檔案 {}」），加 `apply` 才寫回；內建「移除連結後文字必須完全相同」的安全檢查 |
| `check/ghmath.py` | 檢查公式在 GitHub 上會不會走樣，`--fix` 直接改寫，`--live` 在推送後抓 GitHub 的實際輸出逐條比對。GitHub 會先把公式當 Markdown 處理：反斜線加標點（`\,`、`\{`、`\\` 等）會被吃掉、`*` 會變斜體、`*圖：…*` 裡的公式不會被認出來。規則列在檔案開頭 |
| `check/lint.py` | 檢查 GitHub 上容易渲染失敗的寫法：`\operatorname`、`\text{}` 內有中文（僅提示）、非 ASCII 字元後緊接 `$`、獨立公式行首為 `=`/`+`/`-`、表格被切斷或格數不符，以及 SVG 是否為合法 XML；`python3 tools/check/lint.py docs/X.md` 只查該筆記與它引用的圖，新筆記應為 0 |
| `check/blocks.py` | 用 GitHub 的 Markdown 解析器 cmark-gfm（`pip install cmarkgfm`）檢查每個 `$$` 獨立公式是否整段留在同一個段落或清單項目裡，沒有被切成標題、清單、引用；只驗證區塊結構，不含之後的數學式渲染 |
| `check/shot.js` | 把 SVG 截成 PNG 目視檢查（需全域 playwright：`NODE_PATH=$(npm root -g) node tools/check/shot.js <絕對路徑.svg> out.png 840 <高>`） |
| `figlib.py` | 圖示函式庫（寬 820 的垂直堆疊 SVG：`F`、`Plot`、色彩常數）；在產生腳本裡 `from figlib import *`（需 numpy），輸出到 `docs/figures/` |

`run.sh` 的結果：MathJax 與連結任何一項失敗就以非 0 結束；`lint.py` 在全庫模式只列統計。截至 2026-12，全庫 `lint.py` 為 0 個問題，新筆記請單獨跑 `lint.py docs/X.md`，應維持 0。幾件相關問題的處理結果：

- **6 張 SVG 不是合法 XML**（文字裡的裸 `&`、`<`，與重複的 `font-family` 屬性）：已修好，現在全部合法。
- **獨立公式行首為 `=`/`+`/`-`**：用 cmark-gfm 驗證，1222 個 `$$` 區塊沒有任何一個被切開，是誤報；`lint.py` 現在只檢查真正會中斷段落的寫法（整行只有 `=` 或 `-`、以「- 」「+ 」開頭等），全庫 0 處。
- **表格被切斷**：在表格中間插入空行或文字，後面的列會掉到表外，其他檢查都抓不到，所以由 `lint.py` 檢查；連同文字緊貼表格、格數不符一起查，全庫模式也會印出檔名與行號。
- **`\text{中文}`**（約 148 處）：用 mathjax-full 以 SVG 輸出實測，`\sqrt{\text{最大質因數}}`、`\underbrace{x+y}_{\text{總和}}` 等都能正常渲染並顯示中文（本站與 Artifact 用的就是這個引擎）；GitHub 上是否有問題沒有辦法在這裡驗證，所以只當「提示」、不批次修改。

`node_modules/` 不提交（已在 `.gitignore`）。


### 四色定理的檢查程式（tools/fourcolor/）

重現圖論 [§5.1](../docs/Graph-Theory.md#51-brooks-定理部分已驗證)、[§5.2](../docs/Graph-Theory.md#52-邊著色與-vizing-定理部分已驗證)、[§5.3](../docs/Graph-Theory.md#53-kőnig-定理部分已驗證)、[§5.4](../docs/Graph-Theory.md#54-galvin-定理清單邊著色部分已驗證)、[§5.5](../docs/Graph-Theory.md#55-birkhoffvon-neumann-定理雙隨機矩陣部分已驗證)、[§8.8](../docs/Graph-Theory.md#88-曲面上的嵌入)、[§8.9](../docs/Graph-Theory.md#89-證明的骨架部分已驗證)、[§8.12](../docs/Graph-Theory.md#812-證明的歷史記憶)、[§8.13](../docs/Graph-Theory.md#813-六色與五色部分已驗證) 與 [§8.14](../docs/Graph-Theory.md#814-複雜度部分已驗證) 的數字：633 種可約構形的獨立核對、放電規則的實測、五色定理、5 色清單定理、平面圖 3 著色、Grötzsch 定理、Kostochka–Yancey 定理、曲面著色、Brooks 定理、Vizing 定理、Tait 等價、Kőnig 定理、Galvin 定理與 Birkhoff–von Neumann 定理的實測。

```bash
apt-get install coq libcoq-mathcomp-ssreflect libcoq-mathcomp   # Ubuntu 24.04：Coq 8.18、MathComp 2.1
bash tools/fourcolor/run.sh                                     # 4 核心約 4–5 分鐘
```

最後逐項和筆記的數字比對，全部相符才以 0 結束。中間檔放在系統暫存目錄（可用環境變數 `WORK` 指定），不寫進 repo。`small.py`、`five.py`、`listcolor.py`、`threecolor.py`、`grotzsch.py`、`potential.py`、`surface.py`、`brooks.py`、`vizing.py`、`tait.py`、`konig.py`、`galvin.py` 與 `birkhoff.py` 不需要 Coq，可以單獨執行。

| 檔案 | 作用 |
|---|---|
| `run.sh` | 依序執行全部步驟 |
| `small.py` | 4 度頂點、5 度頂點、Birkhoff 鑽石的可約性 |
| `five.py` | 五色定理的證明寫成演算法：4,500 張隨機三角剖分，加上不要求平面的對照組；數字不符就回報失敗 |
| `listcolor.py` | 5 色清單定理的歸納證明寫成演算法：3,000 張隨機三角剖分；另造 98 個頂點的平面圖，驗證 4 色清單不夠；數字不符就回報失敗 |
| `threecolor.py` | 平面圖的 3 著色：305 種小三角剖分、8,845 張三角形很少的平面圖、13 個頂點的交叉零件；內含小型 SAT 求解器；數字不符就回報失敗 |
| `grotzsch.py` | Grötzsch 定理短證明的逐步實測：4-臨界圖的邊數下界、合併 4 邊形面的對角兩點、Grötzsch 圖的對照；用到 `threecolor.py` 的求解器；數字不符就回報失敗 |
| `potential.py` | Kostochka–Yancey 定理的抽查：Ore 合成、達到下界的圖、位能差距、推導的每一步；用到 `threecolor.py` 的求解器；數字不符就回報失敗 |
| `surface.py` | 曲面著色：Heawood 公式的算術檢查、 $K_6$ 與 $K_7$ 的所有三角形畫法、40,000 張環面三角剖分的色數；用到 `threecolor.py` 的求解器；數字不符就回報失敗 |
| `brooks.py` | Brooks 定理：7 個頂點以下的連通圖全部檢查、證明寫成的演算法、照論證找兩個同色鄰居、 $\Delta=8$ 的例子；用到 `threecolor.py` 的求解器；數字不符就回報失敗 |
| `vizing.py` | Vizing 定理：證明寫成的演算法（每一步都檢查）、2 到 7 個頂點的連通圖的第一類與第二類、完全圖與 Petersen 圖；用到 `threecolor.py` 的求解器；數字不符就回報失敗 |
| `tait.py` | Tait 等價：平面與環面三角剖分的區域 4 著色與邊 3 著色分開窮舉再比對、 $K_7$ 環面圖、有橋的圖；數字不符就回報失敗 |
| `konig.py` | Kőnig 定理：二分圖的邊著色、照證明造出最小覆蓋再和窮舉比對、非二分圖對照、拉丁方陣個數；數字不符就回報失敗 |
| `galvin.py` | Galvin 定理：偏好加穩定配對的清單邊著色（每一步都檢查）、 $K_{3,3}$ 的所有 4 選 3 清單、隨機清單、隨便挑的失敗率對照；數字不符就回報失敗 |
| `birkhoff.py` | Birkhoff–von Neumann 定理：把雙隨機矩陣拆成排列矩陣（精確計算、逐步檢查）、分配問題、Sinkhorn 正規化；不依賴其他檔案；數字不符就回報失敗 |
| `tri.py` | 產生隨機三角剖分（`discharge.py` 與 `five.py`、`listcolor.py`、`threecolor.py`、`grotzsch.py` 共用），以及翻邊（`surface.py` 與 `tait.py` 也用） |
| `extract.v` | 從 Coq 印出 71 個放電規則、633 種構形與收縮邊 |
| `decode.py` | 把建構指令還原成圖，並核對邊數、外圈與內部度數 |
| `reduce.cpp` | 可約性檢查器（D 可約、C 可約的顏色條件） |
| `discharge.py` | 在隨機三角剖分上搬電荷，找附近的構形；種子與張數固定，數字可重現 |
| `report.py` | 產生對照組、彙整並比對 |

- 構形與規則的資料來自 [math-comp/fourcolor](https://github.com/math-comp/fourcolor) v1.3.1（CeCILL-B 授權），執行時才下載並核對 commit，**不收錄在這個 repo**。
- 這些程式是佐證，不是證明：放電、五色、5 色清單、3 著色、Grötzsch 定理、位能法、曲面著色、Brooks 定理、Vizing 定理、Tait 等價、Kőnig 定理、Galvin 定理與 Birkhoff–von Neumann 定理只在小例子或抽樣的圖上測；可約性沒有檢查收縮的幾何條件。完整的證明要編譯整份 Coq 原始碼（`make`，3 個核心約 10.5 分鐘）。

### 最佳傳輸的檢查程式（tools/transport/）

`python3 tools/transport/ot_figs.py` 重算 [最佳傳輸與 Sinkhorn](../docs/Optimal-Transport.md) 後來新增六張圖的數字：三種距離的比較、一維配對、Sinkhorn 的第一輪、收斂、ε 的取捨、WGAN 的 h。只用標準庫，約 2 秒。

`python3 tools/transport/sinkhorn.py` 重現 [最佳傳輸與 Sinkhorn](../docs/Optimal-Transport.md) 標「已驗證」的實測：收斂的等式與收縮上限、熵的強度與多花的成本、softmax 的最佳性、60 層混合矩陣相乘、一維依序配對。

`python3 tools/transport/dual.py` 重現同一篇 §6.1 對偶問題的實測：最佳值相等、Sinkhorn 輪流調價與下界、下界與運送成本夾住最低成本、一維的 $h$ 函數；用到 `sinkhorn.py`。

這兩支都只用標準庫，各約 1 秒。

`python3 tools/transport/flow.py` 重現 [流匹配](../docs/Flow-Matching.md) 的實測：平均速度的公式、步數與誤差、流的配對和最佳傳輸比較、每批先配對的效果、reflow、速度與 score 的換算。需要 `pip install numpy scipy`，約 7 秒。

`python3 tools/transport/onestep.py` 重現同一篇 §5.1 一步生成的實測：Consistency 與 MeanFlow 的等式、訓練切段數與誤差、限制斜率的後果；用到 `flow.py`，約 3 秒。

`python3 tools/transport/guidance.py` 重現同一篇 §6.1 引導生成的實測：變準與變窄、和加強版分布的比較、引導的時段、速度外推等於 score 外推。只需要 numpy，約 10 秒。

五支程式遇到數字不符，都以非 0 結束。

### 基礎筆記的查核程式（tools/basics/）

`python3 tools/basics/check.py` 重算 [奇異值分解](../docs/SVD.md)、[貝式定理](../docs/Bayes.md)、[熵](../docs/Entropy.md)、[資訊論](../docs/Information-Theory.md) 標「已驗證」的敘述：低秩近似與條件數、罕見疾病與重複特徵、分組公理、互資訊與 Huffman 碼長、兩種 KL 的擬合。只需要 numpy，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/check2.py` 重算 [梯度下降](../docs/Gradient-Descent.md)、[損失函數](../docs/Loss-Function.md)、[矩陣](../docs/Matrix.md) 標「已驗證」的敘述：學習率上限、Adam 與權重衰減、96 層殘差的梯度大小、重複 softmax 的損失下限、行列式與條件數、換列的必要。同樣只需要 numpy，約 2 秒；數字不符以非 0 結束。

`python3 tools/basics/check3.py` 重算 [三角函數](../docs/Trigonometric-Functions.md)、[歐拉恆等式](../docs/Euler-Identity.md) 標「已驗證」的敘述：全部公式、角度制的極限、環狀編碼、Fourier 特徵的小網路、級數與極限的收斂。只需要 numpy，約 5 秒；數字不符以非 0 結束。

`python3 tools/basics/check4.py` 重算 [泰勒展開](../docs/Taylor.md)、[對數](../docs/Logarithm.md)、[鏈式法則](../docs/Chain-Rule.md)、[柯西方程](../docs/Cauchy-Equation.md) 標「已驗證」的敘述：餘項上界、收斂範圍外的誤差、相消誤差、對數公式、多路徑相加、Q(√2) 上的病態解、主值。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/check5.py` 重算 [NP 問題](../docs/NP.md)、[賽局理論](../docs/Game-Theory.md)、[滲流](../docs/Percolation.md)、[黎曼幾何](../docs/Riemannian-Geometry.md) 標「已驗證」的敘述：真值表、歸約、剪刀石頭布的學習、GSP 反例、貫通機率與分形維數的模擬、重整化固定點、SIR、球面測地線與曲率。需要 numpy、scipy，約 7 秒；數字不符以非 0 結束。

`python3 tools/basics/check6.py` 重算 [調和分析](../docs/Harmonic-Analysis.md)、[波茲曼方程](../docs/Boltzmann-Equation.md)、[Chain-of-Thought](../docs/Chain-of-Thought.md)、[擴散模型](../docs/Diffusion-Model.md) 標「已驗證」的敘述：取樣定理、循環卷積、球諧函數、有限平面的掛谷集、頻率偏好（小型網路訓練）、H 定理與倒放碰撞、多數投票、噪聲排程、取樣步數、CFG。需要 numpy、scipy，約 20 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/check7.py` 重算 [深度學習演化史](../docs/Deep-Learning-History.md)與群論四篇（[群論](../docs/Group-Theory.md)、[環、域、模](../docs/Ring-Field-Module.md)、[伽羅瓦理論](../docs/Galois-Theory.md)、[統一範例](../docs/Algebra-Examples.md)）標「已驗證」的敘述：感知機與 XOR、殘差與 RNN 的梯度大小、注意力的等變性、參數與記憶體的算術、Chinchilla 公式的最低點、小群的子群與共軛類、多項式模質數的分解型、判別式、Burnside 計數、卷積與群卷積的等變誤差。需要 numpy、sympy，約 3 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/check8.py` 重算 [黎曼猜想](../docs/Riemann-Hypothesis.md) 的零點、函數方程、Robin／Mertens／Schoenfeld 的有限範圍檢查，以及 [KV Cache](../docs/KV-Cache.md) §13、§14.2、§16 的點積變異數、RoPE 與記憶體算術。需要 numpy、mpmath，約 3 秒；數字不符以非 0 結束。

`python3 tools/basics/riemann.py` 重算 [黎曼猜想](../docs/Riemann-Hypothesis.md) 四張圖的數字：前三個零點高度的 ζ、質數計數到 10⁸ 的誤差、零點的波、Robin 比值、高度 10,000 以內 10,142 個零點的間距。需要 numpy、mpmath，約 7 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/real_analysis.py`、`hilbert.py`、`brownian.py`（同一資料夾）分別重算 [實變函數](../docs/Real-Analysis.md)、[希爾伯特空間](../docs/Hilbert-Space.md)、[布朗運動](../docs/Brownian-Motion.md) 標「已驗證」的數字。需要 numpy、sympy、scipy，各約 2、3、15 秒。

`python3 tools/crypto/ecc.py`、`groups.py`、`cycles.py`、`factoring.py`（同一資料夾，共用 `lib.py`）分別重算 [橢圓曲線密碼學](../docs/Elliptic-Curve-Cryptography.md)、[群論與密碼學](../docs/Group-Theory-Cryptography.md)、[判圈演算法](../docs/Cycle-Detection.md)、[整數分解演算法](../docs/Factoring-Algorithms.md) 的數字，全是小規模的例子。各約 2 到 20 秒；`groups.py` 需要 numpy，其餘只用標準庫。隨機實驗換一批樣本重做，組數比筆記少，只看是否相近；耗時沒有收。

`python3 tools/basics/vector_calc.py` 重算 [向量微積分](../docs/Vector-Calculus.md) 的數字：最陡方向、散度與旋度、兩個積分定理、有洞的反例、Helmholtz 分解、Maxwell 方程（點電荷、電磁波、Yee 格子）、球座標與圓柱座標公式、球面取點、格子版外微分與數洞、排名分解、對抗更新、跡的隨機估計。只需要 numpy，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/pde_basic.py` 重算 [偏微分方程 §1.3、§4.5](../docs/PDE.md#13-laplacian-算子) 的數字：二階導數是鄰居平均減自己、熱方程實際倒推一次。只需要 numpy，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/pde_ai.py` 重算 [偏微分方程 §6.1、§6.4、§7](../docs/PDE.md#6-pde-與深度學習) 的數字：隨機與確定兩種擴散的分布相同、起點誤差的影響、圖上取平均的過平滑、高維抽樣求解。只需要 numpy，約 10 秒；不符時以非 0 結束。

`python3 tools/basics/gp.py` 重算 [多維高斯與高斯過程](../docs/Gaussian-Process.md) 的數字：馬氏距離、條件分布、高斯過程的預測與涵蓋率、邊際概似、與卡爾曼濾波和寬網路的對照、貝氏最佳化、失靈的情形。需要 numpy、scipy，約 7 秒；不符時以非 0 結束。

`python3 tools/basics/cot_figs.py` 重算 [Chain-of-Thought](../docs/Chain-of-Thought.md) 後來新增圖的數字：照表連查、24 點的窮舉、水池、逐步出錯與檢查、只看答案的強化學習。只用標準庫，約 1 秒，沒有用到真實的語言模型。

`python3 tools/basics/harm_figs.py` 重算 [調和分析](../docs/Harmonic-Analysis.md) 後來新增六張圖的數字：FFT 的乘法次數、不確定性、混疊、圖的頻率與 GCN、DCT 壓縮、有限平面的掛谷集。需要 numpy，約 1 秒。

`python3 tools/basics/gauss_figs.py` 重算 [高斯分布](../docs/Gaussian-distribution.md) 後來新增六張圖的數字：極座標的圓環、標準化、變異數的來源、罕見程度與厚尾、相加與換單位、什麼時候不是鐘形。需要 numpy，約 1 秒。

`python3 tools/basics/markov_figs.py` 重算 [馬可夫鏈](../docs/Markov-Chain.md) 後來新增六張圖的數字：走向平穩分布、不會穩定的鏈、狀態定義不夠好、心情 HMM、Forward、Baum–Welch。需要 numpy，約 4 秒。

`python3 tools/basics/comb_figs.py` 重算 [組合數學](../docs/Combinatorics.md) 後來新增六張圖的數字：走格子、容斥的加減、括號的反射、整除的 6 串、生日的 253 對、六人必有同色三角形。只用標準庫，約 1 秒。

`python3 tools/basics/lap_figs.py` 重算 [Laplace 變換](../docs/Laplace-Transform.md) 後來新增六張圖的數字：衰減因子、沿直線看 |F|、阻尼與極點、解微分方程的路線、卷積、Bromwich 積分。需要 numpy，約 2 秒。

`python3 tools/basics/svd_figs.py` 重算 [奇異值分解](../docs/SVD.md) 新圖中的數字：各方向的拉伸倍率、字母 T 的兩層、條件數與嶺迴歸、SVD 與法方程的誤差、PCA、LSA 小例子。需要 numpy，約 2 秒。

`python3 tools/basics/bpcr_figs.py` 重算 [反向傳播與鏈式法則](../docs/Backpropagation-Chain-Rule.md) 新圖中的數字：數值微分的步子、殘差塊的路徑、前向與反向的乘法次數、checkpointing、初始化大小、四捨五入的零梯度。需要 numpy，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/boltz_figs.py` 重算 [波茲曼方程](../docs/Boltzmann-Equation.md) 新圖中的數字：速度矩、相空間的面積、一次碰撞的守恆量、氣體分子的速率、BGK 的弛豫、Knudsen 數、三個神經元的波茲曼機、模擬退火的成功率。只用 Python 標準庫，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/info_figs.py` 重算 [資訊論](../docs/Information-Theory.md) 新圖中的數字：三種分布的微分熵、看天空猜下雨、相關係數 0 的互資訊、一手傳一手、用錯的碼、Huffman 樹與分組、重複傳送的錯誤率。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/riemann_figs.py` 重算 [黎曼幾何](../docs/Riemannian-Geometry.md) 新圖中的數字：切平面的誤差、經度 10 度的實際長度、極座標的測地線、三種三角形、並排的測地線、繞緯線的轉角、雙曲半平面、常態分布的 KL、時空度量。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/chain_figs.py` 重算 [鏈式法則](../docs/Chain-Rule.md) 新圖中的數字：齒輪的圈數、割線的倍率、Δg=0 的點、剝兩層的例子、二階導數漏項、倍率連乘 50 層、代回微分方程。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/bayes_figs.py` 重算 [貝式定理](../docs/Bayes.md) 新圖中的數字：垃圾郵件的面積、三類別的正規化、10 萬人檢查、盛行率、灑水器、走廊機器人、兩種先驗、重複特徵。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/algebra_figs.py` 重算 [代數統一範例](../docs/Algebra-Examples.md) 新圖中的內容：Z[√2] 的單位、100 以內質數的三種命運、理想的格子、F₉ 的乘法與立方、Z₁₂ 的餘數表與乘法表、2 的次方除以 13 的餘數。只用 Python 標準庫，不到 1 秒；結果不符以非 0 結束。

`python3 tools/basics/galois_figs.py` 重算 [伽羅瓦理論](../docs/Galois-Theory.md) 新圖中的內容：S₃ 的子群、x³−3x+1 的根輪一圈、可作圖的正多邊形、A₅ 的共軛類、兩個五次方程的根、卡爾達諾公式的例子。只用 Python 標準庫，不到 1 秒；結果不符以非 0 結束。

`python3 tools/basics/group_figs.py` 重算 [群論](../docs/Group-Theory.md) 新圖中的內容：正三角形的六個動作與乘法表、左右陪集、A₄ 沒有 6 階子群、除以 4 的同態、輪換的階、項鍊計數、S₃ 到 S₅ 的換位子群。全部用小群窮舉，只用 Python 標準庫，不到 1 秒；結果不符以非 0 結束。

`python3 tools/basics/cauchy.py` 重算 [柯西方程](../docs/Cauchy-Equation.md) 新圖中的數字：有理點的個數與空隙、輸入變小而輸出變大的例子、四種方程、解不唯一的初值問題、主值與挖法的關係。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/np_figs.py` 重算 [NP 問題](../docs/NP.md) 新圖中的數字：真值表、最小頂點覆蓋、環路數、子集和的表格、隨機 3-SAT 的難易與有解比例、多試幾次的成功率。只用 Python 標準庫，4 核心約 10 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/logs.py` 重算 [對數](../docs/Logarithm.md) 新圖中的數字：換底的倍數、刪半次數、1/x 的面積、x = 1 的斜率、連乘何時變成 0、兩種常見錯誤。只用 Python 標準庫，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/entropy.py` 重算 [熵](../docs/Entropy.md) 新圖中的數字：自資訊與分組公理、決策樹的資訊增益與增益率、熵獎勵的小遊戲、低熵但答錯的損失、困惑度、最大熵骰子。只需要 numpy，約 7 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/activations.py` 重算 [激活函數](../docs/Activation-Function.md) 新圖中的數字：XOR 與 ReLU 折線、負半軸的斜率、20 層的梯度大小、Dead ReLU 的兩個小實驗、sigmoid 與 softmax 的對照。只需要 numpy，約 8 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/losses.py` 重算 [損失函數](../docs/Loss-Function.md) 圖中的數字：離群值對最佳猜測的影響、交叉熵與 MSE 的梯度和步數、溢位門檻、Focal Loss 的占比、交叉熵拆成熵加 KL、label smoothing 的最低點、損失與準確率不一致的例子。只需要 numpy，不到 1 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/series.py` 重算 [泰勒展開](../docs/Taylor.md) 與 [傅立葉級數](../docs/Fourier-Series.md) 圖中的數字：各階誤差與拉格朗日上限、 $e^{-20}$ 的捨入誤差、正交性、Gibbs 過衝、能量占比、Dirichlet kernel。只需要 numpy，約 1 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/convex.py` 重算 [凸優化](../docs/Convex-Optimization.md) 標「已驗證」的敘述：凸性抽樣、步長門檻、四種方法的步數、最壞例子與下界、重球法繞圈、牛頓法、LASSO、注水與線性規劃的影子價格、對偶間隙、SVM、SGD 的誤差地板、Adam 反例、鞍點。需要 numpy、scipy，約 3 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/inference.py` 重算 [統計推斷](../docs/Statistical-Inference.md) 標「已驗證」的敘述：變異數除數、標準誤、最大概似與下界、t 與 Wilson 區間的涵蓋率、p 值、檢定力、自助法、多重比較、偷看、Beta 後驗、James–Stein、模型評測的誤差。需要 numpy、scipy，約 4 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/causal.py` 重算 [因果推論](../docs/Causal-Inference.md) 的數字：腎結石的調整、選擇偏差、三種形狀、七種調整方法、工具變數、斷點、前門公式、捷徑學習。只需要 numpy，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/variations.py` 重算 [變分法](../docs/Calculus-of-Variations.md) 的數字：四種滑梯的時間、作用量、肥皂膜、去雜訊、控制、Ritz 法、分數匹配。只需要 numpy，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/mgf.py` 重算 [矩母函數](../docs/Moment-Generating-Function.md) 的數字：骰子、累積量、尾端機率的四種估計、傾斜抽樣、最大值、對數常態的反例、softmax、隱私記帳。只需要 numpy，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/hybrid_kex.py` 重算 [AI 與密碼學 §6.2](../docs/AI-Cryptography.md#62-混合式金鑰交換如何運作) 的數字：混合式金鑰交換的大小、雙方金鑰相同、只知道一個祕密、竄改密文。需要 kyber-py、cryptography，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/hybrid_sig.py [testvectors.json]` 重算 [AI 與密碼學 §6.4](../docs/AI-Cryptography.md#64-混合式簽章如何運作) 的數字：照 RFC 10073 的格式，比較「兩個都要對」與「一個對就好」、有無標記、大小；給了官方測試資料就多驗證一次。需要 dilithium-py、cryptography，約 3 秒；不符時以非 0 結束。

`python3 tools/basics/mtc.py` 重算 [AI 與密碼學 §6.5](../docs/AI-Cryptography.md#65-後量子憑證如何運作) 的數字：憑證鏈的大小、雜湊樹的證明。只用標準庫，不到 1 秒；不符時以非 0 結束。

`python3 tools/basics/agility.py` 重算 [企業金鑰管理 §1](../docs/Key-Management.md#1-密碼敏捷性如何運作) 的數字：更換演算法的順序、竄改標籤、協商降級。需要 `cryptography`、`dilithium-py`，不到 1 秒；不符時以非 0 結束。

`python3 tools/basics/hsm.py` 重算 [企業金鑰管理 §2](../docs/Key-Management.md#2-硬體安全模組如何運作) 的結果：金鑰屬性、借用與換密碼、信封加密、多人分權。需要 `softhsm2`（`apt-get install softhsm2`）與 `python-pkcs11`、`cryptography`，不到 1 秒；權杖建在暫存目錄，跑完就刪；不符時以非 0 結束。

`python3 tools/basics/envelope.py` 重算 [企業金鑰管理 §3](../docs/Key-Management.md#3-信封加密如何運作) 的數字：換主金鑰、資料金鑰外洩、情境資訊、nonce 重複、小信封改用 ML-KEM。需要 `cryptography`、`kyber-py`，不到 1 秒；不符時以非 0 結束。

`python3 tools/basics/kms.py` 重算 [企業金鑰管理 §4](../docs/Key-Management.md#4-金鑰管理服務kms如何運作) 的數字：權限、輪替、延後刪除、入侵警報、快取。需要 `cryptography`，不到 1 秒；不符時以非 0 結束。

`python3 tools/basics/secret_store.py` 重算 [企業金鑰管理 §5](../docs/Key-Management.md#5-機密管理服務如何運作) 的數字：Git 歷史裡的密碼、輪替方式、外洩後的有效時間。只用標準庫與 `git`，不到 1 秒；不符時以非 0 結束。

`python3 tools/basics/zero_trust.py` 重算 [企業金鑰管理 §6](../docs/Key-Management.md#6-零信任架構如何運作) 的數字：雙向 TLS、決策點、入侵範圍、重新檢查的間隔。需要 `cryptography`，只在本機連線，不到 1 秒；不符時以非 0 結束。

`NODE_PATH=$(npm root -g) node tools/basics/passkey.js` 重跑 [企業金鑰管理 §7](../docs/Key-Management.md#7-通行金鑰passkey如何運作) 的實驗：用真的 Chromium 與虛擬驗證器走 WebAuthn，測試重送、竄改與釣魚網站。需要 `playwright`，只在本機連線，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/pki.py` 重跑 [企業金鑰管理 §8](../docs/Key-Management.md#8-數位憑證與-pki-如何運作) 的實驗：發真的憑證、做真的 TLS 連線，逐項弄壞條件，再加公開日誌與有效期的計算。需要 `cryptography`，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/tls13.py` 重跑 [企業金鑰管理 §9](../docs/Key-Management.md#9-tls-13-交握如何運作) 的實驗：自己寫的最小 TLS 1.3 用戶端跟 OpenSSL 交握，再測竄改、前向保密、來回次數與 0-RTT 重送。需要 `cryptography` 與 `openssl` 指令，只在本機連線，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/branching.py` 重算 [分支過程](../docs/Branching-Process.md) 的數字：滅絕機率、臨界存活、總人數、超級傳播、隨機圖的最大群、深網路的倍率。只需要 numpy，約 1 秒；不符時以非 0 結束。

`python3 tools/basics/sampling.py` 重算 [抽樣與變分推論](../docs/Sampling-Variational.md) 標「已驗證」的敘述：蒙地卡羅誤差、重要性抽樣、Metropolis 步伐、R-hat、Gibbs、Langevin 偏差、HMC、平均場、ELBO、EM、梯度雜訊、投機解碼。需要 numpy、scipy，約 4 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/learning.py` 重算 [學習理論](../docs/Learning-Theory.md) 標「已驗證」的敘述：Hoeffding、挑選的代價、直線的分法數、Rademacher、偏差與變異、交叉驗證、隨機標籤、雙重下降、良性過擬合、最短解與最大間隔、分布改變。需要 numpy、scipy，約 6 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/rl.py` 重算 [強化學習的數學](../docs/Reinforcement-Learning.md) 標「已驗證」的敘述：拉霸機的遺憾、懸崖格子的最佳路線、壓縮性、TD 與蒙地卡羅、Q 學習與 SARSA、高估、發散例子、策略梯度、基準線、獎勵塑形、KL 正則與 DPO、評分過度最佳化。需要 numpy、scipy，約 5 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/grpo.py` 重算 [推理模型的訓練：GRPO](../docs/GRPO.md) 的數字：組平均基準線（窮舉）、標準差與長度的偏差、有訊號的機率、截斷、KL 估計、玩具訓練、pass@k。只需要 numpy，約 3 秒；沒有用到真實的語言模型，不符時以非 0 結束。

`python3 tools/basics/matfac.py` 重算 [特徵值與矩陣分解](../docs/Matrix-Factorization.md) 標「已驗證」的敘述：對角化、擾動、LU 換列、三種正交化、Cholesky、冪迭代、QR 演算法、PageRank、低秩近似、隨機化 SVD、PCA 門檻、Newton–Schulz。需要 numpy、scipy，約 3 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/ode.py` 重算 [微分方程數值解](../docs/Numerical-ODE.md) 標「已驗證」的敘述：各方法的階數、剛性、自動步長、能量、混沌、熱方程、對流方程、隨機微分方程、擴散取樣、倒著解。需要 numpy、scipy，約 5 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/redraw.py` 重算擴散模型與滲流筆記裡重畫的圖：曲線資料的 score 場、逆向路徑、有限尺度縮放、隨機網路與傳染病。需要 numpy、scipy，約 3 秒；數字不符以非 0 結束；加 `--json 檔名` 會輸出畫圖用的數據。

`python3 tools/basics/redraw2.py` 重算第二批重畫的 20 張圖：滲流、科赫雪花、低秩近似、Transformer 參數量、AMM、賽局、互資訊、Merkle、逆向 SDE、泰勒、方波、激活函數、熱方程與 Fokker-Planck。需要 numpy、scipy，約 2 秒；數字不符以非 0 結束。

`python3 tools/basics/llmmem.py` 重算 LLM 記憶體筆記：權重與 KV 的容量和讀取時間、訓練狀態、MoE、專家並行、Router、負載平衡、Expert Choice、共享與細粒度專家、輔助損失、容量因子、丟棄。需要 numpy，約 10 秒；數字不符以非 0 結束。

`python3 tools/basics/graphs.py` 重算圖論筆記前半與平面圖各節：計數、一筆畫、Hall、著色、對偶、嵌入、環面、Kempe 鏈、色多項式、Tutte 多項式。需要 numpy、scipy、sympy、mpmath、networkx，約 20 秒；數字不符以非 0 結束。

`python3 tools/basics/continuation.py` 重算 [解析延拓](../docs/Analytic-Continuation.md) 的數字：重新展開、Γ 與 ζ 的值、函數方程式、零點計數、顯式公式、Mertens 函數、多值與缺項級數。需要 numpy、mpmath，約 7 秒；數字不符以非 0 結束。

`python3 tools/basics/zeta.py` 重算 [黎曼 zeta 函數](../docs/Zeta-Function.md) 的數字：級數、特殊值、Euler 乘積、質數定理、互質比例、前十個零點。需要 numpy、mpmath，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/collatz.py`、`collatz2.py`、`collatz3.py` 重算冰雹猜想三檔 32 張圖的數字與主要表格（需要 numpy、sympy、mpmath），各約 4、1、3 秒。`python3 tools/basics/redraw3.py` 重算 9 張零散圖的數字（碎形、梯度下降、PDE、SVD、賽局、資訊論、複變函數、Transformer、激活函數），約 6 秒。`python3 tools/basics/counting.py` 重算 [組合數學](../docs/Combinatorics.md) 與 [生成函數](../docs/Generating-Functions.md) 的數字：排列組合、錯排、Catalan、骨牌、Ramsey 染色、找零錢、分拆數、zeta 分佈等，多為窮舉。只用標準函式庫，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/backprop.py` 重算 [反向傳播](../docs/Backpropagation.md) 與 [反向傳播與鏈式法則](../docs/Backpropagation-Chain-Rule.md) 的數字：小網路的梯度、自己寫的自動微分、RNN、二階導數、softmax 的溢位、SPSA、乘法順序與 20 層的梯度長度。需要 numpy、sympy，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/jacobian.py` 重算 [雅可比矩陣](../docs/Matrix-Jacobian.md) 的數字：線性近似的誤差、極座標、鏈式法則、行列式與換元、密度變換、Hénon 映射、反函數。需要 numpy，約 1 秒；數字不符以非 0 結束。

`python3 tools/basics/primes.py` 重算 [質數理論](../docs/Prime-Theory.md) 的數字：質數計數、特殊質數、RSA、Diffie–Hellman、橢圓曲線、Shor 的理想輸出。需要 numpy、sympy、mpmath（有 cryptography 會多檢查填充），約 5 秒；數字不符以非 0 結束。

`python3 tools/basics/kvcache.py` 重算 KV Cache 筆記：cache 大小、分頁的浪費、前綴重用、批次排程、超長上下文、分塊 softmax。需要 numpy，不到 1 秒；數字不符以非 0 結束。

`python3 tools/basics/shortest_path.py` 重算 [最短路徑](../docs/Shortest-Path.md) 標「已驗證」的敘述：Dijkstra、Bellman–Ford 與窮舉比對，A* 看過的格數、Johnson、對偶下界、Viterbi、換匯負循環、旅行推銷員、貪心走法的成績。只用 Python 標準庫，約 1 秒；數字不符以非 0 結束。各段共用同一串亂數，調換順序會改變數字。

### 流程圖（tools/mermaid/）

`tools/mermaid/*.mmd` 是 [梯度下降](../docs/Gradient-Descent.md)、[環、域、模](../docs/Ring-Field-Module.md)等代數筆記、[KV Cache](../docs/KV-Cache.md)、[最短路徑](../docs/Shortest-Path.md) 流程圖的原始碼。修改後重新產生 SVG：`npm i mermaid@11`，再執行 `MERMAID=<mermaid.min.js 的路徑> node tools/mermaid/render.js [名稱]`（需要 playwright）。

### 雲端環境的 setup script

雲端環境 `AI-maths`（個人，只綁這個 repo）存有一段 setup script，新開的工作階段啟動時自動執行，內容如下，目的是讓 `bash tools/check/run.sh` 一開始就能跑：

```bash
for d in */; do
  if [ -f "${d}tools/check/package.json" ]; then
    (cd "${d}tools/check" && npm ci --no-audit --no-fund --silent) || echo "setup: npm ci failed, skipped"
    (cd "$d" && python3 -m pip install -q -r tools/requirements.txt cmarkgfm numpy) || echo "setup: pip install failed, skipped"
  fi
done
```

script 本身存在環境設定裡，不在 repo；改了這裡要同步改環境。它只在容器全新建立時執行，一般的恢復工作階段不會重跑；失敗不會擋住啟動。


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
