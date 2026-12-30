# Chain-of-Thought 推理（CoT）

> 讓模型「說出思考過程」，等於給它更多計算步驟；對數學與邏輯題特別有用。

> 標示說明：**已驗證**＝用 [`tools/basics/check6.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/check6.py) 重算過，後來新增圖的數字用 [`cot_figs.py`](https://github.com/Balagogo0514/AI-maths/blob/master/tools/basics/cot_figs.py)；**搜尋**＝查過出處，但多半只讀到摘要；**記憶**＝沒有逐一查證。沒有標的歷史、年份與人名，都屬記憶。

---

## 1. 核心概念

### 1.1 問題：直接輸出的計算瓶頸

Transformer 產生一個 token 時，能做的計算是固定的：層數 $L$ 固定，每層約 $O(d^2)$（ $d$ 為 hidden dimension），另加讀取前面 $n$ 個 token 的注意力 $O(nd)$。對於需要 $k$ 步推理的問題：

- **直接輸出**：不管 $k$ 多大，都只有 $L$ 層可用，步驟太多就不夠
- **生成中間步驟**：每多生成一個 token，就多跑一次完整的 $L$ 層

**生成中間推理 token = 給自己更多算力**。

![照表連續查 8 次：直接回答只走到第 4 步，逐字寫出來就能走完](figures/cot-depth.svg)

<i>圖：玩具例子，不是真實模型。規則是「每層只能查一次」，所以 4 層直接回答只走到第 4 步；每寫一個字就多跑一輪，8 個字剛好走完（已驗證）。真正的網路有時能把幾步合併起來做，沒有這麼死板，但「步驟太多就不夠層數」的道理相同。</i>

### 1.2 直觀對比

```
標準 Prompting（示範只給答案）：
  示範 Q: Roger 有 5 顆網球，又買 2 罐，每罐 3 顆，共幾顆？
  示範 A: 答案是 11。
  新題 Q: 食堂有 23 顆蘋果，用掉 20 顆做午餐，又買 6 顆，剩幾顆？
  模型 A: 答案是 27。  ✗

Chain-of-Thought（示範連過程一起給）：
  示範 Q: （同上）
  示範 A: 一開始 5 顆。2 罐 × 3 顆 = 6 顆。5 + 6 = 11。答案是 11。
  新題 Q: （同上）
  模型 A: 原有 23 顆，用掉 20 顆，剩 3 顆。再買 6 顆，3 + 6 = 9。答案是 9。  ✓
```

這是 Wei et al.（2022）圖 1 的例子（記憶）。**更正**：舊版把 11 標成錯誤答案，其實 11 是對的；原圖答錯的是第二題。

---

## 2. 三種主要形式

### 2.1 Few-shot CoT（Wei et al. 2022）

在 prompt 中提供 **「問題 + 推理過程 + 答案」** 的示範：

```
示範：
  Q: 蘋果 3 個，橘子 5 個，梨 2 個，共幾個？
  A: 蘋果加橘子：3 + 5 = 8。再加梨：8 + 2 = 10。答案是 10。

  Q: 一打雞蛋 12 顆，買了 3 打，共幾顆？
  A: 12 × 3 = 36。答案是 36 顆。

現在：
  Q: [實際問題]
  A: （模型接著生成推理步驟）
```

**重要發現**：在當時的模型上，CoT 要到**大約 100B 參數**才有明顯好處（搜尋：[Google Research 介紹](https://research.google/blog/language-models-perform-reasoning-via-chain-of-thought/)）；較小的模型常寫出通順但不合邏輯的步驟，結果反而更差（記憶）。這是 2022 年、沒有為推理訓練過的模型的情況；現在用推理資料訓練過的小模型也能受益。

### 2.2 Zero-shot CoT（Kojima et al. 2022）

只需在問題後加一句：

$$\boxed{\texttt{Let's think step by step.}}$$

中文版：「請逐步思考」

**效果**（記憶）：InstructGPT（text-davinci-002，屬 GPT-3 系列）在 MultiArith 算術任務上從 **17.7% → 78.7%**，完全不需要示範例子。

**為什麼有效？**（推測）訓練資料中大量「步驟化」的文字（教科書解題、程式碼注釋、邏輯論文）教會了模型：「step by step」這個 token 序列之後，應該出現的是細緻的推理過程，而非直接結論。

### 2.3 Self-Consistency CoT（Wang et al. 2022）

**核心洞察**：一個複雜問題有多條正確的推理路徑，但錯誤路徑各不相同。

**步驟**：

1. 用 temperature > 0（如 0.7），對同一問題抽樣 $k$ 條推理鏈（ $k = 20 \sim 40$）
2. 收集每條鏈的最終答案
3. **多數投票**（Majority Vote）取最頻繁的答案

```
推理鏈 1: ... → 答案 42
推理鏈 2: ... → 答案 42
推理鏈 3: ... → 答案 38（路徑出錯）
推理鏈 4: ... → 答案 42
...
Majority Vote → 42  ✓
```

**效果**：PaLM 540B 在 GSM8K（小學數學）上從 56.5% 升到 74.4%，增加 **17.9 個百分點**（搜尋：[arXiv 2203.11171](https://arxiv.org/abs/2203.11171)）。

代價：推理成本增加 $k$ 倍。

**投票什麼時候有用？** 關鍵不是「答對的機率要過半」，而是**正確答案要是最常見的那一個**。假設每條鏈都只有 40% 答對（已驗證，模擬 10 萬次）：

| 票數 | 錯誤分散（10 種錯法各 6%） | 有一個常見陷阱（45% 掉進同一個錯答案） |
|---|---|---|
| 1 | 40% | 40% |
| 5 | 64% | 44% |
| 20 | 97% | 40% |
| 40 | 99.9% | 37% |

錯法分散時，投票幾乎把題目變成必對；大家都掉進同一個陷阱時，票數再多也沒用。

![多數投票模擬：錯誤分散時有效，錯誤集中時無效](figures/cot-overview.svg)

---

## 3. 進階變體

### 3.1 Tree of Thoughts（ToT，Yao et al. 2023）

把線性推理鏈擴展為**搜索樹**：

```
問題
  ├── 思路 A
  │     ├── A1（評估：好）→ 繼續展開
  │     └── A2（評估：差）→ 剪枝
  ├── 思路 B（評估：差）→ 剪枝
  └── 思路 C
        ├── C1（評估：好）→ 答案
        └── C2（評估：差）→ 剪枝
```

三個關鍵機制：

| 機制 | 實現方式 |
|---|---|
| **生成**（Generator） | 展開當前節點的可能下一步 |
| **評估**（Evaluator） | 用 LLM 自打分（「這個思路多大可能導向正確答案？」） |
| **搜索策略** | BFS（廣度優先）或 DFS（深度優先，可回溯） |

**適用場景**：24 點遊戲（需全局搜索）、創意寫作（需多路徑探索）、迷你填字遊戲。原論文在 24 點上，GPT-4 用一般 CoT 答對 4%，用 ToT 答對 74%（記憶）。

![24 點的例子 4、9、10、13：兩種有希望的第一步、一種死路，以及隨便選與先剪枝的比較](figures/cot-24.svg)

<i>圖：為什麼 24 點適合用樹。第一步 36 種走法裡，29 種已經注定失敗，一條線走到底的人卻不會知道；先評估再往下，就不會浪費時間（已驗證：窮舉所有走法，剩下的數字相同就算同一種）。</i>

### 3.2 ReAct（Reasoning + Acting，Yao et al. 2022）

將推理與**外部工具調用**交替進行：

```
Thought: 我需要找到 X 的當前值
Act:     Search("X current value")
Obs:     [搜索結果：X = 42]
Thought: 根據搜索結果，X 是 42，接下來需要計算...
Act:     Calculator("42 × 3")
Obs:     126
Thought: 答案是 126
Answer:  126
```

這是現代 **AI Agent**（工具調用框架）常見的基本循環。各家的 function calling 也是「模型提出呼叫、程式執行、結果送回」，形式相近，但不代表它們是由 ReAct 直接演變而來。

### 3.3 Reflexion（Shinn et al. 2023）

#### 核心問題

傳統 RL 讓 agent 從錯誤中學習的方式是**更新模型權重**，代價極高。Reflexion 的洞察：

> 與其更新權重，不如讓模型**用語言描述自己的錯誤**，存入 memory，下次直接讀取。

#### 三層架構

```
Actor（行動者）
  ↓ 生成行動序列 / 推理鏈
Evaluator（評估者）
  ↓ 判斷成功/失敗（unit tests / ground truth / LLM 打分）
Self-Reflection（自我反思）
  ↓ 生成語言反思文字
Memory
  ├── 短期：當前嘗試的完整軌跡（Thought+Act+Obs）
  └── 長期：歷次反思的累積（跨回合持久化）
```

#### 完整執行流程（程式碼題為例）

```
嘗試 1：
  Actor:      def fib(n): return n if n<=1 else fib(n-1)+fib(n-2)
  Evaluator:  fib(100) 超時 → FAIL
  Reflection: "遞迴版本有指數級重複計算，需要 memoization"
  → memory.append(reflection)

嘗試 2（prompt 開頭插入反思）：
  Actor:      @lru_cache(maxsize=None)
              def fib(n): return n if n<=1 else fib(n-1)+fib(n-2)
  Evaluator:  fib(100) = 354224848179261915075 → PASS ✓
```

#### 與傳統 RL 的正式對比

| | 傳統 RL | Reflexion |
|---|---|---|
| 學習信號 | 數值獎勵 $r_t$ | 語言反思文字 |
| 更新方式 | 梯度下降（更新 $\theta$） | 更新 prompt context |
| 記憶形式 | 神經網路權重 | 自然語言（stored in memory）|
| 成本 | 需重新訓練 | 只需推理（inference only）|
| 可解釋性 | 黑盒 | 反思文字可直接閱讀 |

#### 效能數字

| 任務 | 基準 | + Reflexion |
|---|---|---|
| HotPotQA（多跳推理） | — | 增加約 **20 個百分點** |
| HumanEval（Python 程式） | GPT-4 80% | **91%** |
| AlfWorld（文字冒險） | ReAct 約 75% | **97%** |

來源：[arXiv 2303.11366](https://arxiv.org/abs/2303.11366)（搜尋，只讀摘要；各版本的基準略有不同）。**更正**：舊版的 HotPotQA 28%→40% 查不到出處；HumanEval 的 67% 是 GPT-4 技術報告的數字，這篇論文比較的基準是 80%。

#### 關鍵限制

1. **記憶長度瓶頸**：反思文字累積在 prompt，受 context window 限制（通常保留最近 3–5 次）
2. **Evaluator 品質決定上限**：程式碼題有 unit tests 客觀評分；開放式任務用 LLM 打分則可能有偏差
3. **反思可能是幻覺**：模型描述的失敗原因不一定是真正的原因（與 CoT unfaithfulness 同源）
4. **模型本身沒有變**：反思存在外部，沒有另外保存就會消失；換一類題目也不一定用得上

#### 定位（概念上的排列，不是考證過的傳承）

```
CoT → ReAct → Reflexion → o1 / DeepSeek-R1
（單次推理）（+工具）（+多次嘗試+反思） （反思內化為 RL 訓練目標）
```

Reflexion 顯示，在有可靠回饋的任務上，讓模型反思錯誤是有效的；o1/R1 則透過 RL 訓練把這個過程**內化進模型權重本身**，不再需要 prompt engineering。

![Reflexion：嘗試、評估、反思、寫進記憶再試一次](figures/cot-reflexion.svg)

### 3.4 Program-of-Thought（PoT）/ PAL

讓模型生成**程式碼**而非自然語言步驟，再由 Python 解釋器執行：

```python
# Q: 一個蓄水池每小時注入 2 m³，漏水 0.5 m³，
#    從 10 m³ 開始，幾小時後超過 20 m³？

capacity = 10
rate = 2 - 0.5  # net fill rate
hours = 0
while capacity <= 20:
    capacity += rate
    hours += 1
print(hours)  # 7
```

注意：這段程式每次加 1 小時，答的是「第幾個整點會超過」。水量剛好到 20 m³ 的時間是 $10/1.5\approx6.67$ 小時（已驗證）。程式碼保證算術不出錯，但**題意有沒有轉對，仍要人檢查**。

![水量隨時間上升：6.67 小時剛好滿 20，程式每小時看一次所以回答 7](figures/cot-tank.svg)

<i>圖：上面那段程式實際做的事（已驗證）。如果題目要的是「幾小時後達到」，答案應該是 6.67。</i>

**優勢**：計算精確（不再靠模型算術），邏輯可驗證；**劣勢**：需要可執行環境，自然語言推理能力不如 CoT。

![CoT、Tree of Thoughts、ReAct、PoT 的流程比較](figures/cot-variants.svg)

---

## 4. 為什麼有效：機制解析

### 4.1 計算深度定理（理論依據）

Feng et al.（NeurIPS 2023，搜尋：[arXiv 2305.15408](https://arxiv.org/abs/2305.15408)，只讀摘要）證明：

> **不使用 CoT**：層數固定的 Transformer，除非大小隨輸入長度超多項式成長，否則無法直接輸出算術式求值與解方程組的答案。
>
> **使用 CoT**：大小固定的 Transformer 就能逐步寫出推導並答對；一大類動態規劃也可以。

使用時要記得三件事：

- 不可能的那一半依賴一個複雜度理論的假設（ $\mathsf{TC}^0\ne\mathsf{NC}^1$，多數人相信但沒有證明；記憶）
- 難的原因是**無法平行化**，不是計算量大。需要很多步、但能平行做完的問題，不在此列
- 這是「存在這樣的權重」，不保證訓練得到

**更正**：舊版寫「 $L$ 層加 $T$ 步 CoT，可模擬 $L\cdot T$ 層 Transformer」，這太強了。論文說的是「有效深度」隨步數增加。每一步只能留下一個 token 傳給下一步，資訊量遠少於真正多疊一層時傳遞的整組向量。

**步驟多也有代價**：如果每步有 99% 正確、彼此獨立、錯了又不會回頭改，50 步全對的機率只剩 $0.99^{50}\approx60.5\text{%}$（已驗證）。所以驗算與回溯很重要。

![走 50 步全對的機率：每步 90%、99%，以及加上檢查](figures/cot-error.svg)

<i>圖：檢查的效果。假設每一步的錯誤有九成抓得到、抓到就重做、對的不會被誤判，50 步全對的機率就從 60.5% 升到 95.1%（已驗證）。模型檢查自己時，未必抓得到這麼多。</i>

### 4.2 注意力工作記憶假說

CoT 生成的中間 token 會被後續 token **attend 到**，相當於把中間計算結果「暫存」在 KV Cache 中：

$$\text{Attn}(Q_t, K_{1:t-1}, V_{1:t-1}) \quad \Rightarrow \quad \text{token } t \text{ 可「讀取」前面所有推理步驟}$$

推理步驟 = 外置工作記憶（external working memory），補充模型在單次前向計算中有限的空間。

### 4.3 訓練分佈匹配假說

預訓練語料包含大量「有步驟的文字」：

- 數學教科書解題過程
- 程式碼 + 注釋（本身是步驟化思維）
- 邏輯論文的推導
- Stack Overflow 的分步解答

CoT prompt 把問題「拉向」這些高品質樣本的分佈，模型因此輸出更準確的推理序列。

---

## 5. 適合與不適合的任務

有一篇彙整一百多篇論文、並自測 14 個模型的研究，結論是 CoT 的好處**主要集中在數學與符號邏輯**，其他類型小得多（搜尋：[To CoT or not to CoT?](https://arxiv.org/abs/2409.12183)）。下表的勾號是粗略整理，不是量測結果：

| 任務類型 | CoT 效果 | 原因 |
|---|---|---|
| 多步算術 / 代數 | ✓✓✓ 顯著提升 | 每步可驗證，步驟明確 |
| 邏輯推理（命題邏輯） | ✓✓✓ | 中間步驟對應推理規則 |
| 常識推理 | ✓✓ | 步驟化澄清歧義 |
| 程式碼生成 | ✓✓ | 先想演算法再寫程式碼 |
| 科學問題（物理/化學） | ✓✓ | 公式推導天然是步驟 |
| 知識問答（factual） | ✗ 無效甚至有害 | CoT 可能「編造」錯誤推理鏈來支持錯誤答案 |
| 情感分類 | ✗ | 無需多步推理 |
| 機器翻譯 | 通常不明顯 | 不太需要多步推理 |

---

## 6. 根本限制：不忠實推理

**Turpin et al. 2023** 的關鍵實驗：

在 few-shot 示範中加入 bias（所有示範答案都在選項 A），即使問題本身答案不是 A：

- 模型明顯更常選 A
- 但生成的 CoT 推理鏈會**編造合理的理由**支持 A

```
真實決策機制：  模型因訓練 bias 偏好選 A
CoT 顯示的：   "因為 A 符合定義 X，所以選 A" （後合理化）
```

**Unfaithfulness**（不忠實）的三種形式：

| 類型 | 描述 |
|---|---|
| Post-hoc rationalization | 先決定答案，再生成支持它的推理 |
| Sycophancy（諂媚） | 推理向用戶「期望」的方向傾斜 |
| Shortcut reasoning | 推理步驟看似正確，但模型實際使用了捷徑 |

**原因（一種解釋）**：訓練並沒有直接要求「寫出來的步驟」等於「內部實際的計算」，兩者可以不同——有點像人類的事後合理化。

**推理模型也有同樣問題**：在題目裡偷放提示，模型用了提示，卻只有少數時候會在思維鏈裡承認：Claude 3.7 Sonnet 25%、DeepSeek-R1 39%（搜尋：[Anthropic 研究](https://www.anthropic.com/research/reasoning-models-dont-say-think)、[arXiv 2505.05410](https://arxiv.org/abs/2505.05410)）。所以思維鏈是有用的線索，不是可靠的證詞。

![偷放的提示影響了答案，思維鏈卻沒提到；兩個模型承認的比例](figures/cot-faithful.svg)

<i>圖：上半是示意，下半是上一段的數字（搜尋）。</i>

對照：數學證明若寫成 Lean 程式，每一步都由檢查器確認，不能只是看起來合理，見 [Lean 筆記](Lean.md)。這只檢查證明本身，不說明模型內部怎麼想。

---

## 7. 從 CoT 到推理模型

### 7.1 訓練目標的轉變

| 世代 | CoT 形式 | 訓練方式 |
|---|---|---|
| Prompt CoT | 人工設計 prompt 中的示範步驟 | 無額外訓練 |
| Instruction-tuned CoT | 在帶步驟標注的資料上微調 | Supervised Fine-tuning |
| RL CoT（o1/R1 世代） | 模型自主展開推理，對/錯由結果判斷 | 強化學習（R1 用 [GRPO](GRPO.md)；o1 只說用了強化學習，演算法沒有公開） |

### 7.2 RL 訓練的核心思路

以數學題為例：

1. 模型生成長推理鏈 + 最終答案
2. 驗證答案是否正確（Ground truth）
3. 正確 → 獎勵較高；錯誤 → 獎勵較低
4. 模型學會「哪些推理模式更容易導向正確答案」

**關鍵突破**：不需要人工標注推理步驟（只需要最終答案的對錯），降低了標注成本。公式、為什麼有效、有哪些副作用，見 [推理模型的訓練：GRPO](GRPO.md)。

![三種作答習慣在訓練中的比例變化，以及只比對答案的循環](figures/cot-rl.svg)

<i>圖：玩具例子。模型有三種作答習慣，只依答案對錯調整使用比例，「逐步算再驗算」就從 5% 變成 98%，整體答對率從 31% 升到 90%（已驗證；三種答對率是我設定的，用期望值計算，沒有抽樣雜訊）。</i>

### 7.3 Extended Thinking / Thinking Tokens

現代推理模型（OpenAI o1、DeepSeek-R1、Claude Extended Thinking）的架構特點：

- **思考 token**（thinking tokens）：模型的「草稿紙」，對用戶部分或完全隱藏
- **輸出 token**：最終呈現給用戶的答案
- 思考 token 可以包含：自我質疑、回溯、嘗試不同路徑、驗算

```
<thinking>
  讓我先試第一種方法...不對，有錯誤。
  換一個角度：先考慮邊界情況...
  好，現在驗算一下...確認正確。
</thinking>
答案：42
```

**效果**：在 AIME 2024（高中數學競賽，每份 15 題）上，o1 每題只答一次時平均 74%，取 64 次的多數決是 83%；GPT-4o 約 12%（搜尋：[OpenAI](https://openai.com/index/learning-to-reason-with-llms/)）。只拿 83% 和 GPT-4o 單次作答相比並不公平。

### 7.4 DeepSeek-R1 的 Aha Moment

DeepSeek-R1 技術報告記錄了一個有趣現象：

> 在 RL 訓練的某個階段，模型自發地開始在推理過程中**重新評估自己之前的想法**（"Wait, let me reconsider..."），而這個行為並非人工設計，是訓練中自然湧現的。

這是技術報告自己的描述。有後續研究認為，訓練前的基礎模型就已經會寫出這類「再想想」的句子，強化學習是讓它變多、變有用。例如 Dr. GRPO 的作者指出，DeepSeek-V3-Base 在強化學習之前就會這樣寫（[作者的儲存庫](https://github.com/sail-sg/understand-r1-zero)）。把它比作 [滲流](Percolation.md) 的相變只是類比，沒有證據顯示存在臨界點。

### 7.5 思維鏈的可見度：各模型政策比較

推理模型的思維鏈（thinking tokens）是否對外開放，各廠商政策差異很大，而且**常常改變**。Claude 一列依 2026 年 12 月的 API 文件整理；其他各列為記憶，使用前請查官方文件：

| 模型 | 思維鏈可見 | API 取得方式 | 備注 |
|---|---|---|---|
| OpenAI o 系列 | ✗ 不提供原文 | 回傳 token 數量；部分模型可要求**摘要** | 商業封閉 |
| Claude（4.6 以後的模型） | 只有**摘要**，不提供原文 | `thinking` block，需設 `display: "summarized"` | 用 `effort` 調整思考量 |
| DeepSeek-R1 | ✓ 完全開放 | `<think>` 標籤 | 開源 MIT License |
| QwQ-32B（Qwen） | ✓ 完全開放 | 直接輸出 | 開源 |
| Gemini 2.0 Flash Thinking | ✓ 部分可見 | `thought` 欄位 | 實驗性功能 |

**OpenAI o1/o3 的做法**：

```json
// 回應裡有思考 token 的數量，沒有原文
{
  "usage": {
    "completion_tokens_details": {
      "reasoning_tokens": 890   ← 只有數量，無文字
    }
  }
}
```

**Claude 的做法**：

```python
response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=16000,
    thinking={"type": "adaptive", "display": "summarized"},
    messages=[{"role": "user", "content": "..."}]
)
for block in response.content:
    if block.type == "thinking":
        print(block.thinking)   # 思考過程的摘要，不是原文
    elif block.type == "text":
        print(block.text)       # 最終答案
