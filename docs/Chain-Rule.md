# 鏈式法則

鏈式法則的英文名稱是 **Chain Rule**。它是**微分學**中的基本法則，用來計算複合函數的導數，不屬於微分方程本身，但在解微分方程時常會用到。

> 三篇的分工：[鏈式法則](Chain-Rule.md) 講微積分的定理與證明；[反向傳播](Backpropagation.md) 講神經網路的完整推導與自動微分；[反向傳播與鏈式法則](Backpropagation-Chain-Rule.md) 講兩者的關係，以及為什麼要從輸出端開始乘。

> 標「已驗證」的由 [`tools/basics/check4.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check4.py) 或 [`chain_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/chain_figs.py) 重算過，數值相符不等於證明；標「記憶」的沒有查證。

## 1. 定義

設

$$
y = f(u), \qquad u = g(x)
$$

且 $g$ 在 $x$ 可微、 $f$ 在 $u = g(x)$ 可微，則複合函數

$$
y = f(g(x))
$$

在 $x$ 可微，且

$$
\frac{dy}{dx} = f'(g(x)) \thinspace g'(x)
$$

也可以寫成

$$
(f \circ g)'(x) = f'(g(x)) g'(x)
$$

## 2. 直觀意義

$x$ 先影響 $u = g(x)$，再由 $u$ 影響 $y = f(u)$，因此總變化率等於：

$$
\text{總變化率} = \text{外層變化率} \times \text{內層變化率}
$$

![上圖：x 的一小段經過兩次放大，倍率相乘；下圖：x 分兩條路徑影響 y，各自相乘再相加](figures/chain-rule-lines.svg)

*圖：上圖是一條鏈，倍率相乘；下圖是兩條路徑，相乘後相加（見 5.2）。*

![三段齒輪：x 轉 1 圈，u 轉 3 圈，y 轉 1.5 圈](figures/chain-gears.svg)

*圖：同樣的倍率換成齒輪。36 齒帶 12 齒是 3 倍，12 齒帶 24 齒是 0.5 倍，合起來 1.5 倍。這裡只看圈數，不看方向：相咬的齒輪其實會反轉。齒輪的倍率固定不變，一般函數的倍率則隨位置改變，所以要用導數。*

## 3. 證明

由 $g$ 在 $x$ 可微，可寫成

$$
g(x + \Delta x) = g(x) + g'(x)\Delta x + \varepsilon_1 \Delta x
$$

其中當 $\Delta x \to 0$ 時， $\varepsilon_1 \to 0$。

令

$$
\Delta u = g(x + \Delta x) - g(x)
$$

則

$$
\Delta u = g'(x)\Delta x + \varepsilon_1 \Delta x
$$

又因 $f$ 在 $u = g(x)$ 可微，所以

$$
f(g(x) + \Delta u) - f(g(x))
= f'(g(x))\Delta u + \varepsilon_2 \Delta u
$$

其中當 $\Delta u \to 0$ 時， $\varepsilon_2 \to 0$；並規定 $\Delta u=0$ 時 $\varepsilon_2=0$（這時等式兩邊都是 0，仍然成立）。

設

$$
\Delta y = f(g(x + \Delta x)) - f(g(x))
$$

則

$$
\Delta y = f'(g(x))\Delta u + \varepsilon_2 \Delta u
$$

兩邊除以 $\Delta x$：

$$
\frac{\Delta y}{\Delta x}
= f'(g(x)) \frac{\Delta u}{\Delta x} +
\varepsilon_2 \frac{\Delta u}{\Delta x}
$$

當 $\Delta x \to 0$ 時，

$$
\frac{\Delta u}{\Delta x} \to g'(x), \qquad \varepsilon_2 \to 0
$$

因此

$$
\lim_{\Delta x \to 0} \frac{\Delta y}{\Delta x}
= f'(g(x)) g'(x)
$$

故

$$
\frac{dy}{dx} = f'(g(x)) g'(x)
$$

## 4. 極限定義版嚴格證明

設

$$
h(x) = f(g(x))
$$

假設：

