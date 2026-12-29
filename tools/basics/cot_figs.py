"""重算 docs/Chain-of-Thought.md 後來新增圖的數字（只用標準庫，約 1 秒）。

用法：python3 tools/basics/cot_figs.py
數字不符時以非 0 結束。都是玩具例子，沒有用到任何真實的語言模型。
"""
import sys
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import exp, log

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = (list(v) if isinstance(v, (list, tuple)) else [v] for v in (got, want))
    ok = len(g) == len(w) and all(abs(float(a) - float(b)) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [round(float(v), 5) for v in g], "" if ok else f"筆記寫 {want}")


# §1.1 跟著箭頭走：0 到 9 各指向一個數，每一層只能查一次
NEXT = [3, 7, 5, 8, 0, 9, 2, 4, 6, 1]


def follow(start, k):
    out = [start]
    for _ in range(k):
        out.append(NEXT[out[-1]])
    return out


WALK = follow(0, 8)
check("從 0 走 8 步", WALK, [0, 3, 8, 6, 2, 5, 9, 1, 7])

# §3.1 24 點：4、9、10、13
def steps(state):
    out = set()
    for i, j in combinations(range(len(state)), 2):
        a, b = state[i], state[j]
        rest = [state[k] for k in range(len(state)) if k not in (i, j)]
        for v in [a + b, a - b, b - a, a * b] + ([a / b] if b else []) + ([b / a] if a else []):
            out.add(tuple(sorted(rest + [v])))
    return sorted(out)


@lru_cache(None)
def can(state):
    return state[0] == 24 if len(state) == 1 else any(can(s) for s in steps(state))


@lru_cache(None)
def luck(state):                                    # 每一步都從所有走法中隨便挑一個
    if len(state) == 1:
        return Fraction(int(state[0] == 24))
    nx = steps(state)
    return sum(luck(s) for s in nx) / len(nx)


START = tuple(Fraction(v) for v in (4, 9, 10, 13))
FIRST = steps(START)
GOOD = [s for s in FIRST if can(s)]
SECOND = {s for f in GOOD for s in steps(f)}
SEC_ALL = {s for f in FIRST for s in steps(f)}
check("第一步的走法、還救得回來的", [len(FIRST), len(GOOD)], [36, 7], 0)
check("第二步：全部展開、先剪枝再展開、其中還能成功的", [len(SEC_ALL), len(SECOND), sum(can(s) for s in SECOND)], [347, 90, 2], 0)
check("每一步都亂選，成功的機率", luck(START), 0.0023, 5e-5)

# §3.4 水池
LEVEL = [10 + 1.5 * h for h in range(9)]
check("第 6、7 小時的水量，剛好 20 的時間", [LEVEL[6], LEVEL[7], 10 / 1.5], [19, 20.5, 6.6667])

# §4.1 每步都對的機率；加上檢查（抓得到 90% 的錯，抓到就重做）
check("50 步全對：每步 0.9、0.99、0.999", [p ** 50 for p in (0.9, 0.99, 0.999)], [0.0052, 0.6050, 0.9512])
FIXED = 0.99 / (0.99 + 0.01 * 0.1)
check("加上檢查後，每步與 50 步", [FIXED, FIXED ** 50], [0.99899, 0.9508])

# §7.2 只看答案對錯的強化學習：三種作答習慣，用期望值做策略梯度
ACC = [0.2, 0.7, 0.9]


def learn(acc, start, rate, n):
    th, hist = [log(p) for p in start], []
    for _ in range(n + 1):
        z = sum(map(exp, th))
        pi = [exp(t) / z for t in th]
        hist.append(pi)
        mean = sum(p * a for p, a in zip(pi, acc))
        th = [t + rate * p * (a - mean) for t, p, a in zip(th, pi, acc)]
    return hist


RL = learn(ACC, [0.80, 0.15, 0.05], 1, 200)
check("開始與 200 輪後各習慣的比例", RL[0] + RL[200], [0.8, 0.15, 0.05, 0.003, 0.016, 0.982])
check("答對率：第 0、20、50、100、200 輪", [sum(p * a for p, a in zip(RL[i], ACC)) for i in (0, 20, 50, 100, 200)], [0.31, 0.663, 0.754, 0.882, 0.895])

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
