# 擴散模型（Diffusion Models）

擴散模型（Diffusion Model）的靈感來自**熱力學第二定律**：有序系統在噪聲擾動下逐漸趨於無序。若能學會**逆轉**這個擴散過程，就能從純雜訊生成真實資料。擴散模型（與近親流匹配）是目前圖像、影片、音訊、蛋白質與分子生成的主流方法之一。

> 標示說明：**已驗證**＝用 [`tools/basics/check6.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check6.py) 重算過；**搜尋**＝查過出處，但多半只讀到摘要；**記憶**＝沒有逐一查證。沒有標的歷史、年份與人名，都屬記憶。

## 0. 為什麼要加噪再去噪？（而不是直接學）

> 這是理解擴散模型的**最根本問題**。

### 0.1 直接學圖像分布，為何失敗？

想生成圖像 = 從真實圖像分布 $p(x)$ 中採樣。

**問題在於**： $p(x)$ 是一個極其複雜的高維分布——

```
圖像空間的維度 = 512 × 512 × 3 = 786,432 維
其中「有效圖像」（貓、狗、風景…）只佔極微小的一層薄薄流形
剩下幾乎全部的空間都是「無意義的像素噪聲」
```

**直接生成的嘗試（GAN）**：

```
隨機噪聲 z → [生成器 G] → 圖像 x̂
                              ↓
                        [判別器 D] → 真 or 假？
```

G 和 D 在**博弈**（minimax），訓練訊號不穩定：
- G 找到一種能騙過 D 的「捷徑」→ **模式崩塌**（只生成幾種圖）
- D 訓練太好 → G 梯度消失，學不了
- 收斂條件苛刻，需要大量調參

**插值現有圖像？**

```
(貓的圖像 + 狗的圖像) / 2 = ？
```

在像素空間插值的結果是兩張圖的**模糊疊加**，不是有效圖像。  
高維空間中，兩個真實資料點之間幾乎全是「無效圖像」（維度詛咒）。

---

### 0.2 Score Function：破局的數學洞見

**換一個問題**：不直接生成圖像，而是學習「**方向**」——

$$
\nabla_x \log p(x) \quad \text{（Score Function，分數函數）}
$$

這個梯度的物理意義：**從任意一張圖出發，往哪個方向微調像素，能讓它更像真實圖像？**

有了 Score Function，就能從任意點出發（包括純噪聲），沿梯度「走」到真實圖像的高密度區域。

**去噪 = 學習 Score Function（Tweedie 公式）**：

$$
\hat{x}_ 0 = \frac{x_t + (1-\bar\alpha_t)\nabla_{x_t}\log p(x_t)}{\sqrt{\bar\alpha_t}}
\quad \Longleftrightarrow \quad
\hat\epsilon^{\ast}(x_t,t) = -\sqrt{1-\bar\alpha_t}\mkern5mu\nabla_{x_t}\log p(x_t)
$$

訓練神經網路預測噪聲 $\hat\epsilon_\theta(x_t, t)$，等價於學習各噪聲等級的 Score Function。

---

### 0.2.5 GAN 失敗的數學原因（更深層）

判別器達到最佳時，GAN 的原始損失等價於最小化 **JS 散度**：

$$\mathcal{L}_ {\text{GAN}} = \mathbb{E}[\log D(x)] + \mathbb{E}[\log(1-D(G(z)))] \equiv 2\thinspace\text{JS}(p_{\text{data}} \Vert p_{\text{gen}}) - 2\log 2$$

**訓練初期的梯度消失**：當 $p_{\text{gen}}$ 和 $p_{\text{data}}$ 幾乎不重疊（維度詛咒下幾乎必然如此）：

$$\text{JS}(p_{\text{data}} \Vert p_{\text{gen}}) = \log 2 \quad\text{（常數）} \implies \nabla_\theta \mathcal{L} = 0$$

這是「判別器完美」時的理論極限；實務上常改用不會飽和的損失來避開。WGAN 改用 Wasserstein 距離緩解此問題，但博弈本質不變：  
Generator 和 Discriminator 的**博弈均衡**（Nash equilibrium）極難達到，  
Generator 可能只找「欺騙 D 的捷徑」而不生成多樣圖像 → 模式崩塌。

---

### 0.2.6 Score Function 為何繞過正規化常數？

學習分布 $p(x)$ 通常需要能量模型： $p(x) = e^{-E_\theta(x)} / Z_\theta$，
其中 $Z_\theta = \int e^{-E_\theta(x)} dx$ 在高維中**不可計算**。

但 **Score Function** $s(x) = \nabla_x \log p(x)$ 把 $Z$ 自動消掉：

$$s(x) = \nabla_x \log \frac{e^{-E(x)}}{Z} = \underbrace{-\nabla_x E(x)}_ {\text{可計算}} - \underbrace{\nabla_x \log Z}_ {= 0,\ Z\text{ 不依賴 }x}$$

**Hyvärinen（2005）Score Matching**：用 Fisher 散度訓練，完全不需要 $Z$（關鍵是分部積分，證明見 [變分法](Calculus-of-Variations.md)）：

$$\mathcal{L}_ {\text{SM}} = \mathbb{E}_ {p(x)}\negthinspace\left[\text{tr}(\nabla_x s_\theta(x)) + \tfrac{1}{2}\Vert s_\theta(x)\Vert^2\right]$$

**問題**：需要計算 Jacobian 的跡，大約要做 $d$ 次反向傳播， $d=786{,}432$ 時代價巨大。

**Vincent（2011）Denoising Score Matching 的解法**：加噪聲後 score 有閉合形式：

$$\nabla_{x_t} \log q(x_t | x_0) = -\frac{x_t - \sqrt{\bar\alpha_t}\thinspace x_0}{1-\bar\alpha_t} = -\frac{\epsilon}{\sqrt{1-\bar\alpha_t}}$$

因此訓練目標變成：**「預測加入的噪聲 $\epsilon$」**，完全不需要計算 Jacobian，
每個樣本只要一次反向傳播。這就是為什麼 $\hat\epsilon_\theta(x_t,t)$ 等價於估計 score function。

---

### 0.2.7 高維典型集：高斯雜訊不能直接取平均

高維空間有一個反直覺的現象——**典型集（Typical Set）**：

$$\text{高維高斯 } \mathcal{N}(0, I_d) \text{ 的質量集中在半徑} \approx \sqrt{d} \text{ 的球殼上}$$

驗證： $\mathbb{E}[\Vert x\Vert^2] = d$， $\text{Var}(\Vert x\Vert^2) = 2d$，故 $\Vert x\Vert \approx \sqrt{d}$ 以高概率成立。

**對插值的影響**：兩個獨立的高斯雜訊向量取平均，長度只剩原來的 $1/\sqrt2\approx0.707$ 倍（20 萬維，已驗證），掉到球殼內側、模型沒見過的地方。所以在**雜訊空間**插值時，常改走球面上的弧線（球面插值，slerp）。

**更正**：舊版把這個現象套在圖像上，說它是「插值後變暗、變模糊」與「VAE 模糊」的根源，不對：

- 圖像不是高斯分布。兩張圖取平均，**平均亮度不變**（已驗證）；變差的原因是疊影與對比下降，如 0.1 節所說，兩張真實圖像的中點通常不是真實圖像
- VAE 偏模糊，常見的解釋是用均方誤差重建：不確定時輸出「所有可能的平均」，細節就被抹掉

---

### 0.3 為什麼分多步？（難問題 → T 個簡單問題）

| 方式 | 任務難度 | 結果 |
|---|---|---|
| 一步：純噪聲 → 完整圖像 | 極難（等同直接學 $p(x)$） | 學不好 |
| T 步：每步只去一點噪聲 | 每步容易 | 穩定收斂 |

**每步的任務**：「這張圖加入了 $\epsilon \sim \mathcal{N}(0,I)$，請把它找出來。」  
這是一個**清晰的回歸問題**，損失函數是簡單的 MSE：

$$
\mathcal{L} = \mathbb{E}_ {t, x_0, \epsilon}\negthinspace\left[\Vert\epsilon - \hat\epsilon_\theta(x_t, t)\Vert^2\right]
$$

沒有對抗、沒有博弈，訓練通常穩定得多。目標是單純的 MSE，但神經網路仍是非凸的，並沒有保證收斂到最佳。

---

### 0.4 多尺度學習：自動由粗到細

不同噪聲等級迫使模型學不同粒度的特徵：

```
（概念示意）
t 大（高噪聲）→ 從模糊輪廓中去噪 → 學全局結構（這張圖大概是什麼？）
t 中（中噪聲）→ 半清晰圖中去噪   → 學部位關係（眼睛在哪裡？）
t 小（低噪聲）→ 幾乎清晰的圖去噪 → 學精細細節（毛髮紋理、邊緣銳利度）
```

就像畫家的工作流程：**先打草稿確定構圖，再細化輪廓，最後刻劃細節。**

---

### 0.4.5 SDE 完整理論——為什麼逆向過程必然存在

**前向 SDE（Itô 微分方程）**：

$$dx = \underbrace{f(x,t)}_ {\text{漂移項}} dt + \underbrace{g(t)}_ {\text{擴散係數}} dW$$

DDPM 對應 $f(x,t) = -\frac{\beta(t)}{2}x$（Ornstein-Uhlenbeck 過程），這個 SDE 能將（變異數有限的）任意分布逐漸推向 $\mathcal{N}(0,I)$。其中 $dW$ 是布朗運動的增量；為什麼加上往原點的拉力後變異數不會無限變寬，見 [布朗運動 §8](Brownian-Motion.md#8-加上漂移隨機微分方程)。

**Anderson（1982）逆向 SDE 定理**：

$$dx = \underbrace{\left[f(x,t) - g(t)^2\thinspace\nabla_x\log p_t(x)\right]}_{\text{逆向漂移 = 前向漂移 − g²×score}} dt + g(t)\thinspace d\bar W$$

如果 score 完全正確、起點也正好是 $p_T$，這個方程會**還原出原始分布** $p_{\text{data}}(x)$（不是還原某一張特定的圖），
唯一需要的額外項是 **score function** $\nabla_x\log p_t(x)$。

**關鍵洞見**：
- 前向 SDE 完全由人設計（選 $\beta(t)$），不需要訓練
- 逆向 SDE 存在性是**數學定理**，只要知道 score 就可以反轉
- 神經網路的唯一工作：學習各時間步的 score（即學 $\hat\epsilon_\theta$）

**DDPM / DDIM 的統一視角**：

| 方法 | 採樣方程 | 隨機性 | 步數 |
|---|---|---|---|
| DDPM | 離散化逆向 **SDE**（有 $\sigma_t z$ 隨機項） | 有 | 1000 步 |
| DDIM | 離散化逆向 **ODE**（去掉隨機項） | 無（確定性） | 50 步 |
| DPM-Solver | 高階 ODE 求解器（最高三階） | 無 | 10–20 步 |

**少走幾步差多少？**（已驗證）取一維、兩個峰的資料分布，score 直接用公式算（沒有神經網路誤差），只改變步數，量「生成樣本與真樣本的平均距離」（Wasserstein-1）：

| 步數 | 確定性（DDIM） | 隨機（DDPM 式） |
|---|---|---|
| 5 | 0.301 | 0.391 |
| 10 | 0.119 | 0.201 |
| 20 | 0.053 | 0.106 |
| 50 | 0.022 | 0.050 |
| 1,000 | 0.013 | 0.007 |

兩批真樣本之間的距離約 0.015，所以 1,000 步時兩者都已和真樣本分不出來。步數少時，確定性取樣大約只有一半的誤差。

![取樣步數與誤差：確定性取樣用較少步數達到同樣品質](figures/diffusion-steps.svg)

---

### 0.5 四種生成模型的本質比較

星號是粗略印象，不是量測結果；同一類方法之間差異很大。

| 方法 | 核心思路 | 訓練穩定性 | 分布覆蓋 | 生成品質 | 速度 |
|---|---|---|---|---|---|
| **GAN** | 對抗博弈，直接生成 | ✗ 不穩定 | ✗ 模式崩塌 | ★★★★ | ★★★★★ |
| **VAE** | 壓縮到 latent 再還原 | ✓ 穩定 | ✓ 覆蓋全 | ★★ | ★★★★★ |
| **Flow** | 可逆映射，精確 $p(x)$ | ✓ 穩定 | ✓ 精確 | ★★★ | ★★★ |
| **Diffusion** | Score Function，分步去噪 | ✓ 最穩定 | ✓ 覆蓋全 | ★★★★★ | ★★（DDIM緩解）|

**Diffusion 訓練穩定的三個原因**：
1. **回歸問題**，不是博弈——損失函數是 MSE，梯度方向明確
2. **逐步監督**——每個時間步 $t$ 都有自己的監督訊號，不必等整條鏈跑完
3. **較少模式崩塌**——損失涵蓋每一筆訓練資料；但很少見的類型仍可能學不好

---

![上圖：S 形曲線上任兩點的中點多半掉到曲線外；下圖：雜訊大與雜訊小時的 score 方向](figures/diffusion-why.svg)

上圖的 S 形曲線扮演「真實圖像」：任取兩點，73% 的中點離曲線超過 0.1。下圖的箭頭由公式算出；從純雜訊沿 score 走回來，99% 的點落在曲線 0.05 以內（已驗證， [`tools/basics/redraw.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw.py)）。