1. $g$ 在 $x$ 可微
2. $f$ 在 $g(x)$ 可微

要證明

$$
h'(x) = (f \circ g)'(x) = f'(g(x)) g'(x)
$$

由導數定義，

$$
(f \circ g)'(x)
= \lim_{t \to 0} \frac{f(g(x+t)) - f(g(x))}{t}
$$

令

$$
\Delta g = g(x+t) - g(x)
$$

則上式可寫成

$$
\frac{f(g(x+t)) - f(g(x))}{t}
= \frac{f(g(x) + \Delta g) - f(g(x))}{t}
$$

因為 $f$ 在 $g(x)$ 可微，所以依可微的定義，可寫成

$$
f(g(x)+u) - f(g(x)) = f'(g(x))u + r(u)
$$

其中

$$
\lim_{u \to 0} \frac{r(u)}{u} = 0
$$

把 $u = \Delta g$ 代入，得到

$$
f(g(x+t)) - f(g(x))
= f'(g(x))\Delta g + r(\Delta g)
$$

因此

$$
\frac{f(g(x+t)) - f(g(x))}{t}
= f'(g(x)) \frac{\Delta g}{t} +
\frac{r(\Delta g)}{t}
$$

再把最後一項拆開：

$$
\frac{r(\Delta g)}{t}
= \frac{r(\Delta g)}{\Delta g} \cdot \frac{\Delta g}{t}
\qquad (\Delta g \neq 0)
$$

所以

$$
\frac{f(g(x+t)) - f(g(x))}{t}
= f'(g(x)) \frac{\Delta g}{t} +
\frac{r(\Delta g)}{\Delta g} \cdot \frac{\Delta g}{t}
$$

現在令 $t \to 0$。

因為 $g$ 在 $x$ 可微，所以 $g$ 在 $x$ 連續，故

$$
\Delta g = g(x+t) - g(x) \to 0
$$

又因

$$
\lim_{t \to 0} \frac{\Delta g}{t} = g'(x)
$$

且

$$
\lim_{\Delta g \to 0} \frac{r(\Delta g)}{\Delta g} = 0
$$

所以

$$
\lim_{t \to 0} \frac{f(g(x+t)) - f(g(x))}{t}
= f'(g(x))g'(x) + 0 \cdot g'(x)
= f'(g(x))g'(x)
$$

故

$$
(f \circ g)'(x) = f'(g(x))g'(x)
$$

### 4.1 補上缺口： $\Delta g=0$ 怎麼辦

上面把 $r(\Delta g)/t$ 拆成兩個分數時，要求 $\Delta g\neq 0$。但 $t\to 0$ 的過程中， $\Delta g$ 有可能一再等於 0，例如

$$
g(x)=x^2\sin\frac{1}{x}\ (x\neq 0),\qquad g(0)=0
$$

它在 $0$ 可微，卻在 $t=\frac{1}{\pi},\frac{1}{2\pi},\frac{1}{3\pi},\ldots$ 都有 $\Delta g=0$，而這些點一路逼近 0。所以不能說「 $t$ 夠小就不會遇到」。

![x² sin(1/x) 在 0 附近不斷穿過 0，放大 10 倍之後還是一樣](figures/chain-gap.svg)

*圖：光是前 1,000 個紅點，就有 969 個擠在 0 到 0.01 之間（已驗證）。*

補法是定義

$$
\rho(u)=\frac{r(u)}{u}\ (u\neq 0),\qquad \rho(0)=0
$$

由於 $r(0)=0$，不論 $u$ 是不是 0 都有 $r(u)=\rho(u)\thinspace u$，而且 $\rho(u)\to 0=\rho(0)$。於是

$$
\frac{r(\Delta g)}{t}=\rho(\Delta g)\cdot\frac{\Delta g}{t}\to 0\cdot g'(x)=0
$$

全程沒有除以 $\Delta g$，證明就完整了。常見的「直接約分 $\frac{\Delta y}{\Delta u}\cdot\frac{\Delta u}{\Delta x}$」之所以不算嚴格證明，缺的就是這一步。

