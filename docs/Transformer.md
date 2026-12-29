# Transformer 架構詳解

Transformer（Vaswani et al. 2017，*Attention Is All You Need*）是現代大型語言模型的基礎架構。
它完全放棄 RNN 的順序遞推，改以 **Attention** 在序列任意兩個位置之間直接建立依賴關係，
搭配殘差連接與層正規化，使得深層堆疊成為可能。

---

## 1. 全局結構

原始 Transformer 為 **Encoder-Decoder** 設計，現代 LLM 多採 **Decoder-only**：

![Transformer 架構與三種變體比較](figures/transformer-arch.svg)

| 架構 | Attention 方向 | 訓練任務 | 適合用途 |
|---|---|---|---|
| **Encoder-only** | 雙向（全局）| MLM 遮蔽預測 | 分類、NER、語意相似 |
| **Decoder-only** | 因果（左→右）| CLM 下一詞預測 | 生成、對話、推理 |
| **Encoder-Decoder** | 雙向+因果+Cross | Seq2Seq 配對 | 翻譯、摘要、問答生成 |

**Decoder-only 成為主流的原因**：
- 預訓練數據量遠大於任務標注數據，Causal LM 可用所有文本訓練
- Few-shot/Zero-shot 直接 prompt 即可
- 架構更簡單（無 Encoder + Cross-Attention）

### 1.1 Encoder 與 Decoder 的差異

一句話：**Encoder 負責「讀懂整段輸入」，Decoder 負責「一個字一個字往後寫」。** 差別有三個：能看到哪些位置、每層多了什麼、怎麼運作。結構對照為記憶；下面的數字是我用單層玩具模型（隨機權重）檢查的結果：

![Encoder 與 Decoder 的差異：對照、注意力矩陣、因果、Cross-Attention、平行與逐步](figures/tf-enc-dec.svg)

| | Encoder | Decoder |
|---|---|---|
| Self-Attention 可見範圍 | 雙向：每個位置看整段 | 因果：位置 $t$ 只看 $1\dots t$（遮罩上三角） |
| 每層的子層 | Self-Attn + FFN（2 個） | Masked Self-Attn + **Cross-Attn** + FFN（3 個） |
| 每層參數（約） | $12d^2$ | $16d^2$（有 Cross-Attn）；Decoder-only 沒有 Cross-Attn，約 $12d^2$ |
| Cross-Attention | 沒有 | Q 來自 Decoder，K、V 來自 Encoder 輸出 |
| 處理方式 | 一次平行算完 | 訓練時平行（teacher forcing）；生成時逐 token |

**已驗證（玩具模型： $d=32$、4 個頭、Pre-LN、 $n=8$、隨機權重、一層）**：