![圖像逐漸加噪、分布逐漸變成高斯、確定性與隨機的逆向路徑](figures/diffusion-score.svg)

下圖兩種走法各走 300 步，最後樣本離原點的平均距離都是 1.50、標準差 0.25，與資料一致（已驗證）。

---

## 1. 核心直覺

```
前向：有序（低熵）→ 加噪聲   → 無序（高熵）   規則固定、不用學（但每次加的雜訊是隨機的）
逆向：無序（高熵）→ 學習去噪 → 有序（低熵）   由神經網路學習
```

前向過程（加噪）是已知的物理過程；逆向過程（去噪）由神經網路學習。訓練完成後，從純高斯雜訊出發，反覆執行去噪步驟即可生成資料。

---

## 2. 數學框架

### 2.1 前向過程（加噪）

給定真實資料 $x_0$，逐步加高斯噪聲：

$$q(x_t | x_{t-1}) = \mathcal{N}\negthinspace\left(\sqrt{1-\beta_t}\thinspace x_{t-1},\mkern5mu \beta_t I\right)$$

利用重參數化技巧，可以**一步**從 $x_0$ 採樣任意時間步 $x_t$：

$$x_t = \sqrt{\bar{\alpha}_t}\thinspace x_0 + \sqrt{1 - \bar{\alpha}_t}\thinspace \epsilon, \quad \epsilon \sim \mathcal{N}(0, I)$$

