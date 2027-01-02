# AI 數學筆記庫

AI 所需數學的中文筆記集，涵蓋深度學習核心、機率統計、微積分與分析、線性代數與幾何，以及數論與計算理論。全部以繁體中文撰寫，並含 LaTeX 公式（在 GitHub 上會自動渲染）。

> 共 79 篇筆記。點標題即可開啟對應筆記。

## 深度學習核心

| 筆記 | 內容 |
|---|---|
| [激活函數](docs/Activation-Function.md) | Sigmoid、ReLU、GELU 等：非線性如何讓網路學到複雜函數；含現代 LLM 各位置的激活函數（FFN 的 ReLU→GELU→SwiGLU／GeGLU、softmax、MoE 路由）與理由、已驗證的數值與玩具實驗，XOR、梯度消失、Dead ReLU、sigmoid 對 softmax 的圖解；含七組圖示 |
| [反向傳播](docs/Backpropagation.md) | 以鏈式法則沿計算圖回傳梯度的機制；含前向傳播＝計算圖的拓撲順序求值（5,544 種有效順序結果相同、共用節點只算一次、前向要保存的中間值）；計算圖上的自動微分（反向／前向模式、梯度累加、符號微分的膨脹、迴圈）；反向傳播是反向模式自動微分的特例（VJP 規則、非神經網路、展開的 RNN）；計算圖的結構如何影響自動微分（二階導數、共用節點、節點粒度）；傳播不只用在預訓練（推論、微調、對輸入求梯度、零階法各走哪幾段），含四組圖示 |
| [反向傳播與鏈式法則](docs/Backpropagation-Chain-Rule.md) | δ 的遞迴就是雅可比轉置乘下游梯度；2→3→1 網路 13 個參數與數值微分吻合（已驗證）、逐項路徑乘積、多路徑相加、反向 vs 前向乘法順序（2,010 對 80,400 次乘加）、sigmoid 20 層梯度衰減約 10⁻¹²；數值微分的步子、殘差的 8 條路、checkpointing、初始化大小；共九組圖示 |
| [梯度下降](docs/Gradient-Descent.md) | LLM 的優化核心，與反向傳播、殘差連接的交互作用；學習率上限、AdamW 與 L2 的差別、殘差防消失但不防爆炸（已驗證） |
| [凸優化](docs/Convex-Optimization.md) | 谷底即全域最低的問題：凸集與凸函數、梯度下降的收斂證明與步長上限、Nesterov 加速與理論下界、牛頓法、L1 與 LASSO、對偶與 KKT、影子價格、SVM、SGD 的誤差地板、Adam 的凸反例、鞍點、和神經網路的關係（含六組圖示，數字已驗證） |
| [損失函數](docs/Loss-Function.md) | MSE、交叉熵等：衡量預測與目標的差距並提供梯度；重複 softmax 為什麼學不好（已驗證）；離群值、梯度消失、數值溢位、Focal Loss、KL、label smoothing 的圖解；含九組圖示 |
| [KV Cache 與 Attention 機制](docs/KV-Cache.md) | Scaled Dot-Product Attention（Q/K/V、√dₖ 縮放）、Multi-Head、三種 Attention 形式、位置編碼（Sinusoidal/RoPE/ALiBi）、Flash Attention（Tiling + Online Softmax）；KV Cache 原理（Prefill/Decode）、MHA/MQA/GQA、Paged Attention、量化 KV Cache、跨請求的 prefix caching、多請求同時服務時的 cache 管理、KV cache 的記憶體帳、Paged Attention、超長上下文與多 GPU 協同、KV Cache 與 Flash Attention 的分工（含示意圖）|
| [LLM 的記憶體配置與使用](docs/LLM-Memory.md) | 權重、KV cache、啟動值、訓練狀態四類資料；容量／頻寬／延遲；記憶體階層（暫存器、SRAM、HBM、NVLink、DRAM、SSD）；HBM 的容量與頻寬對 KV cache 的影響（含百萬 token 與離開 HBM 的代價）；推論與訓練的記憶體組成（70B：140 GB 權重、每參數 16 B 的訓練狀態）；ZeRO 切分；MoE 與記憶體（總參數 vs 啟用參數、批次與被碰到的專家數）；MoE 與專家並行（all-to-all 通訊、負載不均）；MoE 與 Router（top-k 選擇、梯度、崩潰）；MoE 與 Load Balancing（輔助損失、容量上限、平衡的代價）；MoE 與 Expert Choice（專家選 token、專家數不固定、因果性與批次依賴）；MoE 與 Shared Expert（通用知識只存一份、讀取／通訊／容量的取捨）；MoE 與 Fine-grained Expert（切細專家、組合數、通訊與單卡負載）；MoE 與 Auxiliary Loss（f×P 結構、強度取捨、z-loss）；MoE 與 Capacity Factor（容量與緩衝區、丟棄與浪費、丟誰與小批次）；MoE 與 Token Dropping（位置偏誤、輸出誤差、批次依賴、dropless 的取捨）；省記憶體手段（量化、GQA、Flash Attention、checkpointing）；單卡預算規劃（含示意圖）|
| [擴散模型](docs/Diffusion-Model.md) | DDPM 前向/逆向數學、Score SDE、DDIM、CFG、LDM；取樣步數與引導強度的一維實驗；**DiT**（adaLN-Zero、規模與 FID）、Cross-Attention 與 **MMDiT**、Sora；圖像/音訊/蛋白質/分子生成應用 |
| [流匹配](docs/Flow-Matching.md) | 學速度場把雜訊推成資料：訓練、為什麼平均速度就夠、路為什麼會彎與步數的誤差、流會改善配對、用最佳傳輸配對、§5.1 一步生成（Consistency、MeanFlow）、和擴散模型的換算、§6.1 引導生成（CFG 為什麼變準又變窄、什麼時候引導）、§6.2 離散資料（文字）（含五組圖示） |
| [深度學習演化史](docs/Deep-Learning-History.md) | 八個演化波次（1943–今）：感知機 → 反向傳播 → CNN → ResNet → Seq2Seq → Transformer → 大模型 → 多模態/推理模型；涵蓋 RNN/LSTM/BERT/GPT、Encoder vs Decoder、Transformer 訓練細節（AdamW、Warmup+Cosine LR、BF16 混合精度、ZeRO 分散式並行）；以小實驗量測殘差與 RNN 的梯度，重算參數、KV cache、ZeRO、QLoRA 的記憶體；含 13 張圖示 |
| [Transformer 架構](docs/Transformer.md) | Encoder-Decoder 全局結構、殘差連接（Pre/Post-LN）、RMSNorm、FFN/SwiGLU、Scaling Law（Chinchilla D*=20N）、MoE；**BERT**（雙向 Attention、MLM/NSP、RoBERTa/ELECTRA 等後繼）；**GPT 系列**（Causal LM、ICL、InstructGPT RLHF 三階段、GPT-4 多模態）；**Mamba/SSM**（選擇性狀態空間、並行 Scan、Mamba-2）；**Transformer vs CNN/RNN**；**DiT/Diffusion**（骨幹框架分離、Cross-Attention 條件注入、adaLN-Zero、Scaling Law、Sora 時空 Patch、MMDiT）；非線性在區塊的哪裡（softmax、FFN 激活、正規化）、純注意力的崩塌玩具實驗、激活選擇的稀疏與重尾、線性注意力（已驗證，含一組圖示）；§8.6 Encoder 的應用地圖、雙向上下文玩具實驗、雙塔與交叉編碼成本（含一組圖示）；§1.1 Encoder 與 Decoder 的差異（遮罩、未來不影響過去、Cross-Attention、參數量、平行與逐步等價；含一組圖示）；§1.2 Cross-Attention 與 Self-Attention 的關係（同一個運算、拼接加區塊遮罩、每頭秩 ≤ 來源數、對來源順序不變；含一組圖示）；§9.9 BERT 與 GPT 的關係（只換遮罩、每格機率能否相乘、反覆填空生成、訓練題數；含一組圖示） |
| [Chain-of-Thought 推理](docs/Chain-of-Thought.md) | Few-shot 與 Zero-shot CoT、Self-Consistency（56.5%→74.4% GSM8K）與投票何時有效的模擬、ToT、ReAct、Reflexion、PoT；計算深度理論；不忠實推理；各模型思維鏈可見度；API 範例與 Prompt 模板；含九組圖示 |
| [滲流理論與湧現](docs/Percolation.md) | 相變（p_c≈0.593、P∞∼(p−p_c)^β）、臨界指數、重整化群、SIR 模型、網路滲流（ER 圖）、自組織臨界性；LLM 湧現能力類比（BIG-Bench、複合技能閾值、Schaeffer 2023 度量幻覺）；量子滲流（Anderson 局域化、表面碼容錯閾值、MIPT、糾纏滲流）；貫通機率模擬、2×2 重整化 |