## 5. 例子

設

$$
y = (3x^2 + 1)^5
$$

令

$$
u = 3x^2 + 1
$$

則

$$
y = u^5
$$

所以

$$
\frac{dy}{dx}
= \frac{dy}{du} \cdot \frac{du}{dx}
= 5u^4 \cdot 6x
= 30x(3x^2 + 1)^4
$$

![外層是五次方、內層是 3x²+1，分別微分再相乘](figures/chain-peel.svg)

<i>圖：在 $x=1$，外層倍率 $5\cdot4^4=1280$，內層倍率 $6$，相乘 $7680$，與數值微分相符（已驗證）。</i>

### 5.1 把圖上的數字算一遍

圖的上半部是 $u=x^2$、 $y=u^2/9$，從 $x=1.5$ 出發。局部倍率是

$$
\frac{du}{dx}=2x=3,\qquad \frac{dy}{du}=\frac{2u}{9}=0.5,\qquad \frac{dy}{dx}=3\times 0.5=1.5
$$

實際移動一小段，倍率會隨著距離縮短而接近 1.5（已驗證）：

| $\Delta x$ | 0.1 | 0.01 | 0.001 |
| --- | --- | --- | --- |
| $\Delta y/\Delta x$ | 1.66 | 1.515 | 1.5015 |

導數是極限下的倍率，不是任何一段實際距離的倍率。

![從 x=1.5 出發走 1、0.5、0.1 的割線，越來越貼近斜率 1.5 的切線](figures/chain-secant.svg)

<i>圖：同一個例子合成一步就是 $y=x^4/9$。走 1 的平均倍率是 3.78，走 0.5 是 2.43，走 0.1 是 1.66，越來越接近切線的 1.5（已驗證）。</i>

### 5.2 不只一條路徑時：相乘之後要相加

若 $x$ 透過 $a$ 和 $b$ 兩個中間量影響 $y=F(a,b)$，而且 $F$ 可微，則

$$
\frac{dy}{dx}=\frac{\partial y}{\partial a}\frac{da}{dx}+\frac{\partial y}{\partial b}\frac{db}{dx}
$$

例如 $y=x^2\sin x$，取 $a=x^2$、 $b=\sin x$，在 $x=1$：

$$
\frac{dy}{dx}=\sin 1\cdot 2+1\cdot\cos 1\approx 1.683+0.540=2.223
$$

與數值微分相符（已驗證）。把 $a,b$ 換回一般函數，這就是乘法的微分公式。殘差連接與權重共用，也要用這個「各路徑相加」的版本；網路上的完整例子見[反向傳播與鏈式法則](Backpropagation-Chain-Rule.md)。

### 5.3 二階導數不能只把倍率相乘

對 $(f\circ g)'=f'(g)\thinspace g'$ 再微分一次，要同時用到乘法公式：

