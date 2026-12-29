# 群論（Group Theory）

> 群只有**一個**運算與四條公理，用來描述「對稱性」。本文從正三角形的對稱講起，依序是子群、商群、同態、群作用、Sylow 定理與可解群，最後是應用與群論在 AI 的角色（第 14 節）。

> 標示說明：**已驗證**＝用 [`tools/basics/check7.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check7.py) 或 [`group_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/group_figs.py) 重算過；**搜尋**＝查過出處，但只讀到摘要；**記憶**＝沒有逐一查證。定理與證明是標準內容，小群的階、子群與等變誤差等數值大多已驗證；沒有標的歷史與人名屬記憶。

> 這一系列由四篇組成：**群論**（本篇） → [環、域、模](Ring-Field-Module.md) → [伽羅瓦理論與五次方程](Galois-Theory.md) → [統一範例](Algebra-Examples.md)。

---

## 目錄

1. [動機：什麼是對稱？](#1-動機什麼是對稱)
2. [群的定義與基本性質](#2-群的定義與基本性質)
3. [常見的群（例子）](#3-常見的群例子)
4. [子群與循環群](#4-子群與循環群)
5. [陪集與拉格朗日定理](#5-陪集與拉格朗日定理)
6. [正規子群與商群](#6-正規子群與商群)
7. [群同態與同構定理](#7-群同態與同構定理)
8. [置換群與凱萊定理](#8-置換群與凱萊定理)
9. [群作用](#9-群作用)
10. [西羅（Sylow）定理](#10-西羅sylow定理)
11. [直積與有限生成交換群](#11-直積與有限生成交換群)
12. [可解群與單群](#12-可解群與單群)
13. [應用](#13-應用)
14. [群論與 AI／機器學習](#14-群論與-ai機器學習)
15. [重要定理速查表](#15-重要定理速查表)
16. [練習題](#16-練習題)
17. [延伸閱讀](#17-延伸閱讀)
18. [相關筆記與沒有涵蓋的內容](#18-相關筆記與沒有涵蓋的內容)

---

## 1. 動機：什麼是對稱？

考慮一個正三角形。能讓它「看起來沒變」的操作有：

- 繞中心旋轉 $0^\circ, 120^\circ, 240^\circ$（3 種）
- 沿三條對稱軸翻轉（3 種）

共 6 個操作。這些操作具有以下特性：

| 特性 | 說明 |
|------|------|
| 可連續進行 | 先做 A 再做 B，結果仍是一個對稱操作 |
| 有「什麼都不做」 | 旋轉 $0^\circ$ |
| 可還原 | 每個操作都有反操作 |
| 結合律 | 連續做三個操作，如何分組不影響結果 |

![正三角形的六種對稱：不動、轉 120 度、轉 240 度，以及三種翻轉](figures/group-triangle.svg)

<i>圖：號碼標的是角原本的身分，紫色虛線是翻轉軸，旋轉用逆時針。六個動作剛好對應三個角的全部 6 種排列（已驗證）； $r$、 $s$ 的寫法見 3.1。</i>

把這些性質抽象化，就得到**群**的定義。

---

## 2. 群的定義與基本性質

### 2.1 定義

設 $G$ 為非空集合， $\cdot : G \times G \to G$ 為二元運算。若滿足下列四條公理，則稱 $(G, \cdot)$ 為**群（group）**：

1. **封閉性（Closure）**：對任意 $a, b \in G$，有 $a \cdot b \in G$。
2. **結合律（Associativity）**： $(a \cdot b) \cdot c = a \cdot (b \cdot c)$。
3. **單位元（Identity）**：存在 $e \in G$，使得對所有 $a \in G$， $e \cdot a = a \cdot e = a$。
4. **反元素（Inverse）**：對每個 $a \in G$，存在 $a^{-1} \in G$，使得 $a \cdot a^{-1} = a^{-1} \cdot a = e$。

若另外滿足**交換律** $a \cdot b = b \cdot a$，則稱為**交換群**（或**阿貝爾群**，Abelian group）。

群 $G$ 的元素個數 $|G|$ 稱為群的**階（order）**。 $|G|$ 有限者稱為**有限群**。

> 記號慣例：運算寫成乘法時， $a \cdot b$ 常簡寫為 $ab$，單位元記為 $e$ 或 $1$；寫成加法時，單位元記為 $0$，反元素記為 $-a$。

### 2.2 基本性質

**命題 2.1**　設 $G$ 為群，則：

1. 單位元唯一。
2. 每個元素的反元素唯一。
3. $(a^{-1})^{-1} = a$。
4. $(ab)^{-1} = b^{-1}a^{-1}$。
5. **消去律**： $ab = ac \Rightarrow b = c$； $ba = ca \Rightarrow b = c$。

**證明（1）**　若 $e, e'$ 皆為單位元，則 $e = e \cdot e' = e'$。

**證明（2）**　若 $b, c$ 皆為 $a$ 的反元素，則
$b = be = b(ac) = (ba)c = ec = c$。

**證明（4）**　$(ab)(b^{-1}a^{-1}) = a(bb^{-1})a^{-1} = aa^{-1} = e$，由反元素唯一性即得。

**證明（5）**　在 $ab = ac$ 兩邊左乘 $a^{-1}$ 即得 $b = c$。 $\blacksquare$

同一個消去律寫成電腦可檢查的證明，並一次套用到整數加法與 XOR，見 [Lean §8.2](Lean.md#82-型別類別讓-lean-自動查有沒有資格)。

### 2.3 元素的階

對 $g \in G$，使 $g^n = e$ 的最小正整數 $n$ 稱為 $g$ 的**階**，記為 $\mathrm{ord}(g)$；若不存在則稱階為無限。

---

## 3. 常見的群（例子）

| 群 | 運算 | 階 | 是否交換 | 備註 |
|----|------|----|----------|------|
| $(\mathbb{Z}, +)$ | 加法 | $\infty$ | 是 | 整數加法群 |
| $(\mathbb{Q}^\times, \cdot)$、 $(\mathbb{R}^\times, \cdot)$ | 乘法 | $\infty$ | 是 | 非零有理／實數 |
| $\mathbb{Z}_n = \mathbb{Z}/n\mathbb{Z}$ | 模 $n$ 加法 | $n$ | 是 | 循環群 |
| $(\mathbb{Z}/n\mathbb{Z})^\times$ | 模 $n$ 乘法 | $\varphi(n)$ | 是 | 與 $n$ 互質的剩餘類 |
| $GL_n(\mathbb{R})$ | 矩陣乘法 | $\infty$ | $n \ge 2$ 時否 | 可逆 $n \times n$ 矩陣 |
| $SL_n(\mathbb{R})$ | 矩陣乘法 | $\infty$ | $n \ge 2$ 時否 | 行列式為 1 |
| $S_n$ | 函數合成 | $n!$ | $n \ge 3$ 時否 | 對稱群（置換群） |
| $D_n$ | 函數合成 | $2n$ | $n \ge 3$ 時否 | 正 $n$ 邊形的二面體群 |
| $Q_8$ | — | 8 | 否 | 四元數群 $\lbrace\pm1, \pm i, \pm j, \pm k\rbrace$ |
| Klein 四元群 $V_4$ | — | 4 | 是 | $\mathbb{Z}_2 \times \mathbb{Z}_2$ |

### 3.1 二面體群 $D_n$

正 $n$ 邊形的對稱群。設 $r$ 為旋轉 $360^\circ/n$， $s$ 為某一條軸的翻轉，則

$$D_n = \langle r, s \mid r^n = s^2 = e,\ srs = r^{-1} \rangle = \lbrace e, r, \dots, r^{n-1}, s, sr, \dots, sr^{n-1}\rbrace.$$

第 1 節的正三角形對稱群即為 $D_3$，階為 6。

![D₃ 與 Z₆ 的乘法表：前者不對稱，後者沿對角線對稱](figures/group-cayley.svg)

<i>圖：同樣是 6 個元素，結構卻不同。 $D_3$ 有 18 格換了順序就不一樣，例如 $rs=sr^2$ 而不是 $sr$（已驗證）；每列每欄各出現一次，正是 2.2 的消去律。</i>

### 3.2 小階群的分類

| 階 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|----|---|---|---|---|---|---|---|---|
| 不同構的群個數 | 1 | 1 | 1 | 2 | 1 | 2 | 1 | 5 |

- 階 4： $\mathbb{Z}_4$、 $V_4$
- 階 6： $\mathbb{Z}_6$、 $S_3$（ $\cong D_3$）
- 階 8： $\mathbb{Z}_8$、 $\mathbb{Z}_4 \times \mathbb{Z}_2$、 $\mathbb{Z}_2^3$、 $D_4$、 $Q_8$

---

## 4. 子群與循環群

### 4.1 子群

$G$ 的子集 $H$ 若對 $G$ 的運算本身也構成群，稱為 $G$ 的**子群**，記為 $H \le G$。

**定理 4.1（子群判定法，一步法）**　非空子集 $H \subseteq G$ 為子群，當且僅當對所有 $a, b \in H$，有 $ab^{-1} \in H$。

**有限情形**　若 $H$ 為有限非空子集，則 $H \le G$ 當且僅當 $H$ 對乘法封閉。

### 4.2 生成子群與循環群

對 $g \in G$，

$$\langle g \rangle = \lbrace g^k : k \in \mathbb{Z} \rbrace$$

稱為由 $g$ 生成的**循環子群**。若 $G = \langle g \rangle$，則 $G$ 為**循環群**， $g$ 為其**生成元**。

**定理 4.2（循環群的結構）**

1. 循環群必為交換群。
2. 無限循環群同構於 $(\mathbb{Z}, +)$； $n$ 階循環群同構於 $(\mathbb{Z}_n, +)$。
3. 循環群的子群仍是循環群。
4. 若 $|G| = n$ 且 $G = \langle g \rangle$，則 $g^k$ 的階為 $\dfrac{n}{\gcd(n, k)}$； $g^k$ 為生成元當且僅當 $\gcd(n, k) = 1$，故生成元共有 $\varphi(n)$ 個。
5. 對 $n$ 的每個正因數 $d$， $\mathbb{Z}_n$ 恰有一個 $d$ 階子群。

### 4.3 其他重要子群

- **中心**　$Z(G) = \lbrace z \in G : zg = gz,\ \forall g \in G \rbrace$，為 $G$ 的交換（正規）子群。
- **中心化子**　$C_G(a) = \lbrace g \in G : ga = ag \rbrace$。
- **正規化子**　$N_G(H) = \lbrace g \in G : gHg^{-1} = H \rbrace$。

---

## 5. 陪集與拉格朗日定理

### 5.1 陪集

設 $H \le G$，對 $g \in G$：

- **左陪集** $gH = \lbrace gh : h \in H \rbrace$
- **右陪集** $Hg = \lbrace hg : h \in H \rbrace$

**性質**

1. 每個陪集大小皆為 $|H|$（因 $h \mapsto gh$ 為雙射）。
2. 兩個左陪集要麼相等，要麼不相交。故左陪集將 $G$ **劃分**為若干等大的塊。
3. $aH = bH \iff a^{-1}b \in H$。

$H$ 在 $G$ 中不同左陪集的個數稱為 **指數（index）**，記為 $[G : H]$。

![Z₁₂ 被切成四個大小為 3 的陪集；D₃ 對 {e, s} 的左右陪集不同，對旋轉子群則相同](figures/group-cosets.svg)

<i>圖：上半是交換群，左右陪集沒有差別。下半是 $D_3$：對 $\lbrace e,s\rbrace$ 左右不同，對旋轉子群 $\lbrace e,r,r^2\rbrace$ 左右相同，後者就是第 6 節的正規子群（已驗證）。</i>

### 5.2 拉格朗日定理

**定理 5.1（Lagrange）**　設 $G$ 為有限群， $H \le G$，則

$$|G| = [G : H] \cdot |H|.$$

特別地，子群的階整除群的階。

**證明**　$G$ 被分成 $[G:H]$ 個互不相交的左陪集，每個含 $|H|$ 個元素，故 $|G| = [G:H]\thinspace|H|$。 $\blacksquare$

### 5.3 推論

| 推論 | 說明 |
|------|------|
| 元素的階整除群的階 | 取 $H = \langle g \rangle$ |
| $g^{\lvert G\rvert} = e$ | 對有限群的任意 $g$ |
| 質數階群必為循環群 | 任取 $g \ne e$， $\langle g \rangle$ 的階整除 $p$ 且大於 1，故為 $p$ |
| **費馬小定理** | $p$ 為質數、 $p \nmid a$ 時， $a^{p-1} \equiv 1 \pmod p$（取群 $\mathbb{Z}_p^\times$） |
| **歐拉定理** | $\gcd(a, n) = 1$ 時， $a^{\varphi(n)} \equiv 1 \pmod n$ |

> ⚠️ 拉格朗日定理的**逆命題不成立**： $A_4$ 的階為 12，卻**沒有** 6 階子群。把它的子群全部列出來，大小只有 1、2、3、4、12（已驗證）。

---

## 6. 正規子群與商群

### 6.1 正規子群

子群 $N \le G$ 稱為**正規子群**，記為 $N \trianglelefteq G$，若對所有 $g \in G$：

$$gNg^{-1} = N \quad(\text{等價地：} gN = Ng).$$

**等價條件**：(a) 每個左陪集等於右陪集；(b) $N$ 為某個群同態的核；(c) 對所有 $g \in G, n \in N$， $gng^{-1} \in N$。

**常見正規子群**

- 指數為 2 的子群必為正規子群。
- 交換群的任何子群都是正規的。
- 中心 $Z(G)$。
- $A_n \trianglelefteq S_n$、 $SL_n \trianglelefteq GL_n$。
- 同態的核。

### 6.2 商群

設 $N \trianglelefteq G$。在陪集集合 $G/N = \lbrace gN : g \in G \rbrace$ 上定義

$$(aN)(bN) = (ab)N,$$

則 $G/N$ 成為群，稱為**商群（quotient group）**，單位元為 $N$， $(gN)^{-1} = g^{-1}N$，且 $|G/N| = [G:N]$。

> 正規性是此運算「定義良好（well-defined）」的充要條件：它保證結果不依賴於代表元的選擇。

**例子**

- $\mathbb{Z}/n\mathbb{Z}$：以 $n\mathbb{Z}$ 為正規子群所得的商，即模 $n$ 加法群。
- $\mathbb{R}/\mathbb{Z} \cong S^1$（圓周群）。
- $D_n / \langle r \rangle \cong \mathbb{Z}_2$。

---

## 7. 群同態與同構定理

### 7.1 同態

映射 $\varphi : G \to H$ 若滿足 $\varphi(ab) = \varphi(a)\varphi(b)$，稱為**群同態**。此時自動有 $\varphi(e_G) = e_H$、 $\varphi(a^{-1}) = \varphi(a)^{-1}$。

- **核**： $\ker \varphi = \lbrace g \in G : \varphi(g) = e_H \rbrace$，為 $G$ 的正規子群。
- **像**： $\mathrm{im} \varphi = \varphi(G)$，為 $H$ 的子群。
- $\varphi$ 為單射 $\iff \ker\varphi = \lbrace e\rbrace$。
- 雙射同態稱為**同構**，記為 $G \cong H$，表示兩群在結構上「完全相同」。

### 7.2 同構定理

**第一同構定理**　設 $\varphi : G \to H$ 為群同態，則

$$G / \ker\varphi \mkern5mu\cong\mkern5mu \mathrm{im}\varphi.$$

**第二同構定理**　設 $H \le G$、 $N \trianglelefteq G$，則 $HN \le G$， $H \cap N \trianglelefteq H$，且

$$H / (H \cap N) \cong HN / N.$$

**第三同構定理**　設 $N \trianglelefteq G$、 $K \trianglelefteq G$ 且 $N \subseteq K$，則 $K/N \trianglelefteq G/N$，且

$$(G/N)\thinspace/\thinspace(K/N) \cong G/K.$$

**對應定理**　$G/N$ 的子群與 $G$ 中包含 $N$ 的子群一一對應，且正規性保持。

### 7.3 第一同構定理的例子

| 同態 $\varphi$ | 核 | 像 | 結論 |
|----------------|-----|-----|------|
| $\det : GL_n(\mathbb{R}) \to \mathbb{R}^\times$ | $SL_n(\mathbb{R})$ | $\mathbb{R}^\times$ | $GL_n / SL_n \cong \mathbb{R}^\times$ |
| $\mathrm{sgn} : S_n \to \lbrace\pm 1\rbrace$ | $A_n$ | $\lbrace\pm1\rbrace$ | $S_n / A_n \cong \mathbb{Z}_2$ |
| $\mathbb{Z} \to \mathbb{Z}_n,\ k \mapsto k \bmod n$ | $n\mathbb{Z}$ | $\mathbb{Z}_n$ | $\mathbb{Z}/n\mathbb{Z} \cong \mathbb{Z}_n$ |
| $\exp : (\mathbb{R}, +) \to (\mathbb{R}_ {\gt0}, \cdot)$ | $\lbrace0\rbrace$ | $\mathbb{R}_ {\gt0}$ | 同構 |
| $\mathbb{R} \to S^1,\ t \mapsto e^{2\pi i t}$ | $\mathbb{Z}$ | $S^1$ | $\mathbb{R}/\mathbb{Z} \cong S^1$ |

![12 小時的鐘取除以 4 的餘數，變成 4 小時的鐘，同色的三個點變成一點](figures/group-quotient.svg)

<i>圖：同態 $\mathbb{Z}_ {12}\to\mathbb{Z}_ 4$、 $k\mapsto k\bmod 4$。核是 $\lbrace0,4,8\rbrace$，把每個陪集捏成一點就得到像，所以 $\mathbb{Z}_ {12}/\lbrace0,4,8\rbrace\cong\mathbb{Z}_ 4$（已驗證）。</i>

---

## 8. 置換群與凱萊定理

### 8.1 對稱群 $S_n$

集合 $\lbrace1, 2, \dots, n\rbrace$ 上所有雙射（置換）構成的群，運算為函數合成， $|S_n| = n!$。

### 8.2 循環表示法

每個置換可唯一（除順序外）分解為**互不相交的輪換**（cycle）之積。例如

$$\sigma = \begin{pmatrix} 1&2&3&4&5&6 \cr 3&1&2&5&4&6 \end{pmatrix} = (1\ 3\ 2)(4\ 5).$$

- 互不相交的輪換可交換。
- 輪換型為 $(c_1, c_2, \dots, c_k)$ 的置換，其階為 $\mathrm{lcm}(c_1, \dots, c_k)$。上例階為 $\mathrm{lcm}(3,2) = 6$。
- $S_n$ 中的**共軛類**恰由輪換型決定，故共軛類個數為 $n$ 的**分拆數** $p(n)$。

![排列 (1 3 2)(4 5) 的三個圈，以及連做 0 到 6 次時哪些數回到原位](figures/group-cycles.svg)

*圖：上例的排列。3 個一圈的每 3 次回來，2 個一圈的每 2 次回來，第 6 次才一起回來（已驗證）。*

### 8.3 對換、符號與交代群

- 每個輪換可寫成**對換**（2-輪換）之積： $(a_1\ a_2 \cdots a_k) = (a_1\ a_k)\cdots(a_1\ a_3)(a_1\ a_2)$。
- 置換寫成對換之積時，對換個數的**奇偶性**唯一。偶數個為**偶置換**，否則為**奇置換**。
- **符號同態** $\mathrm{sgn} : S_n \to \lbrace\pm 1\rbrace$。
- **交代群** $A_n = \ker(\mathrm{sgn})$，為所有偶置換， $|A_n| = n!/2$（ $n \ge 2$）。

### 8.4 凱萊定理

**定理 8.1（Cayley）**　每個群 $G$ 都同構於某個對稱群的子群。特別地， $n$ 階群嵌入 $S_n$。

**證明概要**　對 $g \in G$ 定義左乘映射 $\lambda_g : G \to G,\ x \mapsto gx$，它是 $G$ 上的置換。映射 $g \mapsto \lambda_g$ 為單射群同態，故 $G \cong \lbrace\lambda_g\rbrace \le \mathrm{Sym}(G)$。 $\blacksquare$

> 意義：「抽象群」與「置換群」在表達力上等價——研究所有群，等同於研究置換群的子群。

---

## 9. 群作用

### 9.1 定義

群 $G$ 在集合 $X$ 上的**作用**是映射 $G \times X \to X,\ (g, x) \mapsto g \cdot x$，滿足：

1. $e \cdot x = x$；
2. $(gh) \cdot x = g \cdot (h \cdot x)$。

等價地，這是一個同態 $G \to \mathrm{Sym}(X)$。

### 9.2 軌道與穩定子

- **軌道**　$\mathrm{Orb}(x) = G \cdot x = \lbrace g \cdot x : g \in G \rbrace$。不同軌道構成 $X$ 的一個劃分。
- **穩定子**　$\mathrm{Stab}(x) = G_x = \lbrace g \in G : g \cdot x = x \rbrace \le G$。
- **固定點集**　$\mathrm{Fix}(g) = \lbrace x \in X : g \cdot x = x \rbrace$。

**定理 9.1（軌道—穩定子定理）**

$$|\mathrm{Orb}(x)| = [G : \mathrm{Stab}(x)], \qquad\text{故有限群時}\quad |G| = |\mathrm{Orb}(x)| \cdot |\mathrm{Stab}(x)|.$$

### 9.3 類方程

令 $G$ 以共軛 $g \cdot x = gxg^{-1}$ 作用於自身，則軌道為**共軛類**， $x$ 的穩定子為中心化子 $C_G(x)$。設 $x_1, \dots, x_k$ 為不在中心內的各共軛類代表元，則

$$|G| = |Z(G)| + \sum_{i=1}^{k} [G : C_G(x_i)].$$

**推論**

- **$p$-群的中心非平凡**：若 $|G| = p^n\ (n \ge 1)$，則 $Z(G) \ne \lbrace e\rbrace$。
- 階為 $p^2$ 的群必為交換群（ $\cong \mathbb{Z}_{p^2}$ 或 $\mathbb{Z}_p \times \mathbb{Z}_p$）。

### 9.4 柯西定理

**定理 9.2（Cauchy）**　若質數 $p$ 整除 $|G|$，則 $G$ 含有 $p$ 階元素。

### 9.5 伯恩賽德引理（計數軌道）

**定理 9.3（Burnside）**　有限群 $G$ 作用於有限集 $X$，則軌道個數為

$$|X / G| = \frac{1}{|G|} \sum_{g \in G} |\mathrm{Fix}(g)|.$$

**例：3 顆珠子、2 種顏色的項鍊（只允許旋轉）**

群 $C_3 = \lbrace e, r, r^2\rbrace$ 作用於 $2^3 = 8$ 種塗色：

| 元素 | $\lvert\mathrm{Fix}\rvert$ | 原因 |
|------|------|------|
| $e$ | 8 | 全部不變 |
| $r$ | 2 | 三顆需同色 |
| $r^2$ | 2 | 三顆需同色 |

軌道數 $= (8 + 2 + 2)/3 = 4$，即：全 A、全 B、一 A 兩 B、兩 A 一 B。

![八種塗法分成四條軌道，以及用不變的塗法取平均得到 4](figures/group-necklaces.svg)

*圖：上半直接分堆，下半用引理，兩種算法都得到 4。第 16 節第 9 題的 24 也用兩種算法核對過（已驗證）。*

---

## 10. 西羅（Sylow）定理

設 $|G| = p^k m$，其中 $p$ 為質數且 $p \nmid m$。階為 $p^k$ 的子群稱為 **Sylow $p$-子群**。

**定理 10.1（Sylow 三定理）**

1. **存在性**　Sylow $p$-子群必存在（推廣了 Cauchy 定理）。
2. **共軛性**　任兩個 Sylow $p$-子群互為共軛。且任何 $p$-子群都含於某個 Sylow $p$-子群。
3. **個數**　令 $n_p$ 為 Sylow $p$-子群的個數，則
   $$n_p \equiv 1 \pmod p, \qquad n_p \mid m, \qquad n_p = [G : N_G(P)].$$

**推論**： $n_p = 1 \iff$ Sylow $p$-子群為正規子群。

### 例：15 階群必為循環群

$|G| = 15 = 3 \cdot 5$。

- $n_3 \mid 5$ 且 $n_3 \equiv 1 \pmod 3$，得 $n_3 = 1$。
- $n_5 \mid 3$ 且 $n_5 \equiv 1 \pmod 5$，得 $n_5 = 1$。

故 3 階子群 $P$ 與 5 階子群 $Q$ 皆正規，且 $P \cap Q = \lbrace e\rbrace$， $G \cong P \times Q \cong \mathbb{Z}_ 3 \times \mathbb{Z}_ 5 \cong \mathbb{Z}_ {15}$。

### 例： $pq$ 階群的簡單性

任何 $pq$ 階群都不是單群。若 $p \lt q$： $n_q \mid p$ 且 $n_q \equiv 1 \pmod q$，只能 $n_q = 1$，所以 $q$ 階的 Sylow 子群正規。若 $p = q$：階為 $p^2$ 的群是交換群（第 9.3 節），任何 $p$ 階子群都正規。

---

## 11. 直積與有限生成交換群

### 11.1 直積

群 $G, H$ 的**直積** $G \times H$ 以分量方式運算： $(g_1, h_1)(g_2, h_2) = (g_1g_2,\ h_1h_2)$。 $|G \times H| = |G||H|$。

**中國剩餘定理（群論版）**　$\mathbb{Z}_ m \times \mathbb{Z}_ n \cong \mathbb{Z}_ {mn} \iff \gcd(m, n) = 1$。

**內直積判定**　若 $H, K \trianglelefteq G$， $H \cap K = \lbrace e\rbrace$，且 $G = HK$，則 $G \cong H \times K$。

### 11.2 有限生成交換群基本定理

**定理 11.1**　每個有限生成交換群都同構於

$$\mathbb{Z}^r \times \mathbb{Z}_ {n_1} \times \mathbb{Z}_ {n_2} \times \cdots \times \mathbb{Z}_ {n_k},\qquad n_1 \mid n_2 \mid \cdots \mid n_k \ (\text{不變因子形式}),$$

或等價地寫成**初等因子形式**

$$\mathbb{Z}^r \times \mathbb{Z}_ {p_1^{e_1}} \times \cdots \times \mathbb{Z}_ {p_s^{e_s}},$$

其中 $r \ge 0$ 為**秩**，每個 $n_i \ge 2$，且表示法唯一。

**推論**　$n$ 階有限交換群的同構類個數，等於把 $n$ 的各質冪指數分別做分拆後所得個數之**乘積**。

**例：12 階交換群**　$12 = 2^2 \cdot 3$。

- $2^2$ 的分拆： $\lbrace2\rbrace$、 $\lbrace1, 1\rbrace$ → $\mathbb{Z}_4$、 $\mathbb{Z}_2^2$
- $3^1$ 的分拆： $\lbrace1\rbrace$ → $\mathbb{Z}_3$

故共 2 種： $\mathbb{Z}_{12}$（ $\cong \mathbb{Z}_4 \times \mathbb{Z}_3$）與 $\mathbb{Z}_2 \times \mathbb{Z}_6$（ $\cong \mathbb{Z}_2^2 \times \mathbb{Z}_3$）。

---

## 12. 可解群與單群

### 12.1 單群

**單群**是只有平凡正規子群 $\lbrace e\rbrace$ 與自身的非平凡群。單群之於群，類似質數之於整數。

**若爾當—赫爾德定理（Jordan–Hölder）**　每個有限群都有一條**合成列**

$$\lbrace e\rbrace = G_0 \trianglelefteq G_1 \trianglelefteq \cdots \trianglelefteq G_n = G,$$

使每個因子 $G_{i+1}/G_i$ 為單群，且這些**合成因子**（在不計順序與同構下）由 $G$ 唯一決定。

**有限單群分類定理**（歷經數十年、數百篇論文完成）：每個有限單群必屬於下列之一：

1. 質數階循環群 $\mathbb{Z}_p$；
2. $n \ge 5$ 的交代群 $A_n$；
3. 李型（Lie type）有限單群的無窮族；
4. 26 個**散在單群**（最大者為「魔群」，階約 $8 \times 10^{53}$）。

**定理 12.1**　$n \ge 5$ 時 $A_n$ 為單群。最小的非交換單群為 $A_5$（階 60）。

### 12.2 可解群

若存在正規列 $\lbrace e\rbrace = G_0 \trianglelefteq G_1 \trianglelefteq \cdots \trianglelefteq G_n = G$，使每個因子 $G_{i+1}/G_i$ 皆為**交換群**，則稱 $G$ 為**可解群**。

- 所有交換群、所有 $p$-群皆可解。
- $S_3$、 $S_4$ 可解； $S_n\ (n \ge 5)$ **不可解**（因 $A_n$ 為非交換單群）。
- **費特—湯普森定理（Feit–Thompson）**：奇數階群皆可解。
- **伯恩賽德 $p^a q^b$ 定理**：階形如 $p^aq^b$ 的群皆可解。

![S₃ 拆成 6、3、1，S₄ 拆成 24、12、4、1，S₅ 拆到 60 就卡住](figures/group-solvable.svg)

<i>圖：每一步換成「換位子群」，也就是由所有 $aba^{-1}b^{-1}$ 生成的子群；兩層之間的商一定是交換群。 $S_3$、 $S_4$ 能一路拆到 1， $S_5$ 停在 $A_5$，再拆還是 60（已驗證）。</i>

### 12.3 與方程式可解性的關係

**伽羅瓦（Galois）理論**把多項式方程式與其伽羅瓦群連結：

> 方程式可用**根式**求解 $\iff$ 其伽羅瓦群為**可解群**。

一般 5 次以上方程式的伽羅瓦群為 $S_n$（ $n \ge 5$），不可解，因此**不存在**五次以上方程式的一般根式公式（**阿貝爾—魯菲尼定理**）。這是群論誕生的歷史動機之一。完整的伽羅瓦理論見[伽羅瓦理論 §1](Galois-Theory.md#1-伽羅瓦理論galois-theory)，五次方程不可根式解的完整推導見[伽羅瓦理論 §2](Galois-Theory.md#2-五次方程為何沒有通用根式解阿貝爾魯菲尼定理)。

---

## 13. 應用

| 領域 | 應用 |
|------|------|
| **數論／密碼學** | RSA 使用 $(\mathbb{Z}/n\mathbb{Z})^\times$；Diffie–Hellman 與橢圓曲線密碼（ECC）建立於離散對數問題，使用有限循環群與橢圓曲線群（詳見 [`Group-Theory-Cryptography.md`](Group-Theory-Cryptography.md)） |
| **結晶學** | 晶體對稱由 **230 種空間群**、**32 種點群**分類；壁紙圖樣由 **17 種平面群**分類 |
| **物理** | 諾特定理連結連續對稱與守恆律； $SU(3) \times SU(2) \times U(1)$ 為標準模型的規範群；洛倫茲群描述狹義相對論 |
| **化學** | 分子點群用於預測紅外／拉曼光譜選擇規則、分子軌道 |
| **組合學** | 以 Burnside 引理與 Pólya 計數定理計數等價類（項鍊、著色、圖同構） |
| **拓樸** | 基本群 $\pi_1(X)$ 用以區分空間；覆蓋空間理論與群作用相對應 |
| **編碼理論** | 線性碼、群碼與有限域的加法／乘法群 |
| **魔術方塊** | 3×3 魔術方塊群階為 $\dfrac{8!\cdot 3^7 \cdot 12!\cdot 2^{11}}{2} = 43{,}252{,}003{,}274{,}489{,}856{,}000$；它含有 $A_8$ 與 $A_{12}$，所以**不是**第 12.2 節意義下的可解群（轉得回來是另一回事） |
| **電腦科學** | 圖同構、對稱破除（symmetry breaking）、自動機的半群與群理論 |

---

## 14. 群論與 AI／機器學習

群論在現代深度學習中扮演「結構先驗」的角色。許多最成功的架構——CNN、GNN、Transformer、分子與 3D 模型——都可以用**對稱群**與**等變性**統一解釋。核心口號是：

> 若資料有某種對稱性，模型就應該**內建**這種對稱性，而不是從頭學它。

### 14.1 核心概念：不變性與等變性

設群 $G$ 作用在輸入空間 $X$ 上（見第 9 節群作用）。對一個函數（模型） $f: X \to Y$：

- **不變性（invariance）**：對所有 $g \in G$，

$$
f(g \cdot x) = f(x)
$$

輸入做對稱變換，輸出**不變**。適合分類：貓的照片平移、旋轉後仍是貓。

- **等變性（equivariance）**：存在 $G$ 在輸出空間上的作用（表示 $\rho$），使得

$$
f(g \cdot x) = \rho(g)\thinspace f(x)
$$

輸入變換，輸出以**對應方式**跟著變換。適合分割、偵測、生成：影像平移，分割遮罩也平移。

不變性是等變性在 $\rho(g) = \mathrm{id}$ 時的特例。這裡用到的「群作用」「表示」正是第 9 節與線性表示論的語言。

### 14.2 對稱性作為歸納偏置

把對稱性寫進架構，有三個好處：

| 好處 | 說明 |
|------|------|
| **參數效率** | 等變層共享權重，參數量大減（CNN 相對全連接） |
| **樣本效率** | 不需要用資料增強去「教」模型對稱性 |
| **泛化** | 對變換後、未見過的輸入自動正確 |

形式上，要求 $f$ 等變，等於把假設空間限制在**與 $G$ 作用相容**的函數子空間，這是一種強而正確的先驗。

### 14.3 權重共享：CNN 的平移等變

卷積神經網路（CNN）是最早的群等變模型。影像的平移群 $(\mathbb{Z}^2, +)$ 作用在像素座標上，卷積運算

$$
(f \ast \psi)(x) = \sum_{y} f(y)\thinspace\psi(x - y)
$$

天生對平移等變：先平移輸入再卷積，等於先卷積再平移。CNN 的**權重共享**（同一濾波器滑過全圖）本質上就是對平移群做參數綁定——這正是群作用下「同一軌道上的點用同一套參數」的體現。

這是無限大網格上的理想情形。實際網路有邊界補零與步幅，平移等變只是近似的，見 14.10 的實測。**更正**：舊版標題寫「權重共享即群平均」，但共享權重和對整個群取平均是兩回事。

### 14.4 群等變卷積網路（G-CNN）

Cohen 與 Welling（2016）把卷積從平移群推廣到更大的離散群 $G$（如加上 90° 旋轉與翻轉的 $p4$、 $p4m$ 壁紙群，見第 13 節的 17 種平面群）。**群卷積**定義為在群上的積分／求和：

$$
(f \star \psi)(g) = \sum_{h \in G} f(h)\thinspace\psi(g^{-1} h)
$$

這對整個群 $G$ 等變。直覺：濾波器不只平移，還在所有旋轉／翻轉的「拷貝」上比對，於是旋轉後的特徵也能被同一組權重偵測到。

### 14.5 置換對稱：集合、圖與注意力

當輸入是**無序**的集合或節點時，對稱群是置換群 $S_n$（第 8 節）。

- **集合（DeepSets）**：要求對 $S_n$ 不變。在適當條件下，置換不變函數都可寫成

$$
f(\lbrace x_1, \dots, x_n\rbrace) = \rho\negthinspace\left( \sum_{i=1}^{n} \phi(x_i) \right)
$$

先對每個元素做 $\phi$，求和（置換不變），再做 $\rho$。條件很重要：要求 $\phi$、 $\rho$ 連續時， $\phi$ 的輸出維度大致要不小於集合的最大元素個數（搜尋：[Wagstaff et al. 2019](https://arxiv.org/abs/1901.09006)）。

- **圖神經網路（GNN）**：對節點重新編號不應改變結果，即對 $S_n$ 等變。訊息傳遞（message passing）用的鄰域聚合（sum、mean、max）都是置換不變運算，這保證了整體等變性。

- **Transformer／自注意力**：不含位置編碼與因果遮罩時，自注意力對輸入序列的置換是等變的。這就是為什麼需要額外加入**位置編碼**來打破 $S_n$ 對稱、注入順序資訊。

### 14.6 連續對稱：李群與 3D 資料

處理 3D 點雲、分子、物理系統時，對稱性是**連續群**（李群，Lie group）：

| 群 | 意義 | 應用 |
|----|------|------|
| $SO(3)$ | 3D 旋轉 | 球面訊號、全向影像 |
| $SE(3) = SO(3) \ltimes \mathbb{R}^3$ | 旋轉 + 平移（剛體運動） | 分子、蛋白質、機器人 |
| $E(3)$ | $SE(3)$ 再加鏡射 | 一般 3D 幾何 |

分子能量不應隨分子整體旋轉或平移而改變（ $E(3)$ 不變），力則隨之旋轉（等變）。**SE(3)-Transformer**、**e3nn**、等變 GNN（分子性質預測）都把這種對稱內建進去。AlphaFold 2 的結構模組也是；AlphaFold 3 卻改用不等變的擴散模組，靠隨機旋轉的資料增強來學（搜尋：[回顧文章](https://arxiv.org/abs/2502.19173)），所以內建對稱不是唯一的路。

此處的建構用到**表示論**： $SO(3)$ 的不可約表示由球諧函數（spherical harmonics）給出，steerable CNN 用這些不可約表示作為特徵的「型別」，卷積核則由 Clebsch–Gordan 係數約束。這把[環、域、模 §6](Ring-Field-Module.md#6-模module)的模／表示概念直接用到網路設計。

### 14.7 幾何深度學習的統一框架

Bronstein 等人提出的**幾何深度學習**（Geometric Deep Learning）用對稱群把主流架構統一為一張表——以「資料所在域的對稱群」為分類軸：

| 架構 | 域 | 對稱群 |
|------|-----|--------|
| MLP | 固定長度的向量 | 無 |
| CNN | 網格 | 平移群（+ 旋轉） |
| GNN | 圖 | 置換群 $S_n$ |
| Deep Sets | 集合 | 置換群 $S_n$ |
| 球面 CNN | 球面 | $SO(3)$ |
| 等變網路 | 3D 空間 | $E(3)$、 $SE(3)$ |

設計原則統一為：**在資料域的對稱群下保持等變**。這是群論對深度學習最深刻的貢獻之一。

### 14.8 權重空間的置換對稱

群論也解釋神經網路**參數本身**的對稱：隱藏層的神經元可任意重排而不改變網路函數。對一層 $n$ 個神經元，這給出一個 $S_n$ 作用在權重空間上——不同參數點其實是同一函數的「拷貝」（同一軌道，見第 9 節軌道—穩定子）。

這個對稱的後果：

- **損失地景**的大量等價極小值互為置換。
- **模式連通性（mode connectivity）**：消去置換後，獨立訓練的兩個模型常可用低損失路徑相連。
- **模型合併（Git Re-Basin 等）**：先用一個置換對齊兩個模型的神經元，再平均權重。效果看網路而定：夠寬的網路較好，並非總是有效（記憶）。

### 14.9 對稱與資料增強

資料增強（旋轉、翻轉、裁切）可視為對群 $G$ 的「軟性」對稱約束：用取樣逼近對群的平均，鼓勵模型近似不變。相較之下，等變架構是「硬性」把對稱寫死。兩者的取捨：

| 方式 | 對稱保證 | 成本 |
|------|---------|------|
| 資料增強 | 近似、需學習 | 訓練變慢，模型較大 |
| 等變架構 | 精確、內建 | 設計較難，受限於可用的群 |

### 14.10 動手驗證：等變到底準不準

拿一張隨機的 $16\times16$ 圖片和一個隨機的 $3\times3$ 濾波器，比較「先變換再算」與「先算再變換」（已驗證）：

![卷積、步幅、群卷積在平移與旋轉下的等變誤差](figures/group-equivariance.svg)

| 做法 | 相對誤差 | 原因 |
|------|:--------:|------|
| 卷積＋平移，邊界首尾相接 | 0 | 平移群精確地作用在網格上 |
| 卷積＋平移，邊界補零 | 0.39 | 邊界破壞對稱；圖越大影響越小 |
| 步幅 2＋平移 2 格 | 0 | 縮小後剛好平移 1 格 |
| 步幅 2＋平移 1 格 | 1.37 | 取樣到完全不同的格子，怎麼平移輸出都對不上 |
| 普通卷積＋旋轉 90° | 1.19 | 濾波器沒有跟著轉 |
| 四個方向的群卷積＋旋轉 90° | 0 | 旋轉只是把四個方向的輸出輪換 |

所以「CNN 平移等變」只在步幅的倍數、且忽略邊界時才精確成立。自注意力也驗證過：不加位置編碼與因果遮罩時，交換兩個 token，輸出就跟著交換；加上任何一個就不再成立。

---

### 小結

| 概念 | 群論語言 | AI 體現 |
|------|---------|---------|
| 類別不隨變換改變 | $G$-不變 | 影像分類、分子能量 |
| 輸出隨輸入同步變換 | $G$-等變 | 分割、偵測、力場 |
| 權重共享 | 群作用下的參數綁定 | CNN、G-CNN |
| 無序輸入 | 置換群 $S_n$ | GNN、Deep Sets、注意力 |
| 3D 對稱 | 李群 $SE(3)$、 $SO(3)$ | 分子、點雲、蛋白質 |
| 特徵型別 | 不可約表示 | steerable CNN、e3nn |
| 參數的等價 | 權重空間的 $S_n$ 作用 | 模式連通、模型合併 |

> 一句話：**把資料的對稱性寫進網路，是設計架構的一條主線**；另一條是用大量資料與增強讓模型自己學會，ViT 與 AlphaFold 3 走的就是這條。

---

## 15. 重要定理速查表

| 定理 | 敘述 |
|------|------|
| 拉格朗日 | $\lvert H\rvert$ 整除 $\lvert G\rvert$，且 $\lvert G\rvert  = [G:H]\lvert H\rvert$ |
| 柯西 | $p \mid \lvert G\rvert$ ⟹ 存在 $p$ 階元素 |
| 第一同構 | $G/\ker\varphi \cong \mathrm{im}\varphi$ |
| 凱萊 | 每個群嵌入某個 $S_n$ |
| 軌道—穩定子 | $\lvert \mathrm{Orb}(x)\rvert  = [G : G_x]$ |
| 類方程 | $\lvert G\rvert  = \lvert Z(G)\rvert  + \sum [G : C_G(x_i)]$ |
| Burnside 引理 | 軌道數 $= \frac{1}{\lvert G\rvert }\sum_g \lvert \mathrm{Fix}(g)\rvert$ |
| Sylow | 存在、共軛、 $n_p \equiv 1 \pmod p$ 且 $n_p \mid m$ |
| 交換群結構 | 有限生成交換群 $\cong \mathbb{Z}^r \times$ 有限個循環群 |
| $A_n$ 單 | $n \ge 5$ 時 $A_n$ 為單群 |
| Feit–Thompson | 奇數階群必可解 |
| Jordan–Hölder | 合成因子（至同構及排列）唯一 |

---

## 16. 練習題

### 基礎

1. 證明：若群 $G$ 中每個元素滿足 $x^2 = e$，則 $G$ 為交換群。
2. 證明： $H \le G$ 當且僅當 $H \neq \varnothing$ 且對所有 $a, b \in H$ 有 $ab^{-1} \in H$。
3. 列出 $\mathbb{Z}_{12}$ 的所有子群及所有生成元。
4. 計算置換 $(1\ 2\ 3)(3\ 4\ 5)$ 的輪換分解、階與奇偶性。

### 進階

5. 證明：指數為 2 的子群必為正規子群。
6. 證明： $A_4$ 沒有 6 階子群。
7. 使用第一同構定理證明： $\mathbb{C}^\times / S^1 \cong \mathbb{R}_{\gt0}$。
8. 使用 Sylow 定理證明：30 階群必有正規的 Sylow 子群。
9. 使用 Burnside 引理計算：用 3 種顏色為正方形四個頂點著色，允許旋轉，有多少種不同著色？（答案： $(81 + 3 + 9 + 3)/4 = 24$）

### 挑戰

10. 證明： $n \ge 5$ 時， $A_n$ 為單群（提示：先證明 $A_n$ 由 3-輪換生成，並證明任何含 3-輪換的正規子群即為 $A_n$）。
11. 證明：每個有限群 $G$ 的類方程可推出： $p$-群的中心非平凡。

---

## 17. 延伸閱讀

| 書名 | 作者 | 特色 |
|------|------|------|
| *Contemporary Abstract Algebra* | Joseph Gallian | 入門友善、例子豐富 |
| *Abstract Algebra* | Dummit & Foote | 經典大部頭，涵蓋群、環、域、模 |
| *Algebra* | Michael Artin | 以幾何與線性代數為出發點 |
| *A First Course in Abstract Algebra* | John Fraleigh | 循序漸進的大學教材 |
| *Algebra* | Serge Lang | 研究生等級、完整嚴謹 |
| *Visual Group Theory* | Nathan Carter | 以圖像和凱萊圖建立直覺 |
| *Groups and Symmetry* | M. A. Armstrong | 簡明、以對稱為主軸 |

---

## 18. 相關筆記與沒有涵蓋的內容

- [環、域、模](Ring-Field-Module.md)：兩個運算的結構，以及環作用在交換群上的模
- [伽羅瓦理論與五次方程](Galois-Theory.md)：用群判斷方程式能不能用根式解
- [代數統一範例](Algebra-Examples.md)：用 Z[√2] 與 Z12 把所有概念走一遍
- [群論與密碼學](Group-Theory-Cryptography.md)：離散對數、Pohlig–Hellman
- [量子演算法與後量子密碼](Quantum-Algorithms.md)：Shor 演算法
- [橢圓曲線加密](Elliptic-Curve-Cryptography.md)：另一種有限交換群
- [組合數學](Combinatorics.md)：排列組合與計數
- [調和分析](Harmonic-Analysis.md)：球諧函數與傅立葉變換
- [Transformer](Transformer.md)：注意力與位置編碼

沒有涵蓋：表示論的正式內容（特徵標、Schur 引理）、李群與李代數、有限單群分類與 Feit–Thompson 的證明、Sylow 定理的證明與圖解、等變網路的真實訓練比較。

---

*本文件為群論的概覽性整理，著重於核心概念與重要定理；部分深度定理（如有限單群分類、Feit–Thompson）僅陳述結論。*
