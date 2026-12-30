# 偏微分方程（Partial Differential Equations）

偏微分方程（PDE）是含有多個自變數的未知函數及其**偏導數**的方程式。從熱傳導、流體力學到現代 AI 的擴散模型，PDE 是描述連續變化過程最有力的語言。

## 1. 偏導數與 PDE 的定義

### 1.1 偏導數

設 $u = u(x, y)$，對 $x$ 求偏導時將 $y$ 視為常數：

$$\frac{\partial u}{\partial x} = \lim_{\Delta x \to 0} \frac{u(x+\Delta x, y) - u(x, y)}{\Delta x}$$

高階偏導：

$$\frac{\partial^2 u}{\partial x^2}, \quad \frac{\partial^2 u}{\partial x \partial y} = \frac{\partial^2 u}{\partial y \partial x} \quad \text{（Clairaut 定理：混合偏導在連續時可交換順序）}$$

### 1.2 偏微分方程的階與線性性

- **階（order）**：方程中最高偏導的階數
- **線性**： $u$ 及其偏導只以一次冪出現，係數可以是自變數的函數

$$a(x,t)\frac{\partial u}{\partial t} + b(x,t)\frac{\partial u}{\partial x} = c(x,t)u + d(x,t) \quad \text{（一階線性 PDE）}$$

### 1.3 Laplacian 算子

$$\nabla^2 u = \Delta u = \sum_{i=1}^n \frac{\partial^2 u}{\partial x_i^2} = \frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2} + \frac{\partial^2 u}{\partial z^2}$$

Laplacian 衡量函數在某點的值與其周圍平均值之差，是 PDE 理論的核心算子。

**為什麼二階導數就是「和鄰居平均的差」。** 先看一維，把左右兩個鄰居各自展開（[泰勒展開](Taylor.md)）：

$$
u(x\pm h)=u(x)\pm h\thinspace u'(x)+\frac{h^2}{2}u''(x)\pm\frac{h^3}{6}u^{(3)}(x)+O(h^4).
$$

相加除以 2，一次項與三次項互相抵消，移項得到

$$
u''(x)=\frac{2}{h^2}\Big(\underbrace{\frac{u(x-h)+u(x+h)}{2}}_ {\text{鄰居平均}}-u(x)\Big)+O(h^2).
$$

∎（ $u$ 要有連續的四階導數。） $d$ 維時每個方向各加一次，就是 $\Delta u\approx\frac{2d}{h^2}(\text{鄰居平均}-u)$，鄰居共 $2d$ 個。

**檢查**（已驗證， [`tools/basics/pde_basic.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/pde_basic.py)）：用右邊的式子算 $\sin x$ 在 $x=1$ 的二階導數，正確值是 $-0.8415$。

| $h$ | 0.5 | 0.1 | 0.01 |
|---|:---:|:---:|:---:|
| 算出 | −0.8241 | −0.8408 | −0.8415 |
| 誤差 | 0.017 | 0.0007 | 0.000007 |

$h$ 縮小 10 倍，誤差縮小約 100 倍，符合 $O(h^2)$。

所以符號很好記： $u''\gt0$ 是「比鄰居低」， $u''\lt0$ 是「比鄰居高」。§2 的三個方程，都只是在規定低的時候要怎麼辦：

| 方程 | 比鄰居低的時候 | 結果 |
|---|---|---|
| 熱方程 $u_t=\alpha u_{xx}$ | **往上移動** | 越來越平，到了就停 |
| 波方程 $u_{tt}=c^2u_{xx}$ | **往上加速** | 到了平衡點還有速度，衝過頭，於是來回振動 |
| 拉普拉斯方程 $\Delta u=0$ | 不允許 | 每一點都已等於周圍平均 |

![二階導數是鄰居平均減自己；同樣的起點，熱方程慢慢停下，波方程來回振動](figures/pde-neighbor.svg)

<i>圖：下半部兩者的起點都是 $\sin\pi x$，看正中央那一點。公式解分別是 $e^{-\alpha\pi^2t}$（取 $\alpha=0.2$）與 $\cos\pi t$（ $c=1$、一開始靜止）。</i>

---

## 2. 四大經典 PDE

### 2.1 熱方程（Heat Equation）

$$\frac{\partial u}{\partial t} = \alpha \nabla^2 u$$

$u(x,t)$：溫度； $\alpha \gt 0$：熱擴散率。描述熱能從高溫向低溫**擴散**的過程。

![熱方程：溫度隨時間變平，細的波消得比較快](figures/heat-equation.svg)

**已驗證**（ [`tools/basics/redraw2.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw2.py)）：初始溫度取 $\sin\pi x+0.3\sin3\pi x$、 $\alpha=1$；圖中用的公式與差分法直接計算的結果相差不到 0.0001。

