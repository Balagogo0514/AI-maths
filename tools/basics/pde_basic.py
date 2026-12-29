"""重算 docs/PDE.md §1.3 與 §4.5「實際倒推一次」的數字（只需要 numpy，約 1 秒）。

用法：python3 tools/basics/pde_basic.py
"""
import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.4g}" for x in GOT[name]))


# §1.3：2/h²·(鄰居平均 - 自己) 逼近二階導數
second = lambda f, x, h: 2 / h**2 * ((f(x - h) + f(x + h)) / 2 - f(x))
for h in (0.5, 0.1, 0.01):
    show(f"sin 在 1、h={h}：算出、誤差", second(np.sin, 1.0, h), second(np.sin, 1.0, h) + np.sin(1.0))
# 二維：四個鄰居的平均，4/h²。u=x²+3y²，Laplacian 是 8
u = lambda x, y: x * x + 3 * y * y
h = 0.1
show("二維 x²+3y² 在 (1,2)", 4 / h**2 * ((u(1 - h, 2) + u(1 + h, 2) + u(1, 2 - h) + u(1, 2 + h)) / 4 - u(1, 2)))

# §4.5：兩端固定 0 度的棒子，用正弦展開正推，再倒推
n = 200
x = np.arange(1, n) / n
k = np.arange(1, n)
B = np.sin(np.pi * np.outer(x, k))  # 每一欄是一個波；B.T @ B = n/2 I
TAU = 0.005  # α × 時間
decay = np.exp(-((k * np.pi) ** 2) * TAU)
u0 = np.exp(-((x - 0.35) ** 2) / (2 * 0.05**2)) + 0.7 * np.exp(-((x - 0.62) ** 2) / (2 * 0.05**2))
coef = lambda v: B.T @ v * 2 / n
uT = B @ (coef(u0) * decay)


def back(v, m):
    """只用前 m 個波倒推。"""
    c = coef(v)[:m] * np.exp((k[:m] * np.pi) ** 2 * TAU)
    return B[:, :m] @ c


rms = lambda v: float(np.sqrt(np.mean(v**2)))
if __name__ == "__main__":
    show("抹平前、後的最高值", u0.max(), uT.max())
    show("第 5、10、20 個波要放大幾倍", 1 / decay[[4, 9, 19]])
    r = np.random.default_rng(0)
    E = r.standard_normal((200, n - 1))
    show("原形狀的典型大小", rms(u0))
    for m in (4, 7, 9, 12, 20):
        show(f"量測誤差 0.001、用前 {m} 個波：典型誤差", np.sqrt(np.mean([rms(back(uT + 0.001 * e, m) - u0) ** 2 for e in E])))
    for s in (1e-2, 1e-3, 1e-6, 1e-9):
        err = [np.sqrt(np.mean([rms(back(uT + s * e, m) - u0) ** 2 for e in E[:50]])) for m in range(1, 31)]
        show(f"量測誤差 {s:g}：最好用幾個波、典型誤差", 1 + int(np.argmin(err)), min(err))
    show("不加誤差、用 40 個波（只有電腦的捨入誤差）：log10 誤差", np.log10(rms(back(uT, 40) - u0)))

    # 筆記寫的數字：名稱 → (數字, 相對或絕對容許誤差)
    note = {
        "sin 在 1、h=0.5：算出、誤差": [-0.8241, 0.017],
        "sin 在 1、h=0.1：算出、誤差": [-0.8408, 0.0007],
        "sin 在 1、h=0.01：算出、誤差": [-0.8415, 0.000007],
        "二維 x²+3y² 在 (1,2)": [8],
        "抹平前、後的最高值": [1, 0.47],
        "第 5、10、20 個波要放大幾倍": [3.4, 139, 3.7e8],
        "原形狀的典型大小": [0.36],
        "量測誤差 0.001、用前 4 個波：典型誤差": [0.22],
        "量測誤差 0.001、用前 9 個波：典型誤差": [0.045],
        "量測誤差 0.001、用前 12 個波：典型誤差": [0.096],
        "量測誤差 0.001、用前 20 個波：典型誤差": [26000],
        "量測誤差 0.01：最好用幾個波、典型誤差": [9, 0.063],
        "量測誤差 0.001：最好用幾個波、典型誤差": [10, 0.035],
        "量測誤差 1e-06：最好用幾個波、典型誤差": [15, 0.010],
        "量測誤差 1e-09：最好用幾個波、典型誤差": [18, 0.0017],
        "不加誤差、用 40 個波（只有電腦的捨入誤差）：log10 誤差": [18],
    }
    bad = [q for q, v in note.items() if any(abs(a - b) > 0.03 * abs(b) for a, b in zip(GOT[q], v))]
    print("與筆記不符：" + "、".join(bad) if bad else f"{len(note)} 項全部與筆記相符")
    raise SystemExit(bool(bad))