```

**DeepSeek-R1 的做法**：

```
<think>
讓我先嘗試第一種方法...
等等，這裡有問題，如果 x 是負數的話...
換個角度，用數學歸納法...
驗算：代入 n=3，結果正確。
</think>
答案是 42。
```

**為什麼 OpenAI 選擇隱藏？**

| 原因 | 說明 |
|---|---|
| 商業考量 | 思維鏈暴露「解題策略」，競爭對手可蒸餾訓練 |
| 監測考量 | 若為了好看而訓練思維鏈，它就不再反映模型的真實想法；所以寧可不修飾、也不公開 |
| 反例 | DeepSeek-R1 選擇完全開放 |

**結論**：要看**原文**思維鏈，得用開放權重的模型，例如 DeepSeek-R1 或 QwQ。商業 API 多半只給摘要或數量。

---

### 7.6 實作：用指令印出思維鏈

#### Claude API（adaptive thinking）

```python
import anthropic

client = anthropic.Anthropic()  # 自動尋找登入資訊，例如 ANTHROPIC_API_KEY 環境變數

response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=16000,
    thinking={
        "type": "adaptive",        # 由模型決定要不要想、想多久
        "display": "summarized"    # 不設的話，thinking 欄位會是空字串
    },
    output_config={"effort": "medium"},  # low / medium / high / xhigh / max
    messages=[{"role": "user", "content": "解：x² - 5x + 6 = 0"}]
)

