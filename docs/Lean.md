# Lean：寫證明的程式語言

Lean 可以用一句話說完：**它既是程式語言，也是證明檢查器；你把數學證明寫成程式，電腦逐步檢查，只要有一步不成立就不會通過。** 它近年受到重視，一方面因為數學家用它共建大型數學庫，另一方面因為它能檢查 AI 寫出來的證明。

本筆記的做法是：先看能執行的小例子，再說明程式為什麼能當證明，最後談它保證什麼、不保證什麼。所有標為 `lean` 的程式碼都用官方 Lean 4.37.1 執行過；除了 §8.1，都只用內建功能，沒有使用 Mathlib。數字的來源與可信度，在 §10 逐項標註。

## 0. 超白話版本

1. **命題是題目，證明是答案**：Lean 像一位不會累、也不通融的閱卷老師。
2. **你可以用任何方法找答案**：自己想、用自動工具、請 AI 猜都行。
3. **只看答案對不對**：最後由一個很小的核心程式檢查，不管答案是誰寫的。
4. **但它不管題目出得對不對**：題目寫錯，答對了也沒有意義。

![Lean：檢查流程、命題與型別的對應、歸納法的證明狀態、保證的範圍](figures/lean-overview.svg)

## 1. 先當一般程式語言

```lean
def total : Nat → Nat
  | 0 => 0
  | n + 1 => total n + (n + 1)

#eval total 100
```

`total n` 是 $1+2+\cdots+n$，最後一行印出 5050（已驗證）。測試幾個例子只能說「這幾個對」；Lean 可以進一步**證明它對所有 $n$ 都對**。

## 2. 第一個證明：高斯求和

$$
2\thinspace(1+2+\cdots+n)=n(n+1)
$$

```lean
theorem gauss (n : Nat) : 2 * total n = n * (n + 1) := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [total, Nat.mul_add, ih, Nat.add_mul]
    omega
```

這就是數學歸納法，通過檢查（已驗證）：

- `theorem gauss (n : Nat) : …` 是命題，`by` 之後是證明。
- `zero` 是起始情形，`rfl` 表示「兩邊算出來一樣」。
- `succ` 是從 $k$ 推到 $k+1$，`ih` 是歸納假設。
- `simp only` 用列出的等式改寫；`omega` 自動處理整數的線性算術。

寫證明時，Lean 隨時顯示**目前還要證什麼**。在 `succ` 那一步，它印出（已驗證）：

```text
k : Nat
ih : 2 * total k = k * (k + 1)
⊢ 2 * total (k + 1) = (k + 1) * (k + 1 + 1)
```

`⊢` 上面幾行是已知，`⊢` 後面是目標。寫證明就像玩遊戲：每下一個指令，目標變簡單一點，直到沒有目標為止。這些指令叫**策略**（tactic）。

## 3. 為什麼程式能當證明

核心想法叫 **Curry–Howard 對應**（記憶）：

| 數學 | 程式 |
|---|---|
| 命題 | 型別 |
| 證明 | 屬於該型別的一個值 |
| 若 P 則 Q | 把 P 的證明變成 Q 的證明的函數 |
| P 且 Q | 一對證明 |
| 對所有 $n$， $P(n)$ | 輸入 $n$、輸出 $P(n)$ 的證明的函數 |
| 歸納法 | 遞迴函數 |

所以證明「P 且 Q」推得「Q 且 P」，只是寫一個把兩個元素對調的函數（已驗證）：

```lean
theorem and_swap' (p q : Prop) : p ∧ q → q ∧ p :=
  fun h => ⟨h.2, h.1⟩
```

**檢查證明，就是檢查型別。** 策略只是幫你產生這種函數的工具；產生出來的函數才是真正被檢查的證明。

表格最後兩列需要「型別可以隨數值改變」，例如 `2 * total n = n * (n + 1)` 這個型別就含有 $n$。這叫**依值型別**（dependent type），一般程式語言大多沒有。

最後一列也說明了為什麼 Lean 要求能用在證明裡的函數一定會停：如果允許永不停止的遞迴，就能寫出「無窮循環的證明」，什麼都證得出來。

### 3.1 依值型別：型別裡可以放數值

一句話：一般語言只能說「這是一個串列」，Lean 可以說「這是一個長度剛好是 3 的串列」。像標籤從「螺絲」變成「螺絲，直徑 5 mm」，尺寸不合的零件在組裝前就會被退回。

**經典例子：把長度寫進型別**（已驗證）：

```lean
inductive Vec (α : Type) : Nat → Type where
  | nil : Vec α 0                               -- 空的，長度 0
  | cons {n : Nat} : α → Vec α n → Vec α (n+1)  -- 多放一個，長度加 1

namespace Vec

def head {α : Type} {n : Nat} : Vec α (n+1) → α
  | cons x _ => x

def zipAdd {n : Nat} : Vec Nat n → Vec Nat n → Vec Nat n
  | nil, nil => nil
  | cons x a, cons y b => cons (x + y) (zipAdd a b)

def append {α : Type} {m n : Nat} :
    Vec α m → Vec α n → Vec α (n + m)
  | nil, w => w
  | cons x v, w => cons x (append v w)

end Vec

def v3 : Vec Nat 3 := .cons 1 (.cons 2 (.cons 3 .nil))
def v2 : Vec Nat 2 := .cons 10 (.cons 20 .nil)

#eval v3.head           -- 1
#check Vec.append v3 v2 -- Vec Nat (2 + 3)
```

`head` 的輸入長度是 `n+1`，也就是至少有一個元素。所以對空串列取 `head` ，或把長度 3 與長度 2 的串列交給 `zipAdd` 逐項相加，都在編譯時被擋下（已驗證）。多數語言要到執行時才會出錯。

![依值型別：長度寫進型別、兩種基本形式、n+0 與 0+n 的差別、型別的層級](figures/lean-dependent.svg)

**兩種基本形式：**

| 形式 | 白話 | 對應的數學 |
|---|---|---|
| `(n : Nat) → P n` | 輸入 $n$，輸出的型別隨 $n$ 改變 | 對所有 $n$， $P(n)$ |
| `{ n : Nat // P n }` | 一個值，附上它滿足 $P$ 的證明 | 滿足 $P$ 的那些 $n$ |

這就是命題能寫成型別的原因：「對所有 $n$， $n+0=n$」裡面有 $n$，型別若不能含有數值，連這句話都寫不出來。第二種形式的例子是「平方等於 49 的自然數」，寫 7 通過，寫 6 會因為證不出 $6\times6=49$ 而被擋下（已驗證）：

