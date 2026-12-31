# 奇異值分解（Singular Value Decomposition, SVD）

奇異值分解是線性代數最核心的分解定理：**任何矩陣**（無論形狀、是否可逆）都能分解為三個幾何意義清晰的矩陣之積。PCA、推薦系統、LoRA 微調、最小二乘法……幾乎所有資料分析與 AI 方法的底層都能找到它的身影。

> 標示「（已驗證）」者，是我用程式 [`tools/basics/check.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check.py) 算過的結果（隨機例子與數值計算，不是證明；§3 到 §7 新增的六張圖用 [`tools/basics/svd_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/svd_figs.py)）；「搜尋」為查過來源、只讀搜尋摘要；其餘未標示的是標準說法，依記憶整理。更正紀錄與沒有涵蓋的部分見文末。

> 用詞：本文的**欄**指 column（直的），與 [矩陣筆記](Matrix.md) 相同；台灣教科書常叫「行」。

## 1. 定義

任何 $m \times n$ 實矩陣 $A$ 都可以分解為：

$$\boxed{A = U \Sigma V^\top}$$

| 矩陣 | 大小 | 性質 | 意義 |
|------|------|------|------|
| $U$ | $m \times m$ | 正交： $U^\top U = I$ | **左奇異向量**（輸出空間的旋轉，可能含鏡射） |
| $\Sigma$ | $m \times n$ | 對角， $\sigma_1 \geq \cdots \geq \sigma_r \gt 0$ | **奇異值**（各方向的縮放量） |
| $V$ | $n \times n$ | 正交： $V^\top V = I$ | **右奇異向量**（輸入空間的旋轉，可能含鏡射） |

其中 $r = \text{rank}(A)$，奇異值按降序排列： $\sigma_1 \geq \sigma_2 \geq \cdots \geq \sigma_r \gt 0$。

---

## 2. 幾何直覺

任何線性變換 $A: \mathbb{R}^n \to \mathbb{R}^m$ 由三個步驟組成：

$$x \xrightarrow{V^\top} \text{旋轉} \xrightarrow{\Sigma} \text{各軸縮放} \xrightarrow{U} \text{旋轉}$$

把 $\mathbb{R}^n$ 中的**單位球**經 $A$ 映射後，得到 $\mathbb{R}^m$ 中的**橢球體**，各主軸長度正好是奇異值 $\sigma_1 \geq \sigma_2 \geq \cdots$，方向正好是 $U$ 的欄向量。

![SVD 幾何直覺：單位圓先轉、再沿軸拉、再轉，變成橢圓](figures/svd-geometry.svg)