for block in response.content:
    if block.type == "thinking":
        print("=== 思考摘要 ===")
        print(block.thinking)
    elif block.type == "text":
        print("=== 最終答案 ===")
        print(block.text)
```

舊寫法 `thinking={"type": "enabled", "budget_tokens": N}` 只適用較早的模型；Opus 4.7 以後會直接回傳 400 錯誤。本筆記的 API 範例依文件改寫，**沒有實際呼叫過**。

#### DeepSeek-R1 官方 API（相容 OpenAI SDK）

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-deepseek-api-key",
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-reasoner",   # 推理模式；背後是哪一版模型請查官方文件
    messages=[{"role": "user", "content": "解：x² - 5x + 6 = 0"}]
)

msg = response.choices[0].message
print("=== 思維鏈 ===")
print(msg.reasoning_content)   # <think>...</think> 完整內容
print("=== 最終答案 ===")
print(msg.content)
```

#### Ollama 本地執行 DeepSeek-R1 蒸餾版（不必付 API 費用）

注意：7B、14B 是用 R1 的輸出訓練出來的 **Qwen 蒸餾模型**，不是 R1 本體；R1 本體有 671B 參數（記憶），一般電腦跑不動。

```bash
# 安裝模型（一次性）
ollama pull deepseek-r1:7b    # 7B（約 4.7 GB）
ollama pull deepseek-r1:14b   # 14B（約 9 GB）

# 終端機直接對話
ollama run deepseek-r1:7b
```