其中 $\bar{\alpha}_ t = \prod_{s=1}^t (1 - \beta_s)$， $\beta_t$ 是**噪聲排程（noise schedule）**。

- $t = 0$：原始資料 $x_0$
- $t = T$：幾乎純高斯 $x_T \approx \mathcal{N}(0, I)$

常見的兩種排程（ $T=1000$，已驗證）：

- **線性**： $\beta_t$ 從 $10^{-4}$ 升到 $0.02$。 $\bar\alpha_t$ 在第 260 步就降到 0.5，終點 $\bar\alpha_T\approx4.0\times10^{-5}$，幾乎沒有殘留訊號
- **餘弦**：直接指定 $\bar\alpha_t$ 的形狀，到第 497 步才降到 0.5，中段保留較多訊號

**更正**：舊圖把線性排程的終點畫在 0.66、餘弦畫在 0.9，兩條都錯；若真是如此，最後一步離純雜訊還很遠。

![噪聲排程比較：線性與餘弦，兩者最後都降到接近 0](figures/noise-schedule.svg)

### 2.2 逆向過程（去噪）

逆向條件分布由 Bayes 定理推導，仍是高斯分布：

$$q(x_{t-1}|x_t, x_0) = \mathcal{N}\negthinspace\left(\tilde{\mu}_t(x_t, x_0),\mkern5mu \tilde{\beta}_t I\right)$$

