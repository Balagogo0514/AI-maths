# 向量微積分：梯度、散度、旋度

三個都是導數，只是問的問題不同：**梯度**問「往哪裡升得最快」，**散度**問「有沒有往外冒」，**旋度**問「會不會打轉」。它們是讀懂 [偏微分方程](PDE.md)、[流匹配](Flow-Matching.md) 與對抗訓練的共同語言。

> 標示說明：**已驗證**＝用 [`tools/basics/vector_calc.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/vector_calc.py) 直接計算過，不是證明；**搜尋**＝查過出處，但只讀到摘要；**記憶**與未標示的標準定理，沒有逐一查證。附了證明的地方會寫明。整理見 §11。

## 0. 超白話版本

1. 站在山坡上，**梯度**是一支箭頭，指向最陡的上坡，越長代表越陡。
2. 看一條河，每一點都有水流的箭頭，這叫**向量場**。
3. 在水裡放一個小圈，流出去比流進來多，**散度**就是正的，表示裡面有水源。
4. 在水裡放一個小水車，會轉就代表**旋度**不是 0。
5. 山坡的箭頭不會打轉：如果會，就能一路下坡又回到原點，這不可能。

| | 輸入 | 輸出 | 寫法 |
|---|---|---|---|
| **梯度** | 每點一個數（高度、溫度、損失） | 每點一支箭頭 | $\nabla f$ |
| **散度** | 每點一支箭頭（水流、速度） | 每點一個數 | $\nabla\cdot F$ |
| **旋度** | 每點一支箭頭 | 三維是箭頭，二維是一個數 | $\nabla\times F$ |

## 1. 梯度：最陡的上坡

$$
\nabla f=\Big(\frac{\partial f}{\partial x},\frac{\partial f}{\partial y},\dots\Big).
$$

**為什麼它指向最陡的方向。** 沿單位向量 $u$ 走一小步，高度的變化率是 $\nabla f\cdot u$（多變數的鏈式法則，見 [鏈式法則](Chain-Rule.md)）。內積等於長度相乘再乘上夾角的餘弦：

$$
\nabla f\cdot u=\lVert\nabla f\rVert\cos\theta\le\lVert\nabla f\rVert ,
$$

$\theta=0$ 時最大，也就是 $u$ 與梯度同方向，此時的變化率正好是梯度的長度。∎ 同一條式子還說：

- $\theta=180^\circ$ 下降最快，所以 [梯度下降](Gradient-Descent.md) 走 $-\nabla f$。
- $\theta=90^\circ$ 完全不變，所以**梯度和等高線垂直**。

**檢查**（已驗證）： $f=x^2+3y^2$ 在 $(1,2)$ 的梯度是 $(2,12)$，方向 80.54 度、長度 12.17。把每 0.01 度的方向都試過，上升最快的正是 80.54 度，速率 12.17。

![等高線與梯度箭頭：箭頭永遠垂直等高線，每圈高度差相同時，越密的地方箭頭越長](figures/vc-gradient.svg)

## 2. 散度：流出減流入

$$
\nabla\cdot F=\frac{\partial F_x}{\partial x}+\frac{\partial F_y}{\partial y}+\frac{\partial F_z}{\partial z}.
$$

**推導（二維）。** 在 $(x,y)$ 放一個寬 $a$、高 $b$ 的小方框。右邊流出約 $F_x(x+a,y)\thinspace b$，左邊流入約 $F_x(x,y)\thinspace b$，相減約是 $\frac{\partial F_x}{\partial x}ab$。上下兩邊同理得到 $\frac{\partial F_y}{\partial y}ab$。加起來除以面積 $ab$，再讓方框縮小，就是散度。∎（ $F$ 要有連續的一階導數。）

所以散度是「**每單位面積（或體積）淨流出多少**」。

## 3. 旋度：局部的旋轉

二維時是一個數，三維時是向量：

$$
\frac{\partial F_y}{\partial x}-\frac{\partial F_x}{\partial y},\qquad
\nabla\times F=\begin{pmatrix}\partial_yF_z-\partial_zF_y\cr\partial_zF_x-\partial_xF_z\cr\partial_xF_y-\partial_yF_x\end{pmatrix}.
$$

**推導（二維）。** 沿同一個小方框逆時針走一圈，累加「順著走的流速」。右邊往上走得到 $F_y(x+a,y)\thinspace b$，左邊往下走得到 $-F_y(x,y)\thinspace b$，合計約 $\frac{\partial F_y}{\partial x}ab$。下邊與上邊合計約 $-\frac{\partial F_x}{\partial y}ab$。除以面積就是旋度。∎

三維向量的方向是旋轉軸（右手定則）。物體以角速度 $\omega$ 旋轉時，速度場的旋度是 $2\omega$：取 $\omega=(1,2,3)$，算出 $(2,4,6)$（已驗證）。

**三個最值得記住的例子**（已驗證）：

| 向量場 | 樣子 | 散度 | 旋度 |
|---|---|:---:|:---:|
| $(x,y)$ | 從中心往外噴 | 2 | 0 |
| $(-y,x)$ | 繞圈 | 0 | 2 |
| $(y,0)$ | 平行直流，越上面越往右 | 0 | **−1** |

![往外噴、繞圈、直流三種向量場](figures/vc-three-fields.svg)

第三個最容易誤會：**水流走直線，旋度也可以不是 0**。水車上緣比下緣更被往右推，仍然會轉。反過來，整體在繞圈，旋度也可能是 0（見 §6）。旋度看的是局部。

## 4. 兩個一定是 0 的組合

$$
\nabla\times(\nabla f)=0,\qquad \nabla\cdot(\nabla\times F)=0 .
$$

**證明。** 第一式的第三個分量是 $\partial_x(\partial_yf)-\partial_y(\partial_xf)$，混合偏導數可以交換順序，所以是 0，其他分量相同。第二式展開是

$$
\partial_x(\partial_yF_z-\partial_zF_y)+\partial_y(\partial_zF_x-\partial_xF_z)+\partial_z(\partial_xF_y-\partial_yF_x),
$$

六項兩兩抵消。∎（ $f$、 $F$ 要有連續的二階導數。）各取一個較複雜的例子，數值結果都小於 $10^{-9}$（已驗證）。

白話是：**山坡不會打轉，漩渦不會冒水。**

還有一個組合不是 0，而且很重要：先取梯度、再取散度，就是 Laplacian， $\nabla\cdot(\nabla f)=\Delta f$，也就是 [和鄰居平均的差](PDE.md#13-laplacian-算子)。

## 5. 兩個定理：內部加總等於看邊界

| 定理 | 左邊：內部 | 右邊：邊界 |
|---|---|---|
| 微積分基本定理 | $\int_a^bf'(x)\thinspace dx$ | $f(b)-f(a)$ |
| **散度定理** | 所有散度的總和 | 穿出邊界的總流量 |
| **Stokes 定理**（平面上叫 Green 定理） | 所有旋度的總和 | 沿邊界繞一圈的總量 |

寫成式子：

$$
\int_V\nabla\cdot F\thinspace dV=\oint_{\partial V}F\cdot n\thinspace dA,\qquad
\int_S(\nabla\times F)\cdot n\thinspace dA=\oint_{\partial S}F\cdot dr .
$$

**為什麼成立（證明的想法）。** 把區域切成很多小方格。§2、§3 說每一格的散度、旋度，就是那一格邊界的流出量、環繞量除以面積。全部相加時，**相鄰兩格共用的邊，一格算流出、另一格算流入，剛好抵消**，只剩最外圈。嚴格證明還要處理彎曲的邊界與極限，這裡省略。

![小方格的環繞互相抵消，只剩最外圈](figures/vc-tiling.svg)

**檢查**（已驗證）： $F=(x^3-y,\ xy^2+x)$，圓心 $(1,0.5)$、半徑 1 的圓。

| | 沿邊界算 | 內部加總 |
|---|:---:|:---:|
| 散度定理 | 14.92 | 14.92 |
| Green 定理 | 7.854 | 7.854 |

## 6. 旋度是 0，就一定是某個山坡的梯度嗎

**區域沒有洞時，是；有洞時，不一定。** 經典反例是中間挖掉原點的漩渦：

$$
F=\frac{(-y,\ x)}{x^2+y^2}.
$$

除了原點，每一點的旋度都是 0。可是繞原點一圈，總量是 $2\pi\approx6.283$，不管半徑是 1 還是 3；不圍住原點的圈則是 0（已驗證）。如果它是某個高度的梯度，繞一圈應該回到同樣高度，總量必須是 0，矛盾。

![中心有洞的漩渦：圍住洞的圈總量是 2π，不圍住的是 0](figures/vc-hole.svg)

這和 [複變函數 §3](Complex-Analysis.md#3-複積分與-cauchy-積分定理) 裡 $1/z$ 繞原點一圈得到 $2\pi i$ 是同一件事。事實上， $f=u+iv$ 滿足 Cauchy–Riemann 方程，等於說向量場 $(u,-v)$ 的散度與旋度都是 0：散度是 $u_x-v_y$，旋度是 $-v_x-u_y$，兩者為 0 正是那兩條方程。

## 7. 任何流動都能拆成「冒」加「轉」

**Helmholtz 分解**（標準定理，這裡不證）：夠好的向量場可以寫成

$$
F=\underbrace{\nabla\phi}_ {\text{不打轉}}+\underbrace{G}_ {\text{不冒出，}\nabla\cdot G=0}.
$$

例如螺旋往外的 $(x-y,\ x+y)$，就是往外噴的 $(x,y)$ 加上繞圈的 $(-y,x)$。

![螺旋等於往外噴加上繞圈](figures/vc-decompose.svg)

在週期的格子上，用 [傅立葉變換](Harmonic-Analysis.md) 就能算：對每個頻率 $k$，把係數向量拆成**平行於** $k$ 與**垂直於** $k$ 兩部分，前者是梯度，後者散度為 0。隨機產生一個場來拆，梯度部分的旋度、剩下部分的散度、兩者的內積都是 0（相對誤差小於 $10^{-12}$，已驗證）。

### 7.1 最經典的應用：Maxwell 方程

Helmholtz 分解還有一個意思：一個在無窮遠處夠快變成 0 的場，**只要知道它的散度與旋度，就完全決定了**。電場 $E$ 與磁場 $B$ 各有一個散度、一個旋度，所以正好是**四條**方程：

| 方程 | 白話 | 名稱 |
|---|---|---|
| $\nabla\cdot E=\rho/\varepsilon_0$ | 電荷是電場的水源（正）與水槽（負） | Gauss 定律 |
| $\nabla\cdot B=0$ | 磁場沒有源頭，磁力線不會憑空開始 | 沒有單獨的磁極 |
| $\nabla\times E=-\frac{\partial B}{\partial t}$ | 磁場在變，電場就打轉 | Faraday 定律，發電機 |
| $\nabla\times B=\mu_0j+\mu_0\varepsilon_0\frac{\partial E}{\partial t}$ | 有電流，或電場在變，磁場就打轉 | Ampère–Maxwell 定律 |

$\rho$ 是電荷密度， $j$ 是電流密度， $\varepsilon_0$、 $\mu_0$ 是兩個可以量出來的常數。**散度說「誰在冒」，旋度說「誰讓它轉」**，這就是為什麼要分成兩個概念。

![四條方程：電荷往外冒、磁場沒有源頭、變化的磁場讓電場打轉、電流讓磁場打轉](figures/vc-maxwell-four.svg)

用 §5 的兩個定理，每一條都能換成「看邊界」的說法，例如第一條變成：**穿出任何封閉曲面的電場總量，等於裡面的電荷除以** $\varepsilon_0$。

### 7.2 兩個不動的例子，前面都出現過

**一個點電荷。** 電場往外噴，大小是 $1/r^2$。為什麼偏偏是平方？因為三維中往外的場 $\hat r/r^n$ 的散度是

$$
\nabla\cdot\frac{\hat r}{r^n}=\frac1{r^2}\frac{d}{dr}\big(r^2\cdot r^{-n}\big)=\frac{2-n}{r^{n+1}}.
$$

中間那一步是把 §2 的小方框換成一層薄球殼：半徑 $r$ 的球面流出 $4\pi r^2\cdot r^{-n}$，相鄰兩層相減，再除以薄殼的體積（其他方向也有分量時的完整公式見 [§8.1](#81-換座標極座標圓柱座標球座標)）。**只有 $n=2$ 時，電荷以外的地方完全不冒**。∎ **已驗證**：穿出球面的總量在 $n=2$ 時，半徑 1、半徑 3、球心偏一點都是 $4\pi\approx12.57$，沒包住電荷就是 0；改成 $n=3$，半徑 1 是 12.57，半徑 3 只剩 4.19。

**一條長直導線。** 磁場繞著導線打轉，大小是 $\frac{\mu_0I}{2\pi s}$， $s$ 是到導線的距離， $I$ 是總電流。它正是 §6 的**有洞漩渦**：導線以外每一點的旋度都是 0，但繞導線一圈的總量是 $\mu_0I$。那個「洞」就是電流所在的地方。

### 7.3 Maxwell 補上的那一項

最後一條的 $\mu_0\varepsilon_0\frac{\partial E}{\partial t}$ 是 Maxwell 加的。沒有它，方程會自相矛盾。

**證明。** 假設只有 $\nabla\times B=\mu_0j$。兩邊取散度，左邊由 §4 一定是 0，所以 $\nabla\cdot j=0$：電流永遠不能在任何地方堆積。但電荷不會消失，遵守 §9.3 的連續性方程 $\frac{\partial\rho}{\partial t}=-\nabla\cdot j$，於是電荷密度永遠不能改變，連替電容器充電都不行。補上那一項後，

$$
\nabla\cdot\Big(j+\varepsilon_0\frac{\partial E}{\partial t}\Big)=\nabla\cdot j+\frac{\partial\rho}{\partial t}=0,
$$

用到第一條 $\nabla\cdot E=\rho/\varepsilon_0$，剛好處處成立。∎

用電容器看更直接。導線外繞一圈的磁場總量，可以用**任何以這一圈為邊界的面**來算。面切過導線，有電流；面鼓起來從兩片極板中間穿過，沒有電流。兩個答案必須相同，所以中間增強的電場也得算一份。

![同一圈，兩個面：平的面切過導線，鼓起的面穿過極板之間](figures/vc-maxwell-capacitor.svg)

這個錯誤是**靠「旋度的散度一定是 0」抓出來的**，不必做任何實驗。

### 7.4 光就這樣跑出來

真空中沒有電荷、沒有電流，但兩個場可以互相產生：磁場變，電場就轉；電場變，磁場就轉。

**推導。** 有一個恆等式 $\nabla\times(\nabla\times E)=\nabla(\nabla\cdot E)-\Delta E$（逐項展開即可，第一分量是 $\partial_x(\partial_xE_x+\partial_yE_y+\partial_zE_z)-\Delta E_x$）。真空中 $\nabla\cdot E=0$，所以左邊等於 $-\Delta E$。另一方面，第三條兩邊取旋度，再代入第四條：

$$
\nabla\times(\nabla\times E)=-\frac{\partial}{\partial t}(\nabla\times B)=-\mu_0\varepsilon_0\frac{\partial^2E}{\partial t^2}.
$$

合起來就是 [波方程](PDE.md#22-波方程wave-equation)：

$$
\frac{\partial^2E}{\partial t^2}=c^2\Delta E,\qquad c=\frac1{\sqrt{\mu_0\varepsilon_0}}.\qquad∎
$$

磁場同理。代入現在的常數值（搜尋：[NIST 2022](https://physics.nist.gov/cuu/pdf/wallet_2022.pdf)）得每秒 299,792,458 公尺，就是光速（已驗證）。但今天這樣算**不能當成證據**，因為光速是定義值， $\varepsilon_0$ 反而是由它推出來的。在 Maxwell 的年代，這兩個常數來自電與磁的實驗，和光無關；算出來的波速接近當時量到的光速，Maxwell 於是在 1865 年的論文中認為，光就是電磁的擾動（搜尋：[論文介紹](https://en.wikipedia.org/wiki/A_Dynamical_Theory_of_the_Electromagnetic_Field)）。

**波長什麼樣子。** 取 $c=1$，最簡單的解是

$$
E=(0,\cos(x-t),0),\qquad B=(0,0,\cos(x-t)),
$$

四條方程都滿足（已驗證，也可以直接手算）。電場、磁場、前進方向**兩兩垂直**。電場不能沿著前進方向擺動，原因又是散度：只隨 $x$ 改變的波，若 $E_x$ 也在變， $\nabla\cdot E=\frac{\partial E_x}{\partial x}$ 就不是 0。

![電磁波：電場上下擺動，磁場前後擺動，兩者都和前進方向垂直](figures/vc-maxwell-wave.svg)

### 7.5 兩個一定是 0 的組合，在電腦與 AI 裡的用途

**一、只要開頭對，就一直對。** 對第三條取散度： $\frac{\partial}{\partial t}(\nabla\cdot B)=-\nabla\cdot(\nabla\times E)=0$。所以 $\nabla\cdot B=0$ 只要一開始成立，就永遠成立。∎ 好的數值方法會讓格子上也有這個性質：Yee 1966 年的格子把磁場放在方塊的面上、電場放在邊上（搜尋：[介紹](https://en.wikipedia.org/wiki/Finite-difference_time-domain_method)），§5「相鄰互相抵消」在格子上就精確成立。**已驗證**：24×24×24 的格子走 400 步，散度的相對大小仍小於 $10^{-14}$，隨便產生的場則是 2.4；另外模擬一個脈衝，300 個時間單位正好走 300 格。

**二、讓模型「不可能犯錯」。** 想用神經網路表示磁場或不可壓縮的水流，散度必須是 0。有兩種做法：

| 做法 | 散度 | 代價 |
|---|---|---|
| 直接輸出場，另外加懲罰項 | 變小，但不是 0 | 要調懲罰的權重（[PINN](PDE.md#62-physics-informed-neural-networkspinn) 的典型做法） |
| 輸出 $A$，再取 $B=\nabla\times A$ | **自動是 0** | 多一次微分 |

**已驗證**（隨機的函數，沒有訓練）：直接輸出的散度約 4.8；先輸出 $A$ 再取旋度，小於 $10^{-9}$，只剩數值微分的誤差。2022 年的 Neural Conservation Laws 把同樣的想法推到任何維度，用反對稱矩陣讓網路自動滿足 §9.3 的連續性方程（搜尋：[Richter-Powell 等人](https://arxiv.org/abs/2210.01741)）。

**三、多出來的自由。** 把 $A$ 換成 $A+\nabla\lambda$， $B$ 完全不變，因為梯度的旋度是 0。∎ 同一個物理狀態有很多種寫法，這叫**規範自由**。神經網路也有類似的多餘：ReLU 網路的一層放大兩倍、下一層縮小一半，輸出不變（類比，不是同一個定理）。

**四、為什麼剛好是電加磁。** §8 會看到四維的反對稱矩陣有 6 個獨立的數。相對論把時間當成第四維， $E$ 的 3 個與 $B$ 的 3 個，正好填滿那 6 格（寫法見 [§8.3](#83-微分形式三者其實是同一個運算)）。所以兩者其實是同一個東西的不同側面。

## 8. 用雅可比矩陣一次看懂

向量場所有的偏導數，排成 [雅可比矩陣](Matrix-Jacobian.md) $J$，其中 $J_{ij}=\partial F_i/\partial x_j$。任何方陣都能拆成對稱加反對稱：

$$
J=\underbrace{\tfrac12(J+J^\top)}_ {\text{伸縮}}+\underbrace{\tfrac12(J-J^\top)}_ {\text{旋轉}}.
$$

| 量 | 在 $J$ 裡 | 高維能用嗎 |
|---|---|---|
| 散度 | 對角線的和（跡） | 能，任何維度 |
| 旋度 | 反對稱部分 $J-J^\top$ | 能，但不再是向量 |

$n$ 維的反對稱矩陣有 $n(n-1)/2$ 個獨立的數。**只有 $n=3$ 時剛好是 3 個**，才能排成一個向量；二維是 1 個，所以旋度是一個數；四維有 6 個，就只能用矩陣表示（電磁場正是這樣，見 §7.5）。

如果 $F=\nabla f$，那 $J$ 就是 Hessian，必定對稱，旋度自然是 0。

### 8.1 換座標：極座標、圓柱座標、球座標

東西是圓的時候，用半徑和角度描述最省事。但公式會變，原因只有一個：**角度走一小步，實際走多遠要看你在哪裡**。

這裡的球座標採物理的寫法： $r$ 是到原點的距離， $\theta$ 是從北極往下量的角度， $\varphi$ 是經度：

$$
x=r\sin\theta\cos\varphi,\qquad y=r\sin\theta\sin\varphi,\qquad z=r\cos\theta .
$$

很多數學課本把 $\theta$、 $\varphi$ **對調**（搜尋：[ISO 與數學慣例的比較](https://personal.math.ubc.ca/~CLP/CLP4/clp_4_vc/ap_ISO.html)），抄公式前一定要先看定義。

**放大倍率。** 座標走 1 小步，實際距離是座標變化乘上倍率 $h$：

| 座標 | 三個方向 | 倍率 $h_1,h_2,h_3$ | 小格子的體積 |
|---|---|---|---|
| 平面極座標 | $r,\theta$ | $1,\ r$ | $r\thinspace dr\thinspace d\theta$（面積） |
| 圓柱座標 | $s,\varphi,z$ | $1,\ s,\ 1$ | $s\thinspace ds\thinspace d\varphi\thinspace dz$ |
| 球座標 | $r,\theta,\varphi$ | $1,\ r,\ r\sin\theta$ | $r^2\sin\theta\thinspace dr\thinspace d\theta\thinspace d\varphi$ |

球座標最後一個倍率是 $r\sin\theta$，因為緯線圈的半徑只有 $r\sin\theta$，越靠近極點越小。體積就是三個倍率相乘，也就是 [雅可比行列式](Matrix-Jacobian.md#3-例子極座標)。

![極座標與球座標的小格子：每一邊的實際長度是座標變化乘上放大倍率](figures/vc-coords.svg)

**只要記一組公式。** 三個方向互相垂直時（ $F_1,F_2,F_3$ 是沿三個單位向量的分量， $\partial_i$ 是對第 $i$ 個座標微分）：

$$
\nabla f=\Big(\frac{\partial_1f}{h_1},\ \frac{\partial_2f}{h_2},\ \frac{\partial_3f}{h_3}\Big),
$$

$$
\nabla\cdot F=\frac{1}{h_1h_2h_3}\Big[\partial_1(h_2h_3F_1)+\partial_2(h_3h_1F_2)+\partial_3(h_1h_2F_3)\Big],
$$

$$
(\nabla\times F)_1=\frac{1}{h_2h_3}\Big[\partial_2(h_3F_3)-\partial_3(h_2F_2)\Big],\quad\text{另外兩個分量照 }1\to2\to3\to1\text{ 輪換。}
$$

**推導。** 和 §2、§3 的小方框完全一樣，只是邊長不再固定。

- **梯度**是「每走 1 單位實際距離，升高多少」，所以除以 $h$。
- **散度**：穿出第一對面的流量，是流速乘面積 $F_1\cdot h_2h_3$。外側的面可能比內側大，所以**面積要一起微分**；最後除以體積 $h_1h_2h_3$。
- **旋度**：沿邊走的總量，是流速乘邊長 $F_3\cdot h_3$，邊長一起微分，再除以小面積 $h_2h_3$。∎

代入倍率，球座標就是

$$
\nabla f=\Big(\partial_rf,\ \frac1r\partial_\theta f,\ \frac1{r\sin\theta}\partial_\varphi f\Big),
$$

$$
\nabla\cdot F=\frac1{r^2}\partial_r(r^2F_r)+\frac1{r\sin\theta}\partial_\theta(\sin\theta\thinspace F_\theta)+\frac1{r\sin\theta}\partial_\varphi F_\varphi,
$$

$$
\nabla\times F=\begin{pmatrix}\frac1{r\sin\theta}\big[\partial_\theta(\sin\theta\thinspace F_\varphi)-\partial_\varphi F_\theta\big]\cr\frac1r\big[\frac1{\sin\theta}\partial_\varphi F_r-\partial_r(rF_\varphi)\big]\cr\frac1r\big[\partial_r(rF_\theta)-\partial_\theta F_r\big]\end{pmatrix},
$$

$$
\Delta f=\frac1{r^2}\partial_r(r^2\partial_rf)+\frac1{r^2\sin\theta}\partial_\theta(\sin\theta\thinspace\partial_\theta f)+\frac1{r^2\sin^2\theta}\partial_\varphi^2f .
$$

平面極座標比較短：

$$
\nabla\cdot F=\frac1r\partial_r(rF_r)+\frac1r\partial_\theta F_\theta,\qquad
\text{旋度}=\frac1r\partial_r(rF_\theta)-\frac1r\partial_\theta F_r,\qquad
\Delta f=\frac1r\partial_r(r\thinspace\partial_rf)+\frac1{r^2}\partial_\theta^2f .
$$

圓柱座標就是把極座標的 $(r,\theta)$ 改寫成 $(s,\varphi)$，散度再加 $\partial_zF_z$，Laplacian 再加 $\partial_z^2f$；旋度則要用上面的一般公式。

**檢查**（已驗證）：隨便取一個函數和一個向量場，在 50 個隨機點上，用球座標與圓柱座標的公式算梯度、散度、旋度、Laplacian，和直角座標的結果相差都小於 $10^{-5}$，只剩數值微分的誤差。

**用它重看前面的例子**：

| 場 | 在圓的座標裡 | 一眼看出 |
|---|---|---|
| 往外噴 $(x,y,z)$ | $F_r=r$ | 散度 $\frac1{r^2}\partial_r(r^3)=3$ |
| 點電荷（§7.2） | $F_r=1/r^2$ | $r^2F_r$ 是常數，所以散度是 0 |
| 整體旋轉（§3 的繞圈） | $F_\theta=r$ | 旋度 $\frac1r\partial_r(r^2)=2$ |
| 有洞的漩渦（§6） | $F_\theta=1/r$ | $rF_\theta$ 是常數，所以旋度是 0 |

點電荷與有洞的漩渦原來是同一個道理：強度變弱的速度，剛好抵消面積或周長變大的速度。中心 $r=0$ 除外，那裡公式不適用。

**最常犯的錯**是把倍率放在微分外面，寫成 $\partial_rF_r+\frac1r\partial_\theta F_\theta+\cdots$。對 $(x,y,z)$ 會算出 1，正確答案是 3（已驗證）。

### 8.2 放大倍率在 AI 裡

**一、在球面上均勻取點。** 需要隨機方向或隨機旋轉時，常見的錯是讓 $\theta$ 在 0 到 180 度之間均勻抽。面積的倍率是 $\sin\theta$，所以這樣兩極會擠在一起。正確做法是讓 $\cos\theta$ 在 $-1$ 到 $1$ 之間均勻，因為 $\sin\theta\thinspace d\theta=-d(\cos\theta)$。離兩極 30 度以內的點（已驗證）：

| 做法 | 比例 |
|---|:---:|
| $\cos\theta$ 均勻（正確， $1-\cos30^\circ$） | 13.4% |
| $\theta$ 均勻（錯誤） | 33.3% |

![兩種取點方式：θ 均勻時兩極擁擠，cosθ 均勻時到處一樣密](figures/vc-sphere-sampling.svg)

更省事、任何維度都能用的辦法：抽一個標準高斯向量，再除以它的長度。高斯的密度只和長度有關，所以每個方向機會相同。

**二、全球天氣模型。** 資料放在經緯格上，緯度 60 度以上（到兩極）占了 $1/3$ 的格子，實際面積只有 13.4%，和上面是同一個數字。所以誤差要乘上格子的面積：GraphCast 的損失就用格子面積加權（搜尋：[論文](https://arxiv.org/abs/2212.12794)），否則模型會過度在意兩極。

**三、高維空間。** $n$ 維球面的面積正比於 $r^{n-1}$。照上面散度的推導，只和半徑有關的函數滿足

$$
\Delta f=\frac{1}{r^{n-1}}\frac{d}{dr}\Big(r^{n-1}\frac{df}{dr}\Big)=f''+\frac{n-1}{r}f' .
$$

例如 $r^2$ 的 Laplacian 是 $2n$（5 維時是 10，已驗證）。同一個倍率也解釋了高斯的薄殼：樣本半徑的密度正比於 $r^{n-1}e^{-r^2/2}$，取對數微分得 $\frac{n-1}{r}-r=0$，最可能的半徑是 $\sqrt{n-1}$。100 維時是 9.95（已驗證），和 [高斯過程 §1.2](Gaussian-Process.md#12-維度高時直覺會失靈) 的抽樣結果吻合。∎

### 8.3 微分形式：三者其實是同一個運算

梯度、散度、旋度看起來是三種東西。換個角度就會合而為一：**先問這個量是要沿著什麼加總的**。

| 名稱 | 用來量什麼 | 三維的寫法 | 對應的場 |
|---|---|---|---|
| 0-形式 | 一個**點** | $f$ | 高度、溫度 |
| 1-形式 | 一條**線** | $P\thinspace dx+Q\thinspace dy+R\thinspace dz$ | 沿線累加的場 |
| 2-形式 | 一塊**面** | $P\thinspace dy\wedge dz+Q\thinspace dz\wedge dx+R\thinspace dx\wedge dy$ | 穿過面的流量 |
| 3-形式 | 一塊**體** | $\rho\thinspace dx\wedge dy\wedge dz$ | 密度 |

$\wedge$ 讀作「楔積」， $dx\wedge dy$ 量的是**有方向的小面積**。規則只有一條：交換順序就變號，

$$
dx\wedge dy=-dy\wedge dx,\qquad\text{所以}\quad dx\wedge dx=0 .
$$

這和行列式一樣：兩邊互換會變號，兩邊相同面積就是 0。

**唯一的運算叫外微分** $d$。函數照平常的方式微分，其餘的往後乘：

$$
df=\frac{\partial f}{\partial x}dx+\frac{\partial f}{\partial y}dy+\frac{\partial f}{\partial z}dz,\qquad d(f\thinspace dx)=df\wedge dx,\qquad d(f\thinspace dx\wedge dy)=df\wedge dx\wedge dy .
$$

**推導：它自動變成三種運算。**

- **作用在 0-形式**： $df$ 的三個係數就是梯度。
- **作用在 1-形式**（先看平面）：

$$
d(P\thinspace dx+Q\thinspace dy)=\frac{\partial P}{\partial y}dy\wedge dx+\frac{\partial Q}{\partial x}dx\wedge dy=\Big(\frac{\partial Q}{\partial x}-\frac{\partial P}{\partial y}\Big)dx\wedge dy .
$$

  括號裡就是旋度。§3 那個不好記的負號，來自 $dy\wedge dx=-dx\wedge dy$。三維時同樣展開，得到旋度的三個分量。

- **作用在 2-形式**：每一項只有一個方向活下來，例如 $dP\wedge dy\wedge dz=\frac{\partial P}{\partial x}dx\wedge dy\wedge dz$。加起來是

$$
\Big(\frac{\partial P}{\partial x}+\frac{\partial Q}{\partial y}+\frac{\partial R}{\partial z}\Big)dx\wedge dy\wedge dz ,
$$

  就是散度。∎

![點、線、面、體排成一列，梯度、旋度、散度都是往右走一步的 d](figures/vc-forms-chain.svg)

**兩個恆為 0 的組合變成一條**： $d(df)=0$，任何一種形式連做兩次都是 0。

**證明。** 做兩次會出現 $\sum_{i,j}\frac{\partial^2f}{\partial x_i\partial x_j}dx_i\wedge dx_j$。交換 $i,j$ 時，二階導數不變，楔積變號，所以兩兩抵消。∎ 這一行同時證明了 §4 的兩條恆等式。

**§5 的定理也變成一條**，叫一般的 Stokes 定理（標準定理，這裡不證）：

$$
\int_M d\omega=\int_{\partial M}\omega .
$$

意思是「內部的變化加總，等於邊界上的值」， $\partial M$ 是 $M$ 的邊界。

| $\omega$ | $M$ | 得到 |
|---|---|---|
| 0-形式 | 一段區間 | 微積分基本定理 |
| 1-形式 | 一塊面 | Green 定理、Stokes 定理 |
| 2-形式 | 一塊體 | 散度定理 |

它還說明了**為什麼** $d$ 做兩次是 0：邊界本身沒有邊界。一塊面的邊界是一圈線，一圈線沒有端點；四面體的四個面，每條邊都被相鄰兩個面以相反方向各走一次。

![四面體攤開：每條邊被兩個面以相反方向各走一次，全部抵消](figures/vc-forms-boundary.svg)

**在電腦上，** $d$ **就是只有** $0,\pm1$ **的矩陣。** 函數放在點上，每條邊取「終點減起點」；向量場放在邊上，每一格取「繞一圈的總和」。這兩個矩陣相乘**精確**等於 0，沒有誤差（已驗證）。§7.5 的 Yee 格子就是這樣設計的。

**順便可以數洞。** §6 說有洞時，旋度為 0 不一定是梯度。在 8×8 的格子上算「旋度為 0、但不是梯度」的獨立場有幾個（已驗證）：

| 挖掉幾格（互不相鄰） | 0 | 1 | 3 |
|---|:---:|:---:|:---:|
| 個數 | 0 | 1 | 3 |

**有幾個洞，就多出幾個。** 只靠微分就能知道形狀有幾個洞，這是 de Rham 理論的起點（記憶）。

**放大倍率藏在哪裡。** $d$ 完全不需要知道長度，換座標時直接代入就好：由 $x=r\cos\theta$、 $y=r\sin\theta$，

$$
dx\wedge dy=(\cos\theta\thinspace dr-r\sin\theta\thinspace d\theta)\wedge(\sin\theta\thinspace dr+r\cos\theta\thinspace d\theta)=r\thinspace dr\wedge d\theta .
$$

面積的 $r$ 自己跑出來了。需要長度的，只有「把箭頭換成形式」這一步。例如在 §8.1 的座標裡，流量是 $F_1h_2h_3\thinspace dq_2\wedge dq_3+\cdots$（流速乘實際面積）， $d$ 之後是 $\partial_1(h_2h_3F_1)+\cdots$，再除以體積 $h_1h_2h_3$，就是那裡的散度公式。∎

**四維也沒問題。** 旋度只有三維是向量，但 $d$ 在任何維度都能用。把時間也當成座標，電磁場合成一個 2-形式 $F=B+E\wedge dt$，則

$$
dF=(\nabla\cdot B)\thinspace dx\wedge dy\wedge dz+\Big(\nabla\times E+\frac{\partial B}{\partial t}\Big)\wedge dt ,
$$

其中後面括號看成 2-形式。所以 §7.1 的第二、第三條合起來就是 $dF=0$（用隨意取的位能檢查，四個分量都是 0，已驗證）。另外兩條也能合成一條，但需要用到長度（記憶）。

### 8.4 微分形式在 AI 裡

**一、反向傳播算的其實是微分，不是梯度。** 微分 $df$ 只說「往某方向走一小步， $f$ 變多少」，不需要尺。**梯度是一支箭頭，要先決定怎麼量長度，才知道哪個方向「最陡」。** 例如把某個輸入的單位由公尺改成公分，數字 $u=100x$，則 $\frac{\partial f}{\partial u}=\frac1{100}\frac{\partial f}{\partial x}$；走一步 $\Delta u=-\eta\frac{\partial f}{\partial u}$，換回公尺是

$$
\Delta x=\frac{\Delta u}{100}=-\frac{\eta}{10000}\frac{\partial f}{\partial x} .
$$

同一個問題、同樣的學習率，只換單位，步伐就差一萬倍。∎ 所以輸入要先標準化；Adam 這類方法各方向自己調步長，也是在處理同樣的問題。**自然梯度**則是直接選一把有意義的尺（用機率分布的差異量長度），見 [黎曼幾何 §8.5](Riemannian-Geometry.md#85-三種曲率和機器學習的關係)。

**二、機率密度是最高次的形式。** 真正不變的是「密度乘小體積」 $p\thinspace dx_1\wedge\cdots\wedge dx_n$。換變數時代入，自動多出 [雅可比行列式](Matrix-Jacobian.md)，這就是正規化流（normalizing flow）的公式。

**三、排名能不能成立。** 讓模型兩兩比較，把「贏多少」寫在邊上。能用一個分數解釋的部分，是**梯度**；A 勝 B、B 勝 C、C 又勝 A 的循環，是**旋度**。例如 A 贏 B 3 分、B 贏 C 2 分，但 A 只贏 C 2 分（已驗證）：

| 比較 | 實際差距 | 分數能解釋的 | 剩下的循環 |
|---|:---:|:---:|:---:|
| A 對 B | 3 | 2 | 1 |
| B 對 C | 2 | 1 | 1 |
| A 對 C | 2 | 3 | −1 |

最好的分數是 A $=5/3$、B $=-1/3$、C $=-4/3$（最小平方）。兩部分互相垂直，循環占平方和的 $3/17\approx17.6\text{%}$，**再怎麼調分數都消不掉**。

![三個模型的比較結果，拆成分數能解釋的部分與繞圈的部分](figures/vc-forms-ranking.svg)

Jiang、Lim、Yao、Ye 2011 年用這個方法判斷一份資料適不適合排成一個總名次（搜尋：[論文](https://arxiv.org/abs/0811.1067)）。所以用單一分數做的模型排行榜（例如 Elo），看不出循環；循環占比高時，名次本身就不太有意義。

**四、保證守恆。** §7.5 的 Neural Conservation Laws，正是用「 $d$ 做兩次是 0」在任何維度造出散度為 0 的場。

## 9. 在 AI 裡

### 9.1 訓練：損失的梯度場不打轉

一般訓練只有一個損失 $L$，沿 $-\nabla L$ 走，連續時間下 $L$ 只會下降： $\frac{dL}{dt}=-\lVert\nabla L\rVert^2\le0$，所以不可能繞回原處。（步長太大或有隨機雜訊時，這個保證就不成立。）

### 9.2 對抗訓練：會打轉

兩方搶同一個目標時就不同了。取最簡單的 $\min_x\max_y\ xy$： $x$ 沿 $-y$ 走， $y$ 沿 $+x$ 走，合起來是 $(-y,x)$，正是 §3 的**繞圈場**。旋度是 2，所以它**不是任何函數的梯度**，沒有「下坡」可走。

用步長 $h$ 直接更新，距離的平方每步乘上 $1+h^2$，必定越走越遠。改成「先試走一步，用那裡的方向來更新」（extragradient），則乘上 $(1-h^2)^2+h^2=1-h^2+h^4$，在 $0\lt h\lt1$ 時小於 1，會收斂。

**證明。** 令 $S$ 是轉 90 度的矩陣， $S^2=-I$，而且 $Sz$ 與 $z$ 垂直、等長。直接更新是 $z+hSz$，長度平方是 $(1+h^2)\lVert z\rVert^2$。先試走一步是 $z+hS(z+hSz)=(1-h^2)z+hSz$，長度平方是 $\big((1-h^2)^2+h^2\big)\lVert z\rVert^2$。∎

從距離 1 出發， $h=0.1$ 走 100 步（已驗證）：

| 做法 | 最後的距離 |
|---|:---:|
| 直接更新 | 1.645 |
| 先試走一步 | 0.608 |

![直接更新會螺旋往外，先試走一步則螺旋往內](figures/vc-game.svg)

GAN 就屬於這種情況，見賽局理論的 [§10.1 GAN](Game-Theory.md#101-gan二人零和賽局) 與 [§10.2 繞圈的例子](Game-Theory.md#102-多智能體強化學習marl)。Balduzzi 等人（ICML 2018，[摘要](https://proceedings.mlr.press/v80/balduzzi18a.html)，搜尋）把賽局的這種矩陣拆成對稱與反對稱兩部分：前者對應可以用梯度下降的「位能賽局」，後者對應遵守守恆律的「Hamiltonian 賽局」，並據此提出調整方向的方法。這就是 §8 的拆法。上面只是最簡單的例子，真實的 GAN 還有其他困難。

### 9.3 生成模型：散度管機率的進出

一群點以速度 $v$ 移動時，密度 $p$ 遵守連續性方程

$$
\frac{\partial p}{\partial t}=-\nabla\cdot(v\thinspace p),
$$

意思是「某處機率流出多少，密度就少多少」，也就是 §2 的定義。這是流匹配與擴散模型的共同基礎，推導見 [偏微分方程 §6.1](PDE.md#61-擴散模型diffusion-models)。

如果跟著一個點走，密度的變化更簡單： $\frac{d}{dt}\log p=-\nabla\cdot v$。**周圍在散開，密度就下降。**（證明：展開得 $\partial_tp=-v\cdot\nabla p-p\thinspace\nabla\cdot v$，把 $v\cdot\nabla p$ 移到左邊，正是跟著點走的變化率，再除以 $p$。∎）

### 9.4 高維的散度怎麼算

散度是 $J$ 的跡。圖片有幾十萬維，逐一求對角線要做幾十萬次自動微分。常用的辦法是**隨機估計**：取 $\pm1$ 的隨機向量 $v$，則

$$
E[v^\top Jv]=\sum_{i,j}J_{ij}E[v_iv_j]=\sum_iJ_{ii}=\mathrm{tr}\thinspace J .
$$

∎（因為 $i\ne j$ 時 $E[v_iv_j]=0$， $v_i^2=1$。）每次只要一次「 $J$ 乘向量」。用 200 維的隨機矩陣測試，正確值是 201（已驗證）：

| 抽幾次 | 1 | 10 | 100 |
|---|:---:|:---:|:---:|
| 平均 | 201 | 201 | 201 |
| 標準差 | 14 | 4.5 | 1.4 |

平均正確，誤差按「次數的平方根」縮小。這叫 Hutchinson 估計，FFJORD（[Grathwohl et al., 2018](https://arxiv.org/abs/1810.01367)，搜尋）用它來計算連續流模型的機率。

## 10. 容易弄錯的地方

| 說法 | 正確的是 |
|---|---|
| 梯度是純量 | 梯度是向量；散度才是純量 |
| 看起來在繞圈，旋度就不是 0 | 不一定，見 §6 |
| 流線是直的，旋度就是 0 | 不一定，見 §3 的直流 |
| 散度為 0 就是沒有流動 | 只代表流入等於流出 |
| KL 散度就是這種散度 | 無關。那是兩個機率分布的差異，見 [資訊論](Information-Theory.md) |
| 旋度為 0 就一定有位能 | 區域有洞時不一定 |
| 磁場從北極流出，所以那裡散度是正的 | 磁力線在磁鐵內部接回來，散度處處是 0 |
| 球座標的散度就是三個偏導數相加 | 面積與邊長也會變，要乘上倍率再微分，見 §8.1 |
| 梯度和微分 $df$ 是同一件事 | $df$ 不需要尺，梯度需要，換單位方向就會變，見 §8.4 |
| 沒有電流就沒有磁場 | 變化的電場也會產生磁場，見 §7.3 |

## 11. 小結、標註與相關筆記

一句話：**梯度把高度變成箭頭，散度量箭頭往外冒多少，旋度量箭頭打轉多少；三者都藏在同一個雅可比矩陣裡，也都是同一個外微分。**

**這裡有證明或推導：** 梯度是最陡方向、散度與旋度的小方框推導、兩個恆為 0 的組合、有洞的反例、對抗更新的發散與收斂、密度沿路徑的變化、跡的隨機估計、平方反比的散度、換座標的公式、球面均勻取點、高維的徑向公式、外微分變成三種運算、外微分兩次為 0、換單位對梯度下降的影響、Maxwell 補上的那一項、由四條方程推出波方程、磁場散度保持為 0。

**已驗證（直接計算，不是證明）：** 各節標明的數字。

**搜尋（只讀摘要）：** 球座標的符號慣例、GraphCast 的面積加權、用 Hodge 分解做排名、賽局的拆解、FFJORD、Maxwell 的歷史、物理常數、Yee 格子、Neural Conservation Laws。

**記憶：** Helmholtz 分解的一般定理（包括散度與旋度決定整個場）、沒有洞時旋度為 0 就是梯度場、四條方程本身與長直導線的磁場、另外兩條 Maxwell 方程的相對論寫法、de Rham 理論。四條方程是由實驗歸納的物理定律，不是數學上可以證明的定理。

**沒有涵蓋：** 散度定理與 Stokes 定理的嚴格證明、三個方向不垂直的座標、球面諧函數、曲面積分的計算技巧、一般 Stokes 定理與 de Rham 定理的證明、彎曲空間上的微分形式與 Hodge 星號、電磁學的其餘部分（物質中的方程、能量與輻射、作用在電荷上的力）、擴散模型學到的 score 是否真的沒有旋度。

**相關筆記**：[雅可比矩陣](Matrix-Jacobian.md)、[偏微分方程](PDE.md)、[梯度下降](Gradient-Descent.md)、[流匹配](Flow-Matching.md)、[擴散模型](Diffusion-Model.md)、[賽局理論](Game-Theory.md)（GAN 的繞圈）、[複變函數](Complex-Analysis.md)（Cauchy–Riemann）、[調和分析](Harmonic-Analysis.md)（傅立葉）、[波茲曼方程](Boltzmann-Equation.md)（流體）。