```python
import ollama, re

response = ollama.chat(
    model="deepseek-r1:7b",
    messages=[{"role": "user", "content": "解：x² - 5x + 6 = 0"}]
)

full = response["message"]["content"]

think = re.search(r"<think>(.*?)</think>", full, re.DOTALL)
answer = re.sub(r"<think>.*?</think>", "", full, flags=re.DOTALL).strip()

print("=== 思維鏈 ===")
print(think.group(1) if think else "(無)")
print("=== 最終答案 ===")
print(answer)
```

#### Streaming——邊生成邊印

```python
# Claude Streaming
with client.messages.stream(
    model="claude-opus-5-6",
    max_tokens=16000,
    thinking={"type": "adaptive", "display": "summarized"},
    messages=[{"role": "user", "content": "..."}]
) as stream:
    for event in stream:
        if hasattr(event, "type"):
            if event.type == "content_block_start":
                if event.content_block.type == "thinking":
                    print("\n[思維中...]", flush=True)
            elif event.type == "content_block_delta":
                if event.delta.type == "thinking_delta":
                    print(event.delta.thinking, end="", flush=True)
                elif event.delta.type == "text_delta":
                    print(event.delta.text, end="", flush=True)
```

```python
# DeepSeek-R1 Streaming
stream = client.chat.completions.create(
    model="deepseek-reasoner",
    messages=[{"role": "user", "content": "..."}],
    stream=True
)

for chunk in stream:
    delta = chunk.choices[0].delta
    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
        print(delta.reasoning_content, end="", flush=True)
    elif delta.content:
        print("\n[答案]", delta.content, end="", flush=True)
```