- **可見範圍**：Encoder 的注意力矩陣 100% 非零；Decoder 的 self-attention 只有 56.25% 非零，正好是 $n(n+1)/2n^2=36/64$，上三角最大值為 0。
- **未來對過去的影響**：把位置 5 到 7 的輸入加雜訊，Encoder 位置 0 到 4 的輸出全部改變（最大差 0.65 到 1.30），Decoder 位置 0 到 4 的輸出完全不變（差 0.0），位置 5 到 7 才改變（2.18、2.82、2.54）。這就是「因果」的具體意思。
- **Cross-Attention**：矩陣形狀 $8\times6$（8 個目標位置看 6 個來源位置），100% 非零；只改來源第 0 個 token，Decoder 的 8 個位置輸出全都改變（差 0.12 到 2.54）。
- **參數量**：Encoder 層 $12.0\thinspace d^2$，有 Cross-Attn 的 Decoder 層 $16.0\thinspace d^2$，沒有 Cross-Attn 的 Decoder 層 $12.0\thinspace d^2$。多出的 $4d^2$ 就是 Cross-Attention 的 $W_Q,W_K,W_V,W_O$。
- **平行與逐步等價**：用 KV Cache 一個 token 一個 token 生成，與一次平行算完的結果最大差 $2.0\times10^{-15}$；Cross-Attention 的 K、V 只在 Encoder 輸出後算一次，之後每步重用。KV Cache 的細節見 [`KV-Cache.md` §6.3](KV-Cache.md#63-cross-attention)。
- **打分矩陣格數**（序列長 $T=512$、來源長 100）：Encoder self 262144 格，Decoder 因果實際用到 131328 格，Cross 51200 格。這是格數，不是時間或記憶體。

**記憶**：「Decoder-only 成為主流」的原因（見本節上方）是既有說法，我沒有重新驗證。三種架構分別對應 BERT（§8）、GPT（§9）與文生圖的 Cross-Attention（§12.2）。

**沒有涵蓋**：多層堆疊後的行為、Encoder-Decoder 與 Decoder-only 的實際效能比較、相對位置編碼對遮罩的影響、推測式解碼與非自回歸解碼。玩具模型沒有嵌入、偏置與位置編碼，參數量只算注意力與 FFN，不含 LayerNorm，所以這些數字說明的是結構，不代表真實模型的效能。

### 1.2 Cross-Attention 與 Self-Attention 的關係

一句話：**Cross-Attention 與 Self-Attention 是同一個運算，差別只在 K、V 從哪裡來。** Self 的 Q、K、V 都來自同一個序列 $X$；Cross 的 Q 來自 $X$，K、V 來自另一個序列 $Y$（公式與定義為記憶）：

$$
\mathrm{softmax}\negthinspace\left(\frac{QK^\top}{\sqrt{d_h}}\right)V,\qquad Q=XW_Q,\ K=YW_K,\ V=YW_V .
$$

$Y=X$ 時就是 Self-Attention。下面的數字是我用單層玩具模型檢查的結果（已驗證）：

![Cross-Attention 與 Self-Attention：同一個運算、拼接加遮罩、性質差別](figures/tf-cross-self.svg)

**玩具模型**： $d=32$、4 個頭、隨機權重； $X$ 有 $n=8$ 個 token（當 Query）， $Y$ 有 $m=3$ 個 token（當來源）。

- **同一個函數**：把 $Y$ 換成 $X$ 的副本，輸出與 Self-Attention 完全一致（差 0）。兩者的權重數量一樣，都是 $4d^2$。
- **Cross 是「拼接後加區塊遮罩的 Self」**：把 $X$ 與 $Y$ 拼成 11 個 token 做 Self-Attention，加一個遮罩讓 $X$ 的列只能看 $Y$ 的欄，取 $X$ 那 8 列，與 Cross-Attention 的輸出完全一致（最大差 0）。不加遮罩則不一樣（差 1.98）；不加遮罩的拼接就是聯合注意力（本節末尾連到 MMDiT），它不是 Cross-Attention。
- **矩陣形狀**：Cross 的注意力矩陣是 $8\times3$，Self 是 $8\times8$；每列加總都是 1。
- **每個頭的輸出秩**：Cross 是 3（ $\le m$），Self 是 8，因為每個輸出都是 $Y$ 那 3 個 $V$ 向量的加權平均。4 個頭拼起來的總秩是 8，不受 3 限制。
- **排列性質（沒有位置編碼時）**：Cross 對 $X$ 的順序是等變的（差 0），對 $Y$ 的順序是**不變**的（差 $6.7\times10^{-16}$）；Self 是等變的（差 $4.4\times10^{-16}$）。
- **誰影響誰**：只改 $X$ 的第 0 列，Cross 其他列完全不變（差 0），Self 其他列都改變（差 0.35）；只改 $Y$ 的第 0 列，Cross 的每一列都改變（最小也有 0.60）。
- **格數**：打分矩陣格數 Self 是 $n^2$、Cross 是 $nm$； $n=512$、 $m=77$ 時是 262144 對 39424。這是格數，不是時間或記憶體。

**與本庫其他段落的關係**：Decoder 裡的 Cross-Attention 與它多出的 $4d^2$ 參數見 §1.1；文生圖的文字條件見 §12.2 與 [`Diffusion-Model.md` §7.3](Diffusion-Model.md#73-cross-attention-文字條件注入)；Cross-Attention 的 K、V 只算一次的快取見 [`KV-Cache.md` §6.3](KV-Cache.md#63-cross-attention)；MMDiT 的聯合注意力見 §12.5 與 [`Diffusion-Model.md` §7.3](Diffusion-Model.md#73-cross-attention-文字條件注入)（倉庫既有說法，我只驗證了「聯合注意力不等於 Cross」這個數學事實，沒有查 MMDiT 論文）。

**沒有涵蓋**：多頭的分工、真實模型裡 Cross-Attention 的注意力圖、Cross 與聯合注意力的效能比較。玩具模型沒有位置編碼；有位置編碼時，「對來源順序不變」這一條就不成立。

---

## 2. 殘差連接與正規化

每個子層（Attention 或 FFN）都包裹在殘差連接中：

$$
\text{output} = x + \text{Sublayer}(\text{Norm}(x)) \quad \text{（Pre-LN，現代主流）}
$$

$$
\text{output} = \text{Norm}(x + \text{Sublayer}(x)) \quad \text{（Post-LN，原始）}
$$

**殘差連接的作用**：梯度可「跳過」子層直接流回，子層只需學「修正量」 $\Delta x$，
而非從零映射 $x \to y$，大幅降低優化難度。

### 2.1 LayerNorm vs RMSNorm

**LayerNorm**：對一個 token 的全部 $d$ 個維度計算均值與方差並標準化：

$$
\text{LN}(x) = \frac{x - \mu}{\sigma + \varepsilon} \cdot \gamma + \beta, \quad \mu = \frac{1}{d}\sum x_i,\mkern5mu \sigma^2 = \frac{1}{d}\sum (x_i - \mu)^2
$$

**RMSNorm**（LLaMA、Qwen 採用）：去掉均值計算，只除以均方根：

$$
\text{RMS}(x) = \sqrt{\frac{1}{d}\sum_{i=1}^d x_i^2}, \qquad \text{RMSNorm}(x) = \frac{x}{\text{RMS}(x)} \cdot \gamma
$$

省略均值計算，速度快約 15%，實驗效果相當。

| | Pre-LN | Post-LN |
|---|---|---|
| 訓練穩定性 | 更穩定，可用較大 lr | 需 warmup，早期不穩 |
| 最終性能 | 普遍採用 | 部分研究略優 |
| 代表模型 | LLaMA、GPT-3、Qwen | 原始 Transformer、BERT |

---

## 3. Feed-Forward Network（FFN）

每個 Attention 層後面都跟一個 FFN，負責**逐 token 的非線性變換**（Attention 負責跨 token 聚合）：

$$
\text{Standard FFN}(x) = \text{ReLU}(xW_1 + b_1)\thinspace W_2 + b_2, \quad d_\text{ff} = 4 \times d_\text{model}
$$

**SwiGLU**（LLaMA、PaLM、Qwen，現代主流）：

$$
\text{SwiGLU}(x) = \big(\text{Swish}(xW_1) \odot xW_2\big)\thinspace W_3
$$

$$
\text{Swish}(z) = z \cdot \sigma(z) \quad \text{（平滑版 ReLU，無死區）}
$$

閘控機制（ $\odot$ 逐元素乘）讓模型動態選擇哪些維度通過，性能明顯優於 ReLU/GELU。

![正規化的位置、FFN 的四種寫法、LLaMA-3 8B 一層的參數分布](figures/transformer-components.svg)

| FFN 變體 | 激活函數 | 閘控 | 代表模型 |
|---|---|---|---|
| Standard | ReLU | ✗ | 原始 Transformer |
| GELU FFN | GELU | ✗ | BERT、GPT-2 |
| **SwiGLU** | Swish + GLU | ✓ | LLaMA-3、PaLM、Qwen |
| GeGLU | GELU + GLU | ✓ | T5 v1.1 |

**參數比例**（已驗證算術， [`tools/basics/redraw2.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw2.py)）：標準設定（ $d_\text{ff}=4d$、K 與 V 不共用）FFN 占每層的 **66.7%**，Attention : FFN = 1 : 2。LLaMA-3 8B 的 32 個 Q 頭只配 8 個 KV 頭，FFN 占到 **80.8%**，約 1 : 4.2。

> **更正**：舊版寫「FFN 占 60–65%」；舊圖標明是 LLaMA-3 8B，卻把 K、V 當成沒有共用，又寫成 1 : 2.1，兩個數字都不對。8 個 KV 頭與 14336 的前饋寬度來自[公開的設定檔](https://huggingface.co/jerryzh168/llama3-8B/blob/main/config.json)（搜尋，只讀摘要）。

### 非線性在 Transformer 區塊的哪裡

一個區塊裡的非線性只來自三處：注意力的 **softmax**（跨 token）、FFN 的**激活函數**（逐 token），以及**正規化層**。各個投影矩陣與殘差相加都是線性的。

![Transformer 的非線性：三個不是線性的位置、只疊注意力會讓各字變一樣、閘控激活的極端值較多、線性注意力省下的乘法](figures/tf-nonlinear.svg)

**已驗證**（隨機權重的小例子， $n=8$、 $d=16$；本小節數字由 [`tools/basics/redraw3.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw3.py) 重算）：用可加性差距 $f(X_1+X_2)-f(X_1)-f(X_2)$ 測線性，0 代表線性：

| 部分 | 差距 | 結論 |
|---|---|---|
| softmax 注意力（對輸入 $X$） | $2.11$ | 非線性 |
| 注意力，但把注意力權重固定（對 $V$） | 約 $5\times10^{-16}$ | 線性 |
| FFN 沒有激活函數 | 約 $2\times10^{-15}$ | 線性，兩個矩陣等於一個 |
| FFN 加 GELU | $0.99$ | 非線性 |
| RMSNorm | $1.6$；且 $f(2X)=f(X)$（差約 $2\times10^{-6}$） | 非線性，且對縮放不變 |

所以注意力的非線性來自「權重由輸入決定」；FFN 要靠激活函數才有非線性；正規化層也是非線性函數，常被忽略。

**純注意力的崩塌（已驗證，但只是隨機權重玩具）**：16 個 token、寬度 32、12 層，量各 token 表示離它們平均值的相對距離（接近 1 表示 token 各不相同，0 表示全部變成同一個向量），5 個種子平均：

| 結構 | 第 0 / 1 / 3 / 6 / 12 層 |
|---|---|
| 只有注意力 | 0.97 / 0.73 / 0.09 / 0.00 / 0.00 |
| 注意力 + 殘差 | 0.97 / 0.95 / 0.87 / 0.52 / 0.09 |
| 注意力 + GELU FFN（無殘差） | 0.97 / 0.75 / 0.13 / 0.00 / 0.00 |
| 注意力 + 殘差 + GELU FFN | 0.97 / 0.93 / 0.77 / 0.52 / 0.09 |

純注意力在約 6 層內讓所有 token 變得一樣；殘差大幅減慢崩塌。**這個玩具只支持這兩點**：加上 GELU FFN 在這個設定裡看不出額外好處，而且連有殘差的版本到第 12 層也已降到 $0.09$。這是隨機權重、固定尺度的結果，與訓練好的模型不一定一致，不能據此說 FFN 沒用。文獻說純注意力的秩會隨深度雙指數衰減，殘差連接與 FFN 能緩解（記憶：Dong 等人 2021，我沒有核對）。

**激活函數的選擇（已驗證，預激活取高斯、 $2\times10^{6}$ 個樣本）**：

- **稀疏性**：ReLU 有 $50.0\text{%}$ 的輸出恰好為 0；GELU 沒有任何一個恰好為 0（但約 $2\text{%}$ 落在 $|a|\lt0.01$ 內）。
- **重尾**：峰度（高斯為 3）：GELU 約 $6.1$，SwiGLU（ $\mathrm{SiLU}(z)\cdot w$）約 $21.9$；最大值 GELU $5.0$、SwiGLU $13.8$。閘控的乘積讓分佈更重尾，與「GLU 類 LLM 有激活尖峰、使量化更難」的說法方向一致（論文題目為 *Mitigating Quantization Errors Due to Activation Spikes in GLU-Based LLMs*，我只看到題目，沒有讀內容）。
- **參數占比（已驗證算術）**： $d=4096$、多頭注意力（不含 GQA 與嵌入層）：注意力 $4d^2=67{,}108{,}864$，標準 FFN $8d^2=134{,}217{,}728$（占區塊 $66.7\text{%}$）；11,008 維的 SwiGLU FFN 約占 $66.8\text{%}$。使用 GQA 時注意力占比更小，例子見上面的「參數比例」。

**替換 softmax：線性注意力（已驗證）**：softmax 注意力就是對 $\exp(q\cdot k/\sqrt{d})$ 做歸一化（已驗證兩者相同）。若換成特徵映射 $\varphi(x)=\mathrm{elu}(x)+1$，就能用結合律改變乘法順序： $(\varphi(Q)\varphi(K)^{T})V$ 與 $\varphi(Q)\big(\varphi(K)^{T}V\big)$ 結果相同（差異約 $2\times10^{-16}$）， $n=64$、 $d=16$ 時乘加次數從 $n^2d=65{,}536$ 降到 $nd^2=16{,}384$。代價是品質與表示能力的取捨，這部分是記憶，我沒有驗證。

**沒有涵蓋**：訓練好的真實模型（以上都是隨機權重小例子）、位置編碼、注意力匯聚點（attention sink）、量化的實際影響、不同尺度的穩定性。

---

## 4. 完整參數量計算

以 GPT-2 small（ $L=12$， $d=768$， $H=12$， $d_\text{ff}=3072$， $V=50257$）為例：

$$
\underbrace{V \times d}_ {\text{Token Emb}} + \underbrace{n_\text{ctx} \times d}_ {\text{Pos Emb}} + L \times \underbrace{\left(3d^2 + d^2 + 2d \cdot d_\text{ff}\right)}_ {\text{每層 Attn+FFN}}
$$

$$
= 50257 \times 768 + 1024 \times 768 + 12 \times (3 \times 768^2 + 768^2 + 2 \times 768 \times 3072)
$$

$$
= 38.6\text{M} + 0.8\text{M} + 12 \times 7.08\text{M} \approx 124\text{M 參數}
$$

![代表模型的尺寸、GPT-2 small 的參數分布、放大參數與資料的效果](figures/transformer-scaling.svg)

---

## 5. Scaling Law 與最優配置

Kaplan et al. 2020 的冪律：

$$
L(N) \approx \left(\frac{N_c}{N}\right)^{\alpha_N},\qquad L(D) \approx \left(\frac{D_c}{D}\right)^{\alpha_D}
$$

其中 $\alpha_N \approx 0.076$， $\alpha_D \approx 0.095$（搜尋，只讀摘要：[課程筆記](https://cs.uwaterloo.ca/~k587pate/notes/scaling-laws-kaplan.html)），也就是只看其中一項時，參數變 10 倍損失約變 0.84 倍，資料變 10 倍約變 0.80 倍（由指數算出）。兩者一起變時，論文合併成（搜尋到的二手整理，只讀摘要，沒有對照[原論文](https://arxiv.org/abs/2001.08361)全文）：

$$
L(N, D) \approx \left[\left(\frac{N_c}{N}\right)^{\alpha_N/\alpha_D} + \frac{D_c}{D}\right]^{\alpha_D}
$$

> **更正**：舊版與舊圖寫 $\alpha_N \approx 0.073$、 $\alpha_D \approx 0.050$，並把兩項直接相加。0.050 其實是算力的指數（記憶），與[深度學習史](Deep-Learning-History.md)的寫法不一致，已改正。

**Chinchilla（Hoffmann et al. 2022）**：最優訓練配比為

$$
D^{\ast} = 20N \quad \text{（token 數應為參數量的 20 倍）}
$$

LLaMA-3 8B 以 15 兆 tokens 訓練（大幅超出 Chinchilla 最優），
犧牲訓練效率換取推理時的高性能（over-training 策略）。

**深度 vs 寬度**：Kaplan 等人的結論是，總參數量固定時，做深或做寬對表現的影響**很小**，只有太淺（少於 2 層）或比例極端時才明顯變差（搜尋，只讀摘要：[論文](https://arxiv.org/abs/2001.08361)）。

> **更正**：舊版與舊圖寫「增加深度比增加寬度更有效率，所以大模型傾向深而窄」，並歸給 Kaplan 2020，這與論文的結論不符。GPT-3 有 96 層、 $d=12288$，也稱不上窄。

| 模型 | 層數 | d_model | 頭數 | d_ff | 參數 |
|---|---|---|---|---|---|
| GPT-2 small | 12 | 768 | 12 | 3072 | 117M |
| GPT-2 XL | 48 | 1600 | 25 | 6400 | 1.5B |
| GPT-3 | 96 | 12288 | 96 | 49152 | 175B |
| LLaMA-3 8B | 32 | 4096 | 32 | 14336 | 8B |
| LLaMA-3 70B | 80 | 8192 | 64 | 28672 | 70B |
| DeepSeek-V3 | 61 | 7168 | 128 | 18432 | 671B（MoE）|

---

## 6. MoE（Mixture of Experts）稀疏化

現代超大模型以 **稀疏 MoE** 取代標準 FFN，解耦參數量與計算量：

$$
\text{MoE}(x) = \sum_{i=1}^{K} g_i(x) \cdot \text{Expert}_i(x), \quad g_i(x) = \text{softmax}\negthinspace\left(\text{top-K}(xW_g)\right)_i
$$

每個 token 只激活 $K$ 個（通常 $K=2$ 或 $K=8$）Expert FFN，其餘 $N-K$ 個不計算。

**工程挑戰**：
- **Expert 崩塌**：所有 token 傾向選同幾個 Expert → 加入**負載均衡輔助損失**
- **通訊開銷**：分散式訓練時不同 Expert 在不同 GPU → all-to-all 通訊
- **推理記憶體**：所有 Expert 參數必須常駐 GPU，即便大多數不激活

**代表模型**：
- Mixtral 8×7B：8 個 Expert，每次激活 2 個；等效計算量約 12.9B 密集模型
- DeepSeek-V3：671B 總參數，37B 激活；訓練成本僅 2.78M H800 GPU 小時

---

## 7. 與 KV Cache 的關係

Transformer 的 Attention 形式決定 KV Cache 的使用方式：

- **Decoder-only（Causal）**：每次生成新 token 只需計算新 Q，
  歷史 K/V 已快取 → $O(nd)$ 而非 $O(n^2 d)$
- **MHA → GQA/MQA**：KV 頭數從 $H$ 減到 $G$（ $G \ll H$），
  KV Cache 縮小 $H/G$ 倍（LLaMA-3 70B：64 Q 頭 / 8 KV 頭 → Cache 縮 8×）
- **Flash Attention**：Tiling + Online Softmax，
  訓練時 $O(n^2)$ HBM 讀寫降到 $O(n)$，速度快 2–4×

詳見 [KV Cache 與 Attention 機制](KV-Cache.md)。

---

## 8. BERT：雙向預訓練的 Encoder

> BERT（Devlin et al. 2018，Google）是 Transformer Encoder 的最重要應用，
> 開啟了「預訓練 → Fine-tune」的 NLP 新範式。

### 8.1 核心差異：單向 vs 雙向

```
GPT（Decoder-only）：「他把 _」只看左側 → 只能用前文
BERT（Encoder-only）：「他把 [MASK] 放進了背包」← 左右都看
```

雙向 Attention 讓每個 token 能同時利用完整上下文，
理解任務（分類、問答、NER）因此顯著受益；
但雙向模型**不能自回歸生成**——生成第 $t$ 個詞時不能看 $t+1$。

### 8.2 架構

純 Encoder Stack，無 Decoder，無 Causal Mask：

```
[CLS] token₁ token₂ … [SEP] （+ 句B tokens + [SEP]）
       ↓
Token Embedding
  + Segment Embedding（句 A → Eₐ，句 B → E_B）
  + Position Embedding（Learned，非 Sinusoidal）
       ↓
Bidirectional Self-Attention × L 層
       ↓
h_[CLS], h₁, h₂, …, hₙ
```

| | BERT-base | BERT-large |
|---|---|---|
| 層數 | 12 | 24 |
| d_model | 768 | 1024 |
| 頭數 | 12 | 16 |
| 參數量 | **110M** | **340M** |

### 8.3 預訓練任務

#### MLM（Masked Language Modeling）

隨機遮蔽 **15%** token，要求模型還原：

$$
\mathcal{L}_ \text{MLM} = -\sum_{i \in \text{masked}} \log P(x_i \mid \tilde{x})
$$

遮蔽策略（15% 中）：
- **80%** → `[MASK]`
- **10%** → 隨機替換為其他詞
- **10%** → 保持原詞不變

加入後兩種是為了縮小預訓練（有 `[MASK]`）與 fine-tuning（無 `[MASK]`）的分佈差距。

#### NSP（Next Sentence Prediction）

給兩個句子，預測 B 是否是 A 的下一句（二元分類，從 `[CLS]` 隱狀態輸出）：

```
50% IsNext：  A = "天氣很好。"  B = "我決定去散步。"  → IsNext
50% NotNext： A = "天氣很好。"  B = "股市今日大漲。"  → NotNext
```

> **RoBERTa（2019）後來發現 NSP 效果存疑**：NotNext 範例來自不同段落，
> 模型可能只是學主題差異而非真正的句間邏輯，移除 NSP 後性能反而提升。

### 8.4 Fine-tuning 下游任務

預訓練後加一個小型分類頭，fine-tune 全部參數：

| 任務 | 輸入格式 | 分類頭 |
|---|---|---|
| 句子分類（情感、主題）| `[CLS] 句子 [SEP]` | `h_[CLS]` → Linear |
| 句對分類（NLI）| `[CLS] 句A [SEP] 句B [SEP]` | `h_[CLS]` → Linear |
| 問答（SQuAD）| `[CLS] 問題 [SEP] 段落 [SEP]` | 每個 token → 預測 start/end |
| NER | `[CLS] 句子 [SEP]` | 每個 token → 類別標籤 |

BERT 一次性在 11 個 NLP 任務刷新 SOTA，確立了「預訓練語言模型」的中心地位。

### 8.5 重要後繼模型

| 模型 | 核心改進 |
|---|---|
| **RoBERTa**（Meta 2019）| 去除 NSP、動態遮蔽、更大 batch（8K）、160GB 語料 |
| **ALBERT**（Google 2019）| 跨層參數共享 + Factorized Embedding → 大幅減少參數 |
| **DistilBERT**（HuggingFace 2019）| 知識蒸餾：60% 參數、40% 加速，保留 97% 性能 |
| **ELECTRA**（Google 2020）| 替換 token 偵測，全部 token 都算損失（比 MLM 效率高 4×）|
| **DeBERTa**（Microsoft 2020）| Disentangled Attention：內容向量與位置向量分開做 Attention |

**ELECTRA 的巧思**：

```
Generator（小 BERT）：MLM 還原遮蔽詞（可能還原為錯詞）
Discriminator（ELECTRA）：對每個 token 判斷「是原詞還是被替換」

損失覆蓋全部 token（而非只 15%）
→ 相同計算量下，有效學習訊號是 BERT 的 ~4× 以上
```

### 8.6 Encoder 的應用地圖

Encoder 的特點是每個位置都能看見整段輸入，所以擅長「理解」：把輸入變成帶完整上下文的向量，再接不同的頭。下表的任務與模型對應為記憶，我沒有跑預訓練模型，也沒有量測效能：

![Encoder 的應用地圖、雙向上下文實驗與雙塔／交叉編碼成本](figures/tf-encoder-apps.svg)

| 類別 | 典型任務 | 怎麼接 |
|---|---|---|
| 文字理解 | 情感、主題、NER、抽取式問答 | `[CLS]` 或逐 token 的分類頭（見 §8.4） |
| 檢索嵌入（雙塔） | 語意搜尋、RAG 的向量檢索 | 每段文字各自編碼成一個向量 |
| 重排（交叉編碼） | 對候選精排 | 查詢與文件拼成一條輸入 |
| 多模態對齊 | 圖文互搜、零樣本分類 | 文字與影像各一個 Encoder（CLIP） |
| 視覺 | 影像分類、特徵抽取 | 切成 patch 的 Encoder（ViT，見 §11.6） |
| 語音 | 語音辨識的聲學編碼 | 音訊 Encoder（wav2vec 2.0、Whisper） |
| 生成的條件 | 文生圖的文字條件 | 文字 Encoder 輸出當 K、V（見 §12.2） |

**為什麼理解任務要雙向（已驗證，玩具實驗）**：序列 $(a,x,b)$， $x=(a+b)\bmod 10$， $a,b$ 均勻取自 0 到 9。用查表法預測被遮住的 $x$（訓練 15000、測試 5000）：只看左邊 $a$ 準確率 9.7%，只看右邊 $b$ 是 9.4%，隨機猜是 10%，左右都看是 100%。這是查表法，不是 Transformer，只說明「答案取決於左右兩邊時，單向看不到」。

**雙塔與交叉編碼的成本（已驗證的算式，數的是編碼次數，不是時間）**：雙塔把查詢與文件各自編碼，文件向量可預存；交叉編碼要把每一組查詢與文件拼在一起各跑一次。

| 情境 | 雙塔 | 交叉編碼 |
|---|---|---|
| 1 個查詢、1000 個文件 | 1001 次（文件預存後只要 1 次） | 1000 次 |
| 1 個查詢、100 萬個文件 | 1000001 次（預存後 1 次） | 100 萬次 |
| 100 個查詢、100 萬個文件 | 1000100 次（預存後 100 次） | 1 億次 |

實務上常見做法是雙塔先粗篩、交叉編碼再對少數候選精排（記憶）；交叉編碼通常更準也是記憶，我沒有量測。現代 LLM 也被拿來做嵌入與重排，所以「只有 Encoder 能做這些」並不成立，我沒有查證效能數據。

**沒有涵蓋**：各任務的實際效能數字、對比學習的訓練細節、嵌入維度與相似度度量、長文件的 Encoder 技巧、語音與多模態模型的內部結構。

---

## 9. GPT 系列：Decoder-only 的規模化之路

> GPT（Radford et al. 2018，OpenAI）是 Transformer Decoder 的最重要應用，
> 從 117M 擴展到數兆參數，確立了「預訓練大型語言模型」的現代路線。

### 9.1 演進脈絡

```
GPT-1 (2018)  → GPT-2 (2019) → GPT-3 (2020) → InstructGPT (2022) → GPT-4 (2023)
 117M 參數       1.5B 參數      175B 參數       175B + RLHF          ~1.8T MoE（推測）
 有監督 fine-tune  zero-shot     few-shot ICL    指令跟隨              多模態
```

### 9.2 核心架構差異（vs BERT）

GPT 與 BERT 最大差異在 Attention 方向：

```
BERT（Encoder）：每個位置看完整序列（雙向）
GPT（Decoder） ：位置 t 只看 1…t（Causal Mask）
```

原因：自回歸生成的概率鏈式分解要求遮蔽未來：

$$
P(x_1, x_2, \ldots, x_T) = \prod_{t=1}^{T} P(x_t \mid x_1, \ldots, x_{t-1})
$$

Causal Mask：在 Attention score 矩陣的**上三角**填 $-\infty$，softmax 後歸零。

GPT 相比原始 Transformer 的改動：
- LayerNorm 移到每個子層**前**（Pre-LN），訓練更穩定
- 最後一層後加一個額外 LayerNorm
- 位置編碼：Learned PE（非 Sinusoidal）

**GPT-2 規格**：

| 版本 | 層數 | d_model | 頭數 | 參數 |
|---|---|---|---|---|
| Small | 12 | 768 | 12 | 117M |
| Medium | 24 | 1024 | 16 | 345M |
| Large | 36 | 1280 | 20 | 762M |
| XL | 48 | 1600 | 25 | 1.5B |

> **參數量加註**：上表前三個是 OpenAI 最初公布的數字，後來有更正（記憶）。依詞彙表 50257、位置 1024 與表中的層數、寬度重算（已驗證），
> Small 是 124.4M、Medium 是 354.8M、Large 是 774.0M，XL 是 1557.6M（與表中的 1.5B 大致相符）。

### 9.3 預訓練目標：Causal Language Modeling

$$
\mathcal{L}_ \text{CLM} = -\sum_{t=1}^{T} \log P(x_t \mid x_1, \ldots, x_{t-1};\thinspace \theta)
$$

每個位置都參與損失（不像 MLM 只算 15%），**資料效率更高**。

| 模型 | 訓練資料 | 規模 |
|---|---|---|
| GPT-1 | BooksCorpus（7000 本書）| ~5 GB |
| GPT-2 | WebText（Reddit 外鏈 + 高 karma 過濾）| 40 GB |
| GPT-3 | Common Crawl + Books + Wikipedia + WebText | 570 GB / ~300B tokens |

### 9.4 BPE 分詞（Byte Pair Encoding）

GPT 使用 BPE，GPT-2 改用 **Byte-level BPE**（詞彙表 50,257）：

```
演算法：
1. 初始詞彙表 = 所有 Unicode 字節（256 個）
2. 反覆合併出現頻率最高的 byte pair
3. 重複直到詞彙表達到目標大小

Byte-level 優勢：OOV 為零，任何 Unicode 文字都能表示
```

### 9.5 GPT-3 與 In-Context Learning

GPT-3（175B）最重要的貢獻是展示了 **In-Context Learning（ICL）**——
**不更新任何參數**，只靠 Prompt 中的範例讓模型執行新任務：

```
Zero-shot： "Translate English to French: cheese →"
One-shot：  "sea otter → loutre de mer\ncheese →"
Few-shot：  "sea otter → loutre de mer\npeppermint → menthe poivrée\ncheese →"
```

**為什麼有效**（主要假說）：
- **Meta-learning**：預訓練見過大量「格式 → 答案」結構，模型學會辨識並延續
- **隱式梯度下降**：Akyürek et al. 2022 證明 Transformer Forward Pass 能隱式實現梯度下降
- **模式匹配**：Razeghi et al. 2022 — ICL 更接近「從訓練資料中找匹配模式」

### 9.6 InstructGPT 與 RLHF

**問題**：GPT-3 預測「下一詞」，不是「幫助用戶」，常產生不安全、無用的輸出。

**InstructGPT**（Ouyang et al. 2022）用三階段 RLHF 對齊：

```
Stage 1：Supervised Fine-Tuning（SFT）
  人工示範高質量回答 → fine-tune GPT-3（~13,000 對）

Stage 2：Reward Model（RM）訓練
  人工排名同一 Prompt 的多個回答（A > B > C）
  Bradley-Terry 損失：ℒ = -E[log σ(r(x,yw) − r(x,yl))]

Stage 3：PPO 強化學習
  用 RM 分數為獎勵，PPO 優化語言模型策略
  加 KL 懲罰防止偏離 SFT 太遠：
  r_total = r_RM(x,y) − β · KL(π_RL ‖ π_SFT)
```

**關鍵結果**：1.3B InstructGPT 在人類偏好評估中**明顯優於 175B GPT-3**——
對齊的收益遠大於規模。

### 9.7 GPT-4

OpenAI 未公開架構，已知與推測：

**已確認**：
- 多模態輸入（圖片 + 文字）
- Context window：8K → 32K → 128K（GPT-4 Turbo）

**廣泛推測**：MoE 架構（8 Expert × ~220B，總參 ~1.8T，每次激活 ~220B）

**性能跳躍**：

| 測試 | GPT-3.5 | GPT-4 |
|---|---|---|
| MMLU | 70.0% | 86.4% |
| HumanEval | 48.1% | 67.0% |
| BAR Exam | ~10th %ile | ~90th %ile |

### 9.8 GPT 四個關鍵轉折

| 版本 | 轉折 | 意義 |
|---|---|---|
| GPT-1 | Transformer + 大量無標注文本 | 預訓練可遷移下游任務 |
| GPT-3 | 175B + ICL | 不 fine-tune，prompt 即可解任務；湧現能力初現 |
| InstructGPT | RLHF | 有能力 ≠ 有用；對齊才能落地 |
| GPT-4 | 多模態 + 超長 context | 從語言助手走向通用助手 |

### 9.9 BERT 與 GPT 的關係

一句話：**兩者用的是幾乎同一種 Transformer 積木，差別在每個位置能看哪裡。** 這個選擇決定了訓練題型，也決定了模型擅長理解還是生成。架構與訓練細節見 §8 與 §9.2–9.3，Encoder 與 Decoder 的一般差異見 §1.1；這一節只補兩者的對照。

| | BERT | GPT |
|---|---|---|
| 能看哪裡 | 左右都看 | 只看左邊和自己 |
| 訓練題型 | 克漏字（MLM） | 猜下一個字（CLM） |
| 學到的東西 | 每個位置的填空機率 | 整句話的機率 |
| 直接擅長 | 分類、檢索、標註 | 生成、對話 |

![BERT 與 GPT：只換遮罩、機率能否相乘、反覆填空生成](figures/tf-bert-gpt.svg)

**同一組權重，只切換遮罩**（隨機權重玩具，8 個位置、 $d=32$、4 個頭；已驗證）：

- **一層**：前 7 個位置的輸出都變了（最大差 0.67–2.93），最後一個位置的差是 0，因為它在兩種遮罩下都看得到全部。
- **兩層**：最後一個位置也變了（差 0.83），因為它讀到的前文表示已經不同。所以 GPT 的最後一個位置雖然看得到整句，得到的表示仍與雙向模型不同。

**GPT 的每格機率能相乘，BERT 的不行**：

$$
P(x)=\prod_t P(x_t\mid x_{\lt t}),\qquad P(x)\neq\prod_t P(x_t\mid x_{\neq t})\ \text{(in general)} .
$$

用 3 個符號、長度 6 的馬可夫鏈，精確列舉全部 729 個序列（已驗證）：

| | 所有序列的乘積加總 | 每句平均位元 |
|---|---|---|
| GPT 式 | 1.0000 | 6.579（等於真正的熵） |
| BERT 式 | 4.6659 | 4.783（比熵還低） |

BERT 式的位元較少，是因為左右的資訊被重複計算，乘起來不是合法的機率，所以不能拿來說它壓縮得更好。

**BERT 不是完全不能生成**：§8.1 說雙向模型不能自回歸生成，這沒有錯，但可以改用**反覆填空**，每次遮住一格、依其他格重填（Gibbs 取樣）。同一個馬可夫鏈、假設填空機率完全準確，與真實分布的總變異距離（已驗證）：

| 做法 | 距離 |
|---|---|
| 全部遮住、一次各自填完 | 0.692 |
| 反覆重填 1 輪 | 0.262 |
| 反覆重填 4 輪 | 0.045 |
| 反覆重填 8 輪 | 0.013 |
| GPT 式由左到右 1 輪 | 0（鏈式法則，精確） |

反覆填空與後來的遮罩式擴散語言模型想法相近（記憶）。

**每段文字的訓練題數**：512 個 token，GPT 有 511 題，BERT 遮 15% 約 77 題，相差約 6.7 倍（純計算）。BERT 每題的上下文較多，所以這**不等於**效率差 6.7 倍。

**歷史關係**（記憶，沒有查證）：GPT-1（2018 年 6 月）先確立「預訓練再微調」，BERT（2018 年 10 月）改成雙向，BERT-base 刻意做成與 GPT-1 相近的大小。後來 GPT 路線成為主流，常見的解釋是任何任務都能改寫成「接著寫下去」；BERT 類模型仍常用於檢索、重排序與分類（見 §8.6）。

**沒有涵蓋**：沒有訓練或執行真正的 BERT、GPT，也沒有比較真實任務的分數；沒有談 T5、BART、XLNet 等折衷做法。

---

## 10. Mamba：線性複雜度的 State Space Model

> Mamba（Gu & Dao 2023）以選擇性狀態空間模型取代 Attention，
> 將序列建模複雜度從 $O(n^2)$ 降至 $O(n)$，推理記憶體從 $O(n)$ 降至 $O(1)$。

### 10.1 動機：Transformer 的長序列瓶頸

Attention 計算量與序列長度成**平方**關係，序列翻倍計算量翻四倍。
長文件、長對話、長影片時代價極高。

### 10.2 連續時間狀態空間模型（SSM）

Mamba 源於控制理論的線性時不變系統：

$$
h'(t) = A\thinspace h(t) + B\thinspace x(t), \qquad y(t) = C\thinspace h(t)
$$

- $x(t)$：輸入， $h(t)$：隱狀態（有限大小的「記憶」）， $y(t)$：輸出
- $A, B, C$：學習到的矩陣

**離散化**（電腦處理序列必須）——以 Zero-Order Hold 引入時間步長 $\Delta$：

$$
\bar{A} = e^{\Delta A}, \quad \bar{B} = (\Delta A)^{-1}(e^{\Delta A}-I)\cdot\Delta B
$$

$$
h_t = \bar{A}\thinspace h_{t-1} + \bar{B}\thinspace x_t, \qquad y_t = C\thinspace h_t
$$

### 10.3 Mamba 的核心創新：Selective SSM（S6）

前代 S4 的 $A,B,C$ 是**固定矩陣**，每個 token 被同等對待，無法選擇性記憶。

Mamba 讓 $B_t$、 $C_t$、 $\Delta_t$ **成為輸入的函數**：

$$
B_t = f_B(x_t), \quad C_t = f_C(x_t), \quad \Delta_t = \text{softplus}(W_\Delta x_t)
$$

**$\Delta_t$ 的作用**：
- $\Delta_t$ 小 → 離散化後 $\bar{A} \approx I$，隱狀態幾乎不更新（遺忘）
- $\Delta_t$ 大 → 隱狀態大幅更新（記憶此 token）

模型動態決定「這個 token 值得記多少」，實現選擇性記憶。

### 10.4 兩種計算模式

Mamba 同一組參數，訓練與推理用不同模式：

```
訓練（Parallel Scan）：
  關聯掃描算法（Parallel Prefix Scan）並行計算全序列
  複雜度 O(n)，支援 GPU 並行，不需 n×n Attention 矩陣

推理（Recurrent）：
  逐 token 遞推 h_t = Ā·h_{t-1} + B̄·x_t
  每步 O(1) 計算，隱狀態大小固定不增長
```

**複雜度對比**：

| | Transformer | Mamba |
|---|---|---|
| 訓練複雜度 | $O(n^2 d)$ | $O(n\thinspace d)$ |
| 推理每步成本 | $O(n\thinspace d)$（讀 KV Cache）| $O(d)$（固定隱狀態）|
| 推理記憶體 | $O(n)$（KV 隨長度增長）| $O(1)$（固定大小）|
| 長序列推理速度 | 線性下降 | 恆定 |
| 精確長程查詢 | ✓（Attention 直接存取）| △（壓縮後可能遺失）|

### 10.5 MambaBlock 結構

```
輸入 x
 ├─ Linear → Δ,B,C → Selective SSM ──┐
 │                                    ├── ⊙ → Linear → 輸出
 └─ Linear → SiLU ───────────────────┘
```

兩條分支逐元素相乘：SSM 分支做選擇性記憶，SiLU 分支做門控。
無 Attention，無顯式 Cross-token 操作。

### 10.6 效能數字（Gu & Dao 2023）

```
語言建模（Pile）：Mamba-3B ≈ Transformer++ 3B（perplexity 相近）
推理吞吐量（2K tokens）：Mamba 比 Transformer 快 5×
長序列（16K–1M tokens）：Transformer 記憶體爆炸，Mamba 線性擴展
```

### 10.7 Mamba 的根本限制

Transformer 是**隨機存取記憶體**（任意查詢歷史），
Mamba 是**有損壓縮記憶體**（細節可能遺失）：

```
Transformer：「第 1000 個 token 說了 X」→ Attention 直接取回
Mamba：       該 token 已壓縮進固定大小隱狀態，精確細節可能遺失
```

→ Needle-in-a-haystack 精確召回、In-context Learning 能力目前弱於 Transformer。

### 10.8 Mamba-2 與混合架構

**Mamba-2（Dao & Gu 2024）**：將 SSM 統一到「結構化矩陣乘法」框架（State Space Duality），
與 Attention 建立理論等價關係，更適合矩陣乘法硬體。

**混合架構**——Mamba 層負責長程壓縮記憶，Attention 層負責精確短程查詢：

| 模型 | 架構 | 特點 |
|---|---|---|
| **Jamba**（AI21 2024）| Mamba + Transformer 交替 | 商用 LLM，256K context |
| **Zamba**（Zyphr 2024）| 以 Mamba 為主穿插少量 Attention | 7B 開源 |
| **Hymba**（NVIDIA 2024）| Mamba + Attention 在同一層並行 | 1.5B，短/長程互補 |

**定位**：
```
Transformer  ：隨機存取記憶體（精確查詢，O(n) 空間）
Mamba        ：有損壓縮記憶體（O(1) 空間，但精確召回弱）
混合架構     ：兩種記憶模式並存，取各自優勢
```

---

## 11. Transformer、CNN、RNN 的關係

### 11.1 歷史脈絡

```
1980s–90s  CNN（影像）/ RNN（序列）
2014–17    Seq2Seq + Attention（RNN 的補丁）
2017       Transformer（Attention Is All You Need）
2020+      Vision Transformer（攻入 CNN 的影像領域）
```

Transformer 吸收了 CNN 和 RNN 各自的優點，同時解決了兩者的核心限制。

### 11.2 RNN 的優缺點

**設計**：用隱狀態 $h_t$ 傳遞歷史：

$$
h_t = f(W_h h_{t-1} + W_x x_t + b)
$$

**優點**：自然處理可變長序列，理論上可記住任意長歷史。

**致命缺陷**：
- **無法並行**： $h_t$ 依賴 $h_{t-1}$，訓練速度受限
- **梯度消失**：長序列時 $\partial L/\partial h_1 \approx \prod_i (\partial h_i/\partial h_{i-1})$ 指數衰減
- **資訊瓶頸**：所有歷史壓縮進固定大小 $h_t$，遠距依賴難以保持

LSTM 用遺忘/輸入/輸出三個門緩解梯度消失，但無法並行的本質不變。

### 11.3 CNN 在序列上的應用

1D 卷積：

$$
y_t = \sum_{k=0}^{K-1} w_k \cdot x_{t-k}
$$

**優點**：完全可並行、局部不變性（kernel 共享）。

**核心限制**：感受野 $=K \times$ 層數，覆蓋長程依賴需很深的網路。
WaveNet / TCN 用 Dilated Conv 把感受野指數擴大，但仍是固定結構。

### 11.4 Transformer 如何超越兩者

| 能力 | RNN | CNN | Transformer |
|---|---|---|---|
| 訓練並行 | ✗ | ✓ | ✓ |
| 任意長程依賴 | △（梯度消失）| △（需夠深）| ✓（直接 Attention）|
| **動態權重** | ✗（固定 W）| ✗（固定 kernel）| ✓（依輸入而定）|
| 位置感知 | ✓（天然有序）| △（局部）| 需額外 PE |
| 推理記憶體 | $O(1)$（只需 $h_t$）| $O(1)$ | $O(n)$（KV Cache）|

**關鍵突破**：Attention 權重由輸入內容動態決定，每次 Forward 都不同；
CNN 的 kernel 和 RNN 的 $W_h$ 是靜態的。

### 11.5 數學上的統一視角

**Attention 是廣義的 CNN**：

$$
\text{CNN：} \quad y_t = \sum_k \underbrace{w_k}_ {\text{固定權重}} \cdot x_{t-k}
$$

$$
\text{Attention：} \quad y_t = \sum_j \underbrace{\alpha_{tj}}_{\text{動態 = } f(x_t, x_j)} \cdot v_j
$$

若強制 $\alpha_{tj}$ 只依賴相對位置 $(t-j)$ 而不依賴內容，Self-Attention 退化為 CNN。

**Attention 和 RNN 各有做不到的事**，沒有誰包含誰：

| | 強項 | 限制 |
|---|---|---|
| RNN | 一步接一步更新狀態，步數跟著輸入變長 | 記憶大小固定，很難從長文裡精確找回某一項；就算寫出中間步驟，這個瓶頸還在（搜尋：[arXiv 2402.18510](https://arxiv.org/abs/2402.18510)） |
| Transformer | 能直接回看整段歷史 | 層數固定，又不寫中間步驟時，有些「必須一步一步算」的狀態更新做不到（搜尋：[arXiv 2210.10749](https://arxiv.org/abs/2210.10749)） |

- Transformer 的限制依賴一個多數人相信、但沒有證明的假設（ $\mathsf{TC}^0\ne\mathsf{NC}^1$），而且只針對某些狀態更新規則；較簡單的規則，固定層數就夠了。
- 讓層數隨長度慢慢增加（約 $\log T$ 層），或讓模型把中間步驟寫出來，就能補上這個限制，見 [Chain-of-Thought §4.1](Chain-of-Thought.md#41-計算深度定理理論依據)。
- 以上都是理論上「能不能表示」，不是訓練後「學不學得到」。兩篇來源都只讀摘要。

> **更正**：舊版寫「Attention 能表示 RNN 能表示的一切（反之不然）」，這太強了。能看到完整歷史，不代表固定層數就算得完。

### 11.6 Vision Transformer（ViT）衝擊 CNN

**ViT（Dosovitskiy 2020）**：把影像切成 $16 \times 16$ 的 patch 當 token：

$$
224 \times 224 \text{ 影像} \to 14 \times 14 = 196 \text{ 個 patch} \to \text{Transformer Encoder}
$$

| | CNN（ResNet）| ViT |
|---|---|---|
| 歸納偏置 | 局部性 + 平移不變 | 無（全靠資料學）|
| 小資料集 | 更好 | 更差 |
| 大資料集（JFT-300M）| 好 | 明顯更好 |
| 長程關係 | 需很深 | 直接 Attention |

### 11.7 三者融合的現代架構

**CNN 借鑑 Transformer**：
- **ConvNeXt**（2022）：把 ResNet 一步步改成「像 Transformer」（大 kernel 7×7、LayerNorm、GELU、倒置瓶頸）→ 追平 ViT

**Transformer 借鑑 CNN**：
- **Swin Transformer**：加入局部窗口 Attention，恢復平移不變性， $O(n^2) \to O(n)$

**現代定位**：
```
RNN（LSTM/GRU）：幾乎退出主流；Mamba（SSM）是 RNN 的現代復興
CNN             ：影像特徵提取 backbone；小資料 NLP；音訊生成
Transformer     ：NLP 完全主導；大型影像/多模態模型主導
```

**一句話**：RNN 解決「序列」但無法並行；CNN 解決「並行」但感受野有限；
Transformer 用動態 Attention 同時解決兩個問題，代價是 $O(n^2)$ 記憶體；
Mamba（SSM）試圖把這個代價也消除。

---

## 12. Transformer 與 Diffusion Model

> **一句話**：Diffusion Model 定義了一個「逐步去噪」的訓練框架，骨幹網路只是其中一個模組；U-Net 是早期選擇，Transformer（DiT）是現代選擇。

### 12.1 Diffusion Model 的框架 vs 骨幹

```
Diffusion Framework
│
├── 前向過程：x₀ → x_T  （逐步加噪，固定數學）
├── 逆向過程：x_T → x₀  （學習去噪，依賴骨幹網路）
│       │
│       ├── 骨幹 = U-Net  （SD 1/2 時代）
│       └── 骨幹 = Transformer  （DiT / SD3 / Sora 時代）
└── 損失：MSE(ε̂_θ(x_t,t,c) − ε)
```

骨幹的唯一職責：給定帶噪 latent $x_t$、時間步 $t$、條件 $c$，預測加入的噪聲 $\hat\epsilon$。

---

### 12.2 Cross-Attention：文字如何影響圖像

Transformer 天然支援序列對序列的 Cross-Attention，這正是文生圖的關鍵橋梁：

$$
\text{Cross-Attn}(Q_{\text{image}}, K_{\text{text}}, V_{\text{text}})
= \text{softmax}\negthinspace\left(\frac{Q_{\text{image}} K_{\text{text}}^\top}{\sqrt{d_k}}\right) V_{\text{text}}
$$

| 角色 | 來源 | 作用 |
|---|---|---|
| **Q**（Query） | 圖像 latent patch | 「我需要什麼文字資訊？」 |
| **K, V**（Key / Value） | 文字 token（CLIP/T5） | 「文字描述的語義」 |

每個圖像 patch 透過 Attention 加權選取文字 token 的資訊 → 局部語義對齊。

**U-Net 時代（SD 1/2）**：Cross-Attention 放在 $64\times64$、 $32\times32$、 $16\times16$ 與瓶頸 $8\times8$ 層（依官方設定檔；舊版說只有後兩者，不對）。  
**DiT 時代**：有的在每個區塊加 Cross-Attention（如 PixArt-α），有的把文字與圖像接在一起做聯合注意力（MMDiT，見 12.5）。

---

### 12.3 DiT：純 Transformer 骨幹

Peebles & Xie（2022）提出 **Diffusion Transformer（DiT）**：

**Patch 化流程**：
```
Latent z ∈ R^{H×W×C}
  ↓ 切成 p×p patch（預設 p=2）
  ↓ 展開為序列 (H/p)×(W/p) 個 token
  ↓ Transformer 處理
  ↓ 重組回 H×W，預測 ε̂
```

**條件注入—adaLN-Zero**（最優方式）：

$$
y = x + \alpha\cdot F\bigl((1+\gamma) \cdot \text{LayerNorm}(x) + \beta\bigr), \qquad (\alpha,\beta,\gamma)=\text{MLP}(c,t)
$$

其中 $F$ 是注意力或前饋層。初始化時 $\alpha=\beta=\gamma=0$，每個區塊一開始都原封不動輸出 $x$，訓練較穩定（已對照 [官方程式碼](https://github.com/facebookresearch/DiT/blob/main/models.py)；舊版漏了 $\alpha$）。

**DiT 與 U-Net 的比較**（定性整理）：

| 面向 | U-Net | DiT |
|---|---|---|
| 感受野 | 堆疊 Conv，有限 | 一層 Attn = 任意 patch 連接 |
| 放大規模 | 也能放大，但結構較複雜 | 計算量越大，FID 越低 |
| 解析度彈性 | 卷積可換尺寸，但偏離訓練尺寸時品質下降 | 調整 patch 數即可改變解析度 |
| 影片擴展 | 需特殊 3D Conv | 加 3D patch + temporal PE 自然泛化 |

**規模與品質**：同樣訓練 40 萬步、不用 CFG，DiT-S/2（33M）的 FID 是 68.4，DiT-XL/2（675M）是 19.5；XL/2 訓練到 700 萬步再加 CFG，才到 2.27。

**更正**：舊版寫「43.5 → 2.3」是數字錯列，又混用不同訓練條件；「 $\text{FID}\propto\text{GFLOPs}^{-0.3}$、與 LLM 完全一致」查不到根據，已移除。完整的表見 [擴散模型 §7.2](Diffusion-Model.md#72-diffusion-transformerdit)。

---

### 12.4 Sora：時空 Patch 擴散

OpenAI Sora（2024）被認為是將 DiT 推廣到影片：

```
影片  ──→  3D Patch（空間 p×p × 時間 f frames）
      ──→  展開序列（token 數 ∝ 解析度 × 幀數）
      ──→  Transformer 全局 Attention
      ──→  預測每個 patch 的噪聲
```

**關鍵洞見**：影片只是「更長的序列」，Transformer 的 $O(n^2)$ 複雜度是代價，但 Flash Attention 大幅緩解。任意長寬比、任意時長只需改變序列長度。

---

### 12.5 模型演進時間線

```
2020  DDPM           U-Net（CNN，加少量 Self-Attention）
  │
2022  SD 1/2         U-Net + Cross-Attention（CLIP 文字條件）
  │
2022  DiT            純 Transformer 骨幹，越大越好
  │
2024  Sora           Spatial-Temporal DiT，任意長寬比影片
  │
2024  SD3 / FLUX.1   MMDiT（Multi-Modal DiT，文圖 token 聯合注意力）
```

**MMDiT（SD3/FLUX）**：文字與圖像 token 接在一起做聯合 Self-Attention，兩種 token 各用自己的權重算 Q、K、V。

---

![DiT 區塊的結構與規模比較](figures/diffusion-transformer.svg)

---

## 13. 一句話記憶

$$
\text{Transformer Block} = \underbrace{x + \text{Attn}(\text{Norm}(x))}_ {\text{跨 token 聚合資訊}} + \underbrace{x + \text{FFN}(\text{Norm}(x))}_ {\text{逐 token 非線性變換}}
$$

**深度**帶來表達能力，**寬度**帶來記憶容量，**MoE** 解耦兩者，
**Attention** 負責全局路由，**FFN** 負責局部精煉。

---

## 14. 小結、標註與沒有涵蓋的內容

記住五件事：

1. **三種注意力是同一個運算**：Self、因果 Self 與 Cross 的差別，只在能看哪些位置，以及 K、V 從哪裡來（§1.1、§1.2）。
2. **參數大多在 FFN**：標準設定占每層的 66.7%；LLaMA-3 8B 因為共用 KV 頭，占到 80.8%（§3，已驗證的算術）。
3. **殘差連接不只幫助梯度**：在隨機權重的玩具模型裡，只疊注意力約 6 層，所有 token 就變得一樣；加上殘差會慢很多（§3，已驗證）。
4. **BERT 與 GPT 主要差在遮罩**：GPT 每格的機率可以相乘成整句的機率，BERT 的不行（§9.9，已驗證）。
5. **沒有免費的長文**：Transformer 能精確回看，但每步要讀的內容越來越多；Mamba 每步成本固定，代價是細節可能遺失（§10.4、§10.7）。

**已驗證**：標「已驗證」的都是算術，或隨機權重的小型玩具模型，不是真實模型的實測；程式見各節連結。

**記憶（沒有查證）**：§6 的 MoE、§7 的倍率、§8 與 §9 的模型規格和歷史、§10 的 Mamba 效能數字、§11 與 §12 的架構比較，除了該處另有標示的以外，都是憑記憶整理。

**沒有涵蓋**：

- 訓練或執行任何真實的 Transformer、BERT、GPT 或 Mamba。
- 位置編碼的推導與注意力的逐步計算，見 [KV Cache 與 Attention 機制](KV-Cache.md)。
- 分詞器的訓練細節、優化器與學習率設定、分散式訓練。

**相關筆記**：[KV Cache 與 Attention 機制](KV-Cache.md)、[LLM 的記憶體](LLM-Memory.md)、[激活函數](Activation-Function.md)、[深度學習演化史](Deep-Learning-History.md)、[擴散模型](Diffusion-Model.md)、[Chain-of-Thought](Chain-of-Thought.md)。

---

## 參考文獻

- Vaswani, A. et al. (2017). *Attention Is All You Need*. NeurIPS.
- Brown, T. et al. (2020). *Language Models are Few-Shot Learners*. NeurIPS. (GPT-3)
- Kaplan, J. et al. (2020). *Scaling Laws for Neural Language Models*. arXiv:2001.08361.
- Hoffmann, J. et al. (2022). *Training Compute-Optimal Large Language Models*. arXiv:2203.15556. (Chinchilla)
- Touvron, H. et al. (2023). *LLaMA: Open and Efficient Foundation Language Models*. arXiv:2302.13971.
- Shazeer, N. (2020). *GLU Variants Improve Transformer*. arXiv:2002.05202. (SwiGLU)
- Zhang, B. & Sennrich, R. (2019). *Root Mean Square Layer Normalization*. NeurIPS.
- Peebles, W. & Xie, S. (2022). *Scalable Diffusion Models with Transformers*. arXiv:2212.09748. (DiT)
- Ho, J. et al. (2020). *Denoising Diffusion Probabilistic Models*. NeurIPS. (DDPM)
- Rombach, R. et al. (2022). *High-Resolution Image Synthesis with Latent Diffusion Models*. CVPR. (LDM/SD)
- Fedus, W. et al. (2022). *Switch Transformers: Scaling to Trillion Parameter Models*. JMLR. (MoE)
- DeepSeek-AI. (2024). *DeepSeek-V3 Technical Report*. arXiv:2412.19437.
