# 代數統一範例：Z[√2] 與 Z12

> 用兩個具體對象，把群、環、域、模與伽羅瓦群串在一起：第 1 節是**無限**範例 Z[√2]，第 2 節是**有限**範例 Z12（12 小時制的時鐘）。

> 標示說明：**已驗證**＝用 [`tools/basics/check7.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check7.py) 或 [`algebra_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/algebra_figs.py) 重算過；**搜尋**＝查過出處，但只讀到摘要；**記憶**＝沒有逐一查證。定理與證明是標準內容， $\mathbb{Z}[\sqrt2]$ 與 $\mathbb{Z}_{12}$ 的數值大多已驗證；沒有標的歷史與人名屬記憶。

> 這一系列由四篇組成：[群論](Group-Theory.md) → [環、域、模](Ring-Field-Module.md) → [伽羅瓦理論與五次方程](Galois-Theory.md) → **統一範例**（本篇）。

---

## 目錄

1. [統一範例：以 Z[√2] 貫穿群、環、域、模與伽羅瓦群](#1-統一範例以-z2-貫穿群環域模與伽羅瓦群)
2. [有限版統一範例：以 Z12 貫穿群、環、域、模與伽羅瓦群](#2-有限版統一範例以-z12-貫穿群環域模與伽羅瓦群)
3. [練習題](#3-練習題)
4. [相關筆記與沒有涵蓋的內容](#4-相關筆記與沒有涵蓋的內容)

---

## 1. 統一範例：以 Z[√2] 貫穿群、環、域、模與伽羅瓦群

> [群論](Group-Theory.md)、[環、域、模](Ring-Field-Module.md)與[伽羅瓦理論](Galois-Theory.md)三篇為了說明概念，分別用了 $\mathbb{Z}_n$、 $S_n$、 $D_n$ 等不同例子，容易讓人覺得這些結構互不相干。本節只用**一個對象**：
>
> $$R = \mathbb{Z}[\sqrt2] = \lbrace\thinspace a + b\sqrt2 : a, b \in \mathbb{Z} \thinspace\rbrace,$$
>
> 看同一個東西在不同結構的「眼鏡」下，各自呈現什麼面貌、能回答什麼問題。

### 1.1 同一個對象，六種身份

| 觀點 | 看的是什麼 | 在 $\mathbb{Z}[\sqrt2]$ 上的結果 | 能回答的問題 |
|------|-----------|-------------------------------|--------------|
| **群**（加法） | $(R, +)$ | $\cong \mathbb{Z}^2$，格點 | 怎麼加？子群、商群有多大？ |
| **群**（乘法） | 單位群 $R^\times$ | $\lbrace\pm\varepsilon^n\rbrace \cong \mathbb{Z}_2 \times \mathbb{Z}$， $\varepsilon = 1 + \sqrt2$ | 哪些元素可逆？Pell 方程式 |
| **環** | $(R, +, \cdot)$ | 整環、歐氏整環（故為 PID、UFD） | 怎麼分解？理想與商環長什麼樣？ |
| **域** | $\mathrm{Frac}(R)$ 與 $R/\mathfrak{m}$ | $\mathbb{Q}(\sqrt2)$； $R/(3) = \mathbb{F}_9$ | 何時可以做除法？ |
| **模** | $R$ 作為 $\mathbb{Z}$-模／ $R$-模 | 秩 2 自由 $\mathbb{Z}$-模；乘以 $\sqrt2$ 是矩陣 | 線性代數、行列式、結構定理 |
| **伽羅瓦群** | $\mathrm{Gal}(\mathbb{Q}(\sqrt2)/\mathbb{Q})$ | $\mathbb{Z}_2$， $\sigma: \sqrt2 \mapsto -\sqrt2$ | 範數、跡、質數如何分裂 |

下面逐一展開。

### 1.2 作為群

**（一）加法群 $(R, +)$**

$R \cong \mathbb{Z} \oplus \mathbb{Z}$，以 $\lbrace1, \sqrt2\rbrace$ 為基，是二維格點。它是**無限交換群**，也是**自由**的（對照 $\mathbb{Z}_n$ 是有限循環群）。

| 子群 | 指數（商群大小） | 商群 |
|------|:----------------:|------|
| $2R = \lbrace2a + 2b\sqrt2\rbrace$ | 4 | $R/2R \cong \mathbb{Z}_2 \times \mathbb{Z}_2$（Klein 四元群） |
| $\sqrt2 R = \lbrace x + y\sqrt2 : x \text{ 為偶數}\rbrace$ | 2 | $\mathbb{Z}_2$ |
| $3R$ | 9 | $\mathbb{Z}_3 \times \mathbb{Z}_3$ |
| $4R$ | 16 | $\mathbb{Z}_4 \times \mathbb{Z}_4$ |

這些指數都符合拉格朗日定理（[群論 §5](Group-Theory.md#5-陪集與拉格朗日定理)）。

**（二）單位群 $R^\times$**

$R$ 的元素可逆，當且僅當其**範數** $N(a + b\sqrt2) = a^2 - 2b^2$ 等於 $\pm 1$。因為範數是乘法的： $N(\alpha\beta) = N(\alpha)N(\beta)$。

- $\varepsilon = 1 + \sqrt2$， $N(\varepsilon) = 1 - 2 = -1$， $\varepsilon^{-1} = -1 + \sqrt2$。
- $R^\times = \lbrace\pm \varepsilon^n : n \in \mathbb{Z}\rbrace \cong \mathbb{Z}_2 \times \mathbb{Z}$：一個**無限交換群**，有限的扭部分是 $\lbrace\pm 1\rbrace$。
- 範數限制在 $R^\times$ 上是群同態 $N : R^\times \to \lbrace\pm 1\rbrace$，且為滿射（因 $N(\varepsilon) = -1$）。核為 $\lbrace\pm\varepsilon^{2n}\rbrace$，由第一同構定理：
  $$R^\times \big/ \lbrace\pm\varepsilon^{2n}\rbrace \mkern5mu\cong\mkern5mu \lbrace\pm 1\rbrace.$$
- **Pell 方程式** $x^2 - 2y^2 = 1$ 的正整數解就是 $\varepsilon^{2n}$ 的係數： $(3, 2),\ (17, 12),\ (99, 70), \dots$，因為 $\varepsilon^2 = 3 + 2\sqrt2$、 $\varepsilon^4 = 17 + 12\sqrt2$、 $\varepsilon^6 = 99 + 70\sqrt2$。

![單位 1、ε、ε²、ε³ 輪流落在 a²−2b²=1 與 a²−2b²=−1 兩條曲線上](figures/algex-units.svg)

<i>圖：只畫 $a$、 $b$ 不為負的部分。這個範圍有 63 個格點，只有 $1$、 $\varepsilon$、 $\varepsilon^2$、 $\varepsilon^3$ 可逆（已驗證）。藍線上的點就是 Pell 方程式的解。</i>

**（三）有限商環的單位群給出各種有限群**

| 商環 $R/I$ | 單位群 | 結構 |
|------------|--------|------|
| $R/(\sqrt2) = \mathbb{F}_2$ | $\lbrace1\rbrace$ | 平凡群 |
| $R/(2) = \mathbb{F}_2[\epsilon]/(\epsilon^2)$ | $\lbrace1, 1+\epsilon\rbrace$ | $\mathbb{Z}_2$ |
| $R/(3) = \mathbb{F}_9$ | $\mathbb{F}_9^\times$ | $\mathbb{Z}_8$（循環群，階 8） |
| $R/(5) = \mathbb{F}_ {25}$ | $\mathbb{F}_ {25}^\times$ | $\mathbb{Z}_{24}$ |
| $R/(7) \cong \mathbb{F}_7 \times \mathbb{F}_7$ | $\mathbb{F}_7^\times \times \mathbb{F}_7^\times$ | $\mathbb{Z}_6 \times \mathbb{Z}_6$（階 36，非循環） |
| $R/(17) \cong \mathbb{F}_ {17} \times \mathbb{F}_ {17}$ | 同上型 | $\mathbb{Z}_ {16} \times \mathbb{Z}_ {16}$ |

**群同態的實例**：約化映射 $R^\times \to (R/(3))^\times = \mathbb{F}_9^\times$。在 $\mathbb{F}_9 = \mathbb{F}_3[t]/(t^2 - 2)$ 中， $\varepsilon \mapsto 1 + t$，計算得 $(1+t)^2 = 2t$、 $(1+t)^4 = 4t^2 = 8 = -1$、 $(1+t)^8 = 1$，故 $\varepsilon$ 的像階為 8，生成整個 $\mathbb{Z}_8$，此同態是**滿射**。

### 1.3 作為環

$R$ 是整環（ $\mathbb{R}$ 的子環，沒有零因子）。以 $\lvert N \rvert$ 當「大小」可做帶餘除法，故 $R$ 是**歐氏整環** $\Rightarrow$ PID $\Rightarrow$ UFD（[環、域、模 §4](Ring-Field-Module.md#4-整環的階層從整環到域)）。

**理想與商環**：每個理想都是主理想 $(\alpha)$，且

$$\lvert R/(\alpha) \rvert = \lvert N(\alpha) \rvert.$$

**質數 $p$ 在 $R$ 中的三種命運**（由 $x^2 - 2 \bmod p$ 的分解決定）：

| $p$ | $x^2 - 2 \bmod p$ | 商環 $R/(p)$ | 類型 | 是整環？ | 是域？ |
|:---:|-------------------|--------------|------|:-------:|:-----:|
| 2 | $x^2$（重根） | $\mathbb{F}_2[\epsilon]/(\epsilon^2)$， $\epsilon = \sqrt2$ | **分歧**： $(2) = (\sqrt2)^2$ | ✘ | ✘ |
| 3 | 不可約（2 不是模 3 的平方） | $\mathbb{F}_9$ | **惰性**： $(3)$ 是極大理想 | ✔ | ✔ |
| 5 | 不可約 | $\mathbb{F}_{25}$ | 惰性 | ✔ | ✔ |
| 7 | $(x-3)(x+3)$（ $3^2 = 9 \equiv 2$） | $\mathbb{F}_7 \times \mathbb{F}_7$ | **分裂**： $(7) = (3+\sqrt2)(3-\sqrt2)$ | ✘ | ✘ |
| 17 | $(x-6)(x+6)$ | $\mathbb{F}_ {17} \times \mathbb{F}_ {17}$ | 分裂： $17 = (5+2\sqrt2)(5-2\sqrt2)$ | ✘ | ✘ |

**規律**： $p \equiv \pm 1 \pmod 8$ 時分裂； $p \equiv \pm 3 \pmod 8$ 時惰性； $p = 2$ 時分歧。

![100 以內的質數依除以 8 的餘數分組，餘 1、7 分裂，餘 3、5 惰性](figures/algex-primes.svg)

<i>圖：100 以內的 25 個質數全部符合（已驗證）。能拆開的質數，也剛好是能寫成 $\pm(a^2-2b^2)$ 的質數。</i>

這張表同時展示了[環、域、模 §3](Ring-Field-Module.md#3-理想商環與環同態)的三件事：

- **極大理想 ⟹ 商環為域**： $(3)$、 $(5)$、 $(\sqrt2)$ 是極大理想，商環是域。
- **商環可以有零因子**： $R/(7)$ 有零因子（對應 $(1, 0)(0, 1) = 0$），因此 $(7)$ 不是素理想。
- **中國剩餘定理**： $(3+\sqrt2)$ 與 $(3-\sqrt2)$ 互素，所以 $R/(7) \cong R/(3+\sqrt2) \times R/(3-\sqrt2) \cong \mathbb{F}_7 \times \mathbb{F}_7$，與 $\mathbb{Z}_6 \cong \mathbb{Z}_2 \times \mathbb{Z}_3$ 同一個道理。

### 1.4 作為域

| | $R = \mathbb{Z}[\sqrt2]$ | $K = \mathbb{Q}(\sqrt2)$ |
|---|--------------------------|--------------------------|
| 是什麼 | 環（整環） | 域（ $R$ 的分式域） |
| $\dfrac{1}{a + b\sqrt2}$ | 只在 $a^2 - 2b^2 = \pm 1$ 時屬於 $R$ | 永遠成立： $\dfrac{a - b\sqrt2}{a^2 - 2b^2}$ |
| 可逆元 | $\lbrace\pm\varepsilon^n\rbrace$（很少） | 全體非零元 |
| 理想 | 無窮多個 | 只有 $\lbrace0\rbrace$ 與 $K$ |

另一種「域」的來源是**商**： $R/(3) = \mathbb{F}_9$ 是 9 個元素的有限域，由 $\mathbb{F}_3[t]/(t^2-2)$ 構造。

- 由 $R$ 出發，**往上**取分式域得無限域 $\mathbb{Q}(\sqrt2)$（特徵 0）。
- 由 $R$ 出發，**往下**對極大理想取商得有限域 $\mathbb{F}_9$（特徵 3）。

### 1.5 作為模

**（一） $R$ 是秩 2 的自由 $\mathbb{Z}$-模**

「乘以 $\sqrt2$」是 $\mathbb{Z}$-線性映射。以 $\lbrace1, \sqrt2\rbrace$ 為基：

$$\sqrt2 \cdot 1 = \sqrt2,\qquad \sqrt2\cdot\sqrt2 = 2 \quad\Longrightarrow\quad M = \begin{pmatrix} 0 & 2 \cr 1 & 0 \end{pmatrix},\qquad M^2 = 2I.$$

於是環同態（[環、域、模 §6.2](Ring-Field-Module.md#62-等價描述重要)的「模 = 環到 $\mathrm{End}$ 的同態」）

$$\rho : \mathbb{Z}[\sqrt2] \to M_2(\mathbb{Z}),\qquad a + b\sqrt2 \mkern5mu\mapsto\mkern5mu aI + bM = \begin{pmatrix} a & 2b \cr b & a \end{pmatrix}.$$

這個 $\rho$ 讓 $\mathbb{Z}^2$ 成為 $R$-模。並且

$$\det \rho(\alpha) = a^2 - 2b^2 = N(\alpha),\qquad \mathrm{tr}\rho(\alpha) = 2a = \mathrm{Tr}(\alpha).$$

**範數就是行列式，跡就是矩陣的跡**。「乘法」變成「線性變換」，這正是模論的核心思想。

此外， $M$ 的特徵多項式為 $x^2 - 2$，所以 $R \cong \mathbb{Z}[x]/(x^2-2)$ 作為 $\mathbb{Z}[x]$-模（[環、域、模 §7.2](Ring-Field-Module.md#72-r--fx若爾當標準型與有理標準型)：線性算子 $\leftrightarrow$ $F[x]$-模）。

**（二）理想是子模，商是商模，結構定理給出商群**

理想 $(\alpha)$ 是 $R$ 的子模（即 $\mathbb{Z}^2$ 的子格），對應矩陣 $\rho(\alpha)$ 的欄空間（各欄的整係數組合）。商群 $R/(\alpha)$ 的結構可由矩陣的**史密斯標準型**（PID 上模的結構定理，[環、域、模 §7](Ring-Field-Module.md#7-模的結構定理pid-上)）讀出：

| $\alpha$ | 矩陣 $\rho(\alpha)$ | 標準型 | $R/(\alpha)$ 作為加法群 | 階 $= \lvert N(\alpha)\rvert$ |
|----------|---------------------|--------|-------------------------|:---:|
| $2$ | $`\begin{pmatrix}2&0\\0&2\end{pmatrix}`$ | $\mathrm{diag}(2,2)$ | $\mathbb{Z}_2 \times \mathbb{Z}_2$ | 4 |
| $4$ | $`\begin{pmatrix}4&0\\0&4\end{pmatrix}`$ | $\mathrm{diag}(4,4)$ | $\mathbb{Z}_4 \times \mathbb{Z}_4$ | 16 |
| $3 + \sqrt2$ | $`\begin{pmatrix}3&2\\1&3\end{pmatrix}`$ | $\mathrm{diag}(1,7)$ | $\mathbb{Z}_7$ | 7 |
| $4 + \sqrt2$ | $`\begin{pmatrix}4&2\\1&4\end{pmatrix}`$ | $\mathrm{diag}(1,14)$ | $\mathbb{Z}_{14} \cong \mathbb{Z}_2 \times \mathbb{Z}_7$ | 14 |
| $2\sqrt2$ | $`\begin{pmatrix}0&4\\2&0\end{pmatrix}`$ | $\mathrm{diag}(2,4)$ | $\mathbb{Z}_2 \times \mathbb{Z}_4$ | 8 |

> 例如 $R/(2\sqrt2)$ 的階為 8，卻同構於 $\mathbb{Z}_2 \times \mathbb{Z}_4$ 而不是 $\mathbb{Z}_8$——階相同的群未必同構，史密斯標準型能分辨它們。

![2 的倍數與 3+√2 的倍數各是一張格子，單位格面積 4 與 7，陪集各有 4 種與 7 種](figures/algex-ideals.svg)

<i>圖：橫軸 $a$、縱軸 $b$。右圖的黑框由 $3+\sqrt2$ 和 $-1+2\sqrt2$ 圍成；換別組基，面積還是 7，也就是 $\lvert N(3+\sqrt2)\rvert$（已驗證）。</i>

**（三）同一個集合，換了環就是不同的模**

| 把 $R/(3)$ 看成… | 它是… | 維度／秩 |
|------------------|-------|----------|
| $\mathbb{Z}$-模（交換群） | $\mathbb{Z}_3 \times \mathbb{Z}_3$ | 有扭，**不是**自由模 |
| $\mathbb{F}_3$-模（向量空間） | 2 維 $\mathbb{F}_3$-向量空間 | 一定有基 $\lbrace1, t\rbrace$ |
| $R$-模 | 1 維 $\mathbb{F}_9$-向量空間（因為 $R/(3)$ 是域） | 基為 $\lbrace1\rbrace$ |

同一組元素，「純量環」愈大（ $\mathbb{Z}$ → $\mathbb{F}_3$ → $\mathbb{F}_9$），結構愈乾淨：在域上一定有基，在 $\mathbb{Z}$ 上則可能有扭。

### 1.6 作為伽羅瓦群

$K = \mathbb{Q}(\sqrt2)$ 是 $x^2 - 2$ 的分裂域， $\mathrm{Gal}(K/\mathbb{Q}) = \lbrace1, \sigma\rbrace \cong \mathbb{Z}_2$，其中 $\sigma(a + b\sqrt2) = a - b\sqrt2$。

| 量 | 用 $\sigma$ 表示 | 用模／矩陣表示 | 值 |
|----|------------------|----------------|----|
| **範數** | $N(x) = x\thinspace\sigma(x)$ | $\det\rho(x)$ | $a^2 - 2b^2$ |
| **跡** | $\mathrm{Tr}(x) = x + \sigma(x)$ | $\mathrm{tr}\rho(x)$ | $2a$ |
| 固定域 | $K^{\langle\sigma\rangle} = \mathbb{Q}$ | — | $\mathbb{Q}$ |

- 基本定理（[伽羅瓦理論 §1.6](Galois-Theory.md#16-伽羅瓦基本定理)）： $\mathbb{Z}_2$ 只有兩個子群，故中間域只有 $\mathbb{Q}$ 與 $K$。
- $\sigma$ **作用**於 $R$（群作用，[群論 §9](Group-Theory.md#9-群作用)）：固定點集為 $\mathbb{Z}$， $\sqrt2$ 的軌道為 $\lbrace\pm\sqrt2\rbrace$，軌道—穩定子： $\lvert\mathrm{Orb}\rvert = 2 = [\mathbb{Z}_2 : 1]$。
- $\sigma$ 把理想映到理想： $\sigma(3+\sqrt2) = 3-\sqrt2$。所以 $\sigma$ 把 7 分裂出的兩個素理想**互換**，而 $(3)$、 $(\sqrt2)$ 則被 $\sigma$ 固定。

**弗羅貝尼烏斯與 $\sigma$ 的相遇**（惰性質數 $p = 3$）

$\mathbb{F}_9/\mathbb{F}_3$ 的伽羅瓦群是 $\langle \mathrm{Frob} \rangle \cong \mathbb{Z}_2$， $\mathrm{Frob}(x) = x^3$。在 $\mathbb{F}_9 = \mathbb{F}_3[t]/(t^2-2)$ 中：

$$\mathrm{Frob}(t) = t^3 = t \cdot t^2 = 2t = -t = \bar\sigma(t),$$

即弗羅貝尼烏斯恰好就是 $\sigma$ 在模 3 後的像。

![F₉ 的 8 個非零元素由 1+t 的次方排成一圈，立方把其中三對互換、兩個不動](figures/algex-f9.svg)

<i>圖：沿箭頭一直乘 $1+t$，走 8 步回到 1，這就是 1.2 說的 $\mathbb{Z}_8$。立方只留下 $1$ 和 $2$ 不動，加上 $0$ 就是 $\mathbb{F}_3$（已驗證）。</i>

- **惰性**（ $3, 5$）：分解群是整個 $\mathbb{Z}_2$，剩餘域擴張 $\mathbb{F}_9/\mathbb{F}_3$ 的伽羅瓦群 $=\langle\sigma\rangle$。
- **分裂**（ $7, 17$）：分解群平凡，兩個素理想被 $\sigma$ 互換。
- **分歧**（ $2$）： $\sigma$ 在 $R/(2)$ 上作用平凡，但 $\epsilon = \sqrt2$ 是冪零元（ $\epsilon^2 = 0$）。

**與分圓域的連結**

$\sqrt2 = \zeta_8 + \zeta_8^{-1} \in \mathbb{Q}(\zeta_8)$，且 $\mathrm{Gal}(\mathbb{Q}(\zeta_8)/\mathbb{Q}) \cong (\mathbb{Z}/8\mathbb{Z})^\times = \lbrace1, 3, 5, 7\rbrace \cong \mathbb{Z}_2 \times \mathbb{Z}_2$。固定 $\sqrt2$ 的子群是 $\lbrace1, 7\rbrace$（因 $\sigma_7(\zeta_8) = \zeta_8^{-1}$）。質數 $p$ 在 $\mathbb{Q}(\sqrt2)$ 中分裂 $\iff$ 其弗羅貝尼烏斯元素 $p \bmod 8$ 落在 $\lbrace1, 7\rbrace$，也就是 $p \equiv \pm1 \pmod 8$——與 1.3 的規律一致。

### 1.7 對照：同一個對象，不同結構「看見」的差別

| 結構 | 保留的資訊 | 忽略的資訊 | 在 $\mathbb{Z}[\sqrt2]$ 中的代表結論 |
|------|-----------|-----------|----------------------------------|
| **群** $(R,+)$ | 加法 | 乘法 | $\cong \mathbb{Z}^2$；商群 $\mathbb{Z}_4\times\mathbb{Z}_4$ 等 |
| **群** $R^\times$ | 可逆元的乘法 | 其他元素 | $\mathbb{Z}_2\times\mathbb{Z}$、Pell 方程式 |
| **環** | 加法 + 乘法 | 除法 | 質數分裂、理想與商環、CRT |
| **域** | 加、減、乘、**除** | — | $\mathbb{Q}(\sqrt2)$、 $\mathbb{F}_9$ |
| **模** | 環對交換群的線性作用 | 乘法的細節 | 範數 $=\det$、史密斯標準型、 $R/(\alpha)$ 的群結構 |
| **伽羅瓦群** | 保持底域不變的對稱 | 具體元素的值 | $\sigma$、範數／跡、弗羅貝尼烏斯、質數分裂規律 |

一句話總結：

> **群**看加法或乘法的對稱結構；**環**把兩者放在一起並問「如何分解」；**域**要求「可以除」；**模**把乘法化為線性變換；**伽羅瓦群**則記錄這一切背後的對稱，並解釋為何質數有三種命運。

---

## 2. 有限版統一範例：以 Z12 貫穿群、環、域、模與伽羅瓦群

> 第 1 節的 $\mathbb{Z}[\sqrt2]$ 是**無限**對象。本節改用最小、最直觀的有限對象：**12 小時制的時鐘** $\mathbb{Z}_{12} = \mathbb{Z}/12\mathbb{Z} = \lbrace0, 1, \dots, 11\rbrace$。「現在 10 點，過 5 小時是 3 點」就是 $10 + 5 = 3$。
>
> 因為 $12 = 2^2 \cdot 3$ 有兩個不同質因數，且 $4$ 是質數的平方，它同時示範了循環群、交換群的分解、有零因子的環、扭模，以及「剛好以 $\mathbb{Z}_{12}$ 為伽羅瓦群」的域擴張。

### 2.1 同一個對象，六種身份

| 觀點 | 看的是什麼 | 在 $\mathbb{Z}_{12}$ 上的結果 | 能回答的問題 |
|------|-----------|------------------------------|--------------|
| **群**（加法） | $(\mathbb{Z}_{12}, +)$ | 12 階**循環群** | 子群、商群、元素的階 |
| **群**（乘法） | 單位群 $\mathbb{Z}_{12}^\times$ | $\lbrace1, 5, 7, 11\rbrace \cong \mathbb{Z}_2 \times \mathbb{Z}_2$（**非**循環） | 哪些元素可逆？ |
| **環** | $(\mathbb{Z}_{12}, +, \cdot)$ | 有零因子， $\cong \mathbb{Z}_4 \times \mathbb{Z}_3$ | 理想、商環、中國剩餘定理 |
| **域** | 商 $\mathbb{Z}_ {12}/\mathfrak{m}$ | $\mathbb{F}_ 2$、 $\mathbb{F}_ 3$（ $\mathbb{Z}_ {12}$ 本身不是域） | 何時能除？ |
| **模** | $\mathbb{Z}$-模／ $\mathbb{Z}_{12}$-模 | 扭模 $\mathbb{Z}_4 \oplus \mathbb{Z}_3$ | 結構定理、同態群 |
| **伽羅瓦群** | $\mathrm{Gal}(\mathbb{F}_ {2^{12}}/\mathbb{F}_ 2)$、 $\mathrm{Gal}(\mathbb{Q}(\zeta_{13})/\mathbb{Q})$ | 都同構於 $\mathbb{Z}_ {12}$ | 中間域、尺規作圖 |

### 2.2 作為群

**（一）加法群 $(\mathbb{Z}_{12}, +)$：循環群**

由 $1$ 生成。每個元素的階 $=\dfrac{12}{\gcd(12, k)}$（[群論 §4.2](Group-Theory.md#42-生成子群與循環群)）：

| 元素 | 階 | 個數 |
|------|:--:|:----:|
| $1, 5, 7, 11$ | 12（生成元，共 $\varphi(12) = 4$ 個） | 4 |
| $2, 10$ | 6 | 2 |
| $3, 9$ | 4 | 2 |
| $4, 8$ | 3 | 2 |
| $6$ | 2 | 1 |
| $0$ | 1 | 1 |

**子群**：12 的每個正因數 $d$ 恰有一個 $d$ 階子群（[群論 §4.2](Group-Theory.md#42-生成子群與循環群)），共 6 個。

| 子群 | 元素 | 階 | 指數 | 商群 |
|------|------|:--:|:----:|------|
| $\langle 1 \rangle$ | 全部 | 12 | 1 | 平凡 |
| $\langle 2 \rangle$ | $\lbrace0,2,4,6,8,10\rbrace$ | 6 | 2 | $\mathbb{Z}_2$ |
| $\langle 3 \rangle$ | $\lbrace0,3,6,9\rbrace$ | 4 | 3 | $\mathbb{Z}_3$ |
| $\langle 4 \rangle$ | $\lbrace0,4,8\rbrace$ | 3 | 4 | $\mathbb{Z}_4$ |
| $\langle 6 \rangle$ | $\lbrace0, 6\rbrace$ | 2 | 6 | $\mathbb{Z}_6$ |
| $\langle 0 \rangle$ | $\lbrace0\rbrace$ | 1 | 12 | $\mathbb{Z}_{12}$ |

- 全部子群的階都整除 12（**拉格朗日定理**，[群論 §5](Group-Theory.md#5-陪集與拉格朗日定理)），且因為群是循環的，**逆命題成立**：每個因數都對應一個子群。對照 $A_4$（階 12）沒有 6 階子群。
- 交換群的子群皆正規，所以每個子群都能做商群，且 $\mathbb{Z}_{12}/\langle d \rangle \cong \mathbb{Z}_d$。
- **子群格**與因數格相同：

![Z12 的子群格](figures/group-z12-lattice.svg)

**直積分解（[群論 §11](Group-Theory.md#11-直積與有限生成交換群)）**：因為 $\gcd(4, 3) = 1$，

$$\mathbb{Z}_{12} \mkern5mu\cong\mkern5mu \mathbb{Z}_4 \times \mathbb{Z}_3,\qquad x \mapsto (x \bmod 4,\ x \bmod 3).$$

例如 $5 \mapsto (1, 2)$， $11 \mapsto (3, 2)$。但 $\mathbb{Z}_{12} \not\cong \mathbb{Z}_2 \times \mathbb{Z}_6$，因為後者沒有 12 階元素（最大階為 6）。

![0 到 11 依除以 4 與除以 3 的餘數填進 4×3 的表格，剛好填滿](figures/algex-crt.svg)

*圖：每個數有自己的一格。加法可以兩邊分開算，乘法也可以，所以 2.3 的環同構用的是同一張表（已驗證）。*

**（二）乘法群 $\mathbb{Z}_{12}^\times = \lbrace1, 5, 7, 11\rbrace$：同樣是交換群，結構卻不同**

$5^2 = 25 = 1$、 $7^2 = 49 = 1$、 $11^2 = 121 = 1$，所以除了 1 以外，每個元素的階都是 2，故

$$\mathbb{Z}_{12}^\times \cong \mathbb{Z}_2 \times \mathbb{Z}_2 = V_4\ (\text{Klein 四元群}),\ \text{不是循環群}。$$

並且由 CRT， $\mathbb{Z}_{12}^\times \cong \mathbb{Z}_4^\times \times \mathbb{Z}_3^\times = \lbrace1, 3\rbrace \times \lbrace1, 2\rbrace \cong \mathbb{Z}_2 \times \mathbb{Z}_2$。

> **同一個集合 $\mathbb{Z}_{12}$、同一批數字，加法給出 12 階循環群，乘法（取單位）給出 $V_4$**——運算不同，群就不同。

**自同構群**： $\mathrm{Aut}(\mathbb{Z}_ {12}) = \lbrace x \mapsto ux : u \in \mathbb{Z}_ {12}^\times\rbrace \cong \mathbb{Z}_ {12}^\times \cong V_4$。

**（三）凱萊定理與群作用**

- **凱萊**（[群論 §8.4](Group-Theory.md#84-凱萊定理)）：把每個 $a \in \mathbb{Z}_ {12}$ 對應到平移 $x \mapsto x + a$， $1$ 對應到 12-循環 $(0\ 1\ 2\ \cdots\ 11) \in S_{12}$，所以 $\mathbb{Z}_ {12} \hookrightarrow S_{12}$。
- **群作用**： $\mathbb{Z}_ {12}^\times$ 以乘法作用在 $\mathbb{Z}_ {12}$ 上。軌道由 $\gcd(x, 12)$ 決定：

| 軌道 | 大小 |
|------|:----:|
| $\lbrace0\rbrace$ | 1 |
| $\lbrace1, 5, 7, 11\rbrace$ | 4 |
| $\lbrace2, 10\rbrace$ | 2 |
| $\lbrace3, 9\rbrace$ | 2 |
| $\lbrace4, 8\rbrace$ | 2 |
| $\lbrace6\rbrace$ | 1 |

用 Burnside 引理（[群論 §9.5](Group-Theory.md#95-伯恩賽德引理計數軌道)）驗算： $\mathrm{Fix}(1) = 12$、 $\mathrm{Fix}(5) = 4$（解 $4x = 0$： $x \in \lbrace0,3,6,9\rbrace$）、 $\mathrm{Fix}(7) = 6$（解 $6x = 0$： $x$ 為偶數）、 $\mathrm{Fix}(11) = 2$（解 $10x=0$： $x \in \lbrace0,6\rbrace$），故軌道數 $= (12 + 4 + 6 + 2)/4 = 6$，與上表相符。

- **項鍊計數**：以 $C_{12}$ 旋轉作用在「12 顆珠子、2 種顏色」的塗法上，
  $$\frac{1}{12}\sum_{k=0}^{11} 2^{\gcd(k, 12)} = \frac{4096 + 64 + 2\cdot16 + 2\cdot8 + 2\cdot4 + 4\cdot2}{12} = \frac{4224}{12} = 352.$$

**（四）與其他 12 階群對照**

| 群 | 交換？ | 循環？ | $n_2$ | $n_3$ | 備註 |
|----|:------:|:------:|:-----:|:-----:|------|
| $\mathbb{Z}_{12}$ | ✔ | ✔ | 1 | 1 | 本節主角，有 6 個子群 |
| $\mathbb{Z}_2 \times \mathbb{Z}_6$ | ✔ | ✘ | 1 | 1 | $\cong \mathbb{Z}_2^2 \times \mathbb{Z}_3$，有 10 個子群 |
| $A_4$ | ✘ | ✘ | 1 | 4 | 沒有 6 階子群 |
| $D_6$ | ✘ | ✘ | 3 | 1 | 正六邊形的對稱群 |
| $\mathbb{Z}_3 \rtimes \mathbb{Z}_4$ | ✘ | ✘ | 3 | 1 | 雙循環群 $\mathrm{Dic}_3$，有 8 個子群 |

12 階群共 5 種（[群論 §3.2](Group-Theory.md#32-小階群的分類)的分類延伸）。在 $\mathbb{Z}_ {12}$ 中， $n_2 = n_3 = 1$，Sylow 子群 $\mathbb{Z}_ 4$ 與 $\mathbb{Z}_ 3$ 都是正規的，所以 $\mathbb{Z}_ {12} \cong \mathbb{Z}_ 4 \times \mathbb{Z}_ 3$。

### 2.3 作為環

乘法與加法一起考慮， $\mathbb{Z}_{12}$ 成為**有單位元的交換環**。

**（一）元素分類**

| 類型 | 元素 | 說明 |
|------|------|------|
| 單位 | $1, 5, 7, 11$ | 與 12 互質，構成 $V_4$ |
| 零因子 | $2, 3, 4, 6, 8, 9, 10$ | 與 12 不互質； $2 \cdot 6 = 3 \cdot 4 = 0$ |
| 冪等元（ $e^2 = e$） | $0, 1, 4, 9$ | $4^2 = 16 = 4$， $9^2 = 81 = 9$ |
| 冪零元 | $0, 6$ | $6^2 = 36 = 0$ |

> 除了 $0$ 之外，沒有「既非單位也非零因子」的元素：有限環中每個非零元素不是單位就是零因子。

**消去律失效**： $2 \cdot 3 = 6 = 2 \cdot 9$，但 $3 \ne 9$。這正是「有零因子」的後果，對照 $\mathbb{Z}$ 或域中的消去律。

![Z₁₂ 的乘法表，1、5、7、11 的列含有 1，其他非零列含有多餘的 0](figures/algex-z12-mul.svg)

*圖：144 格全部重算過（已驗證）。最上面和最左邊的 0 是乘以 0 得到的，不算在內。*

**（二）理想與商環**

$\mathbb{Z}_ {12}$ 的理想恰為 $(d)$， $d \mid 12$，與子群一一對應（因為環的理想 $=$ 加法子群且乘封閉，而 $\mathbb{Z}_ {12}$ 的每個加法子群自動乘封閉）：

| 理想 | 元素 | 商環 | 素理想？ | 極大理想？ |
|------|------|------|:--------:|:----------:|
| $(1) = \mathbb{Z}_{12}$ | 全部 | $0$ | — | — |
| $(2)$ | $\lbrace0,2,4,6,8,10\rbrace$ | $\mathbb{Z}_2 = \mathbb{F}_2$（域） | ✔ | ✔ |
| $(3)$ | $\lbrace0,3,6,9\rbrace$ | $\mathbb{Z}_3 = \mathbb{F}_3$（域） | ✔ | ✔ |
| $(4)$ | $\lbrace0,4,8\rbrace$ | $\mathbb{Z}_4$（有零因子，非整環） | ✘ | ✘ |
| $(6)$ | $\lbrace0, 6\rbrace$ | $\mathbb{Z}_6 \cong \mathbb{F}_2 \times \mathbb{F}_3$ | ✘ | ✘ |
| $(0)$ | $\lbrace0\rbrace$ | $\mathbb{Z}_{12}$ | ✘（不是整環） | ✘ |

- 恰有**兩個**極大理想 $(2)$、 $(3)$（對應 12 的兩個質因數），商環都是域。
- $(6)$ 是所有冪零元構成的**冪零根**； $\mathbb{Z}_{12}/(6) \cong \mathbb{Z}_6$ 是「去掉冪零部分」後的環，它是兩個域的直積。

**（三）中國剩餘定理（環版本）**

$$\mathbb{Z}_{12} \mkern5mu\cong\mkern5mu \mathbb{Z}_4 \times \mathbb{Z}_3 \quad(\text{環同構}).$$

分解由兩個冪等元給出： $4 + 9 = 13 = 1$ 且 $4 \cdot 9 = 36 = 0$，所以 $1 = 4 + 9$，

$$\mathbb{Z}_ {12} = 4\mathbb{Z}_ {12} \oplus 9\mathbb{Z}_ {12} = \lbrace0, 4, 8\rbrace \oplus \lbrace0, 3, 6, 9\rbrace \mkern5mu\cong\mkern5mu \mathbb{Z}_ 3 \times \mathbb{Z}_ 4.$$

此外 $\mathbb{Z}_{12} \not\cong \mathbb{Z}_2 \times \mathbb{Z}_6$（作為環也不同構，因為加法群已不同構）。

### 2.4 作為域

| | $\mathbb{Z}_ {12}$ | $\mathbb{F}_ 2,\ \mathbb{F}_ 3$ | $\mathbb{Z}_ {13}$ |
|---|:-:|:-:|:-:|
| 特徵 | 12（合數！） | 2、3 | 13 |
| 有零因子？ | 有 | 無 | 無 |
| 是域？ | **否**（域的特徵必為質數） | 是 | 是 |
| 單位群 | $V_4$ | $\lbrace1\rbrace$、 $\mathbb{Z}_ 2$ | $\mathbb{Z}_ {12}$（**循環**） |

- $\mathbb{Z}_ {12}$ 不是域，但它的兩個**極大理想商**是域： $\mathbb{Z}_ {12}/(2) = \mathbb{F}_ 2$、 $\mathbb{Z}_ {12}/(3) = \mathbb{F}_ 3$（[環、域、模 §3.4](Ring-Field-Module.md#34-素理想與極大理想)）。
- **同階不同命**： $\mathbb{Z}_4$ 與 $\mathbb{F}_4$ 都有 4 個元素。 $\mathbb{Z}_4$ 不是域（ $2 \cdot 2 = 0$，特徵 4）； $\mathbb{F}_4 = \mathbb{F}_2[x]/(x^2+x+1)$ 是域（特徵 2，加法群為 $V_4$）。
- **$\mathbb{Z}_{12}$ 再度出現**： $\mathbb{Z}_ {13}$ 是域，它的乘法群 $\mathbb{Z}_ {13}^\times$ 是 **12 階循環群**（[環、域、模 §5.5](Ring-Field-Module.md#55-有限域)：有限域的乘法群循環）。 $2$ 是模 13 的原根： $2^6 = 64 \equiv -1$、 $2^4 = 16 \equiv 3$，故階為 12。於是

$$(\mathbb{Z}_ {12}, +) \mkern5mu\xrightarrow{\ \cong\ }\mkern5mu (\mathbb{Z}_ {13}^\times, \cdot),\qquad k \mapsto 2^k \bmod 13.$$

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|-----|---|---|---|---|---|---|---|---|---|---|----|----|
| $2^k \bmod 13$ | 1 | 2 | 4 | 8 | 3 | 6 | 12 | 11 | 9 | 5 | 10 | 7 |

這個同構的反方向就是**離散對數**，是 Diffie–Hellman 等密碼學方案的基礎（[群論 §13](Group-Theory.md#13-應用)）。

![左邊 Z₁₂ 的加法鐘與右邊 Z₁₃ 乘法群的鐘，位置互相對應](figures/algex-log.svg)

<i>圖：左邊走幾格，右邊就乘幾次 2。144 組 $(i,j)$ 都滿足 $2^{i+j}=2^i\cdot2^j$（已驗證）。這裡只有 12 個數，反查很容易；密碼學用的數大到無法列表。</i>

### 2.5 作為模

**（一） $\mathbb{Z}_{12}$ 是 $\mathbb{Z}$-模（即交換群）：扭模，不是自由模**

$12 \cdot x = 0$ 對每個 $x$ 成立，所以每個元素都是扭元，不可能有基， $\mathbb{Z}_{12}$ **不是**自由 $\mathbb{Z}$-模（[環、域、模 §6.5](Ring-Field-Module.md#65-生成自由與扭)）。

**結構定理**（[環、域、模 §7](Ring-Field-Module.md#7-模的結構定理pid-上)， $R = \mathbb{Z}$）：

| 表示 | 結果 |
|------|------|
| 初等因子形式 | $\mathbb{Z}_{12} \cong \mathbb{Z}_4 \oplus \mathbb{Z}_3$ |
| 不變因子形式 | $\mathbb{Z}_{12}$（只有一個不變因子 $12$） |

對照 $\mathbb{Z}_2 \oplus \mathbb{Z}_6$：初等因子 $\mathbb{Z}_2 \oplus \mathbb{Z}_2 \oplus \mathbb{Z}_3$，不變因子 $2 \mid 6$。這就是 12 階交換群只有 2 種的原因。

**（二） $\mathbb{Z}_{12}$-模 = 滿足 $12M = 0$ 的交換群**

| 交換群 $M$ | 是 $\mathbb{Z}_{12}$-模？ | 理由 |
|------------|:-----------------------:|------|
| $\mathbb{Z}_{12}$、 $\mathbb{Z}_6$、 $\mathbb{Z}_4$、 $\mathbb{Z}_3$、 $\mathbb{Z}_2$、 $\mathbb{Z}_2 \times \mathbb{Z}_6$ | ✔ | 每個元素被 12 消去 |
| $\mathbb{Z}_5$ | ✘ | $12 \cdot 1 = 2 \ne 0$ |
| $\mathbb{Z}$ | ✘ | 無限， $12 \cdot 1 \ne 0$ |

- $\mathbb{Z}_{12}$ 的**子模**就是它的理想（[環、域、模 §6.4](Ring-Field-Module.md#64-子模商模與模同態)）。
- 自由 $\mathbb{Z}_ {12}$-模只有 $\mathbb{Z}_ {12}^n$。**不是所有模都自由**：
  - $\mathbb{Z}_ 3 = 4\mathbb{Z}_ {12}$ 是 $\mathbb{Z}_{12}$ 的**直和因子**（由冪等元 $4$ 切出），所以是**投射模**，但不是自由模（它只有 3 個元素）。
  - $\mathbb{Z}_2$ **不是**投射模：它是 $\mathbb{Z}_4$ 的子模但不是直和因子。

**（三）模同態： $\mathrm{Hom}_ \mathbb{Z}(\mathbb{Z}_ m, \mathbb{Z}_ n) \cong \mathbb{Z}_ {\gcd(m,n)}$**

同態 $f : \mathbb{Z}_{12} \to M$ 完全由 $f(1)$ 決定，且必須滿足 $12 \cdot f(1) = 0$：

| 目標 | $\mathrm{Hom}(\mathbb{Z}_{12}, -)$ | 例子 |
|------|------------------------------------|------|
| $\mathbb{Z}_ {12}$ | $\mathbb{Z}_ {12}$（即 $\mathrm{End}$，與環同構） | $f(1) = u$ |
| $\mathbb{Z}_ {18}$ | $\mathbb{Z}_ {\gcd(12,18)} = \mathbb{Z}_ 6$ | $f(1) = 3$，因 $12 \cdot 3 = 36 = 0$ |
| $\mathbb{Z}_8$ | $\mathbb{Z}_4$ | $f(1) = 2$，因 $12 \cdot 2 = 24 = 0$ |
| $\mathbb{Z}_5$ | $0$ | 只有零同態 |

這也印證了[環、域、模 §6.2](Ring-Field-Module.md#62-等價描述重要)： $\mathrm{End}_ \mathbb{Z}(\mathbb{Z}_ {12}) \cong \mathbb{Z}_ {12}$ 作為**環**同構。

### 2.6 作為伽羅瓦群

$\mathbb{Z}_{12}$ 不只是被研究的對象，它**本身就是伽羅瓦群**，而且出現在兩個完全不同的地方。

**（一）有限域 $\mathbb{F}_{2^{12}} / \mathbb{F}_2$**

$$\mathrm{Gal}(\mathbb{F}_ {2^{12}}/\mathbb{F}_ 2) = \langle \mathrm{Frob} \rangle \cong \mathbb{Z}_ {12},\qquad \mathrm{Frob}(x) = x^2.$$

基本定理（[伽羅瓦理論 §1.6](Galois-Theory.md#16-伽羅瓦基本定理)）把 $\mathbb{Z}_{12}$ 的 6 個子群與 6 個中間域一一對應（反轉包含）：

| 子群的階 | 子群生成元 | 固定域 | 域的大小 | 擴張次數 $[E:\mathbb{F}_2]$ |
|:--------:|-----------|--------|:--------:|:--------------------------:|
| 1 | $\lbrace e\rbrace$ | $\mathbb{F}_{2^{12}}$ | 4096 | 12 |
| 2 | $\mathrm{Frob}^6$ | $\mathbb{F}_{2^6}$ | 64 | 6 |
| 3 | $\mathrm{Frob}^4$ | $\mathbb{F}_{2^4}$ | 16 | 4 |
| 4 | $\mathrm{Frob}^3$ | $\mathbb{F}_{2^3}$ | 8 | 3 |
| 6 | $\mathrm{Frob}^2$ | $\mathbb{F}_{2^2}$ | 4 | 2 |
| 12 | $\mathrm{Frob}$ | $\mathbb{F}_2$ | 2 | 1 |

- 因為 $\mathbb{Z}_ {12}$ 是交換群，**所有子群都正規**，所以每個中間擴張 $\mathbb{F}_ {2^d}/\mathbb{F}_ 2$ 都是伽羅瓦擴張，且 $\mathrm{Gal}(\mathbb{F}_ {2^d}/\mathbb{F}_ 2) \cong \mathbb{Z}_ {12}/H \cong \mathbb{Z}_ d$。
- 中間域格正是 12 的**因數格**： $d \mid 12 \iff \mathbb{F}_ {2^d} \subseteq \mathbb{F}_ {2^{12}}$（[環、域、模 §5.5](Ring-Field-Module.md#55-有限域)）。注意 $\mathbb{F}_ {2^3}$ 與 $\mathbb{F}_ {2^4}$ 都包含 $\mathbb{F}_2$，但彼此互不包含（ $3 \nmid 4$、 $4 \nmid 3$）。

**（二）分圓域 $\mathbb{Q}(\zeta_{13})/\mathbb{Q}$**

$$\mathrm{Gal}(\mathbb{Q}(\zeta_{13})/\mathbb{Q}) \cong (\mathbb{Z}/13\mathbb{Z})^\times \cong \mathbb{Z}_ {12}\quad(\text{生成元 } \sigma_2 : \zeta_{13} \mapsto \zeta_{13}^2).$$

這與 2.4 中 $k \mapsto 2^k$ 的同構是同一件事。中間域也是 6 個，次數分別為 $1, 2, 3, 4, 6, 12$。

- 唯一的**二次**子域是 $\mathbb{Q}(\sqrt{13})$（對應唯一的 6 階子群，即平方元素 $\lbrace1, 4, 9, 3, 12, 10\rbrace$）。
- **尺規作圖**（[伽羅瓦理論 §1.9](Galois-Theory.md#19-尺規作圖)）： $\varphi(13) = 12$ 不是 2 的冪，故**正 13 邊形不能**尺規作圖。對比： $\varphi(17) = 16$，正 17 邊形可作。

**群的結構決定中間域個數**

| 群 | 子群個數 | 作為伽羅瓦群的例子 | 中間域個數 |
|----|:--------:|--------------------|:----------:|
| $\mathbb{Z}_ {12}$（循環） | 6 | $\mathbb{Q}(\zeta_{13})$ | 6 |
| $\mathbb{Z}_ 2 \times \mathbb{Z}_ 6$（非循環） | 10 | $\mathbb{Q}(\zeta_{21})$，因 $(\mathbb{Z}/21)^\times \cong \mathbb{Z}_2 \times \mathbb{Z}_6$ | 10 |

兩者階都是 12、都是交換群，但**循環與否**使中間域個數不同。

**可解性**： $\mathbb{Z}_{12}$ 是交換群，所以任何以它為伽羅瓦群的多項式都可用**根式**求解（[伽羅瓦理論 §1.7](Galois-Theory.md#17-根式可解性與阿貝爾魯菲尼定理)）。

### 2.7 兩個統一範例的對照

| 結構 | $\mathbb{Z}[\sqrt2]$（第 1 節，無限） | $\mathbb{Z}_{12}$（本節，有限） |
|------|----------------------------------------|----------------------------------|
| 加法群 | $\mathbb{Z}^2$，自由、無限 | $\mathbb{Z}_{12}$，循環、有限、有扭 |
| 單位群 | $\mathbb{Z}_2 \times \mathbb{Z}$（無限） | $\mathbb{Z}_2 \times \mathbb{Z}_2$（有限，非循環） |
| 環的性質 | 整環、歐氏整環、無零因子 | 有零因子、有冪等元與冪零元 |
| 分解 | 質數分歧、惰性、分裂 | CRT： $\mathbb{Z}_{12} \cong \mathbb{Z}_4 \times \mathbb{Z}_3$ |
| 域 | $\mathrm{Frac} = \mathbb{Q}(\sqrt2)$、商 $\mathbb{F}_9$ | 商 $\mathbb{F}_2$、 $\mathbb{F}_3$；特徵 12 故非域 |
| 模 | 秩 2 的自由 $\mathbb{Z}$-模 | 扭模， $\mathbb{Z}_4 \oplus \mathbb{Z}_3$，非自由 |
| 伽羅瓦群 | $\mathbb{Z}_ 2 = \langle \sigma \rangle$ | 本身是 $\mathrm{Gal}(\mathbb{F}_ {2^{12}}/\mathbb{F}_ 2) \cong \mathbb{Z}_ {12}$ |

> **兩種範例互補**： $\mathbb{Z}[\sqrt2]$ 展示結構之間的**轉換**（環如何生出域、模、伽羅瓦群）； $\mathbb{Z}_{12}$ 則展示一個**有限對象的細部差異**：同一個集合可以是循環群、 $V_4$、有零因子的環、扭模，也可以是伽羅瓦群。

---

## 3. 練習題

### A. 統一範例（ $\mathbb{Z}[\sqrt2]$）

#### 基礎

1. 驗證 $N(\alpha\beta) = N(\alpha)N(\beta)$，並證明 $\alpha \in \mathbb{Z}[\sqrt2]$ 可逆 $\iff N(\alpha) = \pm1$。
2. 驗證 $(1+\sqrt2)^{-1} = -1 + \sqrt2$，並列出 $\varepsilon^2, \varepsilon^4, \varepsilon^6$，由此得到 Pell 方程式 $x^2 - 2y^2 = 1$ 的前三組正整數解。

#### 進階

3. 判斷質數 $11, 13, 23, 31$ 在 $\mathbb{Z}[\sqrt2]$ 中是分裂、惰性還是分歧，並寫出 $R/(p)$。（答案： $11, 13$ 惰性， $23, 31$ 分裂。）
4. 求 $R/(5+\sqrt2)$、 $R/(6)$、 $R/(3\sqrt2)$ 作為加法群的結構（提示：寫出 $\rho(\alpha)$ 並化為史密斯標準型）。
5. 證明約化映射 $R^\times \to \mathbb{F}_ {25}^\times$ 的像是 $\mathbb{Z}_ {24}$ 的哪個子群？由此說明 $\varepsilon$ 在 $\mathbb{F}_{25}^\times$ 中的階。

#### 挑戰

6. 在 $\mathbb{F}_{25} = \mathbb{F}_5[t]/(t^2-2)$ 中驗證 $\mathrm{Frob}(t) = t^5 = -t$，即弗羅貝尼烏斯對應 $\sigma$。
7. 利用 $\mathbb{Q}(\zeta_{8})$ 的伽羅瓦群 $(\mathbb{Z}/8\mathbb{Z})^\times$，說明 $\mathbb{Q}(\sqrt2)$、 $\mathbb{Q}(i)$、 $\mathbb{Q}(\sqrt{-2})$ 三個二次子域各自對應哪個子群，並分別判斷質數 $3, 5, 7$ 在它們中的分裂情形。

### B. 有限版統一範例（ $\mathbb{Z}_{12}$）

#### 基礎

8. 列出 $\mathbb{Z}_{12}$ 的所有子群與各自的生成元，並驗證每個子群的階整除 12、每個元素的階與第 2.2 節的表一致。
9. 證明 $\mathbb{Z}_ {12} \cong \mathbb{Z}_ 4 \times \mathbb{Z}_ 3$，但 $\mathbb{Z}_ {12} \not\cong \mathbb{Z}_ 2 \times \mathbb{Z}_ 6$。
10. 求 $\mathbb{Z}_ {12}^\times$ 中每個元素的階，證明它同構於 $V_4$，並說明為什麼它與 $(\mathbb{Z}_ {12}, +)$ 不同構。

#### 進階

11. 找出 $\mathbb{Z}_{12}$ 的所有理想、素理想、極大理想、冪等元與冪零元，並驗證 $4 + 9 = 1$、 $4 \cdot 9 = 0$。
12. 用 Burnside 引理驗證：12 顆珠子、2 種顏色、只允許旋轉的項鍊共 352 種；再計算同條件下 6 顆珠子的項鍊數。（答案： $(64 + 4 + 8 + 8)/6 = 14$。）
13. 計算 $\mathrm{Hom}_ \mathbb{Z}(\mathbb{Z}_ {12}, \mathbb{Z}_ {18})$、 $\mathrm{Hom}_ \mathbb{Z}(\mathbb{Z}_ {12}, \mathbb{Z}_ {8})$，並各寫出一個非零同態。
14. 證明 $2$ 是模 13 的原根，並由此寫出 $(\mathbb{Z}_ {12}, +) \cong (\mathbb{Z}_ {13}^\times, \cdot)$ 的對照表，說明離散對數 $\log_2 5$。（答案： $2^9 = 5$，故 $\log_2 5 = 9$。）

#### 挑戰

15. 列出 $\mathbb{F}_ {2^{12}}$ 的所有子域，並說明為何 $\mathbb{F}_ {2^3}$ 與 $\mathbb{F}_ {2^4}$ 的複合域是 $\mathbb{F}_ {2^{12}}$。
16. 證明 $\mathbb{Q}(\zeta_{13})$ 有唯一的二次子域 $\mathbb{Q}(\sqrt{13})$，並推出正 13 邊形不能尺規作圖。
17. 分別計算 $\mathbb{Z}_ {12}$ 與 $\mathbb{Z}_ 2 \times \mathbb{Z}_ 6$ 的子群個數，並解釋這如何決定 $\mathbb{Q}(\zeta_{13})$ 與 $\mathbb{Q}(\zeta_{21})$ 的中間域個數。

---

## 4. 相關筆記與沒有涵蓋的內容

- [群論](Group-Theory.md)、[環、域、模](Ring-Field-Module.md)、[伽羅瓦理論與五次方程](Galois-Theory.md)：本文用到的定義與定理
- [群論與密碼學](Group-Theory-Cryptography.md)：離散對數在密碼學的用途
- [質數理論](Prime-Theory.md)：質數在整數裡的行為

更正紀錄：第 1.5 節原本寫理想對應 $\rho(\alpha)$ 的「列空間」，應為**欄空間**。以 $3+\sqrt2$ 為例，兩欄都在理想裡，兩列都不在（已驗證）。標準型與商群的表格不受影響。

沒有涵蓋：一般二次域的類數與理想類群（ $\mathbb{Z}[\sqrt2]$ 剛好有唯一分解，看不到這一層）。