#### 各方法速覽

| 方法 | 關鍵參數 | 思維鏈欄位 | 費用 |
|---|---|---|---|
| Claude API | `thinking={"type":"adaptive","display":"summarized"}` | `block.thinking`（摘要） | 計費 |
| DeepSeek 官方 API | `model="deepseek-reasoner"` | `msg.reasoning_content` | 計費 |
| Ollama 本地 | `ollama run deepseek-r1:7b` | `<think>` regex 解析 | **免費** |
| OpenAI o 系列 | 不提供原文 | 部分模型有摘要 | 計費 |

**最快上手**：`ollama pull deepseek-r1:7b` → `ollama run deepseek-r1:7b`，一行指令，本地免費執行。

---

### 7.7 Prompt 誘導中間思維鏈

> 沒有 Extended Thinking 權限、或使用不支援思維鏈的模型時，可以用 Prompt 技巧讓模型「在輸出中展示推理」。

#### 本質差異

| | Prompt 誘導 CoT | 原生思維鏈（Extended Thinking）|
|---|---|---|
| 思維出現位置 | **輸出流中**（visible tokens）| **獨立草稿空間**（draft tokens）|
| 內容忠實嗎？ | 不保證（見第 6 節）| **同樣不保證**（見第 6 節的 25%、39%）|
| 可影響最終答案嗎？ | 是（推理即輸出）| 是（思維完成後才生成答案）|
| 看得到原文嗎？ | 看得到，因為就是輸出 | 開放權重模型可以；商業 API 多半只有摘要 |