```lean
def sq : { n : Nat // n * n = 49 } := ⟨7, rfl⟩

def get (a : Array Nat) (i : Nat) (h : i < a.size) : Nat := a[i]
```

`get` 是實用的例子：取陣列元素要附上「索引在範圍內」的證明。拿掉 `h` 就編譯失敗，訊息要求證明 `i < a.size`（已驗證）。不想證明時可以寫 `a[i]?`，它回傳「可能沒有」的結果。

**最惱人的地方： $n+0$ 與 $0+n$ 待遇不同。** 數學上都等於 $n$，Lean 的反應卻不一樣（已驗證）：

```lean
example (n : Nat) : n + 0 = n := rfl            -- 直接算就相等
example (n : Nat) : 0 + n = n := Nat.zero_add n -- 寫 rfl 會失敗

example (n : Nat) (v : Vec Nat (n + 0)) : Vec Nat n := v
example (n : Nat) (v : Vec Nat (0 + n)) : Vec Nat n :=
  Nat.zero_add n ▸ v                            -- 要先轉換
```

加法是對第二個數遞迴定義的（§4 會自己做一次），第二個數是未知的 $n$ 時就算不下去，只能靠歸納法證明。上面的 `append` 把長度寫成 `n + m` 也是這個原因，寫成 `m + n` 會編譯失敗（已驗證）。所以實務上常少用依值型別：先寫普通的串列，再另外證明長度的定理（記憶）。

**型別也有型別。** `3` 的型別是 `Nat`， `Nat` 的型別是 `Type`， `Type` 的型別是 `Type 1`，一直往上。寫 `Type : Type` 會被拒絕（已驗證）；允許它會引出類似「所有集合的集合」的矛盾，稱為 Girard 悖論（記憶）。

**和 AI 的關係。** 神經網路常見的錯誤是矩陣形狀不合。把形狀寫進型別， $m\times n$ 就只能乘 $n\times p$，接錯會在編譯時被擋下（已驗證，小例子）；PyTorch 則在執行時才檢查（記憶）。

## 4. 從零開始：連加法都自己造

不用內建的自然數，自己定義一套，並證明 $a+b=b+a$（已驗證）：

```lean
inductive N where
  | zero : N
  | succ : N → N

def N.add : N → N → N
  | a, .zero => a
  | a, .succ b => .succ (N.add a b)

theorem N.zero_add (a : N) : N.add .zero a = a := by
  induction a with
  | zero => rfl
  | succ k ih => simp only [N.add, ih]

theorem N.succ_add (a b : N) :
    N.add (.succ a) b = .succ (N.add a b) := by
  induction b with
  | zero => rfl
  | succ k ih => simp only [N.add, ih]

theorem N.add_comm (a b : N) : N.add a b = N.add b a := by
  induction b with
  | zero => simp only [N.add, N.zero_add]
  | succ k ih => simp only [N.add, N.succ_add, ih]
```

第一段說「自然數不是 0，就是某數的下一個」，第二段用遞迴定義加法。交換律並不是一步就有，要先證兩個小引理。整個數學庫就是這樣一層一層疊起來的。

## 5. 稍難的例子：根號 2 是無理數

若 $\sqrt2=a/b$，則 $a^2=2b^2$。下面證明自然數中這只在 $b=0$ 時成立，所以沒有這種分數（已驗證）：

```lean
theorem sqrt2 (b : Nat) : ∀ a, a * a = 2 * (b * b) → b = 0 := by
  induction b using Nat.strongRecOn with
  | ind b ih =>
    intro a h
    cases Nat.eq_zero_or_pos b with
    | inl h0 => exact h0
    | inr hb =>
      -- a 一定是偶數
      have ha : a % 2 = 0 := by
        cases Nat.mod_two_eq_zero_or_one a with
        | inl h1 => exact h1
        | inr h1 =>
          have h2 : (a * a) % 2 = 1 := by rw [Nat.mul_mod, h1]
          omega
      -- 寫成 a = 2c，得到 b² = 2c²
      obtain ⟨c, hc⟩ : ∃ c, a = 2 * c := ⟨a / 2, by omega⟩
      subst hc
      have h3 : b * b = 2 * (c * c) := by
        have : 2 * c * (2 * c) = 4 * (c * c) := by
          rw [Nat.mul_mul_mul_comm]
        omega
      -- c 比 b 小，所以能用歸納假設
      have hlt : c < b := by
        apply Nat.lt_of_not_le
        intro hle
        have h4 := Nat.mul_le_mul hle hle
        have h5 := Nat.mul_pos hb hb
        omega
      have hc0 := ih c hlt b h3
      subst hc0
      have h5 := Nat.mul_pos hb hb
      omega
```

紙上證明約三句話，這裡要三十多行。原因是「顯然」二字不能用：例如「 $c$ 比 $b$ 小」也得交代理由。使用 Mathlib 時會短很多（見 §8.1），因為這些小事實已經有人證過。

## 6. 寫錯時會怎樣

我故意寫錯幾個例子（已驗證）：

| 寫法 | Lean 的反應 |
|---|---|
| 用 `omega` 證明 `n + 1 = n` | 錯誤，並描述可能的反例 |
| 用 `sorry` 跳過證明 | 放行但警告 |
| 定義永不停止的函數 | 錯誤：無法證明會終止 |
| 數字加文字 | 型別錯誤 |

`sorry` 讓人先搭骨架、之後再補。`#print axioms` 可列出一個定理最後依賴哪些公理，藉此查出沒補的洞（已驗證）：

| 定理 | 依賴的公理 |
|---|---|
| `and_swap'` | 沒有 |
| `N.add_comm` | `propext` |
| `gauss`、`sqrt2` | `propext`、`Classical.choice`、`Quot.sound` |
| 用 `sorry` 的假證明 | `sorryAx` |

中間三個是 Lean 的標準公理。看到 `sorryAx`，就表示證明還有洞。

## 7. 它保證什麼，不保證什麼