<i>圖： $`A=\begin{pmatrix}2&1\\0&1\end{pmatrix}`$， $\sigma_1=2.288$、 $\sigma_2=0.874$，相乘等於 $\lvert\det A\rvert=2$（已驗證， [`tools/basics/redraw3.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw3.py)）。這個例子的 $U$、 $V$ 都是純旋轉；行列式為負的矩陣，其中一步要多一次鏡射。</i>

**關鍵洞見**： $v_1$ 是「輸入空間中被拉伸最多的方向」， $v_2$ 是「與 $v_1$ 垂直的方向裡被拉伸最多的」，依此類推； $U$ 的欄向量 $u_i$ 是「輸出空間中被拉伸到的方向」，拉伸倍率為 $\sigma_i$。

---

## 3. 與特徵分解的關係

奇異值是 $A^\top A$（或 $AA^\top$）特徵值的平方根：

$$A^\top A = V \Sigma^\top \Sigma V^\top \quad \Rightarrow \quad \sigma_i = \sqrt{\lambda_i(A^\top A)}$$

- $V$ 的欄 = $A^\top A$ 的特徵向量（右奇異向量）
- $U$ 的欄 = $AA^\top$ 的特徵向量（左奇異向量）

兩邊的特徵向量不能各自任選：選定 $v_i$ 之後， $u_i$ 就由 $u_i = Av_i/\sigma_i$ 決定，否則正負號會對不上。

![往不同方向輸入，長度變成幾倍：奇異向量在最高點與最低點，特徵向量不是](figures/svd-stretch.svg)

<i>圖：和 §2 同一個 $A$。奇異向量剛好是拉伸最多與最少的方向，倍率就是奇異值；特徵向量（方形）是「方向不變」的那兩個，倍率 2 和 1，既不是最大也不是最小（已驗證）。</i>

**為何 SVD 比特徵分解更通用？**

| | 特徵分解 $A = Q\Lambda Q^{-1}$ | SVD $A = U\Sigma V^\top$ |
|---|---|---|
| 適用矩陣 | 方形且可對角化 | **任意形狀** |
| 存在性 | 不保證 | **永遠存在** |
| 分解唯一性 | 否（特徵向量可縮放） | 奇異值唯一（向量方向可能不唯一） |

---

## 4. 低秩近似：Eckart-Young 定理

將 SVD 展開為秩-1 矩陣之和：

$$A = \sum_{i=1}^{r} \sigma_i \thinspace u_i v_i^\top$$

![字母 T 等於兩層秩 1 的圖相加](figures/svd-layers.svg)

<i>圖：7×7 的字母 T 只有兩個不是 0 的奇異值，所以兩層相加就完全還原。每一層的每一列都是同一排數字的倍數，單獨一層畫不出 T（已驗證）。</i>

截取前 $k$ 項，得到**最佳秩-$`k`$ 近似**：

$$A_k = \sum_{i=1}^{k} \sigma_i \thinspace u_i v_i^\top = U_k \Sigma_k V_k^\top$$

**Eckart-Young 定理（1936）**：在所有秩不超過 $k$ 的矩陣中， $A_k$ 使 Frobenius 範數誤差最小：

$$A_k = \arg\min_{\text{rank}(B)\leq k} \Vert A - B\Vert_F, \quad \Vert A - A_k\Vert_F = \sqrt{\sigma_{k+1}^2 + \cdots + \sigma_r^2}$$

換成譜範數， $A_k$ 也是最佳的，誤差是 $\sigma_{k+1}$。（已驗證：100 個隨機 $8\times6$ 矩陣取 $k=2$，誤差公式相符；用交替最小平方直接找秩 2 的矩陣，沒有一次比 $A_k$ 更好。）

![只留前 1、3、8 項還原一張 48×48 的圖，以及它的奇異值](figures/svd-lowrank.svg)

上圖的圖像與誤差是實際算出來的（已驗證， [`tools/basics/redraw2.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw2.py)）：48×48 的簡單圖形，留 8 項時相對誤差 7%，並與上面的誤差公式相符。

**壓縮比**：儲存完整 $A$ 需 $mn$ 個數，儲存 $A_k$ 只需 $k(m + n + 1)$ 個數。當 $k \ll \min(m,n)$ 時效果顯著。例： $1000 \times 1000$ 圖片取 $k=50$ → 壓縮 10 倍，視覺品質通常已足夠。

---

## 5. 重要指標

| 指標 | 公式 | 意義 |
|------|------|------|
| **秩** | $r = \lvert\lbrace\sigma_i \gt 0\rbrace\rvert$ | 線性獨立的欄數 |
| **Frobenius 範數** | $\Vert A\Vert_F = \sqrt{\sum_i \sigma_i^2}$ | 所有元素平方和的根 |
| **譜範數** | $\Vert A\Vert_2 = \sigma_1$ | 最大拉伸量 |
| **條件數** | $\kappa(A) = \sigma_1 / \sigma_r$ | 數值穩定性；越大越病態 |
| **偽逆** | $A^+ = V \Sigma^+ U^\top$ | 最小範數最小二乘解 |

**條件數的意義**：解線性系統 $Ax = b$ 時，**相對**誤差的放大倍率最大為 $\kappa(A)$（已驗證：100 個隨機 $6\times6$ 矩陣，選最壞的 $b$ 與誤差方向時，放大率剛好等於 $\kappa$）；若 $\kappa \gg 1$，微小的 $b$ 誤差會造成 $x$ 劇烈變動。正則化（Regularization）能降低條件數：嶺迴歸把 $A^\top A$ 的特徵值從 $\sigma_i^2$ 變成 $\sigma_i^2+\lambda$，等於墊高最小的那幾個。