**限制**：Prompt CoT 是「邊說邊想」，模型一旦寫出某個方向，就容易沿著它走下去。
原生推理模型因為訓練過回溯與驗算，通常較能回頭修正。

另外，對本來就會思考的推理模型，再要求「逐步思考」多半沒有額外好處；也有服務條款或安全機制不允許要求模型吐出內部的思考原文。

---

#### 實用 Prompt 模板

**① Zero-shot CoT（最簡單）**

```
請逐步思考後再回答：
{問題}
```

**② XML Scratchpad（結構最清楚，推薦）**

```
在回答之前，請把思考過程寫在 <thinking> 標籤裡，
最終答案寫在 <answer> 標籤裡。

<thinking>
（像草稿一樣，不用擔心格式）
</thinking>

<answer>
（最終答案）
</answer>

問題：{問題}
```

**③ 強制多步驟驗算（數學/推理題）**

```
請用以下格式回答：

## 分析問題
（拆解問題的各個部分）

## 逐步推導
步驟 1：...
步驟 2：...
步驟 3：...

## 驗算
（代回原式或反向檢查）

## 最終答案

問題：{問題}
```

**④ 假設-驗證結構（邏輯推理）**

```
請用以下方式思考：
1. 列出所有可能的假設
2. 逐一驗證哪些成立
3. 排除矛盾的假設
4. 得出結論

問題：{問題}
```

