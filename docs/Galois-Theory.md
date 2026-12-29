# 伽羅瓦理論與五次方程（Galois Theory）

> 伽羅瓦理論把域與群連結起來：一個方程式能不能用根式解，只要看它的伽羅瓦群。第 1 節講基本理論，第 2 節完整推導五次方程為何沒有通用根式解。

> 標示說明：**已驗證**＝用 [`tools/basics/check7.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check7.py) 或 [`galois_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/galois_figs.py) 重算過；**搜尋**＝查過出處，但只讀到摘要；**記憶**＝沒有逐一查證。定理與證明是標準內容，判別式、伽羅瓦群與質數分解的比例大多已驗證；沒有標的歷史與人名屬記憶。

> 這一系列由四篇組成：[群論](Group-Theory.md) → [環、域、模](Ring-Field-Module.md) → **伽羅瓦理論與五次方程**（本篇） → [統一範例](Algebra-Examples.md)。

---

## 目錄

1. [伽羅瓦理論（Galois Theory）](#1-伽羅瓦理論galois-theory)
2. [五次方程為何沒有通用根式解（阿貝爾—魯菲尼定理）](#2-五次方程為何沒有通用根式解阿貝爾魯菲尼定理)
3. [重要定理速查表](#3-重要定理速查表)
4. [練習題](#4-練習題)
5. [延伸閱讀](#5-延伸閱讀)
6. [相關筆記與沒有涵蓋的內容](#6-相關筆記與沒有涵蓋的內容)

---

## 1. 伽羅瓦理論（Galois Theory）

> 伽羅瓦理論把**域的擴張**（[環、域、模 §5](Ring-Field-Module.md#5-域field)）翻譯成**有限群的問題**（[群論](Group-Theory.md)）：一個方程式能不能用根式解，只要看它的伽羅瓦群是否可解。這是群論誕生的原始動機，也是把群、環、域串在一起的終點。

### 1.1 動機：根的對稱性

考慮 $x^2 - 2 = 0$，兩個根為 $\pm\sqrt2$。僅用有理數運算，我們**分不出**這兩個根誰是誰：任何有理係數的代數關係，把 $\sqrt2$ 換成 $-\sqrt2$ 之後仍然成立。

這種「不影響有理係數關係的根的重新標記」就是對稱，全體這種對稱構成群，即**伽羅瓦群**。

### 1.2 域擴張回顧

設 $K/F$ 為域擴張（ $K \supseteq F$）， $[K:F] = \dim_F K$ 為擴張次數（[環、域、模 §5.6](Ring-Field-Module.md#56-分式域與域擴張)）。

| 概念 | 說明 |
|------|------|
| **代數元** | $\alpha \in K$ 為某個非零 $f \in F[x]$ 的根 |
| **最小多項式** $m_\alpha$ | $F[x]$ 中以 $\alpha$ 為根的次數最低的首一多項式，在 $F$ 上不可約 |
| **單擴張** | $F(\alpha) \cong F[x]/(m_\alpha)$，且 $[F(\alpha):F] = \deg m_\alpha$ |
| **塔定理** | $[L:F] = [L:K][K:F]$ |
| **有限擴張** | $[K:F] \lt \infty$，則每個元素都是代數元 |

> 這裡用到的是[環、域、模 §4](Ring-Field-Module.md#4-整環的階層從整環到域)、[環、域、模 §5](Ring-Field-Module.md#5-域field)的結論： $F[x]$ 是 PID，不可約多項式生成極大理想，故 $F[x]/(m_\alpha)$ 是域。

### 1.3 分裂域、正規與可分

- **分裂域**：多項式 $f \in F[x]$ 的分裂域是使 $f$ 完全分解為一次因式的**最小**擴域 $K = F(\alpha_1, \dots, \alpha_n)$（ $\alpha_i$ 為 $f$ 的全部根）。它存在，且在同構意義下唯一。
- **可分多項式**：沒有重根的多項式。在特徵 $0$（或有限域）上，不可約多項式必可分。
- **正規擴張**：每個在 $F$ 上不可約、且在 $K$ 中有根的多項式，在 $K$ 中都完全分裂。
- **伽羅瓦擴張**：既正規又可分的有限擴張。

**定理 1.1（有限伽羅瓦擴張的等價刻畫）**　對有限擴張 $K/F$，下列等價：

1. $K/F$ 是伽羅瓦擴張；
2. $K$ 是 $F$ 上某個**可分多項式的分裂域**；
3. $|\mathrm{Gal}(K/F)| = [K:F]$。

另有**本原元素定理**：有限可分擴張必為單擴張，即 $K = F(\theta)$。

### 1.4 伽羅瓦群

**定義**　設 $K/F$ 為域擴張，

$$\mathrm{Gal}(K/F) = \lbrace\ \sigma : K \to K \ \text{為域自同構},\ \sigma(a) = a\ \ \forall a \in F\ \rbrace$$

運算為函數合成，構成群。

**關鍵事實**　若 $\alpha \in K$ 是 $f \in F[x]$ 的根，則對任意 $\sigma \in \mathrm{Gal}(K/F)$，

$$f(\sigma(\alpha)) = \sigma(f(\alpha)) = \sigma(0) = 0,$$

即 $\sigma(\alpha)$ 也是 $f$ 的根。所以 $\sigma$ 只能在 $f$ 的根之間做置換。

**推論**

- 若 $K$ 是 $f$ 的分裂域，則 $\sigma$ 完全由它對 $f$ 的根的置換決定，故 $\mathrm{Gal}(K/F)$ 嵌入 $S_n$（ $n = \deg f$）。
- $|\mathrm{Gal}(K/F)| \le [K:F]$，等號成立 $\iff$ $K/F$ 為伽羅瓦擴張。
- 若 $f$ 不可約，則伽羅瓦群在 $f$ 的根上**傳遞**（可把任一根送到任一根），因此 $\deg f$ 整除 $|\mathrm{Gal}|$。

> 稱 $f$ 的分裂域的伽羅瓦群為 **$f$ 的伽羅瓦群**，記為 $\mathrm{Gal}(f)$。

### 1.5 例子

**例 1： $\mathbb{Q}(\sqrt2)/\mathbb{Q}$**

自同構僅兩個：恆等映射，以及 $a + b\sqrt2 \mapsto a - b\sqrt2$。故 $\mathrm{Gal} \cong \mathbb{Z}_2$。

**例 2： $\mathbb{Q}(\sqrt2, \sqrt3)/\mathbb{Q}$（ $f = (x^2-2)(x^2-3)$ 的分裂域）**

$[K:\mathbb{Q}] = 4$。自同構由 $\sqrt2 \mapsto \pm\sqrt2$、 $\sqrt3 \mapsto \pm\sqrt3$ 決定，共 4 個，故 $\mathrm{Gal} \cong \mathbb{Z}_2 \times \mathbb{Z}_2$（Klein 四元群）。

子群共 5 個（平凡、三個 2 階、全體），恰好對應 5 個中間域：

| 子群 $H$ | 固定域 $K^H$ |
|----------|--------------|
| $\lbrace e\rbrace$ | $K = \mathbb{Q}(\sqrt2, \sqrt3)$ |
| $\langle \sigma_1 \rangle$（ $\sqrt2 \mapsto -\sqrt2$， $\sqrt3$ 不動） | $\mathbb{Q}(\sqrt3)$ |
| $\langle \sigma_2 \rangle$（ $\sqrt3 \mapsto -\sqrt3$， $\sqrt2$ 不動） | $\mathbb{Q}(\sqrt2)$ |
| $\langle \sigma_1\sigma_2 \rangle$（兩者都變號） | $\mathbb{Q}(\sqrt6)$ |
| $G$ | $\mathbb{Q}$ |

**例 3： $x^3 - 2$ 的分裂域 $K = \mathbb{Q}(\sqrt[3]{2}, \omega)$， $\omega = e^{2\pi i/3}$**

- $[K:\mathbb{Q}] = [K:\mathbb{Q}(\sqrt[3]2)]\cdot[\mathbb{Q}(\sqrt[3]2):\mathbb{Q}] = 2 \cdot 3 = 6$。
- 三個根可任意置換， $\mathrm{Gal} \cong S_3$。
- $S_3$ 的子群共 6 個，對應 6 個中間域：

| 子群 | 階 | 是否正規 | 固定域 |
|------|:--:|:--------:|--------|
| $\lbrace e\rbrace$ | 1 | ✔ | $K$ |
| 三個 2 階子群 | 2 | ✘ | $\mathbb{Q}(\sqrt[3]2)$、 $\mathbb{Q}(\omega\sqrt[3]2)$、 $\mathbb{Q}(\omega^2\sqrt[3]2)$ |
| $A_3$ | 3 | ✔ | $\mathbb{Q}(\omega)$ |
| $S_3$ | 6 | ✔ | $\mathbb{Q}$ |

![x³=2 的三個根在複數平面上排成正三角形，兩種基本對稱是輪一圈與上下翻](figures/galois-roots.svg)

<i>圖：「輪一圈」是 $\sqrt[3]2\mapsto\omega\sqrt[3]2$（ $\omega$ 不動），「上下翻」是複數共軛。伽羅瓦群只負責搬動根，不是真的旋轉整個平面。這和[群論 §1](Group-Theory.md#1-動機什麼是對稱) 的正三角形是同一個群。</i>

注意： $\mathbb{Q}(\sqrt[3]2)/\mathbb{Q}$ **不是**伽羅瓦擴張（它只含 $x^3 - 2$ 的一個根），對應的 2 階子群也**不是**正規子群；而 $\mathbb{Q}(\omega)/\mathbb{Q}$ 是伽羅瓦擴張，對應 $A_3 \trianglelefteq S_3$，且 $\mathrm{Gal}(\mathbb{Q}(\omega)/\mathbb{Q}) \cong S_3/A_3 \cong \mathbb{Z}_2$。

**例 4：分圓域 $\mathbb{Q}(\zeta_n)/\mathbb{Q}$， $\zeta_n = e^{2\pi i/n}$**

$$\mathrm{Gal}(\mathbb{Q}(\zeta_n)/\mathbb{Q}) \cong (\mathbb{Z}/n\mathbb{Z})^\times,\qquad \sigma_a : \zeta_n \mapsto \zeta_n^a\ \ (\gcd(a,n) = 1).$$

故 $[\mathbb{Q}(\zeta_n):\mathbb{Q}] = \varphi(n)$，且伽羅瓦群為**交換群**。例如 $\mathrm{Gal}(\mathbb{Q}(\zeta_5)/\mathbb{Q}) \cong \mathbb{Z}_4$，唯一的二次子域是 $\mathbb{Q}(\sqrt5)$。

**例 5：有限域 $\mathbb{F}_{p^n}/\mathbb{F}_p$**

$$\mathrm{Gal}(\mathbb{F}_{p^n}/\mathbb{F}_p) = \langle \mathrm{Frob} \rangle \cong \mathbb{Z}_n,\qquad \mathrm{Frob}(x) = x^p.$$

中間域 $\mathbb{F}_ {p^d}$（ $d \mid n$）與 $\mathbb{Z}_ n$ 的子群一一對應，與[環、域、模 §5.5](Ring-Field-Module.md#55-有限域)「 $\mathbb{F}_ {p^m} \subseteq \mathbb{F}_ {p^n} \iff m \mid n$」吻合。

### 1.6 伽羅瓦基本定理

**定理 1.2（Fundamental Theorem of Galois Theory）**　設 $K/F$ 為有限伽羅瓦擴張， $G = \mathrm{Gal}(K/F)$。

1. **一一對應**　下列兩個映射互為反函數，且**反轉包含關係**：

   $$\lbrace\text{中間域 } F \subseteq E \subseteq K\rbrace \mkern5mu\longleftrightarrow\mkern5mu \lbrace\text{子群 } H \le G\rbrace,\qquad E \mapsto \mathrm{Gal}(K/E),\quad H \mapsto K^H = \lbrace x \in K : \sigma(x) = x\ \forall \sigma\in H\rbrace.$$

2. **次數與階**　$[K : E] = |\mathrm{Gal}(K/E)|$， $[E : F] = [G : \mathrm{Gal}(K/E)]$。
3. **正規性**　$E/F$ 為伽羅瓦擴張 $\iff$ $\mathrm{Gal}(K/E) \trianglelefteq G$，此時
   $$\mathrm{Gal}(E/F) \cong G / \mathrm{Gal}(K/E).$$
4. 對任何中間域 $E$， $K/E$ 仍為伽羅瓦擴張。

**字典**

| 域的語言 | 群的語言 |
|----------|----------|
| 最小的域 $F$ | 最大的群 $G$ |
| 最大的域 $K$ | 平凡子群 $\lbrace e\rbrace$ |
| 中間域 $E$ | 子群 $H = \mathrm{Gal}(K/E)$ |
| 擴張次數 $[E:F]$ | 指數 $[G:H]$ |
| 擴張次數 $[K:E]$ | 階 $\lvert H\rvert$ |
| $E_1 \subseteq E_2$ | $H_1 \supseteq H_2$ |
| 交集 $E_1 \cap E_2$ | 生成的子群 $\langle H_1, H_2\rangle$ |
| 複合域 $E_1E_2$ | 交集 $H_1 \cap H_2$ |
| $E/F$ 為伽羅瓦擴張 | $H$ 為正規子群 |
| $\mathrm{Gal}(E/F)$ | 商群 $G/H$ |
| 共軛的中間域 $\sigma(E)$ | 共軛的子群 $\sigma H \sigma^{-1}$ |

![x³−2 的六個子群與六個中間域，形狀相同而大小順序相反](figures/galois-correspondence.svg)

<i>圖：1.5 例 3 的完整對應。左右位置相同的方框互相對應；左邊往上變大，右邊往上變小。 $S_3$ 的六個子群與哪些是正規子群已驗證。</i>

> 這就是[群論 §6](Group-Theory.md#6-正規子群與商群)「正規子群 ↔ 商群」與[群論 §7](Group-Theory.md#7-群同態與同構定理)「同構定理」的真正歸屬：正規子群對應「本身也是伽羅瓦擴張」的子擴張。

### 1.7 根式可解性與阿貝爾—魯菲尼定理

**根式擴張**：存在塔 $F = F_0 \subseteq F_1 \subseteq \cdots \subseteq F_m$，使每個 $F_{i+1} = F_i(\sqrt[n_i]{a_i})$（逐次添加 $n_i$ 次方根）。若 $f$ 的根都落在某個根式擴張中，則稱 $f$ **可用根式求解**。

**定理 1.3（伽羅瓦）**　設 $F$ 的特徵為 $0$， $f \in F[x]$，則

$$f \text{ 可用根式求解} \iff \mathrm{Gal}(f) \text{ 為可解群}。$$

**證明概要**

- 添加 $n$ 次單位根 $\zeta_n$ 的擴張，伽羅瓦群是 $(\mathbb{Z}/n\mathbb{Z})^\times$ 的子群，為**交換群**。
- 在已含 $\zeta_n$ 的域上添加 $\sqrt[n]{a}$，伽羅瓦群為**循環群**。
- 因此根式塔給出一列正規子群，商群皆為交換群，即伽羅瓦群**可解**（[群論 §12.2](Group-Theory.md#122-可解群)）。反方向則由 Kummer 理論：含 $\zeta_n$ 時， $n$ 次循環擴張必為添加 $n$ 次方根而得。 $\blacksquare$

**推論 1.4（阿貝爾—魯菲尼）**　一般的 $n \ge 5$ 次方程**不存在**根式通解公式（完整證明見第 2 節）。

**理由**　$F(a_1, \dots, a_n)$ 上的一般多項式 $x^n + a_1x^{n-1} + \cdots + a_n$ 的伽羅瓦群為 $S_n$；而 $n \ge 5$ 時 $A_n$ 是非交換單群，故 $S_n$ 不可解（[群論 §12](Group-Theory.md#12-可解群與單群)）。

| 次數 | 一般方程的伽羅瓦群 | 可解？ | 根式公式 |
|:----:|--------------------|:------:|----------|
| 2 | $S_2 \cong \mathbb{Z}_2$ | ✔ | 二次公式 |
| 3 | $S_3$ | ✔ | 卡爾達諾公式 |
| 4 | $S_4$ | ✔ | 費拉里公式 |
| $\ge 5$ | $S_n$ | ✘ | **不存在** |

> 可解性鏈： $S_4 \triangleright A_4 \triangleright V_4 \triangleright \lbrace e\rbrace$，各商群為 $\mathbb{Z}_2, \mathbb{Z}_3, V_4$ 皆交換，所以四次方程可解； $S_5 \triangleright A_5 \triangleright \lbrace e\rbrace$，而 $A_5$ 是單群且非交換，鏈在此卡住。

**具體的不可解例子： $f(x) = x^5 - 6x + 3 \in \mathbb{Q}[x]$， $\mathrm{Gal}(f) \cong S_5$**

1. **不可約**：Eisenstein 判別法取 $p = 3$（ $3 \mid -6$、 $3 \mid 3$、 $9 \nmid 3$）。
2. **含 5-循環**：不可約 $\Rightarrow$ $5 \mid |\mathrm{Gal}(f)|$，由柯西定理（[群論 §9.4](Group-Theory.md#94-柯西定理)）存在 5 階元素；在 $S_5$ 中 5 階元素就是 5-循環。
3. **含對換**： $f'(x) = 5x^4 - 6$ 的實根約為 $\pm 1.047$，且 $f(-1.047) \approx 8.0 \gt 0$、 $f(1.047) \approx -2.0 \lt 0$，故 $f$ 恰有 **3 個實根與 1 對共軛複根**。複數共軛限制到分裂域上，恰好把那兩個複根對調、其餘不動，是一個**對換**。
4. **結論**： $S_p$（ $p$ 為質數）中，一個對換加一個 $p$-循環生成整個 $S_p$。故 $\mathrm{Gal}(f) = S_5$，不可解，方程式 $x^5 - 6x + 3 = 0$ 的根**無法用根式表示**。

### 1.8 計算伽羅瓦群的小技巧

| 技巧 | 說明 |
|------|------|
| **判別式** | $\Delta = \prod_{i \lt j}(\alpha_i - \alpha_j)^2 \in F$。 $\mathrm{Gal}(f) \subseteq A_n \iff \Delta$ 為 $F$ 中的平方 |
| **三次不可約多項式** | $\Delta$ 為平方 $\Rightarrow$ $\mathrm{Gal} = A_3 \cong \mathbb{Z}_3$；否則 $\mathrm{Gal} = S_3$ |
| **傳遞性** | 不可約多項式的伽羅瓦群在根上傳遞， $\deg f \mid \lvert \mathrm{Gal}\rvert$ |
| **模 $p$ 約化（Dedekind）** | 若 $f$ 模 $p$ 後無重根，其分解型（各不可約因式次數）給出 $\mathrm{Gal}(f)$ 中一個該輪換型的元素 |
| **複數共軛** | 有 $k$ 對非實根，就是 $k$ 個不相交對換的積： $k = 1$ 是對換， $k$ 為偶數才是偶置換 |
| **質數次不可約** | 含 $p$-循環；再加一個對換即得 $S_p$ |

**例**　$x^3 - 3x + 1$：首先在 $\mathbb{Q}$ 上不可約（ $\pm1$ 都不是根）； $\Delta = -4(-3)^3 - 27(1)^2 = 81 = 9^2$，為平方，故 $\mathrm{Gal} \cong A_3 \cong \mathbb{Z}_3$。
$x^3 - 2$： $\Delta = -27 \cdot 4 = -108$，不是平方，故 $\mathrm{Gal} \cong S_3$，與例 3 一致。

![x³−3x+1 的三個根可以用「平方減 2」輪一圈；x³−2 的實根算不出另外兩個複數根](figures/galois-cubic.svg)

<i>圖：左邊知道一個根 $r$，算 $r^2-2$ 就得到下一個根，三次之後回到原來的根（已驗證）。右邊只用有理數和 $\sqrt[3]2$ 做四則運算，結果都是實數，不可能得到複數根。</i>

### 1.9 尺規作圖

**可作數**：從單位長 $1$ 出發，用直尺與圓規所能作出的長度。

**定理 1.5**　若 $\alpha$ 可作，則存在塔 $\mathbb{Q} = F_0 \subseteq F_1 \subseteq \cdots \subseteq F_m \ni \alpha$ 且每步 $[F_{i+1}:F_i] = 2$。特別地， $[\mathbb{Q}(\alpha):\mathbb{Q}]$ 必為 $2$ 的冪。

由此得到三大古典難題無解：

| 問題 | 原因 |
|------|------|
| **倍立方**（作出邊長 $\sqrt[3]2$） | $[\mathbb{Q}(\sqrt[3]2):\mathbb{Q}] = 3$，不是 2 的冪 |
| **三等分任意角** | $60^\circ$ 的三等分即作 $\cos 20^\circ$，它是 $8x^3 - 6x - 1 = 0$ 的根；令 $y = 2x$ 得 $y^3 - 3y - 1 = 0$，無有理根故不可約，次數為 3 |
| **化圓為方**（作出 $\sqrt\pi$） | $\pi$ 為超越數（Lindemann），不是代數數 |

**定理 1.6（高斯—Wantzel）**　正 $n$ 邊形可尺規作圖 $\iff$ $\varphi(n)$ 為 2 的冪 $\iff$ $n = 2^k p_1 \cdots p_m$，其中 $p_i$ 為**相異的費馬質數**（形如 $2^{2^j}+1$ 的質數；目前只知道 $3, 5, 17, 257, 65537$ 五個，下一個 $2^{32}+1 = 641 \times 6700417$ 就不是質數）。

**理由**　正 $n$ 邊形可作 $\iff$ $\zeta_n$ 可作。 $\mathrm{Gal}(\mathbb{Q}(\zeta_n)/\mathbb{Q}) \cong (\mathbb{Z}/n\mathbb{Z})^\times$ 是階為 $\varphi(n)$ 的交換群；階為 $2$ 的冪時，必有一列子群每步指數為 2，對應一列二次擴張的塔。

- 正 17 邊形可作（ $\varphi(17) = 16 = 2^4$，高斯 1796 年 3 月 30 日發現，當時差一個月滿 19 歲；搜尋：[Berkeley 講義](https://mathcircle.berkeley.edu/sites/default/files/archivedocs/2009_2010/lectures/0910lecturespdf/HeptadecagonBMC10.pdf)）。
- 正 7 邊形、正 9 邊形**不可作**（ $\varphi(7) = 6$、 $\varphi(9) = 6$）。

![正 3 到 20 邊形的 φ 值，其中 11 種可以用尺規作圖](figures/galois-polygons.svg)

<i>圖：3 到 20 之間可作的有 3、4、5、6、8、10、12、15、16、17、20，共 11 種（已驗證 $\varphi$ 的值）。</i>

### 1.10 延伸話題

- **逆伽羅瓦問題**：每個有限群是否都是 $\mathbb{Q}$ 上某個擴張的伽羅瓦群？目前仍未解決。已知所有可解群（Shafarevich）、對稱群 $S_n$、交代群 $A_n$ 及多數散在單群皆可實現。
- **無窮伽羅瓦理論**：對無窮擴張，伽羅瓦群帶有拓撲（**profinite 群**），基本定理改為「閉子群 ↔ 中間域」。絕對伽羅瓦群 $\mathrm{Gal}(\overline{\mathbb{Q}}/\mathbb{Q})$ 是現代數論的核心研究對象。
- **代數基本定理的證明**：利用伽羅瓦理論與西羅定理，可證明 $\mathbb{C}$ 是代數閉域（只需要實係數奇次多項式必有實根這個分析事實）。
- **覆蓋空間的類比**：伽羅瓦對應與拓樸中的「基本群 ↔ 覆蓋空間」對應在形式上非常相似。
- **微分伽羅瓦理論**：研究線性微分方程的解能不能用積分、指數與代數運算寫出來（劉維爾函數）。

---

## 2. 五次方程為何沒有通用根式解（阿貝爾—魯菲尼定理）

> 本節把[群論 §12.3](Group-Theory.md#123-與方程式可解性的關係)與第 1.7 節簡述的結論**完整推導**，並補上推導所需的所有預備知識。邏輯主線只有一條：
>
> **根式求解 $\Rightarrow$ 伽羅瓦群可解；一般五次方程的伽羅瓦群是 $S_5$； $S_5$ 不可解。**
>
> 其中最關鍵的「石頭」是： $A_5$ 是**非交換單群**，沒有任何正規子群可以再往下切。

### 2.1 問題的精確表述

先澄清「沒有通用根式解」**不是**什麼意思：

| 常見說法 | 是否正確 |
|----------|:--------:|
| 五次方程沒有解 | ✘（代數基本定理保證有 5 個複根） |
| 每個五次方程都不能用根式解 | ✘（ $x^5 - 2 = 0$ 就可以） |
| 五次方程不能用數值方法求根 | ✘（數值法沒有問題） |
| **不存在一個只含 $+,-,\times,\div,\sqrt[n]{\ }$ 的公式，對所有係數都給出根** | ✔ |

**定義（根式可解）**　設 $F$ 為特徵 $0$ 的域， $f \in F[t]$。若存在域塔

$$F = F_0 \subseteq F_1 \subseteq \cdots \subseteq F_m,\qquad F_i = F_{i-1}(\alpha_i),\quad \alpha_i^{\thinspace n_i} \in F_{i-1},$$

使 $f$ 的所有根都落在 $F_m$ 中，則稱 $f$ **可用根式求解**（每一步只是添加一個 $n_i$ 次方根）。

**「通用公式」的形式化**　一個對所有係數都成立的根式公式，就是用 $a_1, \dots, a_n$ 作為符號，用 $+,-,\times,\div$ 與根號寫出的表達式。這等於說：**一般多項式**

$$f(t) = t^n + a_1 t^{n-1} + \cdots + a_n \in \mathbb{Q}(a_1, \dots, a_n)[t]$$

（ $a_i$ 為互相獨立的未定元）可用根式求解。因此要證明「沒有通用公式」，只要證明**這個一般多項式在 $\mathbb{Q}(a_1,\dots,a_n)$ 上不可根式求解**。

**本節要證明的定理**

> **定理 2.1（Abel–Ruffini）**　$n \ge 5$ 時，一般 $n$ 次多項式在 $\mathbb{Q}(a_1, \dots, a_n)$ 上不可用根式求解。進一步，存在有理係數的具體五次多項式（如 $x^5 - 6x + 3$）不可用根式求解。

### 2.2 預備知識一覽

| 需要的知識 | 用在哪一步 | 本節位置 |
|------------|-----------|----------|
| 基本對稱多項式、韋達公式 | 係數與根的關係 | 2.3 |
| 阿廷定理（固定域的次數） | 一般多項式的伽羅瓦群是 $S_n$ | 2.3 |
| 單位根擴張是阿貝爾擴張 | 根式塔的第一步 | 2.4 |
| Kummer 引理（添加 $n$ 次方根 $\Rightarrow$ 循環擴張） | 根式塔的每一步 | 2.4 |
| 伽羅瓦基本定理（第 1.6 節） | 把域塔翻譯成群鏈 | 2.7 |
| 可解群對子群、商群、擴張封閉 | 從 $L$ 的群降到 $K$ 的群、從 $A_n$ 推到 $S_n$ | 2.5 |
| $A_n$（ $n\ge5$）為單群 | $S_n$ 不可解的核心 | 2.6 |
| 傳遞子群含對換 $\Rightarrow$ $S_p$ | 具體例子的伽羅瓦群 | 2.8 |
| 拉格朗日預解式 | 解釋為何 2、3、4 次可解 | 2.9 |

### 2.3 一般多項式的伽羅瓦群是 $S_n$

**基本對稱多項式**　在 $x_1, \dots, x_n$ 中，

$$e_1 = \sum x_i,\quad e_2 = \sum_{i \lt j} x_ix_j,\quad \dots,\quad e_n = x_1x_2\cdots x_n.$$

**韋達公式**　

$$\prod_{i=1}^n (t - x_i) = t^n - e_1 t^{n-1} + e_2 t^{n-2} - \cdots + (-1)^n e_n.$$

即「係數就是根的基本對稱多項式」。（對稱多項式基本定理：每個對稱多項式都是 $e_1,\dots,e_n$ 的多項式。）

**阿廷定理（引用）**　設 $G$ 為域 $K$ 的**有限**自同構群， $K^G$ 為固定域，則 $K/K^G$ 為伽羅瓦擴張，且

$$[K : K^G] = |G|,\qquad \mathrm{Gal}(K/K^G) = G.$$

**定理 2.2**　令 $K = \mathbb{Q}(x_1, \dots, x_n)$（ $x_i$ 為未定元）， $S_n$ 以置換變數作用在 $K$ 上， $F = \mathbb{Q}(e_1, \dots, e_n)$。則

$$K^{S_n} = F,\qquad K/F \text{ 為伽羅瓦擴張},\qquad \mathrm{Gal}(K/F) \cong S_n.$$

**證明**

1. $e_i$ 在 $S_n$ 下不變，故 $F \subseteq K^{S_n}$。
2. $K$ 是 $g(t) = \prod(t - x_i)$ 在 $F$ 上的分裂域（ $g$ 的係數是 $\pm e_i \in F$）。依次添加 $x_1$（次數 $\le n$）、 $x_2$（ $t - x_1$ 已整除 $g$，次數 $\le n-1$）……，得 $[K:F] \le n!$。
3. 阿廷定理： $[K : K^{S_n}] = |S_n| = n!$。
4. $[K:F] = [K:K^{S_n}][K^{S_n}:F] = n!\thinspace[K^{S_n}:F] \le n!$，故 $[K^{S_n}:F] = 1$，即 $K^{S_n} = F$，且 $[K:F] = n!$。 $\blacksquare$

**推論（一般多項式）**

- $x_i$ 是未定元，所以 $\mathrm{tr.deg}_\mathbb{Q} K = n$； $K$ 在 $F$ 上代數，故 $e_1, \dots, e_n$ 也**代數獨立**。
- 因此 $F = \mathbb{Q}(e_1,\dots,e_n) \cong \mathbb{Q}(a_1, \dots, a_n)$（令 $a_i = (-1)^i e_i$）， $g(t)$ 就是一般 $n$ 次多項式，它的分裂域是 $K$，伽羅瓦群是 $S_n$。

> 直覺：「一般」多項式的 $n$ 個根之間**沒有任何代數關係**，所以所有 $n!$ 種重新標記都合法，對稱性最大。

### 2.4 單位根與根式：兩個基本引理

設 $F$ 為特徵 $0$ 的域， $\zeta_n$ 為 $n$ 次本原單位根。

**引理 2.3（單位根擴張是阿貝爾擴張）**　$F(\zeta_n)/F$ 為伽羅瓦擴張，且 $\mathrm{Gal}(F(\zeta_n)/F)$ 是**交換群**。

**證明**　$F(\zeta_n)$ 是 $t^n - 1$ 的分裂域，故為伽羅瓦擴張。任一 $\sigma \in \mathrm{Gal}$ 把 $\zeta_n$ 送到另一個本原 $n$ 次單位根，即 $\sigma(\zeta_n) = \zeta_n^{a(\sigma)}$， $a(\sigma) \in (\mathbb{Z}/n\mathbb{Z})^\times$。又

$$\sigma\tau(\zeta_n) = \sigma(\zeta_n^{a(\tau)}) = \zeta_n^{a(\sigma)a(\tau)},$$

所以 $\sigma \mapsto a(\sigma)$ 是群同態；它是單射（ $\sigma$ 完全由 $\sigma(\zeta_n)$ 決定）。因此 $\mathrm{Gal}$ 同構於交換群 $(\mathbb{Z}/n\mathbb{Z})^\times$ 的子群。 $\blacksquare$

**引理 2.4（Kummer 引理：添加根式給出循環擴張）**　設 $\zeta_n \in F$， $c \in F$， $\beta$ 為 $t^n - c$ 的一個根， $K = F(\beta)$。則 $K/F$ 為伽羅瓦擴張，且 $\mathrm{Gal}(K/F)$ 是**循環群**（階整除 $n$）。

**證明**

1. $t^n - c$ 的根是 $\zeta_n^k \beta$（ $k = 0, \dots, n-1$），都在 $K$ 內，故 $K$ 是它的分裂域；特徵 $0$ 保證可分。因此 $K/F$ 伽羅瓦。
2. 對 $\sigma \in \mathrm{Gal}(K/F)$， $\sigma(\beta)$ 也是根，所以 $\sigma(\beta) = \zeta_n^{c(\sigma)}\beta$， $c(\sigma) \in \mathbb{Z}/n\mathbb{Z}$。
3. 由於 $\zeta_n \in F$ 被 $\sigma$ 固定，
   $$\sigma\tau(\beta) = \sigma(\zeta_n^{c(\tau)}\beta) = \zeta_n^{c(\tau)}\zeta_n^{c(\sigma)}\beta,$$
   故 $\sigma \mapsto c(\sigma)$ 是群同態 $\mathrm{Gal}(K/F) \to (\mathbb{Z}/n\mathbb{Z}, +)$。
4. 它是單射（ $\sigma$ 由 $\sigma(\beta)$ 決定）。所以 $\mathrm{Gal}(K/F)$ 同構於循環群 $\mathbb{Z}_n$ 的子群，仍為循環群。 $\blacksquare$

> **兩個引理的意義**：不論是「添加單位根」還是「添加 $n$ 次方根」，伽羅瓦群的變化都是**交換**的。這正是「根式」在群論裡的指紋。

### 2.5 可解群的性質

**定義**　群 $G$ 為**可解群**，若存在子群鏈

$$G = G_0 \trianglerighteq G_1 \trianglerighteq \cdots \trianglerighteq G_r = \lbrace e\rbrace,\qquad G_{i+1} \trianglelefteq G_i,\quad G_i/G_{i+1}\ \text{為交換群}.$$

**引理 2.5**　設 $G$ 為群。

1. （子群） $G$ 可解且 $H \le G$ $\Rightarrow$ $H$ 可解。
2. （商群） $G$ 可解且 $N \trianglelefteq G$ $\Rightarrow$ $G/N$ 可解。
3. （擴張） $N \trianglelefteq G$， $N$ 與 $G/N$ 都可解 $\Rightarrow$ $G$ 可解。
4. （單群）可解的**單群**必為交換群。

**證明**

1. 令 $H_i = H \cap G_i$。則 $H_{i+1} \trianglelefteq H_i$，且由第二同構定理，
   $$H_i/H_{i+1} = (H\cap G_i)/(H \cap G_{i+1}) \cong (H\cap G_i)G_{i+1}/G_{i+1} \mkern5mu\le\mkern5mu G_i/G_{i+1},$$
   交換群的子群仍交換。
2. 令 $\pi: G \to G/N$，考慮 $\pi(G_i)$。 $\pi(G_{i+1}) \trianglelefteq \pi(G_i)$，且 $G_i \to \pi(G_i) \to \pi(G_i)/\pi(G_{i+1})$ 是滿同態，核含 $G_{i+1}$，所以商 $\pi(G_i)/\pi(G_{i+1})$ 是 $G_i/G_{i+1}$ 的同態像，仍為交換群。
3. $G/N$ 的鏈由對應定理拉回成 $G \trianglerighteq \cdots \trianglerighteq N$，各層商群與 $G/N$ 的相應商群同構（第三同構定理），皆交換；再接上 $N$ 自己的鏈即得。
4. 設 $G$ 為單群且可解，取鏈 $G = G_0 \trianglerighteq G_1 \trianglerighteq \cdots$。 $G_1 \trianglelefteq G$，單群只有 $G_1 = G$ 或 $\lbrace e\rbrace$；跳過重複項後，第一個真子群必為 $\lbrace e\rbrace$，於是 $G \cong G/\lbrace e\rbrace$ 為交換群。 $\blacksquare$

### 2.6 $A_n$（ $n \ge 5$）是單群

**引理 2.6**　$n \ge 3$ 時， $A_n$ 由所有 3-循環生成。

**證明**　$A_n$ 的元素是偶數個對換之積，只要證明**兩個對換之積**是 3-循環之積：

- $(a\ b)(a\ b) = e$；
- $(a\ b)(a\ c) = (a\ c\ b)$（有一個共同點）；
- $(a\ b)(c\ d) = \big[(a\ b)(b\ c)\big]\big[(b\ c)(c\ d)\big]$（無共同點，各括號為 3-循環）。 $\blacksquare$

**引理 2.7**　$n \ge 5$ 時， $A_n$ 中所有 3-循環互相共軛。

**證明**　在 $S_n$ 中任兩個 3-循環互相共軛，設 $\pi\thinspace\gamma\thinspace\pi^{-1} = \gamma'$。若 $\pi$ 為奇置換，因 $n \ge 5$，可取與 $\gamma$ 不相交的對換 $(d\ e)$（它與 $\gamma$ 交換），再用 $\pi(d\ e)$ 取代 $\pi$，仍有 $(\pi(d\ e))\gamma(\pi(d\ e))^{-1} = \gamma'$，且 $\pi(d\ e)$ 為偶置換。 $\blacksquare$

**定理 2.8**　$n \ge 5$ 時， $A_n$ 是單群。

**證明**　設 $N \trianglelefteq A_n$， $N \ne \lbrace e\rbrace$。**目標：證明 $N$ 含一個 3-循環**；之後由引理 2.7， $N$ 含所有 3-循環，再由引理 2.6， $N = A_n$。

取 $\sigma \in N$、 $\sigma \ne e$，按 $\sigma$ 的輪換分解分四種情形（把互不相交的輪換相乘）。

**情形 1： $\sigma$ 含長度 $\ge 4$ 的輪換**　$\sigma = (a_1\ a_2\ a_3\ a_4 \cdots)\tau$。令 $\delta = (a_1\ a_2\ a_3) \in A_n$，則
$$c = \sigma\thinspace\delta\thinspace\sigma^{-1}\delta^{-1} = \sigma\thinspace(\delta\sigma^{-1}\delta^{-1}) \in N.$$
因 $\sigma\delta\sigma^{-1} = (\sigma(a_1)\ \sigma(a_2)\ \sigma(a_3)) = (a_2\ a_3\ a_4)$，直接計算
$$c = (a_2\ a_3\ a_4)(a_1\ a_3\ a_2) = (a_1\ a_4\ a_2),$$
是一個 **3-循環**。

**情形 2： $\sigma$ 沒有長度 $\ge 4$ 的輪換，但至少有兩個 3-循環**　$\sigma = (a_1\ a_2\ a_3)(a_4\ a_5\ a_6)\tau$。令 $\delta = (a_1\ a_2\ a_4)$，同法 $c = \sigma\delta\sigma^{-1}\delta^{-1} = (a_2\ a_3\ a_5)(a_4\ a_2\ a_1) = (a_1\ a_4\ a_3\ a_5\ a_2) \in N$，是 **5-循環**，歸結到情形 1。

**情形 3：恰好一個 3-循環，其餘為對換**　$\sigma = (a_1\ a_2\ a_3)\tau$， $\tau$ 為不相交對換之積， $\tau^2 = e$。則
$$\sigma^2 = (a_1\ a_3\ a_2) \in N$$
是 **3-循環**。

**情形 4： $\sigma$ 只由對換組成**（偶數個，至少 2 個）　$\sigma = (a_1\ a_2)(a_3\ a_4)\tau$。令 $\delta = (a_1\ a_2\ a_3)$，則
$$c = \sigma\delta\sigma^{-1}\delta^{-1} = (a_2\ a_1\ a_4)(a_3\ a_2\ a_1) = (a_1\ a_3)(a_2\ a_4) \in N.$$
因 $n \ge 5$，取 $a_5 \notin \lbrace a_1,\dots,a_4\rbrace$， $\beta = (a_1\ a_3\ a_5)$，則 $\beta c \beta^{-1} = (a_3\ a_5)(a_2\ a_4) \in N$，於是
$$c\cdot \beta c \beta^{-1} = (a_1\ a_3)(a_3\ a_5) = (a_1\ a_3\ a_5) \in N$$
是 **3-循環**。

四種情形涵蓋所有 $\sigma \ne e$，故 $N \supseteq$ 某個 3-循環， $N = A_n$。 $\blacksquare$

**$A_5$ 的快速驗證（共軛類大小）**

$|A_5| = 60$，共軛類大小為

| 類型 | 個數 |
|------|:----:|
| 單位元 | 1 |
| 雙對換 $(\cdot\ \cdot)(\cdot\ \cdot)$ | 15 |
| 3-循環 | 20 |
| 5-循環（分成兩個共軛類） | 12 + 12 |

總和 $1 + 15 + 20 + 12 + 12 = 60$。正規子群必須是若干共軛類的聯集、含單位元、且階整除 60。逐一試算：

$$1+12 = 13,\ 1+15 = 16,\ 1+20 = 21,\ 1+12+12 = 25,\ 1+12+15 = 28,\ 1+12+20 = 33,\ 1+15+20 = 36,$$
$$1+12+12+15 = 40,\ 1+12+12+20 = 45,\ 1+12+15+20 = 48,$$

這些數都**不整除 60**（60 的因數是 $1,2,3,4,5,6,10,12,15,20,30,60$）。只有 $1$ 與 $60$ 可以，所以 $A_5$ 單。

![A₅ 的五個共軛類，以及各種拼法的大小與 60 的因數對照](figures/galois-a5.svg)

*圖：上面試算的樣子。60 個元素逐一算過共軛類，所有拼法的大小共 12 種，和 60 的因數只在兩端重合（已驗證）。*

**推論 2.9**　$n \ge 5$ 時， $S_n$ **不可解**。

**證明**　$A_n \le S_n$。若 $S_n$ 可解，由引理 2.5（1） $A_n$ 可解；而 $A_n$ 是單群，由引理 2.5（4）它必為交換群。但 $A_n$ 含 $(1\thinspace2\thinspace3)$ 與 $(1\thinspace2\thinspace4)$，兩者不交換，矛盾。 $\blacksquare$

> 對比： $S_2, S_3, S_4$ 都可解（鏈 $S_4 \triangleright A_4 \triangleright V_4 \triangleright \lbrace e\rbrace$，商為 $\mathbb{Z}_2, \mathbb{Z}_3, V_4$）。**$n = 5$ 是第一個讓鏈卡在非交換單群的次數。**

### 2.7 主定理的證明：根式可解 $\Rightarrow$ 伽羅瓦群可解

**定理 2.10**　設 $F$ 的特徵為 $0$， $f \in F[t]$ 可用根式求解，則 $f$ 的伽羅瓦群 $\mathrm{Gal}(f)$ 是**可解群**。

**證明**　設 $K$ 為 $f$ 的分裂域，根式塔為 $F = F_0 \subseteq \cdots \subseteq F_m$， $F_i = F_{i-1}(\alpha_i)$， $\alpha_i^{n_i} = a_i \in F_{i-1}$，且 $K \subseteq F_m$。

**步驟 1：擴成伽羅瓦擴張並加入單位根**　令 $N = n_1 n_2\cdots n_m$， $L$ 為 $F_m(\zeta_N)$ 在 $F$ 上的**伽羅瓦閉包**（含所有共軛）。 $L/F$ 為伽羅瓦擴張， $G = \mathrm{Gal}(L/F)$， $K \subseteq L$。

**步驟 2：把 $L$ 寫成一個根式塔**　列出 $G = \lbrace\sigma_1, \dots, \sigma_k\rbrace$。依下列順序逐一添加：

$$F \mkern5mu\subset\mkern5mu E_1 = F(\zeta_N) \mkern5mu\subset\mkern5mu E_1(\sigma_1(\alpha_1)) \mkern5mu\subset\mkern5mu \cdots \mkern5mu\subset\mkern5mu \cdots(\sigma_1(\alpha_m)) \mkern5mu\subset\mkern5mu \cdots(\sigma_2(\alpha_1)) \mkern5mu\subset\mkern5mu \cdots \mkern5mu\subset\mkern5mu \cdots(\sigma_k(\alpha_m)) = L.$$

每一步添加的元素 $\beta = \sigma_j(\alpha_i)$ 滿足
$$\beta^{n_i} = \sigma_j(a_i) \in \sigma_j(F_{i-1}) = F(\sigma_j(\alpha_1), \dots, \sigma_j(\alpha_{i-1})),$$
正好落在**前面已加入的元素生成的域**內。所以這確實是一個根式塔，並且生成整個 $L$（因為 $L$ 由 $\zeta_N$ 與 $\alpha_i$ 的所有共軛生成）。

**步驟 3：每一步都是阿貝爾／循環擴張**

- 第一步 $E_1/F$：由引理 2.3，伽羅瓦且交換。
- 之後每一步 $E \subset E(\beta)$， $\beta^{n_i} \in E$。因 $n_i \mid N$， $\zeta_{n_i} = \zeta_N^{N/n_i} \in E_1 \subseteq E$，由**引理 2.4**，該步為伽羅瓦且循環。

**步驟 4：翻譯成群**　令 $E_0 = F$，塔為 $E_0 \subset E_1 \subset \cdots \subset E_r = L$， $H_j = \mathrm{Gal}(L/E_j)$。則 $G = H_0 \supseteq H_1 \supseteq \cdots \supseteq H_r = \lbrace e\rbrace$。因為 $E_{j+1}/E_j$ 為伽羅瓦擴張，由**基本定理**（第 1.6 節（3））：

$$H_{j+1} \trianglelefteq H_j,\qquad H_j/H_{j+1} \cong \mathrm{Gal}(E_{j+1}/E_j)\ \text{為交換群}.$$

所以 $G$ 可解。

**步驟 5：降回 $f$ 的伽羅瓦群**　$K/F$ 為伽羅瓦擴張， $K \subseteq L$，故 $\mathrm{Gal}(L/K) \trianglelefteq G$，且
$$\mathrm{Gal}(f) = \mathrm{Gal}(K/F) \cong G/\mathrm{Gal}(L/K).$$
由引理 2.5（2），商群可解。 $\blacksquare$

**證明定理 2.1（Abel–Ruffini）**

1. 由定理 2.2，一般 $n$ 次多項式在 $\mathbb{Q}(a_1,\dots,a_n)$ 上的伽羅瓦群是 $S_n$。
2. $n \ge 5$ 時， $S_n$ 不可解（推論 2.9）。
3. 若一般多項式可用根式求解，由定理 2.10 其伽羅瓦群可解，矛盾。
4. 故一般 $n \ge 5$ 次多項式**不可**用根式求解；也就是**不存在通用的根式公式**。 $\blacksquare$

![五次以上方程沒有通用根式公式的證明流程](figures/group-quintic-flow.svg)

### 2.8 具體例子：不可解的五次方程與可解的五次方程

**傳遞子群引理**

**引理 2.11**　設 $p$ 為質數， $G \le S_p$ 在 $\lbrace1, \dots, p\rbrace$ 上**傳遞**，且 $G$ 含一個對換，則 $G = S_p$。

**證明**　定義 $i \sim j$ 當 $i = j$ 或 $(i\ j) \in G$。若 $(i\ j), (j\ k) \in G$，則 $(i\ k) = (i\ j)(j\ k)(i\ j) \in G$，故 $\sim$ 為等價關係。 $G$ 把等價類映到等價類，且因傳遞，所有等價類大小相同，設為 $s$，則 $s \mid p$。 $G$ 含對換，故 $s \ge 2$，所以 $s = p$，即所有對換 $(i\ j) \in G$，故 $G = S_p$。 $\blacksquare$

**例 1： $f(x) = x^5 - 6x + 3 \in \mathbb{Q}[x]$， $\mathrm{Gal}(f) \cong S_5$**

1. **不可約**：Eisenstein 判別法取 $p = 3$（ $3 \mid 6$、 $3 \mid 3$、 $9 \nmid 3$）。不可約 $\Rightarrow$ 伽羅瓦群在 5 個根上**傳遞**。
2. **恰有 3 個實根**： $f'(x) = 5x^4 - 6$ 的實根為 $\pm\sqrt[4]{6/5} \approx \pm 1.047$。
   $$f(-1.047) \approx 8.0 \gt 0,\qquad f(1.047) \approx -2.0 \lt 0.$$
   又 $f(-\infty) = -\infty$、 $f(+\infty) = +\infty$，故 $f$ 在三個區間 $(-\infty,-1.047)$、 $(-1.047, 1.047)$、 $(1.047, \infty)$ 各恰有一個實根，共 **3 個實根與 1 對共軛複根**。
3. **含對換**：複數共軛限制在分裂域上是一個自同構，它固定 3 個實根，只把那一對複根互換——是一個**對換**。
4. 由引理 2.11， $\mathrm{Gal}(f) = S_5$，不可解。所以 $x^5 - 6x + 3 = 0$ 的根**不能用根式表示**。

> 這說明：即使限制到**有理係數**，也有五次方程不能用根式解，不只是「一般符號係數」才失敗。同法可證 $x^5 - 4x + 2$（Eisenstein $p=2$）的伽羅瓦群也是 $S_5$。

**例 2： $x^5 - 2$，可解**

分裂域為 $\mathbb{Q}(\sqrt[5]2, \zeta_5)$，次數 $5 \cdot 4 = 20$。伽羅瓦群是

$$\mathrm{Gal} \cong \mathbb{Z}_ 5 \rtimes \mathbb{Z}_ 4 = F_{20}\ \text{（階 20）},\qquad \mathbb{Z}_ 5 \trianglelefteq F_{20},\quad F_{20}/\mathbb{Z}_ 5 \cong \mathbb{Z}_ 4.$$

這是可解群（ $\mathbb{Z}_5$ 與 $\mathbb{Z}_4$ 皆交換），所以根可用根式表示： $\sqrt[5]2\thinspace\zeta_5^k$。

![x⁵−6x+3 有三個實根和一對共軛複根；x⁵−2 的五個根排成正五邊形](figures/galois-quintics.svg)

<i>圖：左邊的三個實根約為 −1.671、0.506、1.402，複根約為 $-0.118\pm1.587i$（已驗證）；紫色箭頭就是例 1 第 3 步的對換。排得整齊只是幫助想像，能不能用根式解仍要看群。</i>

**不可約五次多項式的完整判別**

$S_5$ 的**傳遞子群**共 5 個：

| 傳遞子群 | 階 | 可解？ |
|----------|:--:|:------:|
| $C_5 = \mathbb{Z}_5$ | 5 | ✔ |
| $D_5$ | 10 | ✔ |
| $F_{20} = \mathbb{Z}_5 \rtimes \mathbb{Z}_4$ | 20 | ✔ |
| $A_5$ | 60 | ✘ |
| $S_5$ | 120 | ✘ |

所以**不可約五次多項式可用根式求解 $\iff$ 其伽羅瓦群是 $C_5$、 $D_5$、 $F_{20}$ 三者之一**。

#### 2.8.1 用電腦看見伽羅瓦群

伽羅瓦群看似抽象，其實可以「抽樣」：把多項式模一個質數 $p$ 分解，各因式的次數，正好是群裡某個元素的輪換型（第 1.8 節的 Dedekind 定理）。換很多個質數，每種分法出現的比例，會趨近群中該輪換型的比例（**Chebotarev 密度定理**，此處引用不證明）。

![兩個五次多項式模質數分解的比例，對照伽羅瓦群的輪換型](figures/group-galois-types.svg)

對 7 到 6000 之間的質數計算（已驗證；整除判別式的除外）：

| 分解型 | $x^5-6x+3$ | $S_5$ 的比例 | $x^5-2$ | $F_{20}$ 的比例 |
|:------:|:----------:|:------------:|:-------:|:---------------:|
| $1+1+1+1+1$ | 0.008 | 0.008 | 0.053 | 0.05 |
| $2+1+1+1$（對換） | 0.078 | 0.083 | **0** | 0 |
| $2+2+1$ | 0.145 | 0.125 | 0.244 | 0.25 |
| $3+1+1$ | 0.150 | 0.167 | **0** | 0 |
| $3+2$ | 0.158 | 0.167 | **0** | 0 |
| $4+1$ | 0.257 | 0.250 | 0.508 | 0.5 |
| $5$ | 0.203 | 0.200 | 0.196 | 0.2 |

- 左邊同時出現 $5$ 與 $2+1+1+1$，由引理 2.11 立刻得到 $S_5$。這是**嚴格證明**，因為只要各找到一個質數就夠。
- 右邊試了 780 個質數，都沒有對換與 3-循環，和 20 階的 $F_{20}$ 吻合。但「沒看到」只是強烈的跡象，不是證明。

---

### 2.9 為何二、三、四次方程可以解：預解式與群鏈

**拉格朗日預解式**　設 $\omega = e^{2\pi i/3} \in F$。對三次方程的根 $r_1, r_2, r_3$，令

$$u = r_1 + \omega r_2 + \omega^2 r_3,\qquad v = r_1 + \omega^2 r_2 + \omega r_3.$$

- 3-循環 $(r_1 \to r_2 \to r_3 \to r_1)$ 使 $u \mapsto \omega^2 u$、 $v \mapsto \omega v$，所以 $u^3, v^3$ 在 $A_3$ 下不變。
- 對換 $(r_2\ r_3)$ 使 $u \leftrightarrow v$，所以 $u^3 + v^3$ 與 $u^3 v^3$ 在整個 $S_3$ 下不變，因此屬於 $F$。

**解三次方程 $x^3 + px + q = 0$**（ $e_1 = 0$、 $e_2 = p$、 $e_3 = -q$）：

1. 計算 $uv = e_1^2 - 3e_2 = -3p$； $u^3 + v^3 = 2e_1^3 - 9e_1e_2 + 27e_3 = -27q$。
2. 故 $u^3, v^3$ 是二次方程 $z^2 + 27q\thinspace z - 27p^3 = 0$ 的兩根——**只需一次平方根**（對應 $S_3/A_3 = \mathbb{Z}_2$）。
3. 再取一次**立方根**得 $u, v$（對應 $A_3 = \mathbb{Z}_3$）。
4. 因 $1 + \omega + \omega^2 = 0$， $r_1 = (r_1+r_2+r_3 + u + v)/3 = (u+v)/3$，其餘根類似。

這正是**卡爾達諾公式**
$$x = \sqrt[3]{-\tfrac q2 + \sqrt{\tfrac{q^2}{4} + \tfrac{p^3}{27}}} + \sqrt[3]{-\tfrac q2 - \sqrt{\tfrac{q^2}{4} + \tfrac{p^3}{27}}}.$$

**群鏈與解法的對應**

| 次數 | 群鏈 | 對應的解法步驟 |
|:----:|------|----------------|
| 2 | $S_2 \triangleright \lbrace e\rbrace$ | 一次平方根（判別式） |
| 3 | $S_3 \triangleright A_3 \triangleright \lbrace e\rbrace$ | 平方根（ $S_3/A_3$） $\to$ 立方根（ $A_3 \cong \mathbb{Z}_3$） |
| 4 | $S_4 \triangleright A_4 \triangleright V_4 \triangleright \lbrace e\rbrace$ | 預解三次方程（ $S_4/V_4 \cong S_3$ 可解） $\to$ 平方根 $\to$ 平方根（ $V_4 = \mathbb{Z}_2^2$） |
| **5** | $S_5 \triangleright A_5 \triangleright \lbrace e\rbrace$ | 平方根（ $S_5/A_5$） $\to$ **卡住**： $A_5$ 除了 $\lbrace e\rbrace$ 與自己之外沒有正規子群，不存在「再開一次根號」就能縮小對稱性的方法 |

![三次方程先開平方由 S₃ 降到 A₃，再開立方降到只剩不動](figures/galois-cardano.svg)

<i>圖：上排是**一般**三次方程的群鏈，下排用 $x^3-6x-9=0$ 示範計算，得到 $x=3$（已驗證）。這個例子有有理根，它自己的伽羅瓦群其實比 $S_3$ 小，選它只是因為數字漂亮；也是第 4 節第 13 題的答案。</i>

> 每個根號（開 $n$ 次方）只能把對稱群切掉一個**交換商**（ $\mathbb{Z}_p$ 或其乘積）。要把 $S_5$ 一路切到 $\lbrace e\rbrace$，就必須一路都有交換商；但 $A_5$ 是單群，唯一的商是它自己，而它不是交換的。

### 2.10 小結與常見誤解

**證明的邏輯鏈**

| 步驟 | 結論 | 依賴 |
|:----:|------|------|
| ① | 根式塔的每一步，伽羅瓦群是**交換**的 | 引理 2.3、2.4 |
| ② | 根式可解 $\Rightarrow$ $\mathrm{Gal}(f)$ 可解 | 定理 2.10 + 基本定理 + 引理 2.5 |
| ③ | 一般 $n$ 次多項式的伽羅瓦群是 $S_n$ | 定理 2.2（阿廷定理） |
| ④ | $A_n$（ $n \ge 5$）為單群且非交換 | 定理 2.8 |
| ⑤ | $S_n$（ $n \ge 5$）不可解 | 推論 2.9 |
| ⑥ | 一般 $n \ge 5$ 次方程無通用根式公式 | ②+③+⑤ |

**常見誤解**

- **「是沒找到公式」**：錯。這是**已被證明的不可能性**（Ruffini 1799 有缺口、Abel 1824 首度完整證明、Galois 約 1830–1832 年給出完整判準，1846 年才發表）。
- **「五次方程都解不出來」**：錯。 $x^5-2$、 $x^5-1$ 等可解；是否可解取決於伽羅瓦群是否可解。
- **「方程式沒有根」**：錯。根存在，只是**無法用根式表示**。
- **「那就完全沒辦法了」**：錯。數值法（牛頓法）可求任意精度；加入**橢圓函數**可解（Hermite、Kronecker、Brioschi，1858）；任何五次方程可先化為 **Bring–Jerrard 型** $x^5 + px + q = 0$，再用橢圓模函數表示根（Klein 以正二十面體群 $A_5$ 的視角解釋）。
- **「 $n \ge 5$ 才不可解是巧合」**：不是巧合—— $A_5$ 是最小的非交換單群（階 60），它是第一個出現的「不能再往下切」的障礙。

**與前面內容的連結**

| 概念 | 在此的角色 |
|------|-----------|
| [群論 §6](Group-Theory.md#6-正規子群與商群) 正規子群、商群 | 群鏈與可解性的語言 |
| [群論 §7](Group-Theory.md#7-群同態與同構定理) 同構定理 | 引理 2.5 的證明工具 |
| [群論 §8](Group-Theory.md#8-置換群與凱萊定理) 置換群、 $A_n$ | 伽羅瓦群的具體載體 |
| [群論 §9](Group-Theory.md#9-群作用) 群作用 | 共軛類與 $A_5$ 單性的驗證 |
| [群論 §12](Group-Theory.md#12-可解群與單群) 單群、可解群 | 定義與歷史背景 |
| [環、域、模 §5](Ring-Field-Module.md#5-域field) 域、特徵 | 根式塔所在的世界 |
| 第 1 節 伽羅瓦理論 | 基本定理把域塔翻譯成群鏈 |

---

## 3. 重要定理速查表

| 定理 | 敘述 |
|------|------|
| 伽羅瓦基本定理 | 中間域 $E \leftrightarrow$ 子群 $\mathrm{Gal}(K/E)$，反轉包含；正規子群 $\leftrightarrow$ 伽羅瓦子擴張 |
| 伽羅瓦（根式可解） | $f$ 可用根式求解 $\iff \mathrm{Gal}(f)$ 為可解群 |
| 阿貝爾—魯菲尼 | 一般 $n \ge 5$ 次方程無根式公式（ $S_n$ 不可解） |
| 高斯—Wantzel | 正 $n$ 邊形可尺規作圖 $\iff \varphi(n)$ 為 2 的冪 |

---

## 4. 練習題

### A. 伽羅瓦理論

#### 基礎

1. 求 $\mathrm{Gal}(\mathbb{Q}(\sqrt2, \sqrt3)/\mathbb{Q})$，並列出所有中間域。
2. 證明： $\mathbb{Q}(\sqrt[3]{2})/\mathbb{Q}$ 不是伽羅瓦擴張。
3. 計算 $\mathrm{Gal}(\mathbb{Q}(\zeta_5)/\mathbb{Q})$ 與所有中間域（提示：群為 $\mathbb{Z}_4$，唯一二次子域為 $\mathbb{Q}(\sqrt5)$）。

#### 進階

4. 利用判別式判斷 $x^3 - x + 1$ 與 $x^3 - 3x + 1$ 在 $\mathbb{Q}$ 上的伽羅瓦群。（答案： $\Delta = -23$，為 $S_3$； $\Delta = 81$，為 $\mathbb{Z}_3$。）
5. 證明正七邊形不能尺規作圖（提示： $\varphi(7) = 6$，並用第 1.9 節）。
6. 證明 $\mathrm{Gal}(\mathbb{F}_ {p^n}/\mathbb{F}_ p)$ 是由弗羅貝尼烏斯映射生成的 $n$ 階循環群，並列出 $\mathbb{F}_ {p^{12}}$ 的所有子域。

#### 挑戰

7. 完整證明 $x^5 - 6x + 3$ 的伽羅瓦群為 $S_5$（需證明：不可約、恰有 3 個實根、 $S_p$ 由對換與 $p$-循環生成）。
8. 設 $K/F$ 為伽羅瓦擴張， $E$ 為中間域。證明 $E/F$ 為伽羅瓦擴張 $\iff$ $\mathrm{Gal}(K/E) \trianglelefteq \mathrm{Gal}(K/F)$。

### B. 五次方程與根式可解性

#### 基礎

9. 證明引理 2.5：可解群的子群、商群皆可解，且若 $N \trianglelefteq G$ 而 $N$ 與 $G/N$ 皆可解，則 $G$ 可解。
10. 證明 $n \ge 5$ 時 $A_n$ 由 3-循環生成，且所有 3-循環在 $A_n$ 中共軛（為何需要 $n \ge 5$？ $A_4$ 中 3-循環共軛嗎？）。
11. 驗證 $A_5$ 的共軛類大小為 $1, 15, 20, 12, 12$，並用它證明 $A_5$ 是單群。

#### 進階

12. 證明 Kummer 引理（引理 2.4）：設 $\zeta_n \in F$， $\beta^n \in F$，則 $\mathrm{Gal}(F(\beta)/F)$ 為循環群。若 $\zeta_n \notin F$，結論為什麼會失敗？（例： $\mathbb{Q}(\sqrt[3]{2})$ 不是伽羅瓦擴張。）
13. 利用拉格朗日預解式，從 $u^3 + v^3 = -27q$、 $uv = -3p$ 推導 $x^3 + px + q = 0$ 的卡爾達諾公式，並解 $x^3 - 6x - 9 = 0$。
14. 證明 $x^5 - 2$ 在 $\mathbb{Q}$ 上的伽羅瓦群是階 20 的 $\mathbb{Z}_5 \rtimes \mathbb{Z}_4$，並寫出一條使每層商群交換的子群鏈。
15. 證明 $x^5 - 4x + 2 \in \mathbb{Q}[x]$ 的伽羅瓦群是 $S_5$（提示：Eisenstein $p=2$； $f' = 5x^4 - 4$ 的臨界點約 $\pm 0.946$；用引理 2.11）。

#### 挑戰

16. 列出 $S_5$ 的全部傳遞子群 $C_5, D_5, F_{20}, A_5, S_5$，並說明 $F_{20}$ 的結構與其可解性；由此說明「不可約五次多項式可根式求解 $\iff$ 伽羅瓦群 $\in\lbrace C_5, D_5, F_{20}\rbrace$」。
17. 說明為何「存在對所有係數都成立的根式公式」等價於「一般多項式在 $\mathbb{Q}(a_1,\dots,a_n)$ 上可用根式求解」，並討論「對所有 **有理** 係數成立」這個較弱的主張為何也不成立。
18. 嘗試證明：若 $\mathrm{Gal}(f)$ 可解，則 $f$ 可用根式求解（逆命題）。提示：先加入單位根；再對可解群的循環商層，使用拉格朗日預解式與 Kummer 理論（定理 2.10 的逆）。

---

## 5. 延伸閱讀

| 書名 | 作者 | 特色 |
|------|------|------|
| *Abstract Algebra* | Dummit & Foote | 經典大部頭，涵蓋群、環、域、模 |
| *Galois Theory* | Ian Stewart | 伽羅瓦理論的標準入門，含歷史脈絡 |
| *Galois Theory* | David Cox | 內容完整，含大量計算與應用 |
| *Galois Theory* | Emil Artin | 以線性代數為主軸的經典小冊子 |

---

## 6. 相關筆記與沒有涵蓋的內容

- [群論](Group-Theory.md)：正規子群、單群與可解群
- [環、域、模](Ring-Field-Module.md)：域、有限域與域擴張
- [代數統一範例](Algebra-Examples.md)：以 $\mathbb{Z}_ 2$ 與 $\mathbb{Z}_ {12}$ 為伽羅瓦群的完整例子
- [矩陣分解](Matrix-Factorization.md)：大矩陣的特徵值因此只能反覆逼近

更正紀錄：第 2.7 節流程圖裡的定理編號原本停留在拆檔前的 22.2、22.9、22.10，已改成 2.2、2.9、2.10，內容不變。

沒有涵蓋：逆伽羅瓦問題、無窮伽羅瓦理論與微分伽羅瓦理論（第 1.10 節只簡述），以及「伽羅瓦群可解 $\Rightarrow$ 可用根式求解」的完整證明（留作練習）。