## 機率與統計

| 筆記 | 內容 |
|---|---|
| [貝氏定理](docs/Bayes.md) | 條件機率與後驗更新，及其在 AI 的應用；罕見疾病檢測、Naive Bayes 為何太有自信（已驗證）；共九組圖示 |
| [矩母函數](docs/Moment-Generating-Function.md) | 把分布裝進一條曲線：相加變相乘、累積量與三行的中央極限定理、指數傾斜、Chernoff 與 Hoeffding 的證明、大偏差、模擬罕見事件、挑最大值會高估多少、矩相同但分布不同的例子，以及和 softmax、KL 懲罰、差分隱私的關係（含四組圖示，數字已驗證） |
| [統計推斷](docs/Statistical-Inference.md) | 從資料能說到什麼程度：偏差與標準誤、為什麼除以 n−1、最大概似就是交叉熵、Cramér–Rao 下界、信賴區間的正確意思、p 值不是什麼、樣本數、自助法與失敗的例子、多重比較與偷看、共軛先驗與 James–Stein、比較兩個 AI 模型要幾題（含六組圖示，數字已驗證） |
| [因果推論](docs/Causal-Inference.md) | 不只問會怎樣，而是問做了會怎樣：腎結石的辛普森悖論、潛在結果與選擇偏差、隨機分派、鏈／叉／撞與該不該調整、傾向分數與雙重穩健的證明、雙重差分、斷點、工具變數、do 記號與反事實、方向分不出來的例子、AI 的捷徑學習（含六組圖示，數字已驗證） |
| [抽樣與變分推論](docs/Sampling-Variational.md) | 算不出來的機率怎麼辦：蒙地卡羅、拒絕與重要性抽樣、Metropolis 與細緻平衡、怎麼看有沒有走夠、Gibbs、Langevin 與 HMC、ELBO、變分為什麼低估不確定、EM、VAE 與重參數化、語言模型的溫度與投機解碼（含五組圖示，數字已驗證） |
| [學習理論](docs/Learning-Theory.md) | 為什麼看過一些例子就能答對沒看過的：沒有免費午餐、挑選的代價與 PAC、VC 維、Rademacher 與間隔、偏差與變異、交叉驗證、隨機標籤、雙重下降、良性過擬合、梯度下降的隱性偏好、分布改變（含五組圖示，數字已驗證） |
| [強化學習的數學](docs/Reinforcement-Learning.md) | 沒有標準答案只有分數時怎麼學：拉霸機與探索、MDP、Bellman 方程與收斂證明、TD、Q 學習與 SARSA、致命三角、策略梯度定理、基準線、PPO、獎勵塑形、KL 正則與 DPO、評分過度最佳化（含四組圖示，數字已驗證） |
| [推理模型的訓練：GRPO](docs/GRPO.md) | 同一題寫很多份、和同組平均比：組平均當基準線的證明、除以標準差的難度偏差、全對全錯沒有訊號、除以長度讓錯的越寫越長、截斷與 KL、逐步評分、DeepSeek-R1 的流程、pass@k 的爭議、Dr. GRPO／DAPO／GSPO 比較（玩具計算已驗證，沒有訓練真實模型）；含六組圖示 |
| [高斯分布](docs/Gaussian-distribution.md) | 常態分布的定義、性質與證明；§7.4 用傅立葉變換看中心極限定理（特徵函數、高斯是不動點、收斂速度、Cauchy 反例）；含九組圖示 |
| [多維高斯與高斯過程](docs/Gaussian-Process.md) | 會說「我不知道」的預測：共變異數與馬氏距離、高維的薄殼、條件分布的公式與證明、核函數、高斯過程迴歸、用邊際概似選長度、與卡爾曼濾波和寬網路的關係、貝氏最佳化、什麼時候會失靈；含八組圖示 |
| [熵](docs/Entropy.md) | 資訊量、交叉熵與 KL 散度的基礎；含分組公理、決策樹的資訊增益、熵獎勵、困惑度、最大熵的圖解，共八組圖示 |
| [資訊論](docs/Information-Theory.md) | Shannon 熵、互資訊、KL 散度、無損壓縮定理、Shannon-Hartley 通道容量；兩種 KL 的差別與 Huffman 碼長實測；深度學習影響（交叉熵損失、困惑度、IB 假說、SimCLR）；共十組圖示 |
| [馬可夫鏈與 HMM](docs/Markov-Chain.md) | 狀態轉移、平穩分布與隱馬可夫模型（Forward、Baum–Welch 的例子）；§13 卡爾曼濾波（合併預測與觀測、雜訊設錯的後果）與粒子濾波（預測、加權、重抽樣，與精確解對照）；含九組圖示 |
| [分支過程](docs/Branching-Process.md) | 會斷掉還是會爆開：平均有沒有超過 1、滅絕機率的定理與證明、剛好等於 1 時的慢與大、總人數的冪律、超級傳播者、隨機網路的大群，以及深網路的訊號、會生出工作的代理人與搜尋樹（含五組圖示，數字已驗證） |
| [布朗運動](docs/Brownian-Motion.md) | 定義、從隨機漫步來、路徑的自相似與二次變差、與熱方程的對應、用亂走解拉普拉斯方程、Itô 積分、反射原理與反正弦定律、OU 過程與幾何布朗運動、§8.1 Black–Scholes 選擇權定價、§8.2 Feynman–Kac 公式（含五組圖示） |
| [最佳傳輸與 Sinkhorn](docs/Optimal-Transport.md) | 搬土問題與 Wasserstein 距離、加熵後的解、Sinkhorn 演算法與收斂證明、ε 的取捨、§6.1 對偶問題（定價格、強對偶的證明、WGAN）、softmax 是只有列限制的版本、與 DeepSeek mHC 殘差連接的關係（含九組圖示） |
| [波茲曼方程](docs/Boltzmann-Equation.md) | 非平衡氣體的演化：碰撞項、H 定理、馬克士威分布、流體方程、BGK；含「倒放碰撞可復原、隨機碰撞不行」的模擬圖；與 softmax、波茲曼機的關係；共十組圖示 |