$$\tilde{\mu}_ t = \frac{\sqrt{\bar{\alpha}_ {t-1}}\thinspace\beta_t}{1-\bar{\alpha}_ t} x_0 + \frac{\sqrt{\alpha_t}(1-\bar{\alpha}_ {t-1})}{1-\bar{\alpha}_ t} x_t$$

神經網路 $\epsilon_\theta(x_t, t)$ 預測加入的噪聲 $\epsilon$，再還原出均值；把 $x_0$ 用 $\epsilon$ 表示代入上式，就得到 2.4 節的取樣公式（四個時間點數值相符，已驗證）。

注意「仍是高斯」是在**已知** $x_0$ 時成立。不知道 $x_0$ 時，真正的逆向分布一般不是高斯，只有步子夠小時才近似——這就是需要很多步的原因。

### 2.3 損失函數

DDPM 的訓練目標（ELBO 的簡化形式）：

$$\mathcal{L} = \mathbb{E}_ {t,\thinspace x_0,\thinspace \epsilon}\negthinspace\left[\Vert\epsilon - \epsilon_\theta(x_t, t)\Vert^2\right]$$

**直覺**：讓網路在每個時間步 $t$ 學會「猜出加了什麼噪聲」。訓練穩定，無 GAN 的對抗訓練困難。

### 2.4 採樣（DDPM）

給定 $x_T \sim \mathcal{N}(0,I)$，逐步去噪：

$$x_{t-1} = \frac{1}{\sqrt{\alpha_t}}\negthinspace\left(x_t - \frac{1-\alpha_t}{\sqrt{1-\bar{\alpha}_ t}}\thinspace\epsilon_\theta(x_t, t)\right) + \sigma_t z, \quad z \sim \mathcal{N}(0,I)$$

共需 $T$（通常 1000）步，每步一次神經網路前向計算。

---

## 3. Score-based SDE：統一框架

Song et al.（2021）將離散步驟推廣為**連續隨機微分方程**：

$$dx = f(x,t)\thinspace dt + g(t)\thinspace dW_t \quad \text{（前向 SDE）}$$

**逆向 SDE**（Anderson, 1982）：

$$dx = \left[f(x,t) - g(t)^2\thinspace \underbrace{\nabla_x \log p_t(x)}_{\text{score function}}\right]dt + g(t)\thinspace d\bar{W}_t$$

神經網路學習 **score function** $s_\theta(x,t) \approx \nabla_x \log p_t(x)$，訓練目標稱為 **score matching**：

$$\mathcal{L}_ {\text{SM}} = \mathbb{E}_ {t, x_0, x_t}\negthinspace\left[\lambda(t)\thinspace\Vert s_\theta(x_t,t) - \nabla_{x_t}\log q(x_t|x_0)\Vert^2\right]$$

其中 $\lambda(t)$ 是權重；取 $\lambda=1-\bar\alpha_t$ 就回到 2.3 節的噪聲預測損失。

DDPM 是此框架的特例（ $f(x,t) = -\frac{1}{2}\beta(t)x$， $g(t) = \sqrt{\beta(t)}$）。

---

## 4. 加速採樣

DDPM 的 1000 步採樣是主要缺點，多種方法大幅加速：

### 4.1 DDIM（確定性採樣）