$$
(f\circ g)''=f''(g)\thinspace(g')^2+f'(g)\thinspace g''
$$

最容易漏掉的是後面那一項。以 $\sin(x^2)$ 在 $x=1$ 為例，正確值是 $-2.285$；漏掉後項會算成 $-3.366$（已驗證）。

![sin(x²) 的二階導數：正確的曲線與漏掉一項的曲線，在 x=0 分別是 2 與 0](figures/chain-second.svg)

<i>圖：在 $x=0$ 差別最好懂：內層的斜率是 0，所以前項是 0，彎曲全部來自後項（已驗證）。</i>

## 6. 在 AI 中的對應應用

鏈式法則在 AI，特別是深度學習中，具有非常直接的作用。神經網路可以看成許多可微函數層層組合而成，例如

$$
x \to z^{(1)} \to a^{(1)} \to z^{(2)} \to a^{(2)} \to \cdots \to \hat{y} \to L
$$

其中 $L$ 是損失函數（loss function）。當我們想知道某個參數（例如某層權重 $W$）如何影響最終損失時，不能只看單一局部變化，而必須沿著整條依賴鏈把影響一路傳回去。這正是鏈式法則的核心作用。

以簡化形式來看，若

$$
L = f(a), \qquad a = g(z), \qquad z = hx + b
$$

則損失對參數的導數會寫成

$$
\frac{\partial L}{\partial h}
= \frac{\partial L}{\partial a}
\cdot \frac{\partial a}{\partial z}
\cdot \frac{\partial z}{\partial h}
$$

這表示最終誤差可以拆成多個局部導數的連乘。這種由輸出端把梯度逐層往回傳遞的程序，就是**反向傳播**（backpropagation）的數學基礎。

在技術實作上，現代 AI 框架如 PyTorch、TensorFlow、JAX，通常會把模型表示成**計算圖**（computational graph）。前向傳播時計算每個節點的值，反向傳播時則依照計算圖自動套用鏈式法則，把損失對各參數的梯度算出來。這種機制稱為**自動微分**（automatic differentiation），其中神經網路訓練最常用的是 reverse-mode automatic differentiation。

鏈式法則不只是理論工具，也直接影響模型是否容易訓練。因為反向傳播本質上是很多局部導數的連乘，若某些導數長期偏小，梯度會一路縮小，形成**梯度消失**（vanishing gradients）；若某些導數偏大，則可能出現**梯度爆炸**（exploding gradients）。因此激活函數的選擇、權重初始化、正規化方法、殘差連接（residual connection）等設計，都可以視為在改善鏈式法則沿途傳遞的梯度品質。

![每層倍率 1.1、1、0.9、0.25，連乘 50 層後約為 117、1、0.005、10⁻³⁰](figures/chain-product.svg)

*圖：假設每層倍率都相同的簡化例子（已驗證）。真的網路每層不同，實測見[反向傳播與鏈式法則](Backpropagation-Chain-Rule.md)。*

從這個角度看，鏈式法則不只是微積分中的公式，而是 AI 訓練能夠成立的核心數學機制之一。

## 7. 與微分方程的關係

鏈式法則屬於**微分學**，不是微分方程本身。

- 鏈式法則：研究如何對函數求導
- 微分方程：研究含有未知函數及其導數的方程

例如下式是微分方程：

$$
y' + 2y = 0
$$

或

$$
\frac{dy}{dx} = x + y
$$

雖然鏈式法則不屬於微分方程，但在求解微分方程、變數代換、座標變換時都很常使用。

例如上面第一個方程式 $y'+2y=0$，把 $y=e^{-2x}$ 代進去驗算，用的就是鏈式法則：外層 $e^u$ 微分不變，內層 $-2x$ 給出 $-2$，所以 $y'=-2e^{-2x}=-2y$。

![y=e^(−2x) 在三個點的高度與斜率，斜率都是高度的 −2 倍](figures/chain-ode.svg)

*圖：三個點的高度是 1、0.368、0.135，斜率是 −2、−0.736、−0.271（已驗證）。*

## 8. 小結、相關筆記與沒有涵蓋的內容

一句話：**一層一層的變化，倍率相乘；有好幾條路時，各條路再相加。**

記住四件事：

1. **倍率是極限下的倍率**：走一段實際的距離時，比值只是接近導數，距離越短越接近（§5.1）。
2. **證明有一個容易漏掉的缺口**：內層可能剛好沒有變化（ $\Delta g=0$），這時不能直接用它當分母，要另外處理（§4.1）。
3. **二階導數不是把倍率再乘一次**：還要加上 $f'(g)\thinspace g''$ 這一項（§5.3）。
4. **在 AI 的用途是反向傳播**：很多局部導數連乘，所以也會出現梯度消失與爆炸（§6）。

- [泰勒展開](Taylor.md)：一階近似的誤差有多大
- [反向傳播](Backpropagation.md)、[反向傳播與鏈式法則](Backpropagation-Chain-Rule.md)：多層網路與矩陣版本

沒有涵蓋：多變數版本的證明、三階以上的一般公式、隨機過程的版本（伊藤公式會多出一項，見[布朗運動](Brownian-Motion.md)）。ReLU 在 0 不可微，嚴格來說不符合本文的條件；實作上是直接指定一個值（記憶）。