## 微積分與分析

| 筆記 | 內容 |
|---|---|
| [鏈式法則](docs/Chain-Rule.md) | 複合函數求導，反向傳播的數學根基；補上 Δg=0 的證明缺口、多路徑相加、二階導數；共八組圖示 |
| [泰勒展開](docs/Taylor.md) | 以多項式逼近函數的推導與證明；兩個反例（超出收斂範圍、收斂到別的函數）、餘項趨近 0 的證明、相消誤差、逐項相加看歐拉公式；含七組圖示 |
| [對數](docs/Logarithm.md) | 定義、基本公式與證明；對數尺、log 的底數慣例、機器學習為何取對數；反函數、換底、量級、面積、常見錯誤的圖解，共九組圖示 |
| [傅立葉級數](docs/Fourier-Series.md) | 週期函數的頻率分解；§11.1 由級數到變換：週期趨近無限長時 $T c_n$ 趨近 $F(n/T)$、Poisson 求和與混疊、週期函數的變換是尖峰（已驗證的數值例子）；正交、Gibbs 過衝、能量占比與 Dirichlet kernel 的圖解；含七組圖示 |
| [柯西方程](docs/Cauchy-Equation.md) | 函數方程與其解的結構；有界就是直線的證明、佈滿平面的病態解；四種換法、解不唯一、主值的圖解，共八組圖示 |
| [歐拉恆等式](docs/Euler-Identity.md) | $e^{i\pi}+1=0$ 的多種證明（級數、微分方程、矩陣、極限）、收斂的數值、複數指數律的陷阱（含圖示）|
| [三角函數](docs/Trigonometric-Functions.md) | 定義、單位圓、常用公式與證明、反三角函數與 `atan2`、導數、週期編碼、Fourier 特徵、位置編碼與旋轉（含圖示）|
| [調和分析](docs/Harmonic-Analysis.md) | 傅立葉變換、FFT $O(N\log N)$、卷積定理、取樣定理、STFT/小波、圖傅立葉/GCN、球諧函數；頻率偏好實驗；掛谷猜想（Wang & Zahl 2025 的 ℝ³ 證明）與限制猜想；含九組圖示 |
| [希爾伯特空間](docs/Hilbert-Space.md) | 向量空間＋內積＋完備；正交投影、標準正交基與 Parseval、多項式空間不完備、 $\ell^2$ 的單位基底距離 $\sqrt2$、DFT 的酉性（已驗證的數值例子，含五組圖示；§4.1 傅立葉級數是座標分解、部分和是投影、L² 與 Gibbs、係數衰減；§7.1 傅立葉變換是 L²(ℝ) 上的酉算子、Plancherel、Hermite 特徵基底） |
| [偏微分方程](docs/PDE.md) | 熱方程、波方程、拉普拉斯、Navier-Stokes；三類分類；Fokker-Planck；擴散模型逆向 SDE、把抹平改寫成搬動（機率流 ODE）、PINN、GNN 圖熱擴散與過平滑、AI 解 PDE 的比較、要懂多少 PDE；二階導數為什麼是「和鄰居平均的差」；§4.5 為什麼熱方程的解是高斯（時間就是變異數、隨機漫步、趨近高斯、實際倒推一次會怎樣）；共十組圖示 |
| [變分法](docs/Calculus-of-Variations.md) | 答案是一整條曲線的最佳化：Euler–Lagrange 方程的證明、最快的滑梯、最小作用量其實不一定最小、圓與高斯為什麼是最佳、肥皂膜何時斷掉、沒有最小值的例子、去雜訊、最佳控制，以及和分數匹配、變分推論、Deep Ritz 的關係（含五組圖示，數字已驗證） |
| [微分方程數值解](docs/Numerical-ODE.md) | 歐拉法與誤差上限、Heun 與 RK4、自動步長、剛性與隱式方法、辛積分保住能量、熱方程與 CFL 條件、混沌、隨機微分方程；梯度下降就是歐拉法、DDIM 的推導與取樣法比較（含五組圖示，數字已驗證） |
| [雅可比矩陣](docs/Matrix-Jacobian.md) | 多變數函數的導數：局部線性近似（誤差為二階小量）、極座標例子、梯度／一維／線性函數的特例、鏈式法則與前向／反向模式（反向傳播）、行列式與換元積分、機率密度的變數變換與流模型、動力系統的穩定性（Hénon 映射、Collatz 循環的乘數）、反函數定理；含六張圖（排列與形狀、局部線性、反向傳播、行列式與面積、密度變換、動力系統）與數值驗證 |
| [向量微積分：梯度、散度、旋度](docs/Vector-Calculus.md) | 往哪裡最陡、有沒有往外冒、會不會打轉：小方框推導、兩個恆為 0 的組合、散度定理與 Stokes 定理的想法、有洞的反例、Helmholtz 分解、Maxwell 方程與光、和雅可比矩陣的關係、極座標與球座標公式、微分形式（三者合一）與排名的循環、對抗訓練為什麼繞圈、連續性方程、高維散度的隨機估計；含十四組圖示 |
| [解析延拓](docs/Analytic-Continuation.md) | 把解析函數唯一地擴張到更大區域：冪級數逐步重新展開（80 位精度驗證）、Γ 與 ζ 的延拓（ζ(−1)=−1/12 的真正意思）、ζ 的三種延拓（η、Euler–Maclaurin、Riemann 積分表示）與函數方程式、零點在原級數看不到、與黎曼猜想的關係（零點計數、顯式公式、Mertens 警示）、與函數方程式的關係（三種類型、局限、非唯一性）、log 與根號的多值性、極點／分支點／自然邊界（含示意圖）|
| [實變函數](docs/Real-Analysis.md) | 測度（有理數、Cantor 集與胖 Cantor 集）、可測函數與幾乎處處、Lebesgue 積分與 Riemann 積分的關係、單調／Fatou／控制收斂定理、收斂方式的差別（尖刺、打字機函數列）、Fubini 的反例、 $L^p$ 與完備性、Cantor 函數、§10.1 與機率論的關係（擲硬幣就是長度、尾端機率、Borel–Cantelli、條件期望是投影）（已驗證的數值例子，含四組圖示） |
| [複變函數](docs/Complex-Analysis.md) | 複可微與 Cauchy–Riemann 方程（ $z^2$、 $e^z$ 通過， $\bar z$ 不通過）、複積分與 Cauchy 定理（ $1/z$ 與 $\bar z$ 得 $2\pi i$）、Cauchy 積分公式（8 位小數吻合）、收斂半徑由複平面的奇點決定（ $1/(1+x^2)$ 半徑 1）、留數算實數積分（ $\pi$、 $\pi/e$）、最大模原理、共形映射保角、輻角原理數零點；§6.1 留數定理就是 Cauchy 定理加 Laurent 級數（大曲線等於各小圓之和、只有 z⁻¹ 留下、環形區域）；§5.1 Laurent 級數與 Taylor 級數（同一函數在三個環形區域的展開、主部決定奇點類型）；§5.2 Laurent 級數與 Fourier 級數（單位圓上的同一個級數、Poisson 核、衰減速度、Gibbs 現象、調和延拓）；含七組圖示（均為已驗證的數值例子） |
| [Laplace 變換](docs/Laplace-Transform.md) | 與 Fourier 變換的關係（乘衰減因子再做 Fourier、虛軸上的取值）、收斂區域（ $e^t$ 沒有 Fourier 變換卻有 Laplace 變換）、極點位置決定時間響應（左半平面衰減、虛軸等幅、右半平面增長）、微分性質與解微分方程（5 個方程與數值解吻合）、卷積定理、10 個常用變換對、Bromwich 反變換；含九組圖示（均為已驗證的數值例子） |

