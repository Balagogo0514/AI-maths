# 調和分析（Harmonic Analysis）

調和分析研究「如何把函數分解成基本振盪（諧波）的疊加，以及這種分解能揭示什麼」。傅立葉分析是其核心，但現代調和分析更延伸至小波、圖信號、球諧等領域，為語音、影像、GNN 與 Transformer 提供共同的數學語言。

> 標示說明：**已驗證**＝用 [`tools/basics/check6.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check6.py) 重算過，後來新增的六張圖用 [`harm_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/harm_figs.py)；**搜尋**＝查過出處，但多半只讀到摘要；**記憶**＝沒有逐一查證。沒有標的歷史、年份與人名，都屬記憶。

## 1. 核心思想：分解與重建

任何信號 $f$ 可分解為基底函數 $\lbrace\phi_i\rbrace$ 的線性組合（投影）：

$$f = \sum_i \langle f, \phi_i \rangle \thinspace \phi_i$$

這條式子要求基底是**標準正交**的（彼此垂直、長度為 1）。傅立葉變換的 $e^{i\xi x}$ 是例外：頻率連續，求和要換成積分，而且它本身的能量無限大，不是 $L^2$ 裡的向量。

選不同的基底，就得到不同的分析工具：

| 基底 | 工具 | 適合信號 |
|------|------|---------|
| 複指數 $e^{inx}$ | 傅立葉級數 | 周期信號 |
| 複指數 $e^{i\xi x}$ | 傅立葉變換 | 非周期連續信號 |
| 單位根（旋轉因子） $e^{2\pi ikn/N}$ | DFT / FFT | 離散數位信號 |
| 小波 $\psi_{j,k}$ | 小波變換 | 局部不規則信號 |
| 球諧函數 $Y_l^m$ | 球諧分析 | 球面信號 |
| 圖拉普拉斯特徵向量 $u_i$ | 圖傅立葉 | 圖節點信號 |

---

## 2. 傅立葉分析

### 2.1 傅立葉級數（周期函數）

$f: [-\pi,\pi] \to \mathbb{R}$ 展開：

$$f(x) = \sum_{n=-\infty}^{\infty} c_n \thinspace e^{inx}, \quad c_n = \frac{1}{2\pi}\int_{-\pi}^{\pi} f(x) \thinspace e^{-inx} \thinspace dx$$

$c_n$ 是 $f$ 在頻率 $n$ 的「投影量」， $|c_n|^2$ 是該頻率的功率。

![傅立葉分解：信號 = 多個正弦波疊加](figures/fourier-decomposition.svg)

### 2.2 傅立葉變換（非周期函數）

$$\hat{f}(\xi) = \int_{-\infty}^{\infty} f(x) \thinspace e^{-2\pi i \xi x} \thinspace dx, \quad f(x) = \int_{-\infty}^{\infty} \hat{f}(\xi) \thinspace e^{2\pi i \xi x} \thinspace d\xi$$

$\hat{f}(\xi)$ 是**頻域表示**： $|\hat{f}(\xi)|^2$ 是頻率 $\xi$ 的功率密度（功率譜）。

### 2.3 離散傅立葉變換（DFT）與 FFT

$N$ 個樣本的 DFT：

$$X_k = \sum_{n=0}^{N-1} x_n \thinspace e^{-2\pi i kn/N}, \quad k=0,\ldots,N-1$$

**FFT（快速傅立葉變換）**：Cooley-Tukey 演算法利用 $W_N^{kn}$ 的對稱性，將 $O(N^2)$ 降至 $O(N \log N)$，是 20 世紀十大演算法之一。

```python
import numpy as np

x = np.array([1.0, 2.0, 1.0, -1.0, 1.5, 0.5, -0.5, 1.0])
X = np.fft.fft(x)        # FFT：O(N log N)
freqs = np.fft.fftfreq(len(x))
power = np.abs(X)**2      # 功率譜
x_rec = np.fft.ifft(X)   # 逆變換重建（應與 x 相同）
```