**保證**：證明確實推得出「寫下來的那個命題」。策略、數學庫、寫證明的人或 AI 都不必信任，只需信任核心檢查器與公理（命題用到的定義則屬於命題的一部分，要自己看懂）。搜尋摘要說核心約 5000 行 C++，但我沒有確認出處；也有人用 Lean 另寫了一個獨立的檢查器來互相核對（搜尋，[Lean4Lean](https://arxiv.org/abs/2403.14064)）。

**不保證**：那個命題就是你想說的意思。以下都能通過，或算出令人意外的結果（已驗證）：

| 寫法 | 結果 | 原因 |
|---|---|---|
| `2 - 3`（自然數） | 0 | 自然數減法不會變負 |
| `1 / 0`（自然數） | 0 | 約定除以 0 得 0 |
| 若自然數 `n < 0`，則 `n = 42` | 通過 | 前提不可能成立，等於什麼都沒說 |

所以看到「已用 Lean 證明」時，要檢查三件事：**命題寫得對不對、前提有沒有互相矛盾、有沒有 `sorryAx` 或自己加的公理。**

## 8. 生態與現況（搜尋，讀的是搜尋摘要，不是全文）

- **版本**：[Wikipedia](https://en.wikipedia.org/wiki/Lean_(proof_assistant)) 列出的穩定版是 4.37.1（2026 年 12 月）。
- **Mathlib**：社群共建的數學庫。同一頁說 2025 年 5 月時有超過 21 萬個定理、10 萬個定義，沒有查到更新的數字。
- **費馬最後定理**：[Kevin Buzzard 主持的形式化計畫](https://lean-lang.org/use-cases/flt)，經費到 2029 年 9 月，尚未查到 2026 年的進度。
- **球體堆積**：Math, Inc. 的 AI「Gauss」在 2026 年用約兩週完成 24 維情形的形式化。行數的說法不一：[該公司的說明](https://gwern.net/doc/math/2026-03-mathinc-completingtheformalproofofhigherdimensionalspherepacking.html) 指整個計畫由 7 萬行增加到約 20 萬行，[Scientific American](https://www.scientificamerican.com/article/what-happens-when-ai-starts-checking-mathematicians-work) 引述的是系統產生約 12 萬行。

同類工具還有 Coq（現名 Rocq）與 Isabelle；四色定理的形式化驗證就是用 Coq 完成的（記憶）。

### 8.1 Mathlib 怎麼用

一句話：Mathlib 是 Lean 的共用數學庫，別人證過的定理可以直接引用，還附有一批自動證明的策略。這一節的程式碼用官方 v4.37.1 版執行過；我只編譯了例子需要的模組，沒有編譯全庫。

**差別有多大。** §5 用三十多行證明的事，引用 Mathlib 只要一行，而且說的是真正的實數 $\sqrt2$，不必繞道 $a^2=2b^2$：

```lean
import Mathlib

example : Irrational (√2) := irrational_sqrt_two
```

![Mathlib：各領域的行數、自動策略、尋找定理、經典定理清單](figures/lean-mathlib.svg)

**規模與內容。** 直接數這一版的原始碼：8,785 個檔案、約 241 萬行、約 19.5 萬個 `theorem` 或 `lemma` 關鍵字（已驗證）。它收錄了本筆記庫談過的幾個主題（只確認檔案存在並讀過敘述，沒有編譯）：

- 中心極限定理，包含多維版本；證明思路見 [高斯分布 §7.4](Gaussian-distribution.md#74-用傅立葉變換看中心極限定理)。
- [布朗運動](Brownian-Motion.md) 的定義與基本性質，例如從任一時刻重新開始仍是布朗運動。
- 傅立葉變換把卷積變成乘法，見 [調和分析 §3.2](Harmonic-Analysis.md#32-卷積定理)。

有一份著名的 100 個定理清單，Mathlib 的紀錄檔中有 81 個列出了對應的證明（已驗證）。沒列的包括費馬最後定理、四色定理、質數定理；沒列不代表沒有人在別的專案做過。

**自動策略。** 以下全部通過（已驗證）：

```lean
example (a b : ℝ) :
    (a + b)^3 = a^3 + 3*a^2*b + 3*a*b^2 + b^3 := by ring
example (x y : ℝ) (h1 : 2*x + y ≤ 4) (h2 : x - y ≤ 2) :
    x ≤ 2 := by linarith
example (a b : ℝ) : 2*a*b ≤ a^2 + b^2 := by
  nlinarith [sq_nonneg (a - b)]
example : Nat.Prime 1000003 := by norm_num
example (x : ℝ) : 0 < x^2 + 1 := by positivity
```

| 策略 | 用途 |
|---|---|
| `ring` | 展開、化簡就成立的恆等式 |
| `linarith` | 由線性不等式推論 |
| `nlinarith` | 稍微非線性的不等式，可給提示 |
| `norm_num` | 具體數字的計算，例如判斷質數 |
| `positivity` | 證明式子是正的或非負 |

寫錯也擋得住：用 `ring` 證明 $(a+b)^2=a^2+b^2$ 會失敗，並顯示左邊多出 $2ab$（已驗證）。

**怎麼找到要的定理。** 這才是日常最花時間的事：

- **讓 Lean 找**：寫 `by exact?`，它會搜尋匯入的定理。問 `Irrational (√2)`，它回答 `exact irrational_sqrt_two`（已驗證）。
- **猜名字**：名稱照內容拼成，例如 `Nat.mul_le_mul` 是「自然數、相乘、小於等於」。
- **用搜尋網站**：Loogle 按形狀搜尋，LeanSearch 用自然語言搜尋（記憶）。

**安裝時最重要的一步**：先用 `lake exe cache get` 下載編譯好的檔案，否則要自己編譯（記憶）。我的環境連不到快取，自己編譯了例子需要的 1,635 個 Mathlib 檔案，花了約 15 分鐘（4 核心），編譯結果佔 2.4 GB；全庫有 8,785 個（已驗證）。

**要注意的地方：**

- Mathlib 與 Lean 的版本必須配對，定理名稱也常改，舊教學的程式碼可能不能用。
- 敘述偏向一般化，例如極限用「濾子」描述，不是課本的 ε–δ（記憶）。
- 實數的 $1/0$ 在 Mathlib 也等於 0（已驗證），讀定理時要留意有沒有「分母不為 0」的前提。
- AI 常寫出不存在的定理名稱，但 Lean 會立刻報錯。

### 8.2 型別類別：讓 Lean 自動查「有沒有資格」

一句話：型別類別（type class）是一張資格登記表。登記某個型別具備哪些運算與規則，之後要用時，Lean 會自動查表。定理只問「有沒有登記」，不問是什麼型別。

**三個動作：定義、登記、使用。** 這一節的兩段程式碼只用內建功能，已驗證：

```lean
class Shape (α : Type) where          -- 定義：有面積才算
  area : α → Nat

structure Sq where
  s : Nat
structure Rect where
  w : Nat
  h : Nat

instance : Shape Sq := ⟨fun x => x.s * x.s⟩      -- 登記
instance : Shape Rect := ⟨fun x => x.w * x.h⟩

def twice {α : Type} [Shape α] (x : α) : Nat :=  -- 使用
  2 * Shape.area x

#eval twice (Sq.mk 3)       -- 18
#eval twice (Rect.mk 2 5)   -- 20

instance {α β : Type} [Shape α] [Shape β] : Shape (α × β) :=
  ⟨fun p => Shape.area p.1 + Shape.area p.2⟩

#eval Shape.area ((Sq.mk 3, Rect.mk 2 5), Sq.mk 1)   -- 20
```

方括號 `[Shape α]` 的意思是「這一項請 Lean 自己去找」。最後一個登記是組合規則：兩個都有面積，配成一對也有面積，所以巢狀的組合不必另外登記。沒登記的型別會被擋下， `twice "abc"` 的錯誤是 `failed to synthesize instance of type class Shape String`（已驗證）。

![型別類別：登記與使用、自動組合、證明一次處處適用、條件寫多少適用多廣](figures/lean-typeclass.svg)

**規則也能登記。** 類別裡不只放運算，還能放必須附上證明的規則。下面自己定義一個小的「群」，把「可以消去」證明一次：

```lean
class MyGroup (G : Type) where
  mul : G → G → G
  one : G
  inv : G → G
  assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a, mul one a = a
  inv_mul : ∀ a, mul (inv a) a = one

open MyGroup

theorem cancel {G : Type} [MyGroup G] (a b c : G)
    (h : mul a b = mul a c) : b = c := by
  have h2 : mul (inv a) (mul a b) = mul (inv a) (mul a c) := by
    rw [h]
  rw [← assoc, ← assoc, inv_mul, one_mul, one_mul] at h2
  exact h2

instance : MyGroup Int :=
  ⟨(· + ·), 0, (- ·), Int.add_assoc, Int.zero_add, Int.add_left_neg⟩
instance : MyGroup Bool :=
  ⟨xor, false, id, by decide, by decide, by decide⟩

example (b c : Int) (h : 5 + b = 5 + c) : b = c :=
  cancel (5 : Int) b c h
example (a b c : Bool) (h : xor a b = xor a c) : b = c :=
  cancel a b c h

-- 自然數的加法配不出反元素
example : ¬ ∃ inv : Nat → Nat, ∀ a, inv a + a = 0 := by
  intro ⟨inv, h⟩
  have := h 1
  omega
```

同一個 `cancel` 立刻用在整數加法與真假值的 XOR 上，兩者除了「都是群」之外毫無關係。自然數的加法登記不了，最後一段證明了反元素不存在。（自然數的加法其實也能消去，只是理由不同，不能套用這個定理。）把共同性質抽象成群、只證明一次的想法見 [群論](Group-Theory.md)；這裡由電腦確實執行。

**Mathlib 的階層。** 代數結構在 Mathlib 排成階層：群包含幺半群，幺半群包含半群，登記了上層就自動擁有下層。粗略數關鍵字，約有 2,000 個類別、28,000 個登記（已驗證）。所以條件寫多少，定理就適用多廣：寫交換環 `CommRing` 時， `ring` 能證明 $(a+b)^2=a^2+2ab+b^2$；只寫環 `Ring` 時失敗（已驗證）。失敗才對，因為矩陣的 $ab$ 不一定等於 $ba$。

**常見的坑：**

- **加法與乘法分開**：查詢 `Group ℤ` 會失敗，因為 `Group` 用的是乘法符號；整數的加法要用 `AddCommGroup`（已驗證）。
- **重複登記沒有警告**：替自然數登記預設值 1，再登記 2，查到的是後來的 2（已驗證）。若兩條路徑得到不同的結構，定理會接不起來，俗稱菱形問題（記憶）。
- **換運算要換型別**：想把自然數的「取最大值」當成加法，慣例是包一層新型別，避免與原本的登記衝突（記憶）。

**和其他語言比較（記憶）**：想法來自 Haskell 的 type class，Rust 的 trait 也很相近。主要差別是，在那些語言裡「要滿足結合律」通常只寫在文件上，Lean 則要求附上證明。

### 8.3 自訂策略：自己寫「幫忙寫證明的程式」

一句話：策略是幫你寫證明的小程式，而 Lean 讓你用 Lean 自己來寫。策略像代筆，核心像審稿人：代筆可以隨便換，審稿標準不會變。這一節的程式碼只用內建功能，已驗證。

**最簡單：替常用步驟取名字。** 「一直拆到不能拆，每一塊都從已知條件裡找」：

```lean
macro "split_all" : tactic =>
  `(tactic| (repeat' constructor) <;> assumption)

example (p q r : Prop) (a : p) (b : q) (c : r) :
    (p ∧ q) ∧ (r ∧ p) := by split_all
```

少給 `q` 的證明就會失敗，並顯示卡在 `⊢ q`（已驗證）。

**可以擴充：一個名字，多種做法。** 用 `macro_rules` 替同一個策略登記好幾種做法，某一種失敗就換下一種：

```lean
syntax "easy" : tactic
macro_rules | `(tactic| easy) => `(tactic| assumption)
macro_rules | `(tactic| easy) => `(tactic| omega)

example (p : Prop) (h : p) : p := by easy
example (x y : Nat) (h : x < y) : x + 1 ≤ y := by easy
```

策略也能呼叫自己，成為小型的搜尋程式。下面這個會自動證明簡單的邏輯命題：

```lean
syntax "tauto_mini" : tactic
macro_rules | `(tactic| tauto_mini) => `(tactic| first
  | assumption
  | (intro h; tauto_mini)
  | (constructor <;> tauto_mini)
  | (apply Or.inl; tauto_mini)
  | (apply Or.inr; tauto_mini)
  | (cases ‹_ ∧ _›; tauto_mini)
  | (cases ‹_ ∨ _› <;> tauto_mini))

theorem and_flip (p q : Prop) : p ∧ q → q ∧ p := by tauto_mini
```

![自訂策略：三種寫法、策略與核心的分工、作弊的下場、先猜答案再驗算](figures/lean-tactic.svg)

**最有彈性：直接操作目標。** 這是內建 `assumption` 的簡化版，連錯誤訊息都能自己寫。檔案開頭要有前兩行：

```lean
import Lean
open Lean Elab Tactic Meta

elab "my_assumption" : tactic => withMainContext do
  let g ← getMainGoal                 -- 目前的目標
  let t ← g.getType
  for d in ← getLCtx do               -- 逐一看已知條件
    unless d.isImplementationDetail do
      if ← isDefEq d.type t then      -- 型別對得上？
        g.assign d.toExpr             -- 填進去，完成
        return
  throwError "找不到符合目標的已知條件：{t}"

example (p q : Prop) (_ : p) (hq : q) : q := by my_assumption
```

| 寫法 | 能做什麼 | 適合 |
|---|---|---|
| `macro` | 展開成既有的策略 | 重複的固定步驟 |
| `macro_rules` | 多種做法輪流試、可遞迴 | 小型搜尋 |
| `elab` | 讀目標、做計算、自己組證明 | 真正的演算法 |

**策略作弊也沒用。** 我寫了兩個作弊策略，拿來證明 $1+1=3$（已驗證）：

| 作弊方式 | 結果 |
|---|---|
| 不管目標是什麼，都交出「真」的證明 | 核心拒絕，錯誤是 `declaration type mismatch` |
| 直接宣告「先跳過」 | 可以編譯，但有警告，公理清單出現 `sorryAx` |

所以策略不必被信任，要信任的只有核心（§7）。這也是大家能放心使用別人寫的策略的原因。

**真實例子：`linarith`。** 依 Mathlib 原始碼的註解（讀過），它分三步：

1. 把要證的不等式反過來，當成已知。
2. 用一個「不受信任」的搜尋程式找出一組係數，使所有不等式乘上係數、相加後得到矛盾。
3. 用 `ring` 這類工具驗算，產生正式證明。

找答案難、驗答案容易，和 [NP 問題 §7.3](NP.md#73-驗證容易與強化學習) 是同一個想法。用 AI 寫證明也是這個架構，只是把「找」的部分換成神經網路。

**要注意的地方：**

- **先找現成的**：`simp`、`omega`、`grind` 往往就夠用。
- **遞迴可能停不下來**：寫一個只會呼叫自己的策略，Lean 會以超過遞迴深度上限的錯誤中止（已驗證）。
- **防寫錯，不等於防惡意**：`elab` 能執行任意程式，刻意的惡意程式碼可能動到 Lean 的環境。來源不可信時，應另外用獨立的檢查器重驗編譯結果（記憶；工具見 §8.4）。
- **產生的證明可能很醜**： `tauto_mini` 證 `and_flip` 產生的證明，比手寫的 `⟨h.2, h.1⟩` 長很多（已驗證）。結果正確，只是難讀。

### 8.4 Lake：編譯、套件與版本

一句話：Lake 是 Lean 附帶的專案管理工具，負責編譯、下載別人的套件，並記住每個套件的確切版本。相當於 Rust 的 Cargo（記憶）。這一節用 Lean 4.37.1 附的 Lake 5.0.0，在小專案上實際走過。

**建立專案**（已驗證）：

```bash
lake new demo      # 建立
cd demo
lake build         # 編譯，同時檢查所有證明
lake exe demo      # 執行，印出 Hello, world!
```

| 檔案 | 用途 |
|---|---|
| `lakefile.toml` | 專案設定：名稱、函式庫、執行檔、依賴 |
| `lean-toolchain` | 一行字，指定 Lean 的版本 |
| `Main.lean`、`Demo/Basic.lean` | 程式與證明 |
| `lake-manifest.json` | 每個依賴的確切版本，自動產生 |
| `.lake/` | 編譯結果，預設不提交到 Git |

它還附上 GitHub 的自動檢查設定，推送後會自動編譯。

![Lake：專案的檔案、只重編需要的部分、鎖定版本的實驗、三道檢查](figures/lean-lake.svg)

**只重編需要的部分。** 改一個檔案，只有它和用到它的檔案會重編。小專案全部重編也不到 1 秒，看不出差別；大專案就很明顯：§8.1 的 Mathlib 模組第一次編譯約 15 分鐘，之後再執行一次，確認「都是最新的」只要約 1 秒（已驗證，檔案已在記憶體中）。

**編譯就是檢查證明，但 `sorry` 只是警告**（已驗證）：

| 情況 | `lake build` | `lake build --wfail` |
|---|---|---|
| 證明正確 | 成功 | 成功 |
| 用 `sorry` 跳過 | 成功，只有警告 | 失敗 |
| 證明錯誤 | 失敗，指出檔案與行號 | 失敗 |

所以自動檢查若要擋住 `sorry`，要加上 `--wfail`。

**使用別人的套件。** 在 `lakefile.toml` 加上依賴，再執行 `lake update`；沒有更新就編譯，會報錯說清單不存在。以 Mathlib 為例：

```toml
[[require]]
name = "mathlib"
scope = "leanprover-community"
rev = "v4.37.1"
```

接著執行 `lake exe cache get` 下載編譯好的檔案（§8.1）。這段設定我沒有跑通，因為我的環境連不到 Lean 的套件目錄；下面的實驗用的是自己做的小套件，以 `git = "網址"` 指定來源。

**鎖定版本。** 設定檔寫的是「我要 `master` 分支」，清單記的是「實際用了哪一次提交」。實驗（已驗證）：套件提供把數字乘 3 的函數，主程式印出 $14\times3$；之後套件作者把它改成加 1000。

| 步驟 | 印出 |
|---|---|
| 加入依賴並編譯 | 42 |
| 套件改了，直接重新編譯 | 42 |
| 執行 `lake update` 之後 | 1014 |

別人的改動不會突然弄壞你的專案，要主動更新才生效。所以 `lake-manifest.json` 應該提交到 Git。

**重驗不可信的專案。** `lake check` 會把證明匯出，用核心重新檢查一遍，遇到非標準的公理就報錯，正好補上 §8.3 說的缺口。我的小專案含有 `sorry` 時，它拒絕並指出 `sorryAx` 被哪個定理使用（已驗證）。證明正確時通過，花了約 100 秒（已驗證）。它預設在隔離環境中執行，需要另外安裝 `bubblewrap`；我沒有安裝，所以是關掉隔離測試的，這種結果不能用來判斷不可信的專案。

**常見的坑：**

- **版本要配對**：`lean-toolchain` 必須和 Mathlib 用的 Lean 版本一致，新手常卡在這裡（記憶）。
- **不要隨手 `lake update`**：依賴寫的是分支時，會一次換成最新版，可能帶來一批定理改名的錯誤。
- **兩種設定檔**：`lakefile.toml` 較簡單，`lakefile.lean` 能寫程式；Mathlib 用後者（已驗證），新專案用前者就夠。

### 8.5 Lean 與 Coq（Rocq）的關係

一句話：兩者像同一家族的表兄弟。底層理論幾乎相同，都把命題當型別、把證明當程式；差別在預設的取捨，以及各自聚集的社群。Coq 在 2025 年 3 月的 9.0 版正式改名為 Rocq（搜尋：[發行說明](https://rocq-prover.org/releases/9.0.0)）。以下對照用改名前的 Coq 8.18 與 Lean 4.37.1，新版 Rocq 沒有測。

**有多像。** 同樣是高斯求和，兩邊都通過（已驗證）：

```coq
Require Import Arith Lia.

Fixpoint total (n:nat) : nat :=
  match n with 0 => 0 | S k => S k + total k end.

Theorem gauss : forall n, 2 * total n = n * (n + 1).
Proof.
  induction n as [|k ih].
  - reflexivity.
  - simpl total. lia.
Qed.
```

```lean
def total' : Nat → Nat
  | 0 => 0
  | k+1 => (k+1) + total' k

theorem gauss' (n : Nat) : 2 * total' n = n * (n + 1) := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [total', Nat.mul_add, ih]; grind
```

結構一樣：遞迴定義、歸納法、策略，最後由小核心檢查。兩者的理論都屬於歸納構造演算；Coq 始於 1980 年代，Lean 始於 2013 年（記憶）。

![Lean 與 Coq：共同的骨架、同一批例子的不同反應、用到的公理、各自的強項](figures/lean-coq.svg)

**同一個例子，不同的反應**（已驗證）：

| 測試 | Coq 8.18 | Lean 4 |
|---|---|---|
| $0+n=n$ 直接算就成立 | 是 | 否 |
| $n+0=n$ 直接算就成立 | 否 | 是 |
| 同一命題的兩個證明自動相等 | 否，要改用 `SProp` | 是 |
| 小宇宙的型別直接當大宇宙的用 | 是 | 否，要另外包裝 |
| 由「非非 P」推得 P | 要匯入古典邏輯公理 | 直接可用 |
| 處處相等的函數就相等 | 要匯入公理 | 內建定理 |
| 自然數 $1/0$ 與 $2-3$ | 都是 0 | 都是 0 |

前兩列剛好相反：Coq 的加法對第一個數遞迴，Lean 對第二個數遞迴（§3.1）。

**對公理的態度。** 列出上面高斯求和用到的公理（已驗證）：Coq 印出 `Closed under the global context`，一條都沒用；Lean 用了 `propext`、`Classical.choice`、`Quot.sound` 三條。這不表示 Lean 的證明不可靠，三條都是標準公理。差別在風格：Coq 預設能不用就不用，Lean 接受一般數學家習慣的邏輯，自動工具會隨手用上。我把最後一步改成手動代入，不用 `simp` 與 `grind`，就只剩 `propext` 一條（已驗證）。

**各自的強項：**

| | Coq／Rocq | Lean |
|---|---|---|
| 代表成果 | 四色定理、Feit–Thompson 定理、CompCert（經過證明的 C 編譯器）（[搜尋](https://en.wikipedia.org/wiki/Coq_%28software%29)） | Mathlib、費馬最後定理計畫（§8） |
| 主要社群 | 程式語言與軟體驗證（記憶） | 純數學、AI 證明（記憶） |
| 數學庫 | 分成數個，如 MathComp（記憶） | 集中在 Mathlib |
| 自訂策略 | Ltac 等專用語言（記憶） | 用 Lean 自己寫（§8.3） |
| 產生可執行程式 | 轉成 OCaml（已驗證） | 本身就是程式語言 |

四色定理的背景見 [圖論 §8.12](Graph-Theory.md#812-證明的歷史記憶)。

**能互通嗎。** 不能直接互用，但有橋樑（搜尋，只讀摘要）： [rocq-lean-import](https://rocq-prover.org/p/rocq-lean-import) 讓 Rocq 讀入 Lean 匯出的檔案；也有人用語言模型把 miniF2F 的 488 題翻成 Rocq，[成功 478 題](https://export.arxiv.org/abs/2503.04763)，只翻命題，不翻證明。

**該學哪個。** 想做純數學或 AI 證明，選 Lean；想做軟體驗證或程式語言理論，選 Rocq。核心觀念相同，學會一個再學另一個會快很多。這是我的建議，不是查來的。

### 8.6 Lean 與 Isabelle 的關係

一句話：兩者做同一件事，但走不同的路。Lean 選擇更有表達力的型別，Isabelle 選擇比較簡單的型別，換來很強的自動化。Isabelle 始於 1986 年，比 Lean 早近三十年（記憶）。以下用 Isabelle2026 與 Lean 4.37.1 實際執行。

**同一個定理：高斯求和。** 第一種寫法只有一行；第二種叫 Isar，接近課本的風格，每一步都寫出要證的式子。兩種都通過（已驗證）：

```isabelle
theory Gauss imports Main begin

fun total :: "nat ⇒ nat" where
  "total 0 = 0"
| "total (Suc k) = Suc k + total k"

theorem gauss: "2 * total n = n * (n + 1)"
  by (induction n) auto

theorem gauss_isar: "2 * total n = n * (n + 1)"
proof (induction n)
  case 0
  show ?case by simp
next
  case (Suc k)
  have "2 * total (Suc k) = 2 * (k + 1) + 2 * total k" by simp
  also have "… = 2 * (k + 1) + k * (k + 1)" using Suc.IH by simp
  also have "… = Suc k * (Suc k + 1)" by simp
  finally show ?case .
qed

end
```

![Lean 與 Isabelle：型別的取捨、大鎚的流程、先找反例、同一批測試](figures/lean-isabelle.svg)

**最根本的差別：型別。**

| | Isabelle/HOL | Lean |
|---|---|---|
| 基礎 | 簡單型別（高階邏輯） | 依值型別（§3.1） |
| 「長度為 $n$ 的串列」當型別 | 不能直接寫 | 可以 |
| 證明是什麼 | 核心的抽象型別 `thm`，只能用推理規則產生（記憶） | 一段程式，可以拿出來重驗 |
| 古典邏輯 | 內建 | 靠公理，預設可用 |

在 Isabelle 的型別裡放數字 3，會直接出現語法錯誤（已驗證）。代價是「 $n$ 維空間」這類概念要繞路；好處是沒有宇宙層級，也少了 §3.1 那些轉換的麻煩。

**大鎚（Sledgehammer）。** 這是 Isabelle 最出名的功能：把目標丟給多個外部證明器，找到後再翻回正式證明。問它「若 $a\le b$，則 $a^2\le b^2$」，它回答（已驗證，節錄）：

```text
metis: Try this: by (metis mult_le_mono) (3 ms)
cvc5: Try this: by (simp add: mult_le_mono) (0.8 ms)
```

外部證明器不必被信任，因為最後仍由核心檢查，和 `linarith`（§8.3）及 [NP 問題 §7.3](NP.md#73-驗證容易與強化學習) 是同一個想法。

**先找反例，再花時間證明。** 故意寫錯「反轉 xs 接 ys，等於反轉 xs 接反轉 ys」，Quickcheck 給出反例（已驗證）：xs 是 $[a_2]$、ys 是 $[a_1]$ 時，左邊是 $[a_1,a_2]$，右邊是 $[a_2,a_1]$。Lean 也有找定理的 `exact?`、自動證明的 `grind`、找反例的 `plausible`，但 Isabelle 這套整合得更早（記憶）。

**同一批測試**（已驗證）：

| 測試 | Isabelle2026 | Lean 4 |
|---|---|---|
| $0+n=n$ 與 $n+0=n$ | 兩個都不能只靠定義，但 `simp` 都能證 | 只有 $n+0=n$ 直接成立 |
| 自然數 $1/0$、 $2-3$ | 都是 0 | 都是 0 |
| 用 `sorry` 跳過 | 批次編譯預設失敗 | 只有警告 |
| 查得出用了 `sorry` 嗎 | 能，顯示 `skip_proof` | 能，顯示 `sorryAx` |

**各自的強項：**

| | Isabelle | Lean |
|---|---|---|
| 代表成果 | seL4 作業系統核心的驗證（[搜尋](https://github.com/seL4/l4v/)） | Mathlib、費馬最後定理計畫（§8） |
| 函式庫 | Archive of Formal Proofs，像期刊一樣各篇獨立（記憶） | 單一整合的 Mathlib |
| 規模 | 2025 年約 530 萬行（[搜尋](https://europroofnet.github.io/_pages/WG4/Orsay25/eberl.pdf)） | 約 241 萬行（§8.1） |

行數不能直接比較，兩邊的內容與寫法不同，統計時間也不同。

**該學哪個。** 想要強自動化、可讀的證明或驗證軟體，可選 Isabelle；想做現代抽象數學或 AI 證明，可選 Lean。這是我的建議。Isabelle 的開發者 Paulson 寫過 [〈Why not just use Lean?〉](https://lawrencecpaulson.github.io/2026/04/23/Why_not_Lean.html)，立場鮮明，可以當另一方的看法（只讀了摘要）。

## 9. 與 AI 及其他篇章的關係

語言模型會寫出看起來對、其實錯的證明，Lean 正好補上這一塊：**AI 負責猜，Lean 負責判。**

- [NP 問題 §7.3](NP.md#73-驗證容易與強化學習)：找證明很難，檢查證明很快。檢查結果只有通過或不通過，適合當強化學習的獎勵。
- [NP 問題 §8.3](NP.md#83-搜尋與驗證結合)：讓模型提出很多候選，由檢查器過濾，是搜尋與驗證結合的例子。
- [Chain-of-Thought 推理](Chain-of-Thought.md)：自然語言的推理步驟沒有人逐步檢查，Lean 的每一步都有。
- [圖論 §8.12](Graph-Theory.md#812-證明的歷史記憶)：四色定理的證明要靠電腦檢查大量情形，正是需要形式化驗證的典型。

弱點在於把自然語言翻譯成 Lean 命題的那一步：翻錯了，檢查得再嚴格也沒用。這一步目前仍需要人來確認。

**想試試看**：可以在瀏覽器開 [live.lean-lang.org](https://live.lean-lang.org) 貼上本篇的程式碼；入門可玩 Natural Number Game，內容和 §4 很像（記憶）。

### 9.1 AI 怎麼寫 Lean 證明

一句話：AI 提出證明，Lean 檢查；不通過就把錯誤訊息交回去再試。AI 可以常常猜錯，因為錯的過不了關。標「搜尋」的只讀了摘要，沒有讀論文全文；我也沒有實測任何 AI 證明模型。

**最笨的版本能走多遠。** 不用任何 AI，只寫程式亂試策略組合，最多連三步，由 Lean 判定。強策略指 `omega`、`simp`、`simp_all`、`grind`（已驗證）：

| 題目 | 11 種基本策略 | 再加 4 種強策略 |
|---|---|---|
| 且的交換 | 三步，1,331 種中 2 種成功 | 一步就成功 |
| 由 p→q、q→r 與 p 推得 r | 三步，1,331 種中 1 種成功 | 一步就成功 |
| 或的交換、 $0+n=n$、串列相接的長度、`map` 恆等函數 | 失敗 | 一步就成功 |
| 高斯求和（遞迴定義） | 失敗 | 兩步就成功 |
| 兩個假命題（對照） | 失敗 | 失敗 |

高斯求和的兩步是 `induction n <;> grind`。基本策略的成功率約千分之一，而且每多一步，組合數再乘十幾倍。所以關鍵有兩個：**猜得準**，交給神經網路；**每一步走得遠**，交給強的策略。

**一個教訓。** 第一次跑時，連假命題都「證出來」了。原因是 Lean 每個檔案預設最多報 100 個錯誤，超過的沒有顯示，被我的程式當成通過。Lean 沒有錯，錯的是外面那層判定。放假命題當對照，才抓得到這種漏洞；AI 系統的評分程式也需要同樣的防備。

![AI 寫 Lean 證明：猜與驗的循環、亂試的實驗、三種做法、題目翻譯的缺口](figures/lean-ai.svg)

**三種做法**（分類是我的整理）：

| 做法 | 怎麼進行 | 代表（搜尋） |
|---|---|---|
| 逐步搜尋 | 看目前的目標，一次提一步，像下棋 | AlphaProof |
| 整段生成 | 一次寫完整份證明，錯了再重寫 | DeepSeek-Prover、Goedel-Prover |
| 代理人 | 通用模型先擬計畫、拆成小引理，再逐一證明並讀錯誤修正 | LEAP、Numina-Lean-Agent |

**怎麼訓練：以 AlphaProof 為例**（搜尋：[論文頁](https://research.google/pubs/olympiad-level-formal-mathematical-reasoning-with-reinforcement-learning/)、[新聞稿](https://www.natureasia.com/en/info/press-releases/detail/9147)）：

1. 把大量自然語言題目自動翻成 Lean，約 8,000 萬個命題。
2. 讓模型嘗試證明或反證，通過 Lean 就給獎勵，也就是 [NP 問題 §7.3](NP.md#73-驗證容易與強化學習) 的可驗證獎勵。
3. 遇到最難的題目，當場產生大量相似的變形題練習，再回頭解原題。

它與負責幾何的 AlphaGeometry 2 合作，在 2024 年國際數學奧林匹亞的題目上得 28 分（滿分 42），達到銀牌水準。2026 年的 [LEAP](https://arxiv.org/abs/2606.03303) 只用通用模型加代理人流程，自報解出 2025 年 Putnam 競賽全部 12 題。這些多是開發團隊自報的成績，花費與嘗試次數不同，不能直接比較。

**真正的弱點：題目翻錯。** Lean 保證證明符合命題，不保證命題符合原題（搜尋）：

- 某個 Lean 4 版的 ProofNet 測驗，約 32% 的題目翻譯有誤（[來源](https://arxiv.org/pdf/2406.07222)）。
- miniF2F 的一次檢查修正了 300 多題，其中 16 題照原本的寫法無解（[來源](https://arxiv.org/abs/2511.03108)）。

常見的原因就是 §7 說的那些：自然數包含 0、 $2-3=0$。

**自己用 AI 寫 Lean 時**，可以先寫骨架，用 `sorry` 留空，確認結構能通過，再逐一填補（已驗證）：

```lean
theorem skeleton (a b : Nat) (h : a ≤ b) : a * a ≤ b * b := by
  have h1 : a * a ≤ a * b := by sorry
  have h2 : a * b ≤ b * b := by sorry
  omega

theorem filled (a b : Nat) (h : a ≤ b) : a * a ≤ b * b := by
  have h1 : a * a ≤ a * b := Nat.mul_le_mul_left a h
  have h2 : a * b ≤ b * b := Nat.mul_le_mul_right b h
  omega
```

最後檢查三件事：沒有錯誤、`#print axioms` 沒有 `sorryAx`、命題沒有被改過。

## 10. 小結與標註

> 命題是型別，證明是程式，檢查證明就是檢查型別。Lean 保證證明沒有漏洞，但命題寫得對不對，仍要由人負責。

記住四件事：

1. **歸納法就是遞迴**：證明 $n+1$ 的情形時，可以使用 $n$ 的結果（§2、§4）。
2. **不必信任寫證明的人**：策略、Mathlib 或 AI 都可能出錯，但錯的證明過不了核心（§6、§7）。
3. **要信任的只剩三樣**：核心檢查器、公理、以及命題的寫法。最後一樣最容易出錯（§7、§9.1）。
4. **看到「已用 Lean 證明」**：先讀命題，再用 `#print axioms` 確認沒有 `sorryAx`（§7）。

**已驗證（用官方 Lean 4.37.1 在 Linux 執行）：**

- §1 到 §5 的全部程式碼、印出的結果與證明狀態，以及 §3.1 文中提到的編譯失敗與矩陣形狀的小例子。
- §6 的錯誤與警告、公理清單，以及 §7 表格的三個例子。
- §8.1 的程式碼、`exact?` 的回答、 `ring` 的失敗訊息、原始碼統計與編譯花費。
- §8.2 的程式碼與印出的結果、三個錯誤（ `String` 沒登記、 `Group ℤ` 、 `Ring` 下的 `ring` ）、重複登記的結果，以及類別與登記的粗略數量。
- §8.3 的程式碼、兩個作弊策略的結果與遞迴上限的錯誤； `linarith` 的步驟是讀原始碼註解，沒有追蹤實際執行。
- §8.4 的建立、編譯、錯誤、鎖定版本與 `lake check`（關閉隔離）；例外是 Mathlib 的依賴設定沒有跑通。
- §9.1 亂試策略的實驗與骨架的程式碼。加上強策略後的三步組合有 3,375 種，只抽試 1,500 種。
- §8.5 的兩邊程式碼、七項對照、公理清單與轉成 OCaml（Coq 用 8.18）。
- §8.6 的 Isabelle 程式碼、大鎚與反例的輸出、型別的語法錯誤與四項對照（Isabelle2026）。

**搜尋（有連結，只讀摘要）：**

- §7 的核心大小與 Lean4Lean，§8 的版本、Mathlib 規模、費馬最後定理與球體堆積。
- §8.5 的 Coq 改名、代表成果與互通工具，§8.6 的 seL4、函式庫規模與 Paulson 的文章。
- §9.1 的各系統、訓練方式、成績與題目翻錯的比例。

**記憶（沒有查證）：**

- Curry–Howard 對應的敘述、§3.1 的 Girard 悖論、實務慣例與 PyTorch 的比較、其他證明助手、線上編輯器與 Natural Number Game、§8.1 的搜尋網站與快取指令、§8.2 的菱形問題、包新型別的慣例與其他語言的比較、§8.3 的惡意程式碼與現成策略的建議、§8.4 與 Cargo 的比較及版本配對的提醒。

**沒有涵蓋：**

- 型別類別的查找演算法、優先順序與自動推導，Mathlib 的貢獻流程、Lake 的自訂編譯目標與套件發布，以及策略的內部機制（ `Expr` 、各層 monad、效能調校）。
- 依值型別論的正式規則、宇宙層級的運算、相等型別的理論、公理的意義。
- Rocq 新版的行為、兩者核心的安全性紀錄與速度，以及 HOL Light、Agda。
- Isabelle 的模組系統（locale）與程式碼產生，各家自動化的正式評比。
- AI 證明系統的模型架構與花費比較、怎麼從 Mathlib 挑選相關定理。

**相關筆記**：[NP 問題](NP.md)（找答案難、驗答案容易）、[Chain-of-Thought](Chain-of-Thought.md)（自然語言推理沒有逐步檢查）、[強化學習的數學](Reinforcement-Learning.md)（可驗證的獎勵）、[圖論](Graph-Theory.md)（四色定理）、[群論](Group-Theory.md)與[環、域、模](Ring-Field-Module.md)（§8.2 的型別類別就在描述這些結構）。