DDIM（Song et al., 2020）利用對應的**確定性 ODE**：

$$dx = \left[f(x,t) - \frac{1}{2}g(t)^2\thinspace s_\theta(x,t)\right]dt$$

與 SDE 具有相同的邊際分布，但去除了隨機項，可用 10–50 步完成生成，且結果可複現。

### 4.2 DPM-Solver

將逆向 ODE 改寫為指數積分形式，高階數值解法約 10–20 步就能得到不錯的品質（論文宣稱，記憶）。

為什麼 DDIM 就是換變數之後的歐拉法，以及一維例子裡各種取樣法的誤差比較，見 [微分方程數值解 §8.2](Numerical-ODE.md#82-擴散模型的取樣)。

### 4.3 Consistency Models

由 Song et al.（2023）提出，訓練一個函數 $f_\theta(x_t, t) \approx x_0$，對任意 $t$ 直接映射到原始資料，實現**1–2 步採樣**。

---

## 5. 條件生成與引導

### 5.1 Classifier Guidance

訓練一個外部分類器 $p_\phi(c|x_t)$，採樣時加入梯度引導：

$$\hat{\epsilon} = \epsilon_\theta(x_t, t) - \sqrt{1-\bar{\alpha}_ t}\thinspace\nabla_{x_t}\log p_\phi(c|x_t)$$

需要在每個噪聲層級訓練分類器，繁瑣。

### 5.2 Classifier-Free Guidance（CFG）

Ho & Salimans（2021）的主流方法，訓練時隨機以機率 $p$ 丟棄條件 $c$：

$$\epsilon_{\text{guided}} = \epsilon_\theta(x_t, \emptyset) + w \cdot \bigl[\epsilon_\theta(x_t, c) - \epsilon_\theta(x_t, \emptyset)\bigr]$$

- $w=0$ 是無條件， $w=1$ 是一般的條件生成（不放大）， $w\gt1$ 才是引導
- 常用值依模型而定：Stable Diffusion 1 預設 7.5，較新的模型常用 3–5 左右（記憶）
- $w$ 越大：越符合條件，多樣性降低
- 一個模型同時學有條件/無條件，無需外部分類器
- 多樣性為什麼降低、該在什麼時候引導，見 [流匹配 §6.1](Flow-Matching.md#61-引導生成cfg放大條件的影響)

**實驗（已驗證）**：兩類資料各是平均 $\pm1$、標準差 1 的常態分布，要求生成「 $+1$ 類」：

| $w$ | 落在正側的比例 | 標準差 | 平均 |
|---|---|---|---|
| 0（無條件） | 50% | 1.40 | 0.01 |
| 1（正確的條件分布） | 84% | 0.99 | 1.00 |
| 3 | 100% | 0.64 | 2.02 |
| 7.5 | 100% | 0.50 | 3.14 |
| 15 | 100% | 0.44 | 4.29 |

$w$ 大時不只變得單調（標準差縮小），平均也被推到 $+1$ 類真正的位置之外。圖像上常見的過飽和與這種「推過頭」相似。

![CFG 實驗：引導越強，分布越窄，也離真正的位置越遠](figures/cfg-guidance.svg)

---

## 6. Latent Diffusion Model（LDM）

像素空間的擴散計算量巨大（ $512\times512 \times 3 = 786432$ 維）。**LDM（Rombach et al., 2022）** 在低維潛在空間做擴散：

```
圖像 ──Encoder──▶ z₀（64×64×4）──加噪──▶ z_T
                                              │
                              擴散模型在 z 空間去噪
                                              │
圖像 ◀──Decoder── z₀ ◀──────────────────────
```

- Encoder/Decoder：預訓練的 VQ-VAE 或 KL-VAE，訓練後**凍結**
- 文字條件：CLIP 編碼後透過 Cross-Attention 注入 U-Net
- **Stable Diffusion** 即基於此架構。維度由 786,432 降到 16,384，是原來的 1/48（已驗證）；實際計算量省多少取決於網路，舊版寫的「約 20×」沒有查到出處

![LDM：訓練時先壓縮再加噪，生成時從純雜訊去噪再解碼](figures/ldm-architecture.svg)

---

## 7. 網路架構

> **核心觀念**：Diffusion Model 是一個**訓練框架**（前向加噪 + 逆向去噪），骨幹網路只是其中一個可替換的模組。
> 早期選擇 **CNN（U-Net）**，現代選擇 **Transformer（DiT）**。

### 7.0 圖像如何從噪聲到清晰

**前向過程（固定數學，無需學習）**：

$$
q(x_t | x_{t-1}) = \mathcal{N}\negthinspace\left(\sqrt{1-\beta_t}\thinspace x_{t-1},\ \beta_t I\right)
$$

每步乘以 $\sqrt{1-\beta_t}$（壓縮訊號）並加高斯噪聲， $T$ 步後 $x_T \sim \mathcal{N}(0, I)$。  
一步採樣公式： $x_t = \sqrt{\bar\alpha_t}\thinspace x_0 + \sqrt{1-\bar\alpha_t}\thinspace \epsilon$， $\epsilon \sim \mathcal{N}(0,I)$。

**逆向過程（神經網路學習）**：

$$
x_{t-1} = \frac{1}{\sqrt{\alpha_t}}\negthinspace\left(x_t - \frac{1-\alpha_t}{\sqrt{1-\bar\alpha_t}}\thinspace\hat\epsilon_\theta(x_t, t, c)\right) + \sigma_t z
$$

骨幹網路 $\hat\epsilon_\theta$ 輸入「帶噪 latent + 時間步 + 條件」，預測加入的噪聲 $\epsilon$，  
然後一步步還原：**純噪聲 → 半清晰輪廓 → 細節 → 完整圖像**。

```
t=1000  ████████████  （純噪聲）
t= 800  ████████▒▒░░  （輪廓浮現）
t= 500  ████▒▒░░░░    （結構成形）
t= 200  ██░░░░        （細節增加）
t=   0  ░░            （完整生成圖像）
```

**為什麼要在 Latent 空間做？（LDM）**

| 空間 | 分辨率 | 計算量 | 範例 |
|---|---|---|---|
| 像素空間 | 512×512×3 | 極大 | DDPM（原始） |
| 潛在空間 | 64×64×4 | 維度 1/48，小很多 | Stable Diffusion |

VAE Encoder 把圖像壓縮到 latent，擴散模型在 latent 上去噪，VAE Decoder 還原到像素。

---

### 7.1 U-Net CNN 骨幹

#### 為什麼選 CNN（U-Net）？

Diffusion Model 需要骨幹能**同時捕捉局部細節（紋理/邊緣）與全局結構**。  
U-Net 的 Encoder-Decoder 結構 + Skip Connection 天然滿足這個需求：

```
輸入 xₜ（64×64×4）
│
├── Encoder（下採樣，CNN 堆疊）
│   ├── 64×64  ← （ResBlock + Self-Attn + Cross-Attn）× 2  → 淺層特徵
│   ├── 32×32  ← （ResBlock + Self-Attn + Cross-Attn）× 2  → 中層特徵
│   ├── 16×16  ← （ResBlock + Self-Attn + Cross-Attn）× 2  → 語義特徵
│   └── 8×8    ← ResBlock × 2
│
├── Bottleneck（8×8）
│   └── ResBlock → Self-Attn + Cross-Attn（文字條件）→ ResBlock
│
├── Decoder（上採樣，對稱）
│   ├── 16×16 ←─────────────────────── skip from Encoder 16×16
│   ├── 32×32 ←─────────────────────── skip from Encoder 32×32
│   └── 64×64 ←─────────────────────── skip from Encoder 64×64
│
└── 輸出 ε̂（與輸入同尺寸，預測噪聲）
```

上面是 Stable Diffusion 1 的配置（搜尋：[官方設定檔](https://github.com/CompVis/stable-diffusion/blob/main/configs/stable-diffusion/v1-inference.yaml) 的 `attention_resolutions: [4, 2, 1]`，指縮小 4、2、1 倍的層，也就是 16×16、32×32、64×64）。Decoder 也對稱地有 8×8 層，圖中省略。

#### ResBlock 內部結構

$$
\text{ResBlock}(x, t) = x + \text{Conv}_ {3\times3}\negthinspace\left(\text{SiLU}\negthinspace\left(\text{GroupNorm}\negthinspace\left(\text{Conv}_ {3\times3}(\text{GroupNorm}(x))\right) + \text{MLP}(t)\right)\right)
$$

| 組件 | 作用 |
|---|---|
| `Conv 3×3` | 局部特徵提取（感受野逐層擴大） |
| `GroupNorm(32組)` | 正規化（比 BN 更適合小 batch） |
| `SiLU` | 平滑非線性（比 ReLU 在擴散模型表現更好） |
| `時間步 MLP` | 將 $t$ 的 sinusoidal 嵌入加進每個 ResBlock |
| `殘差 +x` | 防止梯度消失，保留低頻訊號 |

#### Skip Connection 的角色

Encoder 的中間特徵圖透過 Skip Connection 直接傳給對應的 Decoder 層，  
讓 Decoder 在恢復高解析度時能重用低層的**空間細節**（邊緣、位置）。  
這正是從模糊到清晰「細節還原」的關鍵機制。

以 U-Net 為骨幹，加入：
- **時間嵌入**： $t$ 透過 sinusoidal embedding → MLP，以 AdaGN 注入每個 ResBlock
- **Self-Attention**：放在哪些解析度依模型而定；原始 DDPM 只在 $16\times16$（記憶），SD 1 在 $64$、 $32$、 $16$ 與瓶頸層
- **Cross-Attention**：文字/類別條件注入

![U-Net 的縮小、放大與 skip 連接，以及卷積與注意力的感受野](figures/diffusion-cnn.svg)

**更正**：舊圖把「估計原圖 $\hat x_0=(x_t-\sqrt{1-\bar\alpha_t}\thinspace\hat\epsilon)/\sqrt{\bar\alpha_t}$」誤標成 $x_{t-1}$；正確的一步取樣見 [§2.4](#24-採樣ddpm)。

### 7.2 Diffusion Transformer（DiT）

Peebles & Xie（2022）以 **純 Transformer 取代 U-Net**，發現計算量（Gflops）越大的 DiT，FID 一致地越低。

**核心設計**：

1. **Patch 化**：Latent $z \in \mathbb{R}^{H \times W \times C}$ 切成 $p \times p$ patch，展開為長度 $(H/p)(W/p)$ 的 token 序列
2. **時間步嵌入**： $t$ 透過 sinusoidal → MLP，與類別條件合併為 $c$
3. **adaLN-Zero**（最優條件注入）：

$$
y = x + \alpha(c)\cdot F\bigl((1+\gamma(c)) \cdot \text{LayerNorm}(x) + \beta(c)\bigr)
$$

其中 $F$ 是注意力或前饋層。初始化時 $\alpha=\gamma=\beta=0$，所以每個區塊一開始都是「原封不動輸出 $x$」，訓練較穩定；「Zero」指的就是 $\alpha=0$。（已對照 [官方程式碼](https://github.com/facebookresearch/DiT/blob/main/models.py)；舊版漏了 $\alpha$。）

**規模與品質**（ImageNet 256×256，都訓練 40 萬步、不用 CFG）：

| 模型 | 參數量（記憶） | FID ↓（越低越好） |
|---|---|---|
| DiT-S/2 | 33M | 68.4 |
| DiT-B/2 | 130M | 43.5 |
| DiT-L/2 | 458M | 23.3（記憶） |
| DiT-XL/2 | 675M | 19.5 |

最大的 XL/2 訓練到 700 萬步、再加上 CFG，才達到 **2.27**。

**更正**：舊版整張表錯了一格，還把 2.27（訓練更久、又加 CFG）和其他列放在一起比，看起來像是「變大就從 9.6 掉到 2.3」。除 L/2 外的數字依 [論文](https://arxiv.org/abs/2212.09748) 摘要與 [官方 README](https://github.com/facebookresearch/DiT) 核對（搜尋）。「冪律與 LLM 完全一致」也沒有根據，只能說趨勢相同：越大越好。

---

### 7.3 Cross-Attention 文字條件注入

U-Net 與部分 DiT（如 PixArt-α）透過 **Cross-Attention** 注入文字條件：

$$
\text{Cross-Attn}(Q_{\text{image}}, K_{\text{text}}, V_{\text{text}}) = \text{softmax}\negthinspace\left(\frac{Q K^\top}{\sqrt{d_k}}\right) V
$$

| 角色 | 來源 | 意義 |
|---|---|---|
| Q | 圖像 patch token | 「我需要什麼文字資訊？」 |
| K, V | 文字 token（CLIP/T5） | 「文字描述的語義」 |

每個圖像 patch 透過 Attention 加權選取文字資訊，實現**局部語義對齊**。

三種把文字放進去的方式：

- **U-Net + Cross-Attention（SD 1/2）**：在 $64^2$、 $32^2$、 $16^2$ 與瓶頸 $8^2$ 都有（舊版說只在 $16^2$、 $8^2$，不對）
- **DiT + Cross-Attention（PixArt-α 等）**：每個區塊各加一層（記憶）
- **MMDiT（SD3/FLUX.1）**：文字與圖像 token 接在一起做**聯合注意力**，沒有另外的 Cross-Attention；兩種 token 各用自己的權重（搜尋：[SD3 模型說明](https://huggingface.co/docs/diffusers/api/models/sd3_transformer2d)）

---

### 7.4 Sora：時空 Patch 擴散

OpenAI Sora（2024）把 DiT 用在影片生成；官方只公開了概念，細節沒有發表：

```
影片 ──→ 3D Patch（空間 p×p × 時間 f frames）
     ──→ 展開序列（長度 ∝ 解析度 × 幀數）
     ──→ Transformer 全局 Attention
     ──→ 預測每個 patch 的噪聲 ε̂
```

**關鍵洞見**：影片只是「更長的序列」，任意長寬比、任意時長只需改變序列長度。Flash Attention 緩解 $O(n^2)$ 的記憶體壓力。

---

### 7.5 模型演進時間線

```
2020  DDPM           U-Net（CNN，加少量 Self-Attention）
2022  SD 1/2         U-Net + Cross-Attention（CLIP 文字條件）
2022  DiT            純 Transformer，越大越好
2024  Sora           Spatial-Temporal DiT，任意長寬比影片
2024  SD3 / FLUX.1   MMDiT，文圖 token 聯合 Self-Attention
```

---

![DiT 區塊的結構與規模比較](figures/diffusion-transformer.svg)

---

## 8. 主要應用

### 8.1 圖像生成

| 模型 | 機構 | 核心技術 |
|---|---|---|
| **DALL-E 3** | OpenAI | 用模型重寫的詳細圖說訓練（[論文](https://cdn.openai.com/papers/dall-e-3.pdf) 明說不談模型細節） |
| **Stable Diffusion 3** | Stability AI | Flow Matching + DiT |
| **Imagen 3** | Google | 潛在擴散（[arXiv 2408.07009](https://arxiv.org/abs/2408.07009)）；串聯超解析度是第一代 Imagen |
| **Flux** | Black Forest Labs | Rectified Flow + DiT |

### 8.2 音訊生成

- **WaveGrad / DiffWave**：波形層級語音合成
- **AudioLDM 2**：在音訊 latent space 擴散
- **MusicLDM**：音樂生成（MusicLM 名字相近，但它是自迴歸模型，不是擴散；記憶）

### 8.3 影片生成

- **Sora**（OpenAI）：推測為 Spacetime Patches + DiT
- **VideoLDM、CogVideoX**：在圖像模型上加入時間維度的注意力（更早的 CogVideo 是自迴歸模型；記憶）
- **挑戰**：時間一致性 + 計算量 $O(\text{frames} \times T)$

### 8.4 蛋白質結構設計

- **RFdiffusion**（Baker Lab）：在蛋白質 backbone 的 SE(3) 空間做擴散，從頭設計功能性蛋白質
- **FrameDiff**：等變擴散，原子座標嚴格保持旋轉/平移不變性

### 8.5 分子生成（藥物設計）

- **DiffSBDD / TargetDiff**：生成與蛋白質口袋結合的 3D 分子
- 連續空間（原子座標）+ 離散空間（原子類型）混合擴散

---

## 9. 與其他生成模型比較

| 模型 | 優點 | 缺點 |
|---|---|---|
| **GAN** | 採樣快（單步）、解析度高 | 訓練不穩、模式崩塌 |
| **VAE** | 結構清晰、速度快 | 生成品質較低、影像模糊 |
| **Normalizing Flow** | 精確似然、可逆 | 架構限制多、計算重 |
| **Diffusion** | 品質最高、訓練穩定 | 原始採樣慢（多步） |
| **Consistency Model** | 1–2 步採樣、高品質 | 訓練較複雜 |

---

## 10. 最新進展（2023–2025）

| 方向 | 重點 |
|---|---|
| **Flow Matching** | 直線化 ODE 路徑，SD3 / Flux 採用，採樣更快更穩定（原理見 [流匹配](Flow-Matching.md)） |
| **Rectified Flow** | 用模型自己產生的（雜訊, 圖像）配對重新訓練，使軌跡變直（reflow）；InstaFlow 再接蒸餾做到一步 |
| **Discrete Diffusion** | 文字 token 的擴散（MDM / D3PM / MDLM）；原理見 [流匹配 §6.2](Flow-Matching.md#62-離散資料文字把速度換成換字的機率) |
| **DiT Scaling** | 更大的模型品質持續提升 |
| **Video DiT** | Sora / Movie Gen，時空 patch 擴散 |
| **Distillation** | 將 1000 步 Diffusion 蒸餾至 1–4 步（ADD、LCM、Turbo） |

---

## 11. 小結

| 概念 | 核心要點 |
|---|---|
| 前向過程 | 逐步加高斯噪聲， $t$ 步可一次採樣 |
| 逆向過程 | 學習 $\epsilon_\theta$ 或 score function，逐步去噪 |
| 損失函數 | 預測噪聲的 MSE，訓練穩定無對抗 |
| Score SDE | 連續化統一框架；DDPM 為特例 |
| CFG | 無需外部分類器的條件引導， $w$ 控制強度 |
| LDM | 在潛在空間擴散，維度降為 1/48（SD 設定） |
| DiT | Transformer 骨幹，更好的 scaling |
| 加速採樣 | DDIM → DPM-Solver → Consistency Model → Flow Matching |

---

## 12. 相關筆記與沒有涵蓋的內容

- [流匹配](Flow-Matching.md)：同一件事的另一種寫法，以及一步生成
- [布朗運動](Brownian-Motion.md)：前向 SDE 的基礎
- [最佳傳輸](Optimal-Transport.md)：Wasserstein 距離
- [Transformer](Transformer.md)、[梯度下降](Gradient-Descent.md)：DiT 與 U-Net 的骨幹

沒有涵蓋：ELBO 的完整推導、Anderson 逆向 SDE 定理的證明、任何真實圖像模型的訓練或測量。筆記裡的實驗都是一維、score 用公式精確算出的例子。

0.5 節末的兩張圖與 7.1 節的 U-Net 圖是舊圖，只改了寫錯的字句，版面仍較擁擠。