**解的性質**：
- 初始溫度分布 $u(x,0) = f(x)$ 隨時間「磨平」
- 解可用格林函數（高斯核）表示：

$$u(x,t) = \frac{1}{\sqrt{4\pi\alpha t}} \int_{-\infty}^{\infty} f(\xi)\thinspace e^{-\frac{(x-\xi)^2}{4\alpha t}} d\xi$$

此積分本質上是 $f$ 與高斯函數的**卷積**（convolution）。

### 2.2 波方程（Wave Equation）

$$\frac{\partial^2 u}{\partial t^2} = c^2 \nabla^2 u$$

$c$：波速。描述弦振動、聲波、電磁波的傳播（怎麼由 Maxwell 方程推出光，見 [向量微積分 §7.4](Vector-Calculus.md#74-光就這樣跑出來)）。

**d'Alembert 解**（一維）：

$$u(x,t) = \frac{1}{2}\left[f(x+ct) + f(x-ct)\right] + \frac{1}{2c}\int_{x-ct}^{x+ct} g(\xi)\thinspace d\xi$$

初始位移 $f(x)$ 分裂為向左、向右各走一半的波包。

### 2.3 拉普拉斯方程（Laplace Equation）

$$\nabla^2 u = 0$$

描述**穩態**（時間無關）問題：靜電場、引力場、不可壓縮流體位勢。它也是「讓能量最小」的條件，而熱方程就是那個能量的梯度下降，見 [變分法](Calculus-of-Variations.md)。

解稱為**調和函數（harmonic function）**，滿足均值性質：某點的值等於其任意球面上的平均值。

**泊松方程（Poisson Equation）** 為有源版本：

$$\nabla^2 u = f(x)$$

其中 $f$ 是源項（電荷密度、熱源等）。

### 2.4 Navier-Stokes 方程

$$\rho\left(\frac{\partial \mathbf{v}}{\partial t} + \mathbf{v}\cdot\nabla\mathbf{v}\right) = -\nabla p + \mu\nabla^2\mathbf{v} + \mathbf{f}$$

$\mathbf{v}$：流速； $p$：壓力； $\mu$：黏滯係數； $\rho$：密度； $\mathbf{f}$：外力。

搭配**連續方程** $\nabla \cdot \mathbf{v} = 0$（不可壓縮），完整描述黏性流體。其光滑解是否全局存在是**千禧年七大難題**之一。

---

## 3. 分類：橢圓、拋物、雙曲

對二階線性 PDE $au_{xx} + 2bu_{xy} + cu_{yy} + \cdots = 0$，判別式 $\Delta = b^2 - ac$ 決定類型：

| 類型 | 條件 | 典型方程 | 物理意義 |
|---|---|---|---|
| **橢圓型** | $\Delta \lt 0$ | 拉普拉斯方程 | 穩態、平衡 |
| **拋物型** | $\Delta = 0$ | 熱方程 | 擴散、平滑 |
| **雙曲型** | $\Delta \gt 0$ | 波方程 | 振盪、傳播 |

![三類 PDE：橢圓型的穩定溫度、拋物型的擴散、雙曲型的波分成兩半往兩邊跑](figures/pde-types.svg)

<i>圖：上，方形板的上邊固定 1 度、其餘三邊 0 度，正中央恰好 0.25。中， $u_t=u_{xx}$ 的點源解在三個時刻的樣子。下， $u_{tt}=u_{xx}$，起初靜止的一個鼓包。都是數值算出來的（已驗證， [`tools/basics/redraw3.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw3.py)）。</i>

三種類型對應完全不同的初邊值條件設置與解的正則性。

---

## 4. 求解方法

### 4.1 分離變數法

假設解可分離： $u(x,t) = X(x) \cdot T(t)$

代入熱方程 $u_t = \alpha u_{xx}$：

$$X(x)T'(t) = \alpha X''(x)T(t) \implies \frac{T'}{αT} = \frac{X''}{X} = -\lambda \quad \text{（常數）}$$

各部分化成 ODE，再由邊界條件確定特徵值 $\lambda_n$ 與特徵函數，解為：

$$u(x,t) = \sum_{n=1}^{\infty} c_n X_n(x) e^{-\alpha\lambda_n t}$$

### 4.2 傅立葉變換

對空間做傅立葉變換 $\hat{u}(k,t) = \mathcal{F}[u]{}(k,t)$，熱方程變為：

$$\frac{\partial \hat{u}}{\partial t} = -\alpha k^2 \hat{u} \implies \hat{u}(k,t) = \hat{u}(k,0)\thinspace e^{-\alpha k^2 t}$$

逆變換還原 $u(x,t)$。高頻分量 $k^2$ 大，衰減更快 → 熱方程平滑初始條件的機制。

### 4.3 格林函數（Green's Function）

格林函數 $G(x, x'; t)$ 是點源 $\delta(x-x')$ 在 $t=0$ 的解，一般解為：

$$u(x,t) = \int G(x,x';t)\thinspace f(x')\thinspace dx'$$

熱方程的格林函數是高斯核 $G = \frac{1}{\sqrt{4\pi\alpha t}} e^{-|x-x'|^2/(4\alpha t)}$。

### 4.4 數值方法

**有限差分法（FDM）**：
$$\frac{\partial^2 u}{\partial x^2} \approx \frac{u_{i+1} - 2u_i + u_{i-1}}{(\Delta x)^2}$$

**有限元素法（FEM）**：將解空間投影至有限維子空間，弱形式：

$$\int \nabla u \cdot \nabla v\thinspace dx = \int fv\thinspace dx \quad \forall v \in V_h$$

**譜方法**：以 Fourier 或 Chebyshev 多項式展開，高精度、高計算量。

時間步太大為什麼會爆掉、波為什麼會被抹平、該用顯式還是隱式，見 [微分方程數值解 §5](Numerical-ODE.md#5-偏微分方程空間也要切)。

### 4.5 為什麼熱方程的解是高斯

一句話：把熱集中在一點放手，之後任何時刻的溫度分布都是高斯，而且越來越寬；一般的起始溫度，就是許多這種高斯疊加起來（§2.1 的卷積）。標「已驗證」的是我用程式算過的例子，其餘為記憶。

**時間就是變異數。** §4.3 的點源解是平均 0、變異數 $2\alpha t$ 的高斯：

$$
G_t(x)=\frac{1}{\sqrt{4\pi\alpha t}}\thinspace e^{-x^2/(4\alpha t)} .
$$

用符號計算確認它滿足 $u_t=\alpha u_{xx}$、總量永遠是 1、變異數是 $2\alpha t$（已驗證）。寬度按 $\sqrt t$ 成長，所以擴散越來越慢：要擴散 2 倍遠，得等 4 倍久。

![熱方程與高斯：點源解、隨機漫步、任意形狀趨近高斯、不能倒轉](figures/heat-gaussian.svg)

**為什麼是高斯，有三個角度：**

- **隨機漫步**：把熱想成大量粒子各自左右亂走，每一步獨立，加起來就是中心極限定理（見 [高斯分布 §7.4](Gaussian-distribution.md#74-用傅立葉變換看中心極限定理)）。總時間固定為 1、步數越切越細，密度逐漸貼近高斯（下表，已驗證）。單一粒子的路徑長什麼樣，見 [布朗運動 §4](Brownian-Motion.md#4-熱方程描述一群布朗運動描述一個)。
- **傅立葉側**：每個頻率 $k$ 乘上 $e^{-\alpha k^2t}$（§4.2），這是 $k$ 的高斯函數，變換回來仍是高斯。
- **分段走等於一次走完**： $G_s\ast G_t=G_{s+t}$（已驗證），正是「獨立高斯相加，變異數相加」。

| 步數 | 原點的密度 | $x=1$ 的密度 |
|---|---|---|
| 16 | 0.39276 | 0.24438 |
| 256 | 0.39855 | 0.24213 |
| 1024 | 0.39884 | 0.24201 |
| 高斯 | 0.39894 | 0.24197 |

**任何形狀最後都像高斯**（起始分布的總量與變異數要有限）。從 $[-1,1]$ 上的均勻方塊出發，取 $\alpha=1/2$，與**同變異數**的高斯比較（已驗證；卷積公式與有限差分法的解相差不到 $10^{-4}$）：

| 時間 | 變異數 | 與高斯的最大差距 | 熵 | 同變異數高斯的熵 |
|---|---|---|---|---|
| 0.25 | 0.583 | 0.0451 | 1.1445 | 1.1494 |
| 1 | 1.333 | 0.0042 | 1.5626 | 1.5628 |
| 4 | 4.333 | 0.0002 | 2.1521 | 2.1521 |

變異數是起始的 $1/3$ 加上 $2\alpha t$。熵一路上升，而且不超過同變異數的高斯，因為固定變異數時高斯的熵最大（[熵 §8.6](Entropy.md#86-最大熵原理) 的最大熵原理）。

**為什麼不能倒轉。** 正向時高頻迅速消失，倒轉就得把它們放大同樣倍數。取 $\alpha t=0.1$（已驗證）：

| 頻率 $k$ | 正向剩下 | 倒轉要放大 |
|---|---|---|
| 1 | 0.905 | 1.1 倍 |
| 5 | 0.082 | 12 倍 |
| 10 | 0.000045 | 22026 倍 |

一點點測量誤差就會爆炸，所以倒著解熱方程是**不適定**問題。

**實際倒推一次。** 長度 1、兩端 0 度的棒子，起始溫度有兩個尖峰，走到 $\alpha t=0.005$，最高溫由 1 降到 0.47。每一點的量測誤差只有 0.001，再倒推回去。先把溫度拆成正弦波，第 5、10、20 個波要放大 3.4、139、3.7 億倍，所以關鍵是**用幾個波**（已驗證， [`tools/basics/pde_basic.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/pde_basic.py)）：

| 用前幾個波 | 4 | 9 | 12 | 20 |
|---|:---:|:---:|:---:|:---:|
| 典型誤差（原形狀的大小是 0.36） | 0.22 | **0.045** | 0.096 | 26000 |

太少，尖峰出不來；太多，誤差被放大到蓋過一切。就算量測完全沒有誤差，用 40 個波時，光是電腦的捨入誤差就會被放大到 $10^{18}$（已驗證）。丟掉細的波是一種**正則化**：承認細節已經找不回來，換取穩定。

![兩個尖峰被抹平後倒推：用 4 個波太糊，9 個波不錯，14 個波已經失控](figures/pde-backward.svg)

**量得更準有用嗎？幫助很有限**（已驗證）：

| 量測誤差 | $10^{-2}$ | $10^{-3}$ | $10^{-6}$ | $10^{-9}$ |
|---|:---:|:---:|:---:|:---:|
| 最多能用幾個波 | 9 | 10 | 15 | 18 |
| 典型誤差 | 0.063 | 0.035 | 0.010 | 0.0017 |

準確度提高一千萬倍，可用的波只變成 2 倍。因為第 $n$ 個波要放大 $e^{n^2\pi^2\alpha t}$ 倍，誤差 $\varepsilon$ 能容許的 $n$ 大約只按 $\sqrt{\ln(1/\varepsilon)}$ 成長。要救回更多細節，得靠**額外的知識**，例如「原本是什麼樣的東西」，而不是更準的儀器。

**與擴散模型的關係。** 加噪過程就是這種擴散，再加上一個往原點拉的漂移項，使變異數停在 1，不會無限變寬。每步加噪比例 0.02、從變異數 $1/3$ 出發，200 步後變異數是 0.988（已驗證）。去噪看似在倒轉熱方程，卻沒有爆炸，正是因為有額外的知識：模型學到每個時刻的分數函數 $\nabla_x\log p_t$，等於掌握了當時的分布，不是盲目放大高頻；逆向方程見 [擴散模型 §0.4.5](Diffusion-Model.md#045-sde-完整理論為什麼逆向過程必然存在)。

**一個不符合現實的地方。** 高斯的尾巴永遠不是 0，所以熱方程說熱會瞬間傳到無窮遠。但數值極小： $\alpha=1/2$、時間 0.01 時，距離 10 處約是 $10^{-2171}$（已驗證），實務上不影響使用。

**這一節沒有涵蓋**：解的唯一性、收斂到高斯的一般定理、有邊界的情形（那時解不再是單純的高斯）、非線性擴散，以及布朗運動的嚴格建構。

---

## 5. 隨機微分方程與 Fokker-Planck 方程

**隨機微分方程（SDE）**（Itô 形式）：

$$dx = f(x,t)\thinspace dt + g(t)\thinspace dW_t$$

其中 $dW_t$ 是維納過程（Brownian motion）的增量， $g(t)$ 控制噪聲強度。維納過程的定義、路徑為什麼處處沒有切線，以及 Itô 積分的由來，見 [布朗運動](Brownian-Motion.md)。

SDE 的機率密度 $p(x,t)$ 演化由 **Fokker-Planck 方程**（也稱 Kolmogorov 前向方程）描述：

$$\frac{\partial p}{\partial t} = -\frac{\partial}{\partial x}[f(x,t)p] + \frac{1}{2}\frac{\partial^2}{\partial x^2}[g(t)^2 p]$$

- 第一項（漂移項）：確定性的「推流」
- 第二項（擴散項）：噪聲導致的概率擴散

![許多粒子各自亂走，合起來的分布滿足 Fokker-Planck 方程](figures/fokker-planck.svg)

上圖取 $f=0$、 $g=1$，方程是 $\partial_t p=\frac12\partial_x^2p$，從原點出發的解是變異數為 $t$ 的常態分布：

$$p(x,t)=\frac{1}{\sqrt{2\pi t}}\thinspace e^{-x^2/2t}$$

**已驗證**（ [`tools/basics/redraw2.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw2.py)）：20 萬個粒子的模擬在 $t=0.1$、0.5、1.5 的變異數是 0.1、0.5、1.5。

> **更正**：舊圖把方程寫成有 $\frac12$，畫的卻是變異數 $2t$ 的解（那是沒有 $\frac12$ 的方程的解），代回方程不成立。

---

## 6. PDE 與深度學習

### 6.1 擴散模型（Diffusion Models）⭐

Stable Diffusion、DDPM 的連續時間版本，可以用 §5 的 **SDE 與 Fokker-Planck 方程**描述。（舊文寫「隨機熱方程」，那是另一種東西：對溫度場本身加上隨機擾動的方程，已改正。）

**前向過程**（加噪）：

$$dx = -\frac{\beta(t)}{2}x\thinspace dt + \sqrt{\beta(t)}\thinspace dW_t$$

隨 $t \to T$， $x$ 收斂至標準高斯 $\mathcal{N}(0, I)$。機率密度滿足 Fokker-Planck 方程（拋物型 PDE）。

**逆向過程**（去噪）：Anderson（1982）證明逆向過程同樣是 SDE：

$$dx = \left[-\frac{\beta(t)}{2}x - \beta(t)\nabla_x \log p_t(x)\right]dt + \sqrt{\beta(t)}\thinspace d\bar{W}_t$$

其中 $\nabla_x \log p_t(x)$ 是 **score function**，由神經網路學習近似。生成圖片 = 求解逆向 SDE。

![前向把曲線變成雜訊，逆向從雜訊生成一條新曲線](figures/diffusion-model-sde.svg)

圖中兩排都是實際算出來的（已驗證， [`tools/basics/redraw2.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/redraw2.py)）。「資料」是隨機的平滑曲線，這種資料的 score 有精確公式，不需要神經網路；逆向走 4000 步後，200 條生成曲線的平滑程度與起伏大小，和真資料到小數第一位都相同。舊圖的終點標成「還原資料」，會讓人誤會：逆向生成的是新樣本，不是找回原來那一筆。

| 階段 | PDE 對應 |
|---|---|
| 加噪（前向） | Fokker-Planck，拋物型 |
| 去噪（逆向） | 逆向 SDE，score matching |
| 採樣器 | 數值求解 SDE（Euler-Maruyama / DPM-Solver） |

#### 把「抹平」改寫成「搬動」

為什麼去噪可以完全不加亂數（DDIM 一類的取樣法）？答案就在 PDE 裡。上面的 SDE 對應的 Fokker-Planck 方程，在多維時是

$$
\frac{\partial p}{\partial t}=\underbrace{-\nabla\cdot(f\thinspace p)}_ {\text{搬動}}+\underbrace{\tfrac12g^2\thinspace\Delta p}_ {\text{抹平}} .
$$

因為 $\nabla\log p=\nabla p/p$，所以 $\nabla p=p\thinspace\nabla\log p$，再取一次散度就是 $\Delta p=\nabla\cdot(p\thinspace\nabla\log p)$。代回去，抹平項也變成搬動項：

$$
\boxed{\ \frac{\partial p}{\partial t}=-\nabla\cdot(v\thinspace p),\qquad v=f-\tfrac12g^2\thinspace\nabla\log p\ }
$$

這叫**連續性方程**，描述「一群點都照速度 $v$ 移動」時密度怎麼變。所以讓每個點走**沒有亂數**的 $dx/dt=v(x,t)$，每一刻的分布都和隨機版相同。∎（假設 $p\gt0$ 且夠平滑，速度也夠規矩，使解存在且唯一。）這條方程稱為 **probability flow ODE**（[Song et al., 2020](https://arxiv.org/abs/2011.13456)，搜尋，只讀摘要與搜尋結果的說明）。

![同樣的起點，隨機版與確定版的路徑完全不同，但每一刻的分布相同](figures/pde-probability-flow.svg)

<i>圖：資料是自編的一維分布，左邊一群佔七成、右邊一群佔三成，score 有精確公式，不需要神經網路。</i>

用 4 萬個點檢查（已驗證， [`tools/basics/pde_ai.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/pde_ai.py)）：

- **分布相同**：三個時刻，兩種版本和正確分布的差距都在 0.02 以內，和兩組正確樣本彼此的差距同一等級。
- **路徑不同**：走到最後，隨機版的位置和起點幾乎無關（排名相關 0.06）；確定版的先後順序完全不變（1.00）。所以確定版可以把圖片對應到唯一的雜訊，再走回來。

**兩種倒著走的方法，對誤差的反應不同。** 生成時從標準常態出發，但真正的 $p_T$ 只是**接近**標準常態。各走 200 步（已驗證；兩組正確樣本彼此的差距約 0.02）：

| 起點 | 隨機版的差距 | 確定版的差距 |
|---|:---:|:---:|
| 標準常態 | 0.02 | **0.08** |
| 真正的 $p_T$ | 0.02 | 0.03 |

確定版把起點的誤差一路帶到終點，右邊那群的比例變成 31%，正確是 30%；隨機版每一步都重新加雜訊，會慢慢忘掉起點的誤差。

**score 不可少。** 只把漂移項倒過來、不用 score，標準差會變成 20，資料其實是 1.6（已驗證）。

[流匹配](Flow-Matching.md) 走得更遠：直接從連續性方程出發，讓神經網路學速度 $v$，完全不提雜訊的 SDE。

### 6.2 Physics-Informed Neural Networks（PINN）

用神經網路 $u_\theta(x,t)$ 近似 PDE 的解，損失函數同時包含：

$$\mathcal{L} = \underbrace{\lambda_1 \mathcal{L}_ {\text{PDE}}}_ {\text{內部殘差}} + \underbrace{\lambda_2 \mathcal{L}_ {\text{BC}}}_ {\text{邊界條件}} + \underbrace{\lambda_3 \mathcal{L}_ {\text{data}}}_ {\text{量測數據}}$$

$$\mathcal{L}_ {\text{PDE}} = \frac{1}{N}\sum_{i=1}^N \left|\mathcal{N}[u_\theta]{}(x_i,t_i)\right|^2$$

$\mathcal{N}[\cdot]$ 是 PDE 算子（例如 $\partial_t u - \alpha \nabla^2 u$），利用自動微分計算偏導數。

**優勢**：無網格、無監督、可融入物理先驗  
**挑戰**：高剛性 PDE 訓練困難、頻譜偏差（spectral bias）

### 6.3 Neural ODE 與 Neural PDE

**Neural ODE**（Chen et al., 2018）：ResNet 殘差連接在深度 → ∞ 的連續極限：

$$\frac{dh}{dt} = f_\theta(h, t), \quad h(0) = h_{\text{input}}$$

推廣至空間維度，特徵圖在空間-深度域演化：

$$\frac{\partial H}{\partial t} = \mathcal{F}_\theta(H, \nabla H, \nabla^2 H, t)$$

此為神經網路定義的 PDE，結合卷積（ $\nabla^2$）與深度（ $t$）兩個維度。

### 6.4 圖神經網路與圖熱擴散

GNN 的訊息傳遞和圖上的**熱方程**很像：

$$\frac{dH}{dt} = -\mathbf{L} H$$

$\mathbf{L} = D - A$ 是**圖拉普拉斯矩陣**（ $D$：度數矩陣， $A$：鄰接矩陣），解為 $H(t) = e^{-\mathbf{L}t} H(0)$。

**一層就是走一步。** 用步長 $\tau$ 的歐拉法：

$$
H_{k+1}=H_k-\tau\thinspace\mathbf{L}H_k .
$$

實際的 GNN 多半用除過度數的版本 $\mathbf{L}=I-D^{-1}A$，此時每一層就是「往鄰居的平均靠近一點」。不除度數時， $\tau$ 要小於 $2/\lambda_{\max}$，否則數值會爆掉，和熱方程的步長限制是同一件事（見 [微分方程數值解 §5](Numerical-ODE.md#5-偏微分方程空間也要切)）。

**層數多為什麼會過平滑（over-smoothing）。** 熱方程走得夠久，相連的節點溫度會全部相同。20 個節點分成兩群，取 $\tau=0.5$（已驗證， [`tools/basics/pde_ai.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/pde_ai.py)）：

| 層數 | 0 | 4 | 16 | 64 |
|---|:---:|:---:|:---:|:---:|
| 最大與最小的差 | 6.13 | 2.42 | 0.68 | 0.005 |

前幾層有幫助：同群的雜訊互相抵消，照數值從中間切成兩半，分對的比例由 90% 變成 100%。再往下，兩群也被抹成幾乎一樣，稍有誤差就分不出來。

![20 個節點的數值隨層數變化：先聚成兩群，再全部變成一樣](figures/pde-gnn-smoothing.svg)

> **更正**：舊文說「 $K$ 層對應時間步長 $1/K$」，又說「層數多，擴散更充分」，兩句互相矛盾。步長是 $1/K$ 時，總時間永遠是 1，64 層的差距仍有 3.58，不會越來越平（已驗證）。過平滑發生在**每層步長固定**的時候。

**這是類比，不是等式。** 真正的 GNN 每層還有可訓練的權重、非線性與殘差連接，會改變平滑的程度。圖 Transformer 等架構讓每個節點不只看鄰居，是常見的緩解方向（記憶）。

### 6.5 訓練動態：連續時間分析

SGD 在小步長 $\eta$ 極限下可建模為 SDE：

$$d\theta = -\nabla\mathcal{L}(\theta)\thinspace dt + \sqrt{\eta \cdot \text{Cov}[\nabla\mathcal{L}]}\thinspace dW_t$$

參數分布 $\rho(\theta, t)$ 的演化由 Fokker-Planck 方程描述，分析：

- 損失地形中的平衡點與鞍點
- 逃出 sharp minima → 廣闊極小值（常被認為泛化更好，但有爭議；記憶）
- 學習率調度的 PDE 解讀

### 6.6 注意力機制的 Mean-Field PDE

Transformer 的 Self-Attention 在序列長度 $N \to \infty$ 時，token 演化收斂至**非線性輸運方程**：

$$\frac{\partial \mu}{\partial t} + \nabla \cdot (\mu V[\mu]) = 0$$

$\mu(x,t)$ 是 token 的概率測度， $V[\mu]$ 是 Attention 誘導的速度場（依賴整體分布 → mean-field 耦合）。這是用來分析連續深度 Transformer 的理論框架之一（[Geshkovski et al., 2023](https://arxiv.org/abs/2312.10794)，搜尋，只讀摘要），分析的是簡化模型，不是實際訓練中的 LLM。

### 6.7 對學 AI 的人，要懂多少 PDE

先分清楚三種關係：

| 關係 | 例子 | PDE 的角色 |
|---|---|---|
| **地基** | 擴散模型、流匹配 | 取樣法直接由方程推導出來（§6.1） |
| **類比** | GNN、殘差網路、寬網路、注意力 | 幫助理解與證明，訓練時不會真的去解（§6.3–6.6） |
| **反過來** | PINN、神經算子、天氣預報 | 用 AI 解方程，或取代方程（§6.2、§7） |

依目標決定要學多深（這是整理的建議，不是查來的標準）：

| 你的目標 | 需要的 PDE |
|---|---|
| 使用或微調 LLM | 幾乎不需要 |
| 看懂擴散模型、流匹配的論文 | 熱方程、連續性方程、Fokker-Planck |
| 改良取樣器 | 再加上 [ODE 與 SDE 的數值解](Numerical-ODE.md) |
| 科學計算 AI | 完整的 PDE 理論與數值方法 |

---

## 7. 求解 PDE 的 AI 加速

![傳統解法、PINN、神經算子、直接從資料學，各自需要什麼、換一題要做什麼](figures/pde-ai-solvers.svg)

| 方法 | 核心思想 | 代表工作 |
|---|---|---|
| **FNO**（Fourier Neural Operator） | 在頻域學習算子 $\mathcal{G}: u_0 \mapsto u$ | [Li et al., 2020](https://arxiv.org/abs/2010.08895)（ICLR 2021） |
| **DeepONet** | 分支網路 + 主幹網路逼近算子 | Lu et al., 2021（記憶） |
| **PINN** | PDE 殘差進損失 | Raissi et al., 2019（記憶） |
| **GraphCast** | 用 GNN 直接從歷史天氣資料學預報，**沒有去解方程** | [Google DeepMind, 2023](https://arxiv.org/abs/2212.12794) |

> **更正**：舊表把 FNO 的第一作者寫成 Kovachki（實際是第二作者）；說 GraphCast「求解大氣 PDE」，但摘要寫的是直接用再分析資料訓練；又把 AlphaFold 說成「橢圓型 PDE」，它是從序列與已知結構學習的神經網路，並不解 PDE，已移出表格（AlphaFold 的部分是記憶）。

**真的比較快嗎？要看怎麼比**（搜尋，只讀摘要）：

- **FNO**：摘要說比傳統解法快，最多三個數量級。這是訓練好之後每次求解的時間，準備資料與訓練要另外算。
- **PINN**：一項和有限元素法的比較（[Grossmann et al., 2024](https://arxiv.org/abs/2302.04107)）發現，以求解時間與準確度來看，PINN **沒有**勝過有限元素法；只有訓練完後的查值，在部分實驗中較快。測的是 Poisson、Allen-Cahn、Schrödinger 等幾個方程，不能代表全部。
- **GraphCast**：摘要說在 1380 個項目中，有九成優於當時最準的確定性業務系統。但它的訓練資料，是傳統數值模式結合觀測做出來的，所以不算完全擺脫 PDE。

**高維才是抽樣法的主場。** 每一維切 100 格，10 維就要 $100^{10}=10^{20}$ 格，記不下。改用抽樣就不需要格子：熱方程在一點的解，等於從那一點隨機亂走後的平均。例如 $u_t=\frac12\Delta u$，各取 1 萬個樣本，在 $t=1$ 時（已驗證， [`tools/basics/pde_ai.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/pde_ai.py)）：

| 維度 | 1 | 10 | 100 |
|---|:---:|:---:|:---:|
| 典型誤差 | 0.005 | 0.005 | 0.005 |

維度增加，誤差不變。代價是一次只得到一個點的值，而且要準 10 倍就要 100 倍的樣本。原理見 [布朗運動](Brownian-Motion.md) 的 Feynman–Kac 公式。用神經網路把許多點的答案記起來，就是高維 PDE 深度學習方法的出發點（記憶）。

**共同的弱點**：遇到訓練時沒見過的條件，可能錯得很離譜，而且通常沒有誤差保證。

---

## 8. 程式碼範例：PINN 求解熱方程

```python
import torch
import torch.nn as nn

class PINN(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(2, 64), nn.Tanh(),
            nn.Linear(64, 64), nn.Tanh(),
            nn.Linear(64, 1)
        )

    def forward(self, x, t):
        return self.net(torch.cat([x, t], dim=1))

def pde_residual(model, x, t, alpha=0.01):
    x.requires_grad_(True); t.requires_grad_(True)
    u = model(x, t)
    u_t = torch.autograd.grad(u.sum(), t, create_graph=True)[0]
    u_x = torch.autograd.grad(u.sum(), x, create_graph=True)[0]
    u_xx = torch.autograd.grad(u_x.sum(), x, create_graph=True)[0]
    return u_t - alpha * u_xx   # 熱方程殘差，應為 0

# 損失 = PDE 殘差² + 初始條件² + 邊界條件²
```

自動微分直接計算 $\partial u/\partial t$、 $\partial^2 u/\partial x^2$，無需手動差分格點。

---

## 9. 小結

| 概念 | 核心要點 |
|---|---|
| 二階導數 | 鄰居平均減自己（乘上 $2/h^2$）；大於 0 就是比鄰居低 |
| 倒轉熱方程 | 細節已被抹掉，誤差會爆炸；只能丟掉細的波，或靠額外的知識 |
| PDE 定義 | 多自變數函數的偏導方程；三類：橢圓/拋物/雙曲 |
| 四大方程 | 熱方程、波方程、拉普拉斯、Navier-Stokes |
| Fokker-Planck | SDE 的機率密度演化 PDE，擴散模型的理論核心 |
| 擴散模型 | 加噪 = 前向 SDE；去噪 = 逆向 SDE；score function ≈ $\nabla \log p$ |
| PINN | 神經網路 + PDE 殘差損失，無網格求解 |
| 機率流 ODE | 抹平項可改寫成搬動項，所以能不加亂數就得到相同的分布 |
| GNN | 訊息傳遞近似圖上熱擴散（圖拉普拉斯）；每層步長固定時，層數多會過平滑 |
| 訓練動態 | SGD → SDE → Fokker-Planck，分析泛化與逃逸 |

**標註**：§6.1 的改寫有推導；標明「已驗證」的數字是模擬或直接計算，不是證明；標明「搜尋」的只讀了摘要；§6 與 §7 其餘沒有標示的說法是標準內容或記憶，沒有逐條查證。

**§6、§7 沒有涵蓋**：score 怎麼訓練、FNO 與 DeepONet 的架構、各方法在相同成本下的完整比較、弱解與激波、解的存在與唯一性。

**相關筆記**：[向量微積分](Vector-Calculus.md)（梯度、散度、旋度）、[擴散模型](Diffusion-Model.md)、[流匹配](Flow-Matching.md)、[布朗運動](Brownian-Motion.md)、[微分方程數值解](Numerical-ODE.md)、[波茲曼方程](Boltzmann-Equation.md)、[調和分析](Harmonic-Analysis.md)（圖傅立葉）。
