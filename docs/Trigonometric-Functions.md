# 三角函數介紹與作用

三角函數起源於三角形邊長與角度的關係，但它真正的重要性來自更一般的結構：週期、旋轉、波動、方向與座標變換。只要問題中出現「重複循環」或「沿圓周改變」，三角函數通常就會出現。

本文面向大學程度讀者，依序介紹三角函數的定義、基本性質、常用公式與證明、反三角函數與微積分關係，最後說明它們在 AI 與工程中的實際應用。

> 標示「（已驗證）」者，是我用程式 [`tools/basics/check3.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check3.py) 算過的結果（隨機例子與數值計算，不是證明）；「搜尋」為查過來源、只讀搜尋摘要；其餘未標示的是標準說法，依記憶整理。更正紀錄與沒有涵蓋的部分見文末。

## 1. 為什麼需要三角函數？

最早的三角函數來自測量。若已知一個角與一條邊，就能利用邊比求出其他邊長；這對天文、航海、測地都很重要。不過，三角函數的用途遠不只解三角形。

從更高的角度看，三角函數有三個核心作用：

1. 把角度轉成數值關係，例如邊比、座標與斜率。
2. 描述週期現象，例如聲波、震動、季節性與時間訊號。
3. 描述旋轉與方向，例如平面旋轉、機器人朝向與圖學中的座標變換。

因此，三角函數同時是幾何工具、分析工具，也是工程與 AI 中常見的表示工具。

## 2. 三角函數的基本定義

### 2.1 直角三角形中的定義

在直角三角形中，對一個銳角 $\theta$，定義

$$
\sin\theta=\frac{\text{對邊}}{\text{斜邊}},\qquad
\cos\theta=\frac{\text{鄰邊}}{\text{斜邊}},\qquad
\tan\theta=\frac{\text{對邊}}{\text{鄰邊}}.
$$

這些比值只依賴角度，不依賴三角形的整體大小，原因是具有相同角度的直角三角形彼此相似，因此對應邊長比相同。

其餘三個常見函數定義為

$$
\cot\theta=\frac{1}{\tan\theta}=\frac{\text{鄰邊}}{\text{對邊}},\qquad
\sec\theta=\frac{1}{\cos\theta}=\frac{\text{斜邊}}{\text{鄰邊}},\qquad
\csc\theta=\frac{1}{\sin\theta}=\frac{\text{斜邊}}{\text{對邊}}.
$$

（ $\cot\theta=1/\tan\theta$ 在 $90^\circ$ 不能直接用，因為 $\tan 90^\circ$ 沒有定義；但 $\cot 90^\circ=\cos 90^\circ/\sin 90^\circ=0$。）

這套定義直觀，但只適用於 $0 \lt \theta \lt \pi/2$ 的銳角。若要處理鈍角、負角、超過 $360^\circ$ 的角，就需要更一般的定義。

### 2.2 單位圓中的定義

在平面上考慮單位圓

$$
x^2+y^2=1.
$$

從原點出發，逆時針轉過角度 $\theta$，其終點落在單位圓上的點 $P=(x,y)$。定義

$$
\cos\theta=x,\qquad \sin\theta=y.
$$

若 $\cos\theta\neq 0$，則定義

$$
\tan\theta=\frac{\sin\theta}{\cos\theta}=\frac{y}{x}.
$$

同理，

$$
\cot\theta=\frac{\cos\theta}{\sin\theta},\qquad
\sec\theta=\frac{1}{\cos\theta},\qquad
\csc\theta=\frac{1}{\sin\theta}.
$$

![單位圓上角度 θ 對應的點 P=(cosθ, sinθ)，顯示 cos 為橫投影、sin 為縱投影](figures/unit-circle.svg)

<i>圖：單位圓定義下， $\cos\theta$ 是點 $P$ 在 $x$ 軸的投影， $\sin\theta$ 是在 $y$ 軸的投影。四個特殊點 $(1,0)$、 $(0,1)$、 $(-1,0)$、 $(0,-1)$ 分別對應 $\theta=0,\thinspace\pi/2,\thinspace\pi,\thinspace3\pi/2$。</i>

在這張圖中，點 $P$ 的水平座標是 $\cos\theta$，垂直座標是 $\sin\theta$。因此，三角函數不只是邊長比，也可以理解為單位圓上的座標函數。

![從原點出發的射線與直線 x=1 相交，高度就是 tan θ](figures/trig-tan.svg)

在這張圖中，從原點出發的射線斜率是 $\tan\theta$，所以它可寫成 $y=(\tan\theta)x$。當這條射線與切線 $x=1$ 相交時，高度就等於 $\tan\theta$，這就是正切的幾何意義。

這一定義比直角三角形更根本，因為：

- 它適用於所有實數角度。
- 它自然表現正負號、週期性與對稱性。
- 它直接把三角函數和座標幾何連在一起。

### 2.3 角度與弧度

一個完整圓周等於 $360^\circ$，也等於 $2\pi$ 弧度，因此

$$
180^\circ=\pi,\qquad 90^\circ=\frac{\pi}{2},\qquad 1^\circ=\frac{\pi}{180}.
$$

弧度的幾何意義很自然：在半徑為 $1$ 的圓上，角度 $\theta$ 對應的弧長就是 $\theta$ 本身。這個性質使弧度制在微積分中特別重要，因為

$$
\lim_{h\to 0}\frac{\sin h}{h}=1
$$

只有在 $h$ 用弧度表示時才成立。

## 3. 基本性質與圖形直觀

### 3.1 定義域與值域

由單位圓定義可知：

- $\sin x$ 與 $\cos x$ 對所有 $x\in\mathbb{R}$ 都有定義。
- $\tan x$ 在 $\cos x=0$ 時無定義，即

  $$
  x\neq \frac{\pi}{2}+k\pi,\qquad k\in\mathbb{Z}.
  $$
- $\cot x$ 在 $\sin x=0$ 時無定義，即

  $$
  x\neq k\pi,\qquad k\in\mathbb{Z}.
  $$

又因為單位圓上座標滿足 $-1\le x,y\le 1$，所以

$$
-1\le \sin x\le 1,\qquad -1\le \cos x\le 1.
$$

而 $\tan x,\cot x$ 的值域是整個實數集合。

### 3.2 奇偶性與對稱性

由單位圓的對稱性可得：

$$
\sin(-x)=-\sin x,\qquad \cos(-x)=\cos x.
$$

因此， $\sin x$ 是奇函數， $\cos x$ 是偶函數。再由 $\tan x=\sin x/\cos x$ 可得

$$
\tan(-x)=-\tan x,
$$

所以 $\tan x$ 也是奇函數。

這些性質反映的是幾何上的鏡射對稱：角度取負值，相當於把點對 $x$ 軸反射。

### 3.3 週期性

轉過一整圈後，單位圓上的點回到原位，因此

$$
\sin(x+2\pi)=\sin x,\qquad \cos(x+2\pi)=\cos x.
$$

這表示 $\sin x$ 與 $\cos x$ 的週期都是 $2\pi$。進一步地，

$$
\tan(x+\pi)=\tan x,\qquad \cot(x+\pi)=\cot x,
$$

所以 $\tan x$ 與 $\cot x$ 的週期是 $\pi$。

### 3.4 零點、極值與符號

常見的零點與極值如下：

- $\sin x=0$ 當且僅當 $x=k\pi$。
- $\cos x=0$ 當且僅當 $x=\frac{\pi}{2}+k\pi$。
- $\tan x=0$ 當且僅當 $x=k\pi$。
- $\sin x$ 在 $x=\frac{\pi}{2}+2k\pi$ 取最大值 $1$，在 $x=\frac{3\pi}{2}+2k\pi$ 取最小值 $-1$。
- $\cos x$ 在 $x=2k\pi$ 取最大值 $1$，在 $x=\pi+2k\pi$ 取最小值 $-1$。

符號則由象限決定：

- 第一象限： $\sin,\cos,\tan$ 都為正。
- 第二象限： $\sin$ 正、 $\cos$ 負、 $\tan$ 負。
- 第三象限： $\sin,\cos$ 負、 $\tan$ 正。
- 第四象限： $\sin$ 負、 $\cos$ 正、 $\tan$ 負。

### 3.5 圖形直觀

若把 $\sin x$ 和 $\cos x$ 畫成圖形，會得到平滑的週期波。幾何上：

- $\sin x$ 是單位圓上點的 $y$ 座標。
- $\cos x$ 是單位圓上點的 $x$ 座標。
- $\tan x$ 可視為斜率，因而在 $\cos x=0$ 附近會發散。

這三種觀點分別對應到波動、位置與方向變化。

## 4. 常用公式與證明

本節的主幹是和差角公式。很多看似不同的公式，實際上都由它推出。

### 4.1 倒數關係與商數關係

由定義直接得到

$$
\tan x=\frac{\sin x}{\cos x},\qquad
\cot x=\frac{\cos x}{\sin x},\qquad
\sec x=\frac{1}{\cos x},\qquad
\csc x=\frac{1}{\sin x}.
$$

這些公式本質上不是新定理，而是符號整理。它們的意義在於讓很多恆等式可以只用 $\sin$ 和 $\cos$ 來推導。

### 4.2 畢氏恆等式

由單位圓上點 $(u,v)=(\cos x,\sin x)$ 滿足

$$
u^2+v^2=1
$$

可知

$$
\cos^2 x+\sin^2 x=1.
$$

![單位圓內的直角三角形：水平邊 cos x、垂直邊 sin x、斜邊 1](figures/trig-pythagoras.svg)

在這張圖中，從原點到點 $P$ 的半徑長度是 $1$，水平邊與垂直邊分別是 $\cos x$ 與 $\sin x$。因此由畢氏定理立刻得到 $\cos^2 x+\sin^2 x=1$。

這就是最重要的三角恆等式之一。

#### 證明

單位圓的每一點 $(u,v)$ 都滿足方程（這裡用 $u,v$ 表示座標，避免和角度 $x$ 混淆）

$$
u^2+v^2=1.
$$

又由定義 $u=\cos x$、 $v=\sin x$，直接代入可得

$$
\cos^2 x+\sin^2 x=1.
$$

證畢。

若 $\cos x\neq0$，兩邊同除以 $\cos^2 x$，可得

$$
1+\tan^2 x=\sec^2 x.
$$

若 $\sin x\neq0$，兩邊同除以 $\sin^2 x$，可得

$$
1+\cot^2 x=\csc^2 x.
$$

### 4.3 和差角公式

三角函數最核心的公式是

$$
\sin(\alpha+\beta)=\sin\alpha\cos\beta+\cos\alpha\sin\beta,
$$

$$
\cos(\alpha+\beta)=\cos\alpha\cos\beta-\sin\alpha\sin\beta.
$$

相應的差角公式為

$$
\sin(\alpha-\beta)=\sin\alpha\cos\beta-\cos\alpha\sin\beta,
$$

$$
\cos(\alpha-\beta)=\cos\alpha\cos\beta+\sin\alpha\sin\beta.
$$

#### 證明思路：利用旋轉矩陣

平面上逆時針旋轉 $\beta$ 的線性變換可以寫成

$$
R(\beta)=
\begin{pmatrix}
\cos\beta & -\sin\beta\cr
\sin\beta & \cos\beta
\end{pmatrix}.
$$

這一點可由基底向量的旋轉看出：

- $(1,0)$ 旋轉後變成 $(\cos\beta,\sin\beta)$；
- $(0,1)$ 旋轉後變成 $(-\sin\beta,\cos\beta)$。

![單位圓上角度 α 的點 P 再逆時針旋轉 β 得到 Q](figures/trig-rotation-sum.svg)

在這張圖中，點 $P$ 是單位圓上角度為 $\alpha$ 的點；將它逆時針旋轉 $\beta$ 後，得到點 $Q$。因此 $Q$ 一方面可寫成 $R(\beta)P$，另一方面又是角度為 $\alpha+\beta$ 的單位圓點，所以兩種表示法的座標必須一致。

因此，若一個點原本是

$$
\begin{pmatrix}
\cos\alpha\cr
\sin\alpha
\end{pmatrix},
$$

旋轉 $\beta$ 後應是角度變成 $\alpha+\beta$ 的點，也就是

$$
\begin{pmatrix}
\cos(\alpha+\beta)\cr
\sin(\alpha+\beta)
\end{pmatrix}.
$$

另一方面，由矩陣乘法，

$$
R(\beta)
\begin{pmatrix}
\cos\alpha\cr
\sin\alpha
\end{pmatrix}
= \begin{pmatrix}
\cos\beta\cos\alpha-\sin\beta\sin\alpha\cr
\sin\beta\cos\alpha+\cos\beta\sin\alpha
\end{pmatrix}.
$$

比較兩邊座標，得到

$$
\cos(\alpha+\beta)=\cos\alpha\cos\beta-\sin\alpha\sin\beta,
$$

$$
\sin(\alpha+\beta)=\sin\alpha\cos\beta+\cos\alpha\sin\beta.
$$

證畢。

#### 差角公式的推導

令 $\beta$ 換成 $-\beta$，再利用

$$
\cos(-\beta)=\cos\beta,\qquad \sin(-\beta)=-\sin\beta,
$$

便得到差角公式。

#### 正切和差角公式

若 $\tan\alpha$、 $\tan\beta$ 都有定義，且分母不為零，則

$$
\tan(\alpha+\beta)
=\frac{\sin(\alpha+\beta)}{\cos(\alpha+\beta)}
=\frac{\tan\alpha+\tan\beta}{1-\tan\alpha\tan\beta},
$$

$$
\tan(\alpha-\beta)
=\frac{\tan\alpha-\tan\beta}{1+\tan\alpha\tan\beta}.
$$

#### 例 1：計算 $\sin 75^\circ$

因為 $75^\circ=45^\circ+30^\circ$，所以

$$
\sin 75^\circ
=\sin 45^\circ\cos 30^\circ+\cos 45^\circ\sin 30^\circ
=\frac{\sqrt2}{2}\cdot\frac{\sqrt3}{2}+\frac{\sqrt2}{2}\cdot\frac12
=\frac{\sqrt6+\sqrt2}{4}.
$$

### 4.4 倍角公式

令 $\alpha=\beta=x$，即可從和角公式得到

$$
\sin 2x=2\sin x\cos x,
$$

$$
\cos 2x=\cos^2 x-\sin^2 x.
$$

![單位圓上角度 x 與 2x 的兩點及其座標](figures/trig-double.svg)

在這張圖中，點 $Q$ 是單位圓上角度為 $2x$ 的點，因此它的座標直接給出 $\cos 2x$ 與 $\sin 2x$。又因為 $2x=x+x$，把上一節和角公式中的 $\alpha=\beta=x$ 代入，就得到 $\sin 2x=2\sin x\cos x$ 與 $\cos 2x=\cos^2 x-\sin^2 x$。

再配合 $\sin^2 x+\cos^2 x=1$，可以改寫成兩個等價形式：

$$
\cos 2x=2\cos^2 x-1,
$$

$$
\cos 2x=1-2\sin^2 x.
$$

#### 證明

直接把和角公式中的 $\alpha,\beta$ 都換成 $x$：

$$
\sin(x+x)=\sin x\cos x+\cos x\sin x=2\sin x\cos x,
$$

$$
\cos(x+x)=\cos x\cos x-\sin x\sin x=\cos^2 x-\sin^2 x.
$$

再由

$$
\sin^2 x+\cos^2 x=1
$$

得到

$$
\sin^2 x=1-\cos^2 x,\qquad \cos^2 x=1-\sin^2 x,
$$

代回即可得到另外兩個形式。

### 4.5 半角公式

由倍角公式反向整理，令 $x=2u$，得

$$
\cos 2u=1-2\sin^2 u,
$$

因此

$$
\sin^2 u=\frac{1-\cos 2u}{2}.
$$

將 $u$ 改寫為 $x/2$，便得到

$$
\sin^2\frac{x}{2}=\frac{1-\cos x}{2}.
$$

同理，由

$$
\cos 2u=2\cos^2 u-1
$$

可得

$$
\cos^2\frac{x}{2}=\frac{1+\cos x}{2}.
$$

![等腰三角形 OAB 中，弦 AB 的中點 M 把頂角 x 平分](figures/trig-half.svg)

在等腰三角形 $OAB$ 中，弦 $AB$ 的中點 $M$ 會把頂角 $x$ 平分成兩個 $x/2$，因此 $OMA$ 是關鍵直角三角形。由 $OA=1$、 $OM=\cos(x/2)$、 $AM=\sin(x/2)$，再配合中點的長度關係，可得到 $\cos^2\frac{x}{2}=\frac{1+\cos x}{2}$ 與 $\sin^2\frac{x}{2}=\frac{1-\cos x}{2}$。

若要進一步寫成平方根形式，需注意象限與符號：

$$
\sin\frac{x}{2}=\pm\sqrt{\frac{1-\cos x}{2}},\qquad
\cos\frac{x}{2}=\pm\sqrt{\frac{1+\cos x}{2}}.
$$

符號由 $x/2$ 所在象限決定。

### 4.6 積化和差與和差化積

這一組公式在訊號處理與積分化簡中特別常見。

常用的積化和差公式有

$$
\sin A\sin B=\frac{1}{2}\bigl[\cos(A-B)-\cos(A+B)\bigr],
$$

$$
\cos A\cos B=\frac{1}{2}\bigl[\cos(A-B)+\cos(A+B)\bigr],
$$

$$
\sin A\cos B=\frac{1}{2}\bigl[\sin(A+B)+\sin(A-B)\bigr].
$$

而和差化積公式有

$$
\sin A+\sin B=2\sin\frac{A+B}{2}\cos\frac{A-B}{2},
$$

$$
\sin A-\sin B=2\cos\frac{A+B}{2}\sin\frac{A-B}{2},
$$

$$
\cos A+\cos B=2\cos\frac{A+B}{2}\cos\frac{A-B}{2},
$$

$$
\cos A-\cos B=-2\sin\frac{A+B}{2}\sin\frac{A-B}{2}.
$$

#### 證明示例

由差角與和角公式，

$$
\cos(A-B)=\cos A\cos B+\sin A\sin B,
$$

$$
\cos(A+B)=\cos A\cos B-\sin A\sin B.
$$

兩式相減得

$$
\cos(A-B)-\cos(A+B)=2\sin A\sin B,
$$

因此

$$
\sin A\sin B=\frac{1}{2}\bigl[\cos(A-B)-\cos(A+B)\bigr].
$$

其餘公式可用同樣方式，由和差角公式相加或相減得到。

#### 例 2：化簡 $\sin x\cos x$

由倍角公式

$$
\sin 2x=2\sin x\cos x
$$

可得

$$
\sin x\cos x=\frac{1}{2}\sin 2x.
$$

這種變形在積分中非常常見。

本節所有公式都用 1,000 組隨機角代入過，左右兩邊相差不到 $10^{-11}$（已驗證；這是檢查有沒有抄錯，不是證明）。

## 5. 反三角函數與微積分關係

### 5.1 反三角函數的主值

由於 $\sin x,\cos x,\tan x$ 都不是整體單射，所以要定義反函數，必須先限制區間。

常用主值區間為：

- $\arcsin x:[-1,1]\to\left[-\frac{\pi}{2},\frac{\pi}{2}\right]$
- $\arccos x:[-1,1]\to[0,\pi]$
- $\arctan x:\mathbb{R}\to\left(-\frac{\pi}{2},\frac{\pi}{2}\right)$

也就是說，

$$
y=\arcsin x \iff \sin y=x,\quad y\in\left[-\frac{\pi}{2},\frac{\pi}{2}\right],
$$

$$
y=\arccos x \iff \cos y=x,\quad y\in[0,\pi],
$$

$$
y=\arctan x \iff \tan y=x,\quad y\in\left(-\frac{\pi}{2},\frac{\pi}{2}\right).
$$

**兩個常見陷阱（已驗證）**

- $\sin(\arcsin x)=x$ 永遠成立，但 $\arcsin(\sin x)=x$ 只在主值區間內成立。例如 $\arcsin(\sin 2)=\pi-2\approx1.142$，不是 $2$。
- 由座標 $(x,y)$ 求角度時，用 $\arctan(y/x)$ 會分不出相反的兩個方向： $(-1,-1)$ 會得到 $45^\circ$，正確是 $-135^\circ$。程式裡要用 `atan2(y, x)`。

### 5.2 兩個基本極限與弧度制

微積分中的關鍵是下面兩個極限：

$$
\lim_{h\to 0}\frac{\sin h}{h}=1,
$$

$$
\lim_{h\to 0}\frac{\cos h-1}{h}=0.
$$

![上：弧長等於 h；下：三塊面積夾出 sin h < h < tan h](figures/trig-limit.svg)

在這張圖中，上半板表示在單位圓裡若角度用弧度表示，角 $h$ 對應的弧長就是 $h$ 本身；下半板則呈現 $0\lt h\lt\pi/2$ 時 $\sin h \lt h \lt \tan h$ 的幾何夾擠（比較三塊面積），因此可進一步推出 $1 \lt \frac{h}{\sin h} \lt \frac{1}{\cos h}$，在 $h\to 0$ 時夾出 $\frac{\sin h}{h}\to 1$。 $h\lt0$ 時， $\sin h/h$ 是偶函數，結果相同。

第一個極限若用幾何夾擠可以證明，第二個則可由

$$
\cos h-1=-2\sin^2\frac{h}{2}
$$

得到：

$$
\left|\frac{\cos h-1}{h}\right|
=2\left|\frac{\sin^2(h/2)}{h}\right|
=\left|\frac{\sin(h/2)}{h/2}\right|\cdot|\sin(h/2)|
\to 1\cdot 0=0.
$$

第一個極限依賴弧度制：若 $h$ 用角度表示， $\sin h/h\to\pi/180\approx0.01745$，不是 $1$。第二個極限則不受影響，用角度制仍是 $0$（已驗證）。

### 5.3 $\sin x,\cos x,\tan x$ 的導數

#### 定理

$$
\frac{d}{dx}\sin x=\cos x,\qquad
\frac{d}{dx}\cos x=-\sin x,\qquad
\frac{d}{dx}\tan x=\sec^2 x.
$$

#### 證明 $\frac{d}{dx}\sin x=\cos x$

由導數定義，

$$
\frac{d}{dx}\sin x
=\lim_{h\to 0}\frac{\sin(x+h)-\sin x}{h}.
$$

用和角公式展開：

$$
\sin(x+h)=\sin x\cos h+\cos x\sin h.
$$

因此

$$
\frac{\sin(x+h)-\sin x}{h}
=\sin x\cdot\frac{\cos h-1}{h}+\cos x\cdot\frac{\sin h}{h}.
$$

令 $h\to 0$，由上一節兩個極限得到

$$
\frac{d}{dx}\sin x=\sin x\cdot 0+\cos x\cdot 1=\cos x.
$$

#### 證明 $\frac{d}{dx}\cos x=-\sin x$

同理，

$$
\frac{d}{dx}\cos x
=\lim_{h\to 0}\frac{\cos(x+h)-\cos x}{h}.
$$

由和角公式，

$$
\cos(x+h)=\cos x\cos h-\sin x\sin h.
$$

所以

$$
\frac{\cos(x+h)-\cos x}{h}
=\cos x\cdot\frac{\cos h-1}{h}-\sin x\cdot\frac{\sin h}{h}.
$$

令 $h\to 0$，得

$$
\frac{d}{dx}\cos x=-\sin x.
$$

#### 證明 $\frac{d}{dx}\tan x=\sec^2 x$

由

$$
\tan x=\frac{\sin x}{\cos x}
$$

與商法則，

$$
\frac{d}{dx}\tan x
=\frac{\cos x\cdot\cos x-\sin x\cdot(-\sin x)}{\cos^2 x}
=\frac{\cos^2 x+\sin^2 x}{\cos^2 x}
=\frac{1}{\cos^2 x}
=\sec^2 x.
$$

### 5.4 反三角函數的導數

#### $\arcsin x$ 的導數

令

$$
y=\arcsin x,
$$

則

$$
\sin y=x.
$$

兩邊對 $x$ 微分：

$$
\cos y\cdot \frac{dy}{dx}=1.
$$

因此

$$
\frac{dy}{dx}=\frac{1}{\cos y}.
$$

又由 $\sin y=x$ 和畢氏恆等式，

$$
\cos y=\sqrt{1-\sin^2 y}=\sqrt{1-x^2}.
$$

這裡取正號，是因為 $y\in[-\pi/2,\pi/2]$ 時 $\cos y\ge 0$。故

$$
\frac{d}{dx}\arcsin x=\frac{1}{\sqrt{1-x^2}},\qquad |x|\lt1.
$$

同理可得

$$
\frac{d}{dx}\arccos x=-\frac{1}{\sqrt{1-x^2}},\qquad |x|\lt1.
$$

#### $\arctan x$ 的導數

令

$$
y=\arctan x,
$$

則

$$
\tan y=x.
$$

兩邊微分得

$$
\sec^2 y\cdot\frac{dy}{dx}=1.
$$

所以

$$
\frac{dy}{dx}=\frac{1}{\sec^2 y}.
$$

由 $1+\tan^2 y=\sec^2 y$ 與 $\tan y=x$ 得

$$
\sec^2 y=1+x^2.
$$

因此

$$
\frac{d}{dx}\arctan x=\frac{1}{1+x^2}.
$$

### 5.5 常用積分

由導數公式可立刻得到

$$
\int \sin x\thinspace dx=-\cos x+C,
$$

$$
\int \cos x\thinspace dx=\sin x+C,
$$

$$
\int \sec^2 x\thinspace dx=\tan x+C.
$$

由反三角函數導數又可得到

$$
\int \frac{1}{\sqrt{1-x^2}}\thinspace dx=\arcsin x+C,
$$

$$
\int \frac{1}{\sqrt{1-x^2}}\thinspace dx=-\arccos x+C,
$$

$$
\int \frac{1}{1+x^2}\thinspace dx=\arctan x+C.
$$

前兩式看似不同，其實只差常數： $\arcsin x+\arccos x=\pi/2$（已驗證），所以兩個 $C$ 不是同一個數。

## 6. AI 與工程中的應用

三角函數在 AI 中最常見的角色，不是「拿來解三角形」，而是「拿來表示週期、相位、位置與方向」。

### 6.1 週期特徵編碼

許多資料有明顯週期性，例如：

- 一天中的時間
- 一週中的日期
- 一年中的季節
- 感測器的週期振動

若直接把時間 $t$ 當成一個實數輸入模型，會出現邊界不連續問題。例如 23:59 和 00:01 實際上非常接近，但數值上卻分別接近一天的尾端與開頭。

一個標準做法是使用

$$
\left(\sin\frac{2\pi t}{T},\ \cos\frac{2\pi t}{T}\right)
$$

來表示週期長度為 $T$ 的時間變數。這樣有三個好處：

1. 週期起點與終點會自然接在一起。
2. 特徵被放到單位圓上，尺度穩定。
3. 相位差會以幾何方式反映在向量角度上。

兩個都要用：只用 $\sin$ 的話，3 點與 9 點的值相同，模型分不出來（已驗證）。

#### 例 3：一天中的小時編碼

若 $t$ 表示一天中的小時數， $T=24$，則

$$
\phi(t)=\left(\sin\frac{2\pi t}{24},\ \cos\frac{2\pi t}{24}\right).
$$

此時 $t=23$ 和 $t=0$ 在平面上會落在彼此接近的位置，而不會像直接使用數值時相差 23。圓上的距離是 $0.261$，和 0 點到 1 點一樣；最遠的 12 點則是 $2$（已驗證）。

![上：24 小時排在圓上，23 與 0 相鄰；下：359° 與 1° 相鄰](figures/trig-cyclic.svg)

把週期時間或方向角改寫成正弦餘弦對，會把原本有邊界斷裂的一維數值，轉成單位圓上的二維連續表示，因此週期起點與終點、接近的方向角，都會在幾何上保持接近。

### 6.2 Fourier features 與頻率表示

神經網路對低頻函數通常較容易擬合，對高頻細節則可能較慢，這種現象稱為 spectral bias（搜尋，來源同下方論文）。為了讓模型更容易表示快速變化，可以先把輸入映射成多個不同頻率的正弦餘弦特徵，例如

$$
\gamma(x)=
\bigl[
\sin(2\pi b_1 x),\cos(2\pi b_1 x),
\sin(2\pi b_2 x),\cos(2\pi b_2 x),
\ldots
\bigr].
$$

![低頻波、高頻波與兩者相加的訊號](figures/trig-fourier.svg)

低頻成分先描述整體輪廓，高頻成分再補上局部細節；把輸入映射到多個不同頻率的正弦餘弦特徵後，模型會更容易表示快速變化的訊號。

**小實驗（已驗證）**：讓兩層、每層 64 個 tanh 的小網路去擬合圖中的 $\sin(2\pi x)+0.35\sin(8\pi x)$，看高頻那一項學到幾成（3 次平均）：

| 訓練步數 | 300 | 1,000 | 3,000 |
|---|---|---|---|
| 直接輸入 $x$ | 17% | 68% | 96% |
| 先轉成 Fourier 特徵 | 100% | 100% | 100% |

兩者的低頻項在 300 步時都已學到 98% 以上，差別只在高頻。不過這個例子對 Fourier 特徵很有利：我給的頻率 $b=1,2,4,8$ 剛好包含答案的 1 與 4。實際問題不知道頻率，要自己調；[Fourier features 論文](https://arxiv.org/abs/2006.10739)也指出，頻率的大小決定模型偏向欠擬合或過擬合（搜尋）。

這種表示稱為 Fourier features。其核心想法是：

- 低頻項描述整體趨勢；
- 高頻項描述細節變化；
- 把輸入先投影到多個頻率空間，有助於模型表示複雜訊號。

這類做法常出現在隱式神經表示、座標型網路與某些時間序列模型中。

### 6.3 位置與時間訊號表示

三角函數也常被用來表示位置或順序資訊。典型例子是正弦位置編碼：

$$
\mathrm{PE}(\text{pos},2i)=\sin\left(\frac{\text{pos}}{10000^{2i/d}}\right),
$$

$$
\mathrm{PE}(\text{pos},2i+1)=\cos\left(\frac{\text{pos}}{10000^{2i/d}}\right).
$$

這種表示同時使用不同頻率，使模型可以在不同尺度上感知位置差異。從數學角度看，它利用了三角函數天然適合表示相位與頻率的特性。

更具體地說，把位置往後移 $k$，每一對 $(\sin,\cos)$ 就是旋轉一個只和 $k$ 有關的角度（令 $\omega_i=10000^{-2i/d}$）：

$$
\begin{pmatrix}\sin\omega_i(\text{pos}+k)\cr \cos\omega_i(\text{pos}+k)\end{pmatrix}
=\begin{pmatrix}\cos\omega_i k & \sin\omega_i k\cr -\sin\omega_i k & \cos\omega_i k\end{pmatrix}
\begin{pmatrix}\sin\omega_i\text{pos}\cr \cos\omega_i\text{pos}\end{pmatrix}.
$$

這就是和角公式（已驗證）。把「旋轉」直接用在 Q 與 K 上，就是 [RoPE](KV-Cache.md#142-rope旋轉位置編碼現代主流)。

### 6.4 為什麼常用 $(\cos\theta,\sin\theta)$ 或 $(\sin\theta,\cos\theta)$ 取代直接用角度？

在機器學習與機器人中，若要預測方向角 $\theta$，直接回歸一個角度值常會遇到環狀不連續問題。例如：

- $1^\circ$ 和 $359^\circ$ 的幾何方向非常接近；
- 但若直接用數值比較，它們差了 $358^\circ$。

連平均都會出錯：兩者數值平均是 $180^\circ$，剛好指向反方向；先平均向量再取角度，才得到 $0^\circ$（已驗證）。

改用一對週期特徵，例如

$$
(\cos\theta,\sin\theta)
$$

後，方向資訊會被嵌入到單位圓上，鄰近方向會在向量空間中保持鄰近。實作時用 $(\sin\theta,\cos\theta)$ 或 $(\cos\theta,\sin\theta)$ 都可以，重點是保持一致。把模型輸出的 $(c,s)$ 換回角度時用 `atan2(s, c)`，輸出不必剛好在單位圓上。這對方向估計、姿態預測、循環時間表示都非常實用。這和 `6.1` 的時間週期編碼是同一個想法：都是把環狀變數嵌入單位圓，只是實作時可能採用不同的座標排列慣例。

### 6.5 2D 旋轉矩陣與座標變換

若平面上一點為 $(x,y)$，逆時針旋轉角度 $\theta$ 後，得到的新座標為

$$
\begin{pmatrix}
x'\cr
y'
\end{pmatrix}
= \begin{pmatrix}
\cos\theta & -\sin\theta\cr
\sin\theta & \cos\theta
\end{pmatrix}
\begin{pmatrix}
x\cr
y
\end{pmatrix}.
$$

![點 P 旋轉 θ 後到 P′，長度不變、座標改變](figures/trig-rotate-point.svg)

旋轉矩陣可以看成把向量整體逆時針轉過 $\theta$；同一個點在旋轉前後長度不變，但它在座標軸上的投影會改變，因此得到新的座標 $(x',y')$。

也就是

$$
x'=x\cos\theta-y\sin\theta,\qquad
y'=x\sin\theta+y\cos\theta.
$$

這個公式在下列場景都很常見：

- 電腦圖學中的物件旋轉
- 機器人中的平面位姿更新
- SLAM 與座標系轉換（座標軸轉 $\theta$、點不動時，要用反方向 $R(-\theta)$，這是常見的正負號錯誤）
- 影像與點雲的剛體變換

#### 例 4：旋轉 $(1,0)$

把向量 $(1,0)$ 逆時針旋轉 $\theta$，得到

$$
\begin{pmatrix}
\cos\theta\cr
\sin\theta
\end{pmatrix},
$$

這再次說明單位圓定義與旋轉幾何本質上是同一件事。

### 6.6 圖學與機器人中的方向表示

在圖學與機器人中，方向通常不是孤立存在，而是與位置、速度、角速度、感測器量測一起出現。

![機器人位置 p、朝向向量與左方向量](figures/trig-heading.svg)

在機器人與圖學中，朝向角 $\theta$ 常先轉成方向向量 $(\cos\theta,\sin\theta)$，再用來描述前進方向、控制更新或局部座標軸的朝向。

三角函數扮演的角色包括：

- 把朝向角轉成方向向量；
- 把局部座標系轉換到全域座標系；
- 描述週期運動，例如擺動、步態與振動；
- 在學習模型中把角度變數轉成較平滑、較適合優化的特徵。

更高維的旋轉理論會延伸到旋轉矩陣、四元數與李群，但 2D 情況下的核心仍然是 $\sin$ 與 $\cos$。

## 7. 小結與常用公式速查表

### 7.1 小結

三角函數可以從兩個角度理解：

- 幾何上，它描述角度、邊比、座標與旋轉。
- 分析上，它描述週期、波動、相位與頻率。

在理論上，和差角公式是許多公式的樞紐；在應用上， $(\sin\theta,\cos\theta)$、週期編碼與旋轉矩陣則是最常見的實務形式。

### 7.2 常用公式速查表

| 類別 | 公式 |
|---|---|
| 基本定義 | $\tan x=\dfrac{\sin x}{\cos x}$， $\cot x=\dfrac{\cos x}{\sin x}$ |
| 倒數關係 | $\sec x=\dfrac{1}{\cos x}$， $\csc x=\dfrac{1}{\sin x}$ |
| 畢氏恆等式 | $\sin^2 x+\cos^2 x=1$ |
| 正切版本 | $1+\tan^2 x=\sec^2 x$， $1+\cot^2 x=\csc^2 x$ |
| 和角公式 | $\sin(\alpha+\beta)=\sin\alpha\cos\beta+\cos\alpha\sin\beta$ |
| 和角公式 | $\cos(\alpha+\beta)=\cos\alpha\cos\beta-\sin\alpha\sin\beta$ |
| 差角公式 | $\sin(\alpha-\beta)=\sin\alpha\cos\beta-\cos\alpha\sin\beta$ |
| 差角公式 | $\cos(\alpha-\beta)=\cos\alpha\cos\beta+\sin\alpha\sin\beta$ |
| 倍角公式 | $\sin 2x=2\sin x\cos x$ |
| 倍角公式 | $\cos 2x=\cos^2 x-\sin^2 x=2\cos^2 x-1=1-2\sin^2 x$ |
| 和差化積 | $\cos A-\cos B=-2\sin\dfrac{A+B}{2}\sin\dfrac{A-B}{2}$（其餘見 §4.6） |
| 半角公式 | $\sin^2\dfrac{x}{2}=\dfrac{1-\cos x}{2}$， $\cos^2\dfrac{x}{2}=\dfrac{1+\cos x}{2}$ |
| 導數 | $(\sin x)'=\cos x$， $(\cos x)'=-\sin x$， $(\tan x)'=\sec^2 x$ |
| 反函數導數 | $(\arcsin x)'=\dfrac{1}{\sqrt{1-x^2}}$， $(\arccos x)'=-\dfrac{1}{\sqrt{1-x^2}}$， $(\arctan x)'=\dfrac{1}{1+x^2}$ |
| 積分 | $\int \sin x\thinspace dx=-\cos x+C$， $\int \cos x\thinspace dx=\sin x+C$ |
| 反三角積分 | $\int \dfrac{1}{\sqrt{1-x^2}}\thinspace dx=\arcsin x+C=-\arccos x+C$， $\int \dfrac{1}{1+x^2}\thinspace dx=\arctan x+C$ |

若把本篇濃縮成一句話，可以說：三角函數是把「角度」轉成「可運算的座標與訊號」的語言，而這正是它在數學、AI 與工程中持續重要的原因。

## 8. 更正紀錄、沒有涵蓋與相關筆記

**這次更正的地方**

| 位置 | 原文 | 更正 |
|---|---|---|
| §4.2 | 同一個 $x$ 既是角度又是座標（ $x=\cos x$） | 座標改用 $u,v$ |
| §4.2、§4.3 | 沒寫除法與 $\tan$ 的條件 | 補上 $\cos x\neq0$ 等條件 |
| §4.6 | 和差化積缺 $\cos A-\cos B$ | 補上 |
| §5.1 | 主值定義缺 $\arccos$ | 補上 |
| §5.2 | 用角度制時「上式不會等於 $1$」，但上式的極限是 $0$ | 只有 $\sin h/h$ 受影響， $(\cos h-1)/h$ 仍趨近 $0$ |
| §5.2 | $\sin h\lt h\lt\tan h$ 沒寫範圍 | 補上 $0\lt h\lt\pi/2$ |
| §6.2 的圖 | 標示 $0.35\sin(8\pi x)$，畫出來的比例卻約 $0.65$ | 按公式重畫 |

原本 11 張 TikZ 圖在 GitHub 與網頁上只會顯示原始碼：10 張改成 SVG，1 張和 §2.2 的單位圓圖重複，已合併。

**沒有涵蓋**：正弦定理與餘弦定理、球面三角、雙曲函數、三角函數的級數定義（見 [泰勒展開](Taylor.md)）、三維旋轉與四元數。

**相關筆記**：[歐拉恆等式](Euler-Identity.md)、[傅立葉級數](Fourier-Series.md)、[泰勒展開](Taylor.md)、[複變函數](Complex-Analysis.md)、[KV Cache 與位置編碼](KV-Cache.md)。