## 線性代數與幾何

| 筆記 | 內容 |
|---|---|
| [矩陣、內積與外積](docs/Matrix.md) | 向量運算的幾何意義與相對關係 |
| [群論](docs/Group-Theory.md) | 對稱的數學：子群、商群、同態、群作用、Sylow 定理、可解群，以及群論在 AI 的應用與等變性實測；共八組圖示 |
| [環、域、模](docs/Ring-Field-Module.md) | 群、環、域、模的完整階層圖、理想與商環、整環的階層、有限域、模的結構定理，以及三者的對照 |
| [伽羅瓦理論與五次方程](docs/Galois-Theory.md) | 伽羅瓦群與基本定理、尺規作圖，以及五次方程不可解的完整證明（並用質數分解「看見」伽羅瓦群）；共九組圖示 |
| [代數統一範例](docs/Algebra-Examples.md) | 用 Z[√2] 與 Z12 兩個對象，把群、環、域、模與伽羅瓦群從頭走一遍；共八組圖示 |
| [黎曼幾何](docs/Riemannian-Geometry.md) | 流形、度量、測地線與曲率；球面測地線、平行移動、常態分布的幾何；共十組圖示 |
| [碎形幾何](docs/Fractal.md) | 自相似性、碎形維度、IFS、Mandelbrot 集合、分岔圖與費根鮑姆常數、混沌密碼學；§8.6 實測 Logistic Map keystream 為何不可靠（週期變短、r=4 時位元是種子位數的 XOR、r=3.9999 看 40 位元就能還原種子）與 §8.7 和 Pollard rho 的二次映射連結、§8.8 實測 x²+c 的入度分布與 rho 長度（c=0、−2 是壞參數） |
| [奇異值分解](docs/SVD.md) | $A=U\Sigma V^\top$ 幾何直覺；Eckart-Young 定理；PCA、推薦系統、LSA、LoRA 微調、譜正規化 |
| [特徵值與矩陣分解](docs/Matrix-Factorization.md) | 特徵值的意義與陷阱、譜定理、LU 與換列、Cholesky、QR 與數值誤差、冪迭代與 PageRank、QR 演算法、SVD 存在與 Eckart–Young 的證明、隨機化 SVD、PCA 的雜訊門檻、極分解與 Muon（含四組圖示，數字已驗證） |