![FFT 把 8 個樣本一直對半拆開，以及三種大小的乘法次數](figures/ha-fft.svg)

<i>圖：為什麼是 $N\log N$。每拆一次長度減半，所以只有 $\log_2N$ 層，每層只做 $N/2$ 次乘法。自己寫一個來數：8 個樣本 12 次、1,024 個樣本 5,120 次，結果與 numpy 相同；最後一列是公式值（已驗證）。</i>

---

## 3. 核心定理

### 3.1 Parseval 定理（能量守恆）

$$\int_{-\infty}^{\infty} |f(x)|^2 \thinspace dx = \int_{-\infty}^{\infty} |\hat{f}(\xi)|^2 \thinspace d\xi$$

時域總能量 = 頻域總能量。傅立葉變換是 $L^2(\mathbb{R})$ 空間的**等距同構**（Hilbert 空間的酉算子）。

### 3.2 卷積定理

$$\widehat{f \ast g}(\xi) = \hat{f}(\xi) \cdot \hat{g}(\xi)$$

**時域卷積 = 頻域點乘**。這是 FFT 加速卷積（ $O(N\log N)$）的理論基礎。兩個實作上的提醒：

- FFT 相乘得到的是**循環**卷積，尾端會繞回開頭。例： $[1,2,3]$ 與 $[1,1]$，不補零得 $[4,3,5]$，補零到長度 5 才是正確的 $[1,3,5,3]$（已驗證）
- CNN 常用的 $3\times3$ 小核直接算就很快，一般不走 FFT；而且多數框架算的是「互相關」（核不翻轉），差別只在權重的排列

### 3.3 不確定性原理（Heisenberg）

$$\Delta x \cdot \Delta \xi \geq \frac{1}{4\pi}$$

這裡 $\Delta x$、 $\Delta\xi$ 是把 $\lvert f\rvert^2$、 $\lvert\hat f\rvert^2$ 當機率密度時的標準差。高斯函數剛好等於下限；三角形函數是下限的 1.096 倍（已驗證）。

信號在時域越集中（ $\Delta x$ 小），頻域就越分散（ $\Delta \xi$ 大）。**時間精確與頻率精確不能兼得**——這是所有時頻分析工具設計的根本限制。

![三種寬度的高斯：時間寬度減半，頻率寬度就加倍](figures/ha-uncertainty.svg)

<i>圖：寬度指標準差。三組的 $\Delta x\cdot\Delta\xi$ 都是 0.0796（已驗證：用數值積分算傅立葉變換）。</i>

### 3.4 Nyquist-Shannon 採樣定理

若信號最高頻率為 $f_{\max}$，採樣率需滿足：

$$f_s \gt 2 f_{\max} \quad \text{（ } 2f_{\max} \text{ 稱為 Nyquist 率）}$$

**剛好等於 2 倍不夠**：3 Hz 的正弦波用 6 Hz 取樣，每次都取在過零點，全部是 0（已驗證）。相關名詞「Nyquist 頻率」指的是 $f_s/2$，不要和 Nyquist 率混用。

違反此條件則發生**混疊（aliasing）**：高頻信號被誤判為低頻；例如用 10 Hz 取樣，7 Hz 和 3 Hz 的餘弦波取到的數字完全相同（已驗證）。影像縮放中的鋸齒感、音訊的失真均源於此。

![7 Hz 與 3 Hz 的波經過同樣的取樣點；剛好 2 倍取樣時全部取到 0](figures/ha-alias.svg)

<i>圖：上半是混疊，下半是「剛好 2 倍不夠」。每秒取 8 次時，3 Hz 的起伏就看得到了（已驗證）。從傅立葉級數看混疊的來源，見 [傅立葉級數](Fourier-Series.md) 的 Poisson 求和。</i>

---

## 4. 時頻分析

### 4.1 短時傅立葉變換（STFT）

傅立葉變換告訴「有哪些頻率」，但不告訴「何時出現」。STFT 加滑動窗函數 $w$：