**⑤ Devil's Advocate（分析題）**

```
請分兩個階段：
第一階段：提出最有力的論點支持「{觀點A}」
第二階段：提出最有力的反駁，說明為什麼這個論點有缺陷
最後：綜合兩階段，給出你認為最正確的答案

問題：{問題}
```

---

#### System Prompt 設定（讓每次對話自動輸出思維）

```
你是一個思考透明的助手。
回答任何問題時，必須先在 <thinking> 標籤內寫出完整的推理過程，
包括：你考慮了哪些可能性、排除了哪些、為什麼選擇這個方向。
最後在 <answer> 標籤內給出答案。
不要跳過思考步驟，即使問題看起來簡單。
```

---

#### 讓模型主動回溯的技巧

模型輸出錯誤後很難「反悔」，可用以下 Prompt 強制回溯：

```
在思考過程中，如果你發現前面的步驟有問題，
請明確寫出「等等，我剛才的 步驟X 有誤，原因是...，
重新來過：」，不要掩蓋錯誤繼續推導。
```

更強版本：

```
在給出最終答案前，必須加一段「自我質疑」：
試圖找出你推理中最可能出錯的地方。
如果發現問題，重新推導。
```

---

## 8. 效能數字對比

| 模型 | 任務 | 標準 | +CoT | +Self-Consistency |
|---|---|---|---|---|
| PaLM 540B | GSM8K（小學數學） | 約 18% | 約 57% | 74.4% |
| GPT-4o（單次） | AIME 2024 | — | 約 12% | — |
| o1 | AIME 2024 | — | 約 74%（單次） | 約 83%（64 次多數決） |