![條件數大時，右邊改一點解就跑很遠；嶺迴歸壓低小奇異值的放大倍率](figures/svd-condition.svg)

<i>圖：上，右邊的一個數加 0.05。兩條線垂直時解幾乎不動；兩條線快要平行時（ $\kappa=82$），右邊只變 1.75%，解卻從 $(1,1)$ 跑到 $(0,2)$。下，嶺迴歸把放大倍率從 $1/\sigma$ 改成 $\sigma/(\sigma^2+\lambda)$，代價是解會有一點偏（已驗證）。</i>

---

## 6. 偽逆與最小二乘

求解超定系統 $Ax \approx b$（ $m \gt n$，方程比未知數多）的最小二乘解：

$$x^{\ast} = A^+ b = V \Sigma^+ U^\top b, \quad \Sigma^+_{ii} = \begin{cases} 1/\sigma_i & \sigma_i \gt 0 \cr 0 & \text{otherwise} \end{cases}$$

這等價於 $\min_x \Vert Ax - b\Vert_2$，數值穩定性遠優於直接求法方程 $(A^\top A)x = A^\top b$（後者條件數為 $\kappa^2$，已驗證）。

![同樣的最小平方問題，法方程的誤差比 SVD 大很多](figures/svd-lstsq.svg)

<i>圖： $30\times8$ 的隨機問題，正確答案已知，每種條件數做 30 次取中位數。 $\kappa$ 每乘 10，SVD 的誤差大約乘 10，法方程大約乘 100；到 $\kappa=10^8$ 時，法方程的答案已經錯一成以上（已驗證，雙精度）。條件數小的時候兩者差不多。</i>

---

## 7. SVD 在 AI 的應用

### 7.1 PCA（主成分分析）

資料矩陣 $X \in \mathbb{R}^{n \times d}$（ $n$ 筆樣本， $d$ 維特徵，已中心化），對 $X$ 做 SVD：

$$X = U \Sigma V^\top \quad \Rightarrow \quad \text{主成分方向} = V \text{ 的欄}$$

前 $k$ 個主成分捕捉最大方差， $A_k$ 是在 $k$ 維子空間中對 $X$ 的最佳重建。

**變異數解釋比**（explained variance ratio）：

$$\text{EVR}_ k = \frac{\sum_{i=1}^k \sigma_i^2}{\sum_{i=1}^r \sigma_i^2}$$

![PCA 在一團斜斜的點裡找到最長的方向](figures/svd-pca.svg)