## 數論與計算理論

| 筆記 | 內容 |
|---|---|
| [質數理論](docs/Prime-Theory.md) | 唯一分解、質數定理、判定與分解、密碼學，含孿生質數與螺旋視覺化；RSA 的數值驗證（每個 m 都還原、2048 位元成本、課本 RSA 的缺陷與填充、分解成本、秀爾演算法的古典一半）；RSA 為什麼盛行的歷史（附時間軸）；RSA 與橢圓曲線密碼的對照（Hasse 界、離散對數的根號成本、簽章時間與大小）；§13 另有單向函數與陷門、RSA 為何還原、Diffie–Hellman 協定、離散對數與橢圓曲線的關係、橢圓曲線與 Shor 演算法的關係、複雜度地圖的說明，共含九組圖示 |
| [橢圓曲線加密](docs/Elliptic-Curve-Cryptography.md) | 曲線上的點加法與群公理（19 元素玩具曲線 6859 組三元組全成立）、double-and-add（256 位元約 378 次群運算、4.9 ms）、橢圓曲線離散對數的通用攻擊約 $\sqrt{N}$（三條小曲線已驗證）、ECDH 與 ECDSA（同一 nonce 洩漏私鑰）、§5.1 變形總覽（ECDH、ECIES、簽章；Weierstrass、Montgomery、Edwards 三種寫法的對應；配對與同源）、secp256k1 的 $2^{128}$ 與攻擊所需時間、例外情況（平滑階、弱亂數、弱曲線、量子）；§6.1 與 RSA 的比較（同一台機器的金鑰產生、簽章、驗證、大小實測，ECC 簽章快、RSA 驗證快）；§6.2 看起來隨機不等於沒有結構（什麼是光滑數與分解 1649 的小例子、光滑數與乘法、點加法打散「小」的性質）；§4.1 大步小步法（拆成大步與小步、模 29 與 19 點曲線的小例子、時間與記憶體互換的實測）；§4.2 Pollard rho 與大步小步法的關係（走路畫出 ρ 的真實例子、步數與記憶體對比）；含八組圖示 |
| [群論與密碼學](docs/Group-Theory-Cryptography.md) | 群論在 RSA、Diffie–Hellman、橢圓曲線的對應：三種密碼學用的群、元素的階與拉格朗日（RSA 在 n=3233 全部 3233 個 m 還原）、中國剩餘定理就是群同構（RSA 陷門與 RSA-CRT）、離散對數是同構的反方向（加法群一次模反元素解出、乘法子群要 √n）、同一份大步小步法與 rho 程式在乘法子群與橢圓曲線上都解對、Pohlig–Hellman（光滑階 70 步對 40 萬步；§6.1 與大步小步法的關係：拆成子群再用 CRT 合併、質數冪逐位提升 92467 步降到 96 步、瓶頸是最大質因數；§6.2 與 Pollard rho 的關係：PH+BSGS、PH+rho、整個群直接 rho 的步數與記憶體對比；§6.3 與 Index Calculus 的關係：拆階與拆元素、p=227 玩具版 IC、PH 接在模 2 的部分、24 到 40 位元實測）、群論之外要靠別的數學；離散對數與 Pohlig–Hellman（小子群攻擊、PH 加量子步驟的執行次數）；橢圓曲線與 Pohlig–Hellman（光滑階曲線的 PH、餘因子攻擊、無效曲線攻擊）；§6.3 補充 IC 與 PH 的實測時間（安全質數的交叉點、兩個中等質因數）；§6.2 補充整個群直接跑 rho 的碰撞統計與 PH 加 rho 的步數比較；拆出的三篇見下；含十二組圖示 |
| [整數分解演算法](docs/Factoring-Algorithms.md) | 由群論與密碼學 §6 拆出，編號不變；§6.37 從公鑰到解出明文的完整小例子；§6.36 RSA 的難度隨金鑰長度怎麼成長（次指數，不是指數），以及「安全強度」是什麼意思；§6.4 與數域篩的關係：共同骨架、光滑率隨數字變大的實測、L[1/2] 對 L[1/3]；§6.5 與二次篩法的關係：n=1649 的最小版、39 到 63 位元的玩具 QS 分解成功；§6.6 與連分數分解法的關係：連分數給的 Q 恆小於 2√n、玩具 CFRAC 分解成功、演化線；§6.7 與 Fermat 分解法的關係：n=1649 在 17 步分解、Fermat 步數由兩因數距離決定、64 位元 Fermat 的上限；§6.8 與 Lehman 分解法的關係：對 4kn 做 Fermat、次數約為 n^(1/3) 的一倍多、63 位元以下全部成功；§6.9 與 Pollard rho 分解法的關係：n=8051 在模 97 先繞圈、rho 約 √p 對 Lehman 約 n^(1/3) 的實測；§6.10 與 Pollard p−1 的關係：n=8051 的 B 由小到大、光滑與安全質數、隨機半素數成功率 0.10/0.31/0.54；§6.11 與橢圓曲線分解法（ECM）的關係：n=8051 換不同曲線、安全質數 p−1 全失敗 ECM 全成功、隨機半素數 9 對 87；§6.12 與二次篩法的關係：ECM 曲線數隨最小因數變小而驟降、QS 成本看整個 n；§6.13 與函數域篩的關係：整數換成多項式、光滑多項式與光滑整數的比例同一量級、次數 12 暴力與動態規劃一致；§6.14 與 Index Calculus 的關係：F_{2^5} 的最小例子、F_{2^13}／2^17／2^19 玩具 IC 全部解對；§6.21 RSA 512 位元的分解時間（歷史數字、NFS 相對工作量、玩具 QS 計時）；含十二組圖示 |
| [判圈演算法](docs/Cycle-Detection.md) | 由群論與密碼學 §6 拆出，編號不變：§6.15 與 Floyd 判圈的關係：n=83 的龜兔賽跑、會合公式 4000/4000、Floyd 3.08√p 與 Brent 1.97√p 與存表 1.25√p 的求值次數；§6.16 與 Brent 的關係：Brent 軌跡例子、完整找 (μ,λ) 時 Floyd 4.93√p 對 Brent 3.82√p；§6.17 與類 Gosper 檢查點表的關係：n=83 的檢查點表軌跡、偵測步數 1.54√p 對 Brent 2.01√p、表約 11 個值；§6.18 與 Nivasch 堆疊的關係：n=83 的堆疊軌跡、偵測 1.61√p、週期 3000/3000 精確、偵測不超過 μ+2λ；§6.19 與 Pollard rho 的關係：離散對數 rho 用 Nivasch 最省 2.58√q 對 Floyd 4.55√q、分解 rho 只看堆疊頂端成功率 72/200；§6.20 與特徵點的關係：兩種規則的 n=83 例子、θ 越小記憶越省但圈上可能沒有特徵點、成功率 1770 到 2975/3000 對 Nivasch 3000/3000；§6.15 補充離散對數兩種走法的 Floyd 與 Brent 求值次數；§6.17 補充離散對數兩種走法的 Brent 與類 Gosper 求值次數與表的大小；§6.18 補充 Gosper 與 Nivasch 的平均與峰值大小、找 μ 的階段與耗時；§6.19 補充分解 rho 的 gcd 總次數與耗時（含批次 gcd 的 Brent）；§6.20 補充離散對數的平行 rho（加速、中央存的特徵點）；§6.20 補充特徵點門檻 θ 的掃描；§6.16 補充分解 rho 上 Floyd 與 Brent 的求值、gcd 次數與耗時；含十三組圖示 |
| [量子演算法與後量子密碼](docs/Quantum-Algorithms.md) | 由群論與密碼學 §6 拆出，編號不變：RSA 與 Shor 演算法（找階、理想量子找階模擬、資源估計，含 2026 年的更新）；Shor 演算法與橢圓曲線（一維對二維、多條曲線的理想模擬、資源估計）；Shor 演算法與後量子密碼（為什麼 AES 只受小傷、Grover 的平方根加速、玩具 LWE 的 LLL 攻擊、SIKE 被破解）；Shor 演算法與格密碼（加誤差的找階模擬、Chen 2024 事件）；格密碼與後量子密碼（ML-KEM 與 ML-DSA 的實測大小、玩具 LWE 的誤差取捨）；Shor 演算法與量子傅立葉變換（QFT 電路等於 DFT、週期峰值、近似 QFT）；量子傅立葉變換與相位估計（相位估計的成功機率、Shor 即相位估計）；相位估計與 Grover 演算法（量子計數、與古典抽樣的成本比較）；Grover 演算法與振幅放大（任意狀態準備的成功機率公式、與古典重複的成本、調相位使成功機率為 1）；振幅放大與量子計數（誤差隨呼叫次數 1/N 下降、最大概似振幅估計、先估計再放大）；量子計數與量子傅立葉變換（QFT 前量測無資訊、近似逆 QFT 的界內機率、QFT 的成本）；量子傅立葉變換與離散對數（二維 QFT 與隱藏的直線、2^m 大小 QFT 的捨入、合數階的 gcd 瓶頸）；含十二組圖示 |
| [AI 與密碼學](docs/AI-Cryptography.md) | AI 對密碼學的五種影響（直接破密碼、攻擊更便宜、AI 寫的程式碼、AI 系統是新資產、量子）與對應建議；機器學習以前 32 位元預測下一位元的實驗（LCG 低位元 100%、標準來源約 0.5）；學不到不等於安全（MT19937 看 624 個輸出預測 2000 個全對、混沌映射被結構攻擊還原）；搜尋：Gohr 神經區分器、AI 程式碼的密碼誤用、NIST 後量子標準；§3.1 側信道攻擊與深度學習的模擬（無防護時模板最好、一階遮罩時一階 CPA 失效而二階 CPA 成功、我的 MLP 沒學到）；§3.2 側信道攻擊與遮罩（每多一階遮罩所需波形數乘以約 20–30 倍、雜訊讓遮罩的代價更大）；§3.3 側信道攻擊與隱藏（隨機延遲 W=16 時 N90 約 93 倍、洗牌 s=16 時約 163 倍、重新對齊後回到無防護水準）；§3.4 側信道攻擊與常數時間實作（提早離開的比較被計時還原 5/5、compare_digest 不能；平方再乘的運算總數 = 64 + HW(d)、Montgomery ladder 固定 128）；§3.5 側信道攻擊與故障注入（RSA-CRT 一個錯誤簽章就分解 300/300、AES 差分故障分析平均 2.25 對錯誤密文確定一個金鑰位元組）；§3.6 側信道攻擊與 Rowhammer（翻一個位元的 RSA 模數約 3%–5% 可完全分解、21/21 偽造簽章成功；Rowhammer 是故障注入）；§3.7 側信道攻擊與快取攻擊（AES 查表分成 16 條快取線、只觀察第一輪 5 次加密確定高 4 位元、整個加密約 50–100 次、預載入整張表無資訊）；§3.8 側信道攻擊與 Spectre（推測執行加快取側信道的抽象玩具模型：無緩解重複 3 次還原 1.000、有推測屏障約等於亂猜）；§3.9 側信道攻擊與 Meltdown（亂序執行在權限例外前轉出核心資料的抽象玩具模型：無 KPTI 重複 10 次還原 1.000、有 KPTI 約等於亂猜）；§3.10 側信道攻擊與 Foreshadow（祕密需在 L1D：q=1 時 R=10 即還原 1.000、q=0.05 時要約 100 次；PTE 反轉與清空 L1D 約等於亂猜；可信執行環境的隔離被微架構側信道越過）；§3.11 側信道攻擊與 MDS（CPU 內部緩衝區抽樣：切換時清緩衝區擋得住輪流執行、擋不住超執行緒同時執行，要關閉 SMT）；§2.6 2026 年 12 月的 256 位元橢圓曲線警訊；§6 後量子遷移：各地時程、混合式金鑰交換與簽章、RSA 該不該改 ECC、後量子憑證；含二十二組圖示（§2.5 AI 與 RSA 的風險；§3.12 ZombieLoad 的抽樣統計） |
| [企業金鑰管理](docs/Key-Management.md) | 由 AI 與密碼學 §6 拆出：密碼敏捷性（更換順序反了失敗 54%、盲信標籤會被騙）、硬體安全模組（SoftHSM 實測：偷不走但借得到）、信封加密（換主金鑰救不了外洩的資料金鑰）、金鑰管理服務 KMS（警報抓得到大量搬、抓不到慢慢偷）、機密管理服務（輪替方式與外洩後能用多久）、零信任架構（真的雙向 TLS、權限給多少的差別）、通行金鑰（真的瀏覽器實測：釣魚網站騙不走）、數位憑證與 PKI（真的 TLS 連線：另一家機構亂發也連得上）、TLS 1.3 交握（自己寫用戶端實測：前向保密與 0-RTT 重送）；含九組圖示 |
| [黎曼 zeta 函數](docs/Zeta-Function.md) | 定義與收斂、特殊值（ζ(2)=π²/6）、Euler 乘積（整數與質數的橋）與質數定理的關係、互質機率 6/π²、延拓與零點概觀、常見誤解（含示意圖）|
| [黎曼猜想](docs/Riemann-Hypothesis.md) | zeta 函數、零點與素數分布；§14 應用與條件結果（RH 的等價陳述、GRH 條件結果、與物理的類比、一萬個零點的間距檢查）；含四組圖示 |
| [NP 問題](docs/NP.md) | P/NP、NP-complete 與 AI 的關係，含逐步範例；類別關係圖、歸約窮舉核對、ETH 的最新進展；驗證與求解、歸約、難題集中在哪裡的圖解，共九組圖示 |
| [Lean](docs/Lean.md) | 寫證明的程式語言：歸納法與根號 2 的完整證明、命題即型別、從零造自然數、保證與不保證的範圍、與 AI 的關係；§8.1 Mathlib 怎麼用（自動策略、尋找定理）；§8.2 型別類別；§8.3 自訂策略；§8.4 Lake；§3.1 依值型別；§8.5 與 Coq 的關係；§8.6 與 Isabelle 的關係；§9.1 AI 怎麼寫證明（Lean 程式碼皆實際執行；含九組圖示） |
| [組合數學](docs/Combinatorics.md) | 排列組合與隔板法、Pascal 三角與二項式定理、Stirling 近似、容斥與錯排（→1/e）、Fibonacci 與 Catalan、鴿籠原理與 Ramsey 數 R(3,3)=6、組合爆炸；多為窮舉驗證（含九組圖示）|
| [生成函數](docs/Generating-Functions.md) | 把計數序列打包成冪級數：組合操作對應乘法／加法／1/(1−xᵏ)；二項式、骰子、找零錢（292 種）、整數分拆、Fibonacci、Catalan、錯排（指數型）；與機率論的關係（機率生成函數、Poisson、zeta 分佈）、奇點決定增長速度（含示意圖）|
| [圖論](docs/Graph-Theory.md) | 圖與組合數學：圖的計數（同構類）、Cayley 公式與矩陣樹定理、握手引理與歐拉迴路、Hall 定理、著色與 §5.1 Brooks 定理、§5.2 邊著色與 Vizing 定理、§5.3 Kőnig 定理、§5.4 Galvin 定理、§5.5 Birkhoff–von Neumann 定理、鄰接矩陣數步行、Turán／Ramsey、平面圖與四色定理（Euler 公式、Kuratowski、對偶圖、嵌入、曲面上的嵌入與 §8.8 曲面著色、色多項式、Tutte 多項式、證明骨架與 Tait 等價的證明、§8.12 怎麼用 Coq 證明四色定理、放電法的規則與可約構形的檢查、§8.13 五色定理與 5 色清單定理的證明、§8.14 平面圖的 3 著色與 Grötzsch 定理的證明、Kostochka–Yancey 定理）、複雜度對比；多為窮舉驗證（含二十七張示意圖）|
| [最短路徑](docs/Shortest-Path.md) | 最佳路徑怎麼算：Bellman 方程、Dijkstra 的逐步例子與正確性證明、負成本與 Bellman–Ford、負循環與換匯套利、A* 與估計的條件、所有點對、對偶下界、Viterbi 就是最短路徑、和旅行推銷員及隨機問題的差別、選擇流程（含五組圖示）|
| [區塊鏈理論](docs/Blockchain.md) | SHA-256、ECDSA、Merkle Tree；PoW/PoS/BFT；zk-SNARK/STARK、AMM 恆積公式；量子威脅與 NIST 後量子標準；加強密碼學、避開 AI 相關攻擊（弱亂數、縮減輪數、慢速 KDF、決定性 nonce）；為何用橢圓曲線而非 RSA（體積、公開衍生、速度）；Ed25519 與 ECDSA 的關係；Schnorr 簽章與 ECDSA 的關係；Ed25519 與 Schnorr 簽章的關係；Ed25519 與 BIP340 的關係；Schnorr 簽章與 MuSig2 的關係；§15 攻擊威脅全貌（雙花、自私挖礦、三明治、重入的玩具模擬與 2025 年數據、51% 攻擊與自私挖礦的關係、長程攻擊與無利害關係的關係、Eclipse 攻擊與 BGP 劫持的關係、Sybil 攻擊與 Eclipse 攻擊的關係、Sybil 攻擊與 51% 攻擊的關係、DDoS 攻擊與 Eclipse 攻擊的關係、DDoS 攻擊與 51% 攻擊的關係）；目前遇到的挑戰（2026 年：盜竊數字、比特幣量子遷移之爭、監管執行，全來自搜尋）；共含十六組圖示 |
| [冰雹猜想](docs/Collatz.md) | 3n+1 問題（考拉茲／角谷／敘拉古猜想）：定義與別名、軌道與紀錄保持者、反向樹、隨機漂移模型（步數≈10.43 ln n）、為什麼這麼難、已知結果（Conway 不可判定性、Tao 2019「幾乎所有軌道」、驗證至 2⁶⁸）、推廣與變形（qn+r 家族、F₂[x] 類比、複平面延拓、Juggler）、與本庫的連結；含軌道與停止時間散布、反向樹與進展時間線、變形對照、複平面碎形共四組圖示；第 3 章另列於下兩篇 |
| [冰雹猜想（續）](docs/Collatz-Connections.md) | Collatz 第 3 章前半（§3.0–§3.12）：Syracuse 映射與等價陳述、2-進位／3-進位觀點、§3.0 特殊數列對照總表；與 Mersenne、Fibonacci、Lucas、Catalan、Bernoulli、Euler 數與 e、Stirling、Pell、Motzkin、Fermat 的關係（真實連結／類比／無關係，標明已驗證與記憶）；共十三組圖示 |
| [冰雹猜想（續二）](docs/Collatz-Functions.md) | Collatz 第 3 章後半（§3.13–§3.26）：與 Riemann zeta 及動力 zeta（含 ζ 零點檢查）、Dirichlet 級數、Möbius 函數、Lambert W、Gamma 函數、Euler 乘積、Selberg 跡公式、Hecke 算子、Ramanujan 求和、Mellin／Fourier／Laplace 變換、Gauss 求和、Bernoulli 多項式的關係檢查（多數「無已知關係」，並標明已驗證與記憶）；拆檔是因為單頁公式過多時 GitHub 會有大量公式無法渲染；共十五組圖示 |
| [賽局理論](docs/Game-Theory.md) | Nash 均衡、囚徒困境、逆向歸納、Folk Theorem、Shapley Value、VCG 機制；GAN、MARL、聯邦學習；含學習不收斂與 GSP 反例圖示 |

---

## 閱讀方式

- **GitHub**：直接點上方連結，GitHub 會渲染 Markdown 與 LaTeX 公式。
- **本機**：`git clone` 或 `git pull` 後，用 VS Code（`Ctrl/Cmd+Shift+V` 預覽）、Typora 或 Obsidian 開 `docs/` 下的檔案。
- **互動版**（含公式渲染與圖示）：每篇筆記皆有對應的 HTML 版本，可透過目錄頁一鍵開啟。
- **網頁版建置**：`python3 tools/build_site.py` 把 `docs/*.md` 轉成靜態網頁（首頁索引加每篇一頁，數學式由 MathJax 渲染），做法與 [AI-models](https://github.com/Balagogo0514/AI-models) 筆記庫相同，細節見 `tools/README.md`。