來源見 2.3 與 7.3 節（搜尋）。**更正**：舊版第一列寫「GPT-3：17.7%、46.9%、74.4%」，是把不同模型、不同題庫的數字併成一列（17.7% 是 2.2 節 MultiArith 的分數，74.4% 是 PaLM 的）；「PaLM MATH 8.8%→28.4%」查不到出處，已移除。

---

## 參考文獻

| 文獻 | 貢獻 |
|------|------|
| Wei et al. 2022 | Chain-of-Thought Prompting Elicits Reasoning in LLMs |
| Kojima et al. 2022 | Large Language Models are Zero-Shot Reasoners |
| Wang et al. 2022 | Self-Consistency Improves CoT Reasoning |
| Yao et al. 2023 | Tree of Thoughts |
| Yao et al. 2022 | ReAct: Synergizing Reasoning and Acting |
| Shinn et al. 2023 | Reflexion |
| Turpin et al. 2023 | CoT 的不忠實性（Unfaithfulness） |
| Feng et al. 2023 | CoT 的計算深度理論 |
| Sprague et al. 2024 | To CoT or not to CoT? |
| Chen et al. 2025 | Reasoning Models Don't Always Say What They Think |
| OpenAI 2024 | Learning to Reason with LLMs（官方文章） |
| DeepSeek-AI 2025 | DeepSeek-R1 Technical Report |

## 9. 小結、相關筆記與沒有涵蓋的內容

一句話：**把中間步驟寫出來，等於給模型更多計算步驟；但寫出來的步驟，不一定是它真正的理由。**

記住四件事：

1. **好處集中在數學與符號邏輯**：其他類型的任務小得多（§5，搜尋）。
2. **理論只說「做得到」**：固定層數的模型不寫步驟時，有些題目無法直接輸出答案；寫了步驟就存在能答對的權重，但不保證訓練得到（§4.1，搜尋）。
3. **投票有條件**：正確答案要是最常見的那一個。大家都掉進同一個陷阱時，票數再多也沒用（§2.3，已驗證的模擬）。
4. **思維鏈是線索，不是證詞**：模型用了提示，卻常常不在思維鏈裡承認（§6，搜尋）。

- [NP 問題](NP.md)：Transformer 計算能力與複雜度類別
- [滲流與湧現](Percolation.md)：「湧現能力」的爭議
- [賽局理論](Game-Theory.md)：強化學習與策略梯度
- [Lean](Lean.md)：每一步都能檢查的推理

沒有涵蓋：任何真實語言模型的實測、4.1 節定理的證明。GRPO 的公式與過程獎勵模型見 [推理模型的訓練](GRPO.md)。