<i>圖：60 個隨機點，兩個主成分互相垂直。第 1 主成分是 32°，和產生資料時用的 30° 差一點，因為點數有限（已驗證）。維度很高時，雜訊本身也會有大的奇異值，怎麼分辨見 [特徵值與矩陣分解 §7](Matrix-Factorization.md#7-pca-的陷阱雜訊也有主成分)。</i>

### 7.2 推薦系統（矩陣分解）

用戶-物品評分矩陣 $R \approx U_k \Sigma_k V_k^\top$：將用戶與物品同時嵌入 $k$ 維潛在語義空間，預測未評分項目。Netflix Prize 讓矩陣分解廣為人知，但有兩點要分清楚：評分矩陣大多是空格，不能直接做 SVD，實際做法是只對已知評分做最佳化；冠軍方案是很多模型的組合，矩陣分解是其中重要的一部分（記憶）。

### 7.3 LSA（潛在語義分析）

詞-文件矩陣 $\xrightarrow{\text{SVD}}$ 語義空間：語義相近的詞在低維空間中距離接近，是 word2vec 之前 NLP 的基礎方法。

![從沒一起出現的「車」與「汽車」，壓到 2 維後變得相近](figures/svd-lsa.svg)

<i>圖：自己編的 6 個詞、7 份文件。「車」和「汽車」從不同時出現，但都和「引擎」一起出現過，壓縮後相似度從 0 變成 0.82。「車」和「貓」也從 0 升到 0.18，因為第 7 份文件把兩個主題連在一起（已驗證）。這是小例子，不代表真實語料的效果。</i>

### 7.4 LoRA：語言模型的低秩微調

預訓練大模型的**權重更新量**可用低秩矩陣近似：

$$W = W_0 + \Delta W, \quad \Delta W = B A, \quad B \in \mathbb{R}^{d \times r},\mkern5mu A \in \mathbb{R}^{r \times k},\mkern5mu r \ll \min(d,k)$$

假設 $\Delta W$ 本質上是低秩的，只訓練 $A, B$ 兩個小矩陣，可凍結 $W_0$，訓練參數量從 $dk$ 降至 $r(d+k)$。例如 $4096\times4096$ 的權重取 $r=8$，只需訓練原來的 0.39%（已驗證）。這是開放權重模型常見的微調方法。

### 7.5 注意力機制的穩定性

Transformer 的 $W_Q, W_K, W_V$ 的奇異值分布影響訓練穩定性。譜正規化（Spectral Normalization）直接對 $\sigma_1(W)$ 加限制，使每層不過度放大訊號與梯度；它最早是為了穩定 GAN 的判別器而提出（記憶）。

![SVD 在 AI 的應用概覽](figures/svd-applications.svg)

---

## 8. 計算方式

實際計算不直接解 $A^\top A$ 的特徵值（數值精度差），而是用 **Golub-Kahan 二對角化** + QR 迭代，複雜度 $O(mn \cdot \min(m,n))$。

大型矩陣只需要前幾個奇異值時，使用**截斷 SVD**，隨機化 SVD（Randomized SVD）是其中一種算法：

$$\text{只計算前 } k \text{ 個奇異值/向量，複雜度} O(mnk)$$

```python
import numpy as np

A = np.random.randn(1000, 500)
U, s, Vt = np.linalg.svd(A, full_matrices=False)  # 經濟型 SVD

# 低秩近似（取前 k=50 個）
k = 50
Ak = U[:, :k] @ np.diag(s[:k]) @ Vt[:k, :]

# 重建誤差
print(f"Frobenius error: {np.linalg.norm(A - Ak, 'fro'):.4f}")
print(f"Explained variance: {(s[:k]**2).sum() / (s**2).sum():.4f}")
```

---

## 9. 小結

| 概念 | 核心要點 |
|------|---------|
| $A = U\Sigma V^\top$ | 旋轉 × 縮放 × 旋轉；任意矩陣永遠存在 |
| 奇異值 $\sigma_i$ | $A^\top A$ 特徵值的平方根；資訊重要性排序 |
| Eckart-Young | 截斷 $k$ 項 = Frobenius 範數最佳低秩近似 |
| 條件數 $\kappa$ | $\sigma_1/\sigma_r$；衡量數值穩定性 |
| 偽逆 $A^+$ | 最小二乘的數值穩定解 |
| PCA | 資料矩陣 SVD 的右奇異向量 = 主成分方向 |
| LoRA | 低秩假設 $\Delta W = BA$；微調參數量大幅下降 |

## 10. 更正紀錄、沒有涵蓋與相關筆記

**這次更正的地方**

- 原文說每個 $v_i$ 都是「被最大拉伸的方向」，只有 $v_1$ 是。
- 原文說正則化「給 $\sigma_i$ 加上下限」，嶺迴歸其實是在 $\sigma_i^2$ 上加一個常數。
- 原文說「GPT-4 等模型微調常用 LoRA」，沒有公開來源，已改寫。
- 原文把截斷 SVD 與隨機化 SVD 當成同一件事；前者是目標，後者是其中一種算法。

SVD 存在性與 Eckart–Young 定理的證明、隨機化 SVD 的實測，見 [特徵值與矩陣分解 §6](Matrix-Factorization.md#6-svd任何矩陣都能拆)。

**沒有涵蓋**：Golub–Kahan 演算法的細節。真實語料上的 LSA、推薦系統的實測。§7 的應用概覽圖只檢查了文字，沒有重畫。

**相關筆記**：[矩陣筆記 §12](Matrix.md#12-svd-奇異值分解) 從外積的角度介紹 SVD；[希爾伯特空間](Hilbert-Space.md) 把低秩近似看成投影。