$$\text{STFT}(t, \xi) = \int_{-\infty}^{\infty} f(\tau) \thinspace w(\tau - t) \thinspace e^{-2\pi i \xi \tau} \thinspace d\tau$$

輸出是二維**頻譜圖**（spectrogram） $|\text{STFT}(t,\xi)|^2$，橫軸時間、縱軸頻率。

**缺點**：窗大小固定 → 時間解析度與頻率解析度的取捨固定（受不確定性原理約束）。

**Mel 頻譜**：對頻譜圖取 Mel 濾波器組（對數頻率刻度，模擬人耳感知），是 Whisper 等語音模型的輸入。並非所有語音模型都用它：wav2vec 2.0 直接吃原始波形（搜尋：[比較研究](https://arxiv.org/abs/2308.04286)），AudioLM 用的是學出來的離散 token（記憶）。

### 4.2 小波變換（Wavelet Transform）

小波解決 STFT「窗大小固定」的問題：**高頻用短窗（時間精確），低頻用長窗（頻率精確）**：

$$W_\psi f(a, b) = \frac{1}{\sqrt{|a|}} \int_{-\infty}^{\infty} f(t) \thinspace \overline{\psi\negthinspace\left(\frac{t-b}{a}\right)} \thinspace dt$$

- $a$：**尺度**（大 = 低頻，對應長窗）
- $b$：**平移**（時間位置）
- $\psi$：**母小波**（Morlet、Daubechies、Haar 等）

**多解析度分析（MRA）**：將信號分解為不同尺度的近似係數（低頻）與細節係數（高頻），遞迴分解形成樹狀結構。JPEG 2000、醫學 EEG/fMRI 分析廣泛使用；U-Net 的多尺度跳接結構有其影子（類比）。

下圖每一格的**面積都相同**，這就是不確定性原理：能換形狀，不能縮小。

![時頻分析比較：傅立葉 vs STFT vs 小波](figures/time-frequency.svg)

---

## 5. 圖傅立葉變換與 GNN

普通傅立葉依賴「平移不變性」，對不規則圖結構不適用。**圖傅立葉變換**以圖拉普拉斯特徵向量為基底：

$$L = D - A \quad \text{（圖拉普拉斯矩陣）}, \quad L = U\Lambda U^\top \quad \text{（特徵分解）}$$

圖傅立葉變換與逆變換：

$$\hat{f} = U^\top f, \quad f = U\hat{f}$$

**圖卷積（頻域定義）**：

$$g \ast_G f = U \thinspace \hat{g}(\Lambda) \thinspace U^\top f$$

**ChebNet**：用 Chebyshev 多項式 $T_k(\tilde{L})$ 近似 $\hat{g}(\Lambda)$，避免完整特徵分解（ $O(n^3) \to O(|\mathcal{E}|k)$）。**GCN** 從 $k=1$ 出發，再做兩個簡化：把兩個係數綁成一個，並替每個節點加上自環（ $\tilde A=A+I$， $\tilde D$ 是它的度數矩陣）：

$$H^{(l+1)} = \sigma\negthinspace\left(\tilde{D}^{-1/2}\tilde{A}\tilde{D}^{-1/2} H^{(l)} W^{(l)}\right)$$

中間那個矩陣的特徵值全部落在 $(-1,1]$，最大值 1 對應最平滑的信號（40 個節點的隨機圖，已驗證）。每乘一次，不平滑的成分就縮小一些，所以 GCN 是**低通濾波器**；疊太多層，節點特徵會變得太像，稱為過度平滑（over-smoothing）。

![兩群各 4 個點的圖：三個特徵向量，以及 GCN 疊到 40 層時兩群的平均值](figures/ha-graph.svg)

<i>圖：特徵值等於「每條邊兩端相差的平方」加起來，所以它就是圖上的頻率。第二小的特徵向量剛好把兩群分成一正一負。下半用上面那個矩陣反覆相乘，兩群的平均從 1 與 0 變成 0.51 與 0.49（已驗證；沒有放進權重與非線性，實際的 GCN 會慢一些或快一些，看權重而定）。</i>

---

## 6. 球諧函數

球面 $S^2$ 上的調和分析基底：

$$Y_l^m(\theta,\phi) = \sqrt{\frac{(2l+1)(l-|m|)!}{4\pi(l+|m|)!}} \thinspace P_l^{|m|}(\cos\theta) \thinspace e^{im\phi}$$

$l$：**次數**（頻率）， $m$：**階數**（方位）。球諧函數是**球面拉普拉斯算子的特徵函數**：

$$\Delta_{S^2}Y_l^m=-l(l+1)\thinspace Y_l^m$$

例如 $Y_3^2$ 的特徵值是 $-12$（已驗證）。它和拉普拉斯方程的關係是： $r^l\thinspace Y_l^m$ 才滿足 $\nabla^2f=0$。（不同書的正負號慣例可能差一個 $(-1)^m$。）應用於：
- 量子力學：原子軌道（ $s, p, d, f$ 殼層對應 $l=0,1,2,3$）
- 3D 形狀分析與等變網路（SE(3)-Transformer）
- 全球大氣模型、球面 CNN

---

## 7. 調和分析與深度學習

### 7.1 頻率偏好（Spectral Bias / Frequency Principle）

神經網路訓練時傾向**先學低頻、後學高頻**（Rahaman et al., 2019）。下式只是幫助想像的示意，實際上沒有一刀切的頻率上限：

$$f_\theta(x) \approx \sum_{|\xi| \leq k_t} \hat{f}(\xi) \thinspace e^{2\pi i \xi x} \quad \text{（訓練步驟 } t \text{ 時的頻率截斷近似）}$$

**含義**：
- 是深度網路泛化良好的**可能原因之一**（高頻噪聲較晚才被學到），不是完整解釋
- 解釋 MLP 難以學習高頻細節（需要 Fourier Features 或位置編碼）
- 物理資訊神經網路（PINN）的收斂困難部分源於此

**實驗（已驗證）**：讓兩層、每層 64 個神經元的 tanh 網路擬合 $\sin 2\pi x+\sin 6\pi x+\sin 16\pi x$（頻率 1、3、8），記錄每個頻率還剩多少誤差，三個亂數種子取平均：

| 訓練步數 | 頻率 1 | 頻率 3 | 頻率 8 |
|---|---|---|---|
| 100 | 0.02 | 0.75 | 0.91 |
| 800 | 0.01 | 0.06 | 0.74 |
| 3,000 | 0.00 | 0.01 | 0.05 |
| 100（輸入先做傅立葉特徵） | 0.00 | 0.00 | 0.01 |

高頻不是學不會，是比較慢；把輸入換成 7.2 的傅立葉特徵，差別幾乎消失。這裡的特徵剛好包含目標的三個頻率，是對它有利的設定。

![頻率偏好實驗：低頻先學會，傅立葉特徵讓高頻也變快](figures/spectral-bias.svg)

### 7.2 Fourier Features 與位置編碼

**Random Fourier Features**：用 $\gamma(x) = [\cos(2\pi\omega_i^\top x), \sin(2\pi\omega_i^\top x)]_{i=1}^D$ 嵌入。Rahimi & Recht（2007）提出時是為了**快速近似核函數**；把它放在 MLP 前面、讓網路學得到高頻，是 Tancik 等人（2020）的工作（記憶）。

**Transformer 正弦位置編碼**：

$$PE_{pos,2i} = \sin\negthinspace\left(\frac{pos}{10000^{2i/d}}\right), \quad PE_{pos,2i+1} = \cos\negthinspace\left(\frac{pos}{10000^{2i/d}}\right)$$

不同維度對應不同頻率，使模型能以各尺度感知相對位置。**RoPE**（旋轉位置編碼）用同樣的一組頻率，但改成旋轉 Query 與 Key，LLaMA 等開放模型採用。GPT-4 的架構沒有公開，無從得知。

### 7.3 影像壓縮（DCT / JPEG）

DCT（離散餘弦變換，傅立葉的實數版本）：

$$X_k = \sum_{n=0}^{N-1} x_n \cos\negthinspace\left(\frac{\pi k(2n+1)}{2N}\right)$$

JPEG 對每個 $8\times8$ 圖塊做 2D DCT，對低頻係數（人眼敏感）高精度保留，對高頻係數（人眼不敏感）量化截斷，實現有損壓縮。

![平滑與有邊緣的圖塊，分別只留 1、6、15、64 個低頻係數](figures/ha-dct.svg)

<i>圖：平滑的地方留 6 個係數，誤差就只剩 4.1；有邊緣的地方留 15 個還有 30.4，這就是 JPEG 壓得太重時，文字與輪廓旁邊會糊、有雜紋的原因（已驗證誤差值）。真正的 JPEG 不是直接丟掉高頻，而是把它們除以較大的數再取整數，這裡是簡化。</i>

### 7.4 注意力機制的頻率觀點

有人把 multi-head attention **比喻**成不同頻率尺度上的查詢：有的頭看鄰近的詞，有的頭看遠處。這只是比喻，「語義頻率」沒有嚴格定義，本筆記也沒有查到「高頻頭管句法、低頻頭管語義」的證據。

---

## 8. 掛谷猜想：調和分析的核心難題

> **掛谷宗一（1917）**：在平面上把一根單位長度的針旋轉 360°，最小需要多少面積？

直覺答案是圓盤（面積 $\pi/4$），但 **Besicovitch（1928）** 震驚地證明：可以在**任意小面積**內完成！這類集合稱為 **Besicovitch 集**；更早（1919）他已造出面積為 0、卻包含每個方向線段的集合（年份為記憶）。

### 8.1 掛谷猜想

**定義**： $\mathbb{R}^n$ 中的**掛谷集**（Kakeya set）是一個包含每個方向上至少一條單位線段的集合。

**猜想**： $\mathbb{R}^n$ 中的掛谷集的 Hausdorff 維度 $= n$（體積可以為零，但維度必須最大）。

| 維度 | 狀態 |
|------|------|
| $\mathbb{R}^2$ | 已解決（Davies 1971，維度確實為 2） |
| $\mathbb{R}^3$ | **Hong Wang 與 Joshua Zahl 於 2025 年 2 月公布證明**（搜尋：[arXiv 2502.17655](https://arxiv.org/abs/2502.17655)） |
| $\mathbb{R}^n$， $n \geq 4$ | 仍未解決 |

### 8.2 與調和分析的深層連結

**有限版本可以直接數**：把平面換成 $q\times q$ 的有限平面（座標對質數 $q$ 取餘數），要求每個方向各有一條完整的線。窮舉得到最少需要 7 格（共 9 格）、17 格（共 25 格）、31 格（共 49 格），對應 $q=3,5,7$（已驗證），都等於 $\frac{q(q+1)}2+\frac{q-1}2$。佔的比例始終超過一半，不會像實數平面那樣縮到 0。

![5×5 平面上六個方向各一條線，疊起來只佔 17 格](figures/ha-kakeya.svg)

<i>圖： $q=5$ 的一種最省排法。每兩條線都會相交，交得越平均，省得越多（已驗證：窮舉 15,625 種）。</i>

表面是幾何問題，本質是「**傅立葉振盪能量如何在不同方向分布**」的問題：

**傅立葉限制猜想（Restriction Conjecture）**： $L^p$ 函數的傅立葉變換限制在球面上，對哪些 $p,q$ 有 $L^q$ 估計？（不是所有指數都成立，猜想說的就是確切範圍。）

$$\left\Vert\hat{f}\big|_ {S^{n-1}}\right\Vert_{L^q(S^{n-1})} \leq C \Vert f\Vert_{L^p(\mathbb{R}^n)}$$

**連結**：限制猜想蘊含掛谷猜想。分析傅立葉積分時，能量沿**細長管子**（tube）傳播，管子的方向分布正是掛谷集的幾何——若掛谷集可以很「細」（維度 $\lt n$），就意味著振盪積分可以病態集中，破壞諸多重要估計式。

**解耦定理（Decoupling Theorem，Bourgain & Demeter 2015）**：

$$\left\Vert\sum_\tau f_\tau\right\Vert_{L^p}^2 \lesssim_\varepsilon \delta^{-\varepsilon} \sum_\tau \Vert f_\tau\Vert_{L^p}^2$$

（對拋物面， $2\le p\le\frac{2(n+1)}{n-1}$；記憶。）它帶來了環面上 Strichartz 估計（PDE）的結果，其後 Bourgain、Demeter 與 Guth 再用它的曲線版本證出 Vinogradov 均值定理的主猜想（數論）。它沒有解決掛谷猜想；核心正是控制不同方向振盪函數的「干涉」。

### 8.3 Hong Wang 與 Zahl 的 $\mathbb{R}^3$ 證明（2025）

論文題目是〈凸集聯集的體積估計，以及三維掛谷集猜想〉（[arXiv 2502.17655](https://arxiv.org/abs/2502.17655)，搜尋，只讀摘要）。大意是：

1. 把線段加粗成半徑 $\delta$ 的細管，問「這些管子的聯集體積能多小」
2. 先處理「黏性」（sticky）情形：方向相近的管子也靠在一起，在每個尺度都長得差不多。這是兩人先前的論文
3. 再證明一般情形可以化約到黏性情形。做法是在各種尺度之間反覆歸納，並把估計從管子推廣到一般的**凸集**

Larry Guth 寫了綜述 [The Kakeya conjecture, after Wang and Zahl](https://arxiv.org/abs/2604.03416)（搜尋，只讀摘要）。

**更正**：舊版說這個證明用的是「多項式方法」，不對。多項式方法解決的是**有限體**版本（Dvir，2008 年，記憶），也就是 8.2 那種 $q\times q$ 平面的高維推廣。

**跨學科連結**：

- 限制猜想 ⟹ 掛谷猜想（單向；反過來目前不知道）
- 限制型估計 ⟹ Strichartz 估計（PDE）
- 解耦定理 ⟹ 環面上的 Strichartz 估計，以及 Vinogradov 均值定理（數論）

---

## 9. 小結

| 概念 | 核心要點 |
|------|---------|
| 傅立葉變換 | 時域 ↔ 頻域； $\hat{f}(\xi)$ 量化頻率成分 |
| FFT | Cooley-Tukey 分治； $O(N^2) \to O(N\log N)$ |
| Parseval 定理 | 時頻能量守恆；傅立葉為 $L^2$ 酉算子 |
| 卷積定理 | 時域卷積 = 頻域點乘；FFT 加速卷積的基礎 |
| 不確定性原理 | $\Delta x \cdot \Delta\xi \geq 1/(4\pi)$；時頻不可兼得 |
| Nyquist 定理 | 採樣率需 $\gt 2f_{\max}$；違反則混疊 |
| STFT | 滑動窗傅立葉；固定時頻解析度 |
| 小波 | 多尺度分析；高頻短窗/低頻長窗 |
| 圖傅立葉 | 拉普拉斯特徵向量為基底；GCN 的頻域根基 |
| Spectral Bias | 網路先學低頻；加傅立葉特徵可改善 |
| RoPE | 旋轉位置編碼；現代 LLM 的位置感知機制 |

---

## 10. 相關筆記與沒有涵蓋的內容

- [傅立葉級數](Fourier-Series.md)、[希爾伯特空間](Hilbert-Space.md)：第 2、3 節的完整推導
- [圖論](Graph-Theory.md)：第 5 節的圖與拉普拉斯矩陣
- [Transformer](Transformer.md)：位置編碼與注意力

沒有涵蓋：傅立葉級數收斂的嚴格條件、小波基底的構造、掛谷與解耦定理的證明、NTK 理論（只做了一個小實驗）。
