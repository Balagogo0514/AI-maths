# Laplace 變換（Laplace Transform）

Laplace 變換把時間函數 $f(t)$ 變成複數變數 $s$ 的函數 $F(s)$。它和 Fourier 變換是近親：Fourier 變換只看虛軸 $s=i\omega$，Laplace 變換把整個複平面都用上，所以能處理指數增長的函數，也能把微分方程變成代數方程，初始條件直接進入計算。

> 標示「（已驗證）」者，是我用程式算過的數值結果（浮點近似，只檢查具體例子，不是證明）；「記憶」為依印象整理、尚未核對；「沒有涵蓋」列出本文沒做的事。

---

## 目錄

1. [超白話版](#0-超白話版)
2. [定義與兩個變換的關係](#1-定義與兩個變換的關係)
3. [收斂區域](#2-收斂區域)
4. [因果函數：虛軸上就是 Fourier 變換](#3-因果函數虛軸上就是-fourier-變換)
5. [極點與時間響應](#4-極點與時間響應)
6. [微分性質與解微分方程](#5-微分性質與解微分方程)
7. [卷積與常用變換對](#6-卷積與常用變換對)
8. [反變換：Bromwich 積分](#7-反變換bromwich-積分)
9. [與本筆記庫其他筆記的關係](#8-與本筆記庫其他筆記的關係)
10. [常見誤解](#9-常見誤解)
11. [小結與標註](#10-小結與標註)
12. [參考資料](#參考資料)

---

## 0. 超白話版

- Fourier 變換把函數拆成不同頻率的正弦波；Laplace 變換多拆一個維度：把函數先乘上衰減因子 $e^{-\sigma t}$，再拆。
- 這個衰減因子讓「會爆炸」的函數（例如 $e^{t}$）也能被處理，只要 $\sigma$ 夠大。
- 微分變成乘以 $s$： $\mathcal{L}\lbrace f'\rbrace=sF(s)-f(0)$，所以微分方程變成代數方程，初始條件自動帶進來。
- $F(s)$ 的**極點**位置（複平面上的點）決定函數隨時間怎麼變：左半平面衰減、虛軸上等幅振盪、右半平面增長。
- 把 $s$ 限制在虛軸上，就回到 Fourier 變換（前提是虛軸在收斂區域內）。

---

## 1. 定義與兩個變換的關係

**單邊 Laplace 變換**：

$$
\mathcal{L}\lbrace f\rbrace(s)=F(s)=\int_0^\infty f(t)\thinspace e^{-st}\thinspace dt,\qquad s=\sigma+i\omega .
$$

**Fourier 變換**： $\displaystyle\hat f(\omega)=\int_{-\infty}^{\infty}f(t)\thinspace e^{-i\omega t}\thinspace dt$。

**關係**：

- $F(\sigma+i\omega)$ 就是 $f(t)e^{-\sigma t}$（在 $t\ge0$ 上）的 Fourier 變換：先乘衰減因子，再做 Fourier。
- 若 $f(t)=0$（ $t\lt0$）且虛軸在收斂區域內，則 $\hat f(\omega)=F(i\omega)$。

![把會爆炸的 e^t 乘上三種衰減因子](figures/lap-damp.svg)

<i>圖： $\sigma$ 要大過 1，曲線下的面積才有限，這就是 §2 的收斂區域 $\mathrm{Re}\thinspace s\gt1$（已驗證：積到 $T=20$ 時，三種 $\sigma$ 的面積是 44050、20、1.00）。</i>

![收斂區域、增長函數與衰減因子、因果函數的 Fourier 變換就是虛軸上的 Laplace 變換](figures/lap-roc.svg)

| | Fourier 變換 | Laplace 變換 |
|---|---|---|
| 變數 | 實頻率 $\omega$ | 複數 $s=\sigma+i\omega$ |
| 能處理的函數 | 要求可積（或廣義函數） | 可以指數增長，只要 $\mathrm{Re}\thinspace s$ 夠大 |
| 初始條件 | 沒有自然的位置 | 微分性質自帶初值 |
| 收斂 | 在實軸上 | 在一個右半平面（單邊）或一條帶狀區域（雙邊）內 |
| 常用於 | 穩態頻率分析、訊號 | 暫態與微分方程、控制系統 |

---

## 2. 收斂區域

Laplace 積分只在 $s$ 的某個區域內收斂，叫**收斂區域**（region of convergence, ROC）。

- $f=e^{-t}u(t)$（ $u$ 是單位階躍函數）： $\mathcal{L}=\dfrac{1}{s+1}$，收斂區域是 $\mathrm{Re}\thinspace s\gt-1$，**虛軸在區域內**，所以 Fourier 變換存在。
- $f=e^{t}u(t)$： $\mathcal{L}=\dfrac{1}{s-1}$，收斂區域是 $\mathrm{Re}\thinspace s\gt1$，**虛軸在區域外**，所以 Fourier 變換不存在。

**數值檢查（已驗證）**： $f=e^{t}u(t)$ 在 $\omega=1$ 的截斷積分 $\bigl|\int_0^Te^{t}e^{-it}dt\bigr|$： $T=5,10,15,20$ 時是 $1.0\times10^{2}$、 $1.6\times10^{4}$、 $2.3\times10^{6}$、 $3.4\times10^{8}$，持續暴增。乘上衰減因子 $e^{-\sigma t}$ 後（ $\sigma=2$ 或 $1.5$）： $(\sigma,\omega)=(2,0)$、 $(2,3)$、 $(1.5,-2)$ 的結果是 $1$、 $0.1-0.3i$、 $0.117647+0.470588i$，與 $1/(s-1)$ 一致。

---

## 3. 因果函數：虛軸上就是 Fourier 變換

**數值檢查（已驗證）**： $f=e^{-2t}u(t)$， $\mathcal{L}=\dfrac{1}{s+2}$。直接積分得到的 Fourier 變換，與 $\dfrac{1}{i\omega+2}$ 在 $\omega=0,1,3,10$ 的最大差距是 $10^{-14}$（例如 $\omega=1$ 都是 $0.4-0.2i$）。

![沿三條直線看 |F|：越靠近極點，山越高](figures/lap-slices.svg)

<i>圖：換成 $e^{-0.5t}\cos2t$，沿三條垂直線看 $|F(\sigma+i\omega)|$。紅線是虛軸，也就是 Fourier 變換；它在頻率 2 附近有兩座山，因為極點 $-0.5\pm2i$ 就在旁邊。山高（ $\omega=2$）依序是 1.023、0.660、0.390，和直接積分相符（已驗證）。</i>

**雙邊 Laplace 變換**（積分從 $-\infty$ 開始）： $e^{-|t|}$ 的雙邊 Laplace 變換是 $\dfrac{2}{1-s^2}$，收斂區域是帶狀 $-1\lt\mathrm{Re}\thinspace s\lt1$。虛軸在帶內， $s=i\omega$ 就是 Fourier 變換 $\dfrac{2}{1+\omega^2}$。

**數值檢查（已驗證）**： $\omega=0,1,3$ 時 Fourier 變換為 $2$、 $1$、 $0.2$，與公式吻合到 8 位小數； $s=0.5$（帶內）用積分得 $2.66666666$，公式 $2.66666667$； $s=1.5$（帶外）截到 $T=5,10,15$ 得 $2.3\times10^{1}$、 $3.0\times10^{2}$、 $3.6\times10^{3}$，發散。

---

## 4. 極點與時間響應

$F(s)$ 的極點決定 $f(t)$ 的長期行為。極點 $s=\sigma_0\pm i\omega_0$ 對應 $e^{\sigma_0t}\cos\omega_0t$ 之類的項：

![極點位置決定時間響應；極點在虛軸上時 Laplace 變換往虛軸逼近發散](figures/lap-poles.svg)

| 極點位置 | 時間響應 | 例 |
|---|---|---|
| 左半平面（ $\sigma_0\lt0$） | 衰減 | $e^{-0.5t}\cos2t$ |
| 虛軸（ $\sigma_0=0$） | 等幅振盪 | $\cos2t$ |
| 右半平面（ $\sigma_0\gt0$） | 增長 | $e^{0.3t}\cos2t$ |

**數值檢查（已驗證）**： $\mathcal{L}\lbrace e^{\sigma_0t}\cos2t\rbrace=\dfrac{s-\sigma_0}{(s-\sigma_0)^2+4}$，在 $s=3$： $\sigma_0=-0.5$ 時數值 $0.21538462$、公式 $0.21538462$； $\sigma_0=0.3$ 時數值 $0.23914969$、公式 $0.23914969$。

**極點在虛軸上**： $f=\cos2t\thinspace u(t)$， $\mathcal{L}=\dfrac{s}{s^2+4}$，極點在 $\pm2i$。 $|\mathcal{L}(\sigma+2i)|$ 在 $\sigma=0.1,0.01,0.001$ 是 $5.00$、 $50.00$、 $500.00$，剛好是 $1/(2\sigma)$（已驗證），往虛軸逼近時發散。這對應 Fourier 變換裡的 $\delta$ 函數，所以不能直接把 $s=i\omega$ 代進去。

**例：阻尼怎麼移動極點。** 彈簧加上阻力的方程是 $y''+2\zeta y'+y=0$，極點是 $-\zeta\pm\sqrt{\zeta^2-1}$：

![阻尼加大時，兩個極點先相撞再分開，以及三種阻尼的時間響應](figures/lap-damping.svg)

<i>圖：阻尼小，極點靠近虛軸，會晃很久；阻尼很大時，其中一個極點又跑回虛軸旁邊，所以也拖很久。 $\zeta=1$ 是不會晃的情形裡最快的（記憶）；若容許晃一下、以進入 ±5% 為準， $\zeta\approx0.7$ 更快，約 2.9 就停（已驗證，解與數值積分相符）。</i>

---

## 5. 微分性質與解微分方程

**微分性質**： $\mathcal{L}\lbrace f'\rbrace(s)=sF(s)-f(0)$；二階： $\mathcal{L}\lbrace f''\rbrace=s^2F(s)-sf(0)-f'(0)$。

**數值檢查（已驗證）**： $f=\sin t$、 $s=2$： $\mathcal{L}\lbrace f'\rbrace=0.40000000$， $sF(s)-f(0)=0.40000000$。

**解法**：兩邊取 Laplace 變換，把導數換成 $s$ 的代數式，解出 $Y(s)$，再反變換。

![用 Laplace 變換解微分方程、微分與卷積性質、Bromwich 積分的收斂、常用變換對](figures/lap-solve.svg)

**數值檢查（已驗證）**：與數值積分在 $t=0.5,1,2,4$ 比較，五個方程的最大誤差都在 $10^{-12}$ 量級：

| 方程與初值 | 解 | 最大誤差 |
|---|---|---|
| $y'+2y=0$， $y(0)=3$ | $3e^{-2t}$ | $1.0\times10^{-12}$ |
| $y'+2y=1$， $y(0)=0$ | $\frac12(1-e^{-2t})$ | $9.6\times10^{-13}$ |
| $y''+3y'+2y=0$， $y(0)=1$， $y'(0)=0$ | $2e^{-t}-e^{-2t}$ | $3.7\times10^{-13}$ |
| $y''+y=0$， $y(0)=0$， $y'(0)=1$ | $\sin t$ | $3.5\times10^{-12}$ |
| $y''+2y'+5y=0$， $y(0)=1$， $y'(0)=0$ | $e^{-t}(\cos2t+\frac12\sin2t)$ | $9.2\times10^{-13}$ |

例：第三題 $Y(s)=\dfrac{s+3}{(s+1)(s+2)}=\dfrac{2}{s+1}-\dfrac{1}{s+2}$，反變換得 $2e^{-t}-e^{-2t}$。

![從微分方程到代數、再回到時間的四個步驟，以及解由兩個衰減相加](figures/lap-route.svg)

<i>圖：第三題的完整路線。初值在第一步就進到式子裡，不用最後再解常數。 $Y(3)=0.3$，和直接對解積分相符（已驗證）。</i>

---

## 6. 卷積與常用變換對

**卷積定理**： $\mathcal{L}\lbrace f\ast g\rbrace=F(s)\thinspace G(s)$。

**數值檢查（已驗證）**： $f=e^{-t}$、 $g=e^{-2t}$， $(f\ast g)(t)=e^{-t}-e^{-2t}$， $s=1$： $\mathcal{L}\lbrace f\ast g\rbrace=0.16666667$， $F(1)G(1)=\dfrac12\cdot\dfrac13=0.16666667$。

![卷積：過去每一刻的輸入，乘上還剩幾成，再加起來](figures/lap-conv.svg)

<i>圖：同一個例子在 $t=2$ 的樣子。可以想成一直往水池倒水（藍），水又一直漏掉（橘是還剩幾成），綠色面積就是現在的水量 $e^{-2}-e^{-4}=0.117$（已驗證）。</i>

**常用變換對**（ $s=3$ 的數值與公式，10 組差距都在 $10^{-16}$ 量級，已驗證）：

| $f(t)$（ $t\ge0$） | $\mathcal{L}\lbrace f\rbrace(s)$ | 數值（ $s=3$） |
|---|---|---|
| $1$ | $\dfrac1s$ | $0.33333333$ |
| $t$ | $\dfrac{1}{s^2}$ | $0.11111111$ |
| $t^2$ | $\dfrac{2}{s^3}$ | $0.07407407$ |
| $e^{-2t}$ | $\dfrac{1}{s+2}$ | $0.20000000$ |
| $e^{t}$ | $\dfrac{1}{s-1}$ | $0.50000000$ |
| $\sin2t$ | $\dfrac{2}{s^2+4}$ | $0.15384615$ |
| $\cos2t$ | $\dfrac{s}{s^2+4}$ | $0.23076923$ |
| $te^{-2t}$ | $\dfrac{1}{(s+2)^2}$ | $0.04000000$ |
| $e^{-0.5t}\cos2t$ | $\dfrac{s+0.5}{(s+0.5)^2+4}$ | $0.21538462$ |
| $e^{0.3t}\cos2t$ | $\dfrac{s-0.3}{(s-0.3)^2+4}$ | $0.23914969$ |

---

## 7. 反變換：Bromwich 積分

**Bromwich 積分**（記憶）：沿一條落在收斂區域內的垂直線，

$$
f(t)=\frac{1}{2\pi i}\int_{c-i\infty}^{c+i\infty}F(s)\thinspace e^{st}\thinspace ds .
$$

這是複平面上的一條積分線，可以用留數定理（[`Complex-Analysis.md` §6](Complex-Analysis.md#6-留數定理與實數積分)）把它封成閉曲線來算。Fourier 反變換就是 $c=0$ 的特例。

**數值檢查（已驗證）**： $F=\dfrac{1}{s+1}$、 $t=1$、 $c=0.5$，精確值 $e^{-1}=0.36787944$。積分截到 $\pm W$： $W=50,500,5000,50000$ 時算得 $0.35773072$、 $0.36880645$、 $0.36786320$、 $0.36787963$，誤差 $1.0\times10^{-2}$、 $9.3\times10^{-4}$、 $1.6\times10^{-5}$、 $1.9\times10^{-7}$。

![積分線放在極點右邊，以及截斷長度對還原結果的影響](figures/lap-bromwich.svg)

<i>圖：同一個 $F$，還原整條曲線。線放在 $\mathrm{Re}\thinspace s=-0.5$、0.5、1.5，截到 $W=1000$ 時 $t=1$ 的結果都是 0.367 左右（已驗證）。 $t=0$ 有跳躍，那裡會得到中點 0.5，旁邊的波紋和 [傅立葉級數的 Gibbs 現象](Fourier-Series.md#9-gibbs-現象) 是同一回事（記憶）。</i>

---

## 8. 與本筆記庫其他筆記的關係

| 筆記 | 關係 |
|---|---|
| [`Fourier-Series.md`（§11.1](Fourier-Series.md#111-由級數到變換週期趨近無限長)）、[`Harmonic-Analysis.md`](Harmonic-Analysis.md) | Fourier 級數與變換；Laplace 變換是把 Fourier 變換延拓到整個複平面 |
| [`Complex-Analysis.md`](Complex-Analysis.md) | $F(s)$ 是複變函數：極點、留數、Bromwich 積分用的都是複分析 |
| [`PDE.md`](PDE.md) | Laplace 變換可把時間變數消掉，把熱方程、波方程變成常微分方程；不要和拉普拉斯方程（ $\Delta u=0$）搞混，只是名稱同源 |
| [`Euler-Identity.md`](Euler-Identity.md)、[`Taylor.md`](Taylor.md) | 複指數 $e^{st}$ 是兩個變換共同的核心 |
| [`Moment-Generating-Function.md`](Moment-Generating-Function.md) | 機率分布的 Laplace 變換，差一個負號；相加變相乘、壓住罕見事件的機率 |

---

## 9. 常見誤解

| 說法 | 為什麼不精確 |
|---|---|
| 「Laplace 變換就是 Fourier 變換換個名字」 | Fourier 只看虛軸；Laplace 用整個右半平面，能處理增長函數（§2） |
| 「把 $s=i\omega$ 代進去就是 Fourier 變換」 | 要虛軸在收斂區域內；極點在虛軸上時 Fourier 變換含 $\delta$ 函數（§4） |
| 「Laplace 變換只能處理 $t\ge0$」 | 單邊版是；雙邊版可處理 $t\lt0$，但收斂區域變成帶狀（§3） |
| 「極點只是代數上的奇異點」 | 極點的位置直接決定時間響應的增長或衰減（§4） |
| 「Laplace 變換與拉普拉斯方程是同一件事」 | 名稱同源，內容不同；前者是積分變換，後者是 $\Delta u=0$ |

---

## 10. 小結與標註

| 主題 | 要點 |
|---|---|
| 定義與關係 | $F(\sigma+i\omega)$ 是 $f(t)e^{-\sigma t}$ 的 Fourier 變換；因果且虛軸在收斂區域內時， $\hat f(\omega)=F(i\omega)$（已驗證） |
| 收斂區域 | $e^{-t}u(t)$ 為 $\mathrm{Re}\thinspace s\gt-1$、 $e^{t}u(t)$ 為 $\mathrm{Re}\thinspace s\gt1$；截斷積分 $T=20$ 達 $3.4\times10^{8}$（已驗證） |
| 極點 | 左半平面衰減、虛軸等幅、右半平面增長；虛軸上的極點使 $\lvert F\rvert\approx1/(2\sigma)$（已驗證） |
| 微分方程 | 5 個方程與數值解吻合在 $10^{-12}$ 量級（已驗證） |
| 卷積與變換對 | $\mathcal{L}\lbrace f\ast g\rbrace=FG$；10 個變換對在 $s=3$ 吻合（已驗證） |
| 反變換 | Bromwich 積分截到 $W=50000$ 誤差 $1.9\times10^{-7}$（已驗證） |

**本文的驗證範圍**

- **已驗證**： $e^{-2t}$、 $e^{t}$、 $e^{-|t|}$、 $\cos2t$、 $\sin t$、一階與二階常係數 ODE、10 個常用變換對、卷積例子、Bromwich 積分的數值收斂。後來新增的六張圖用 [`lap_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/lap_figs.py) 重算。數值誤差約 $10^{-12}$ 到 $10^{-16}$。
- **記憶（未驗證）**：單邊 Laplace 的收斂區域是右半平面；因果線性系統穩定 $\Leftrightarrow$ 極點在左半平面；因果函數的 Fourier 變換實部與虛部由 Hilbert 變換（Kramers–Kronig 關係）相連；Bromwich 積分的條件與留數的用法；與 $z$ 變換（離散時間）的關係。
- **沒有涵蓋**：Laplace 變換的存在與唯一性的證明、收斂區域的一般性質、最終值與初值定理、延遲（時移）與週期函數的變換、控制系統的穩定性判據（Routh–Hurwitz、Nyquist）、 $z$ 變換、廣義函數與 $\delta$ 的 Laplace 變換。所有數值只涵蓋具體例子，不構成一般性的證明。

---

## 參考資料

- Oppenheim, A. & Willsky, A. *Signals and Systems*（Laplace 變換與系統的標準教材）.
- Churchill, R. *Operational Mathematics*.
- Kreyszig, E. *Advanced Engineering Mathematics*（Laplace 變換與常微分方程）.
- Doetsch, G. *Introduction to the Theory and Application of the Laplace Transformation*.
