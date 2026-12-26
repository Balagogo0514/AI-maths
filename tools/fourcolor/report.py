"""彙整結果並和筆記的數字比對；controls 模式產生「應該會失敗」的對照組。

  python3 report.py controls <cfg.txt> <red.txt> <ctl.txt>
  python3 report.py check <red.txt> <ctlred.txt> [discharge.txt]
"""
import collections, json, random, sys

rows = lambda p: [[float(x) for x in l.split()] for l in open(p)]
mode = sys.argv[1]

if mode == 'controls':
    cfg, red, out = sys.argv[2:5]
    hard = {int(r[0]) for r in rows(red) if r[5] > 0}      # C 可約的構形
    random.seed(1)
    o = ['1001 5 6 10 1 0 1 1 2 2 3 3 4 0 4 0 5 1 5 2 5 3 5 4 5 0 5\n']   # 單獨一個 5 度頂點
    k = 0
    for l in map(str.split, open(cfg)):
        n, E = int(l[1]), int(l[3])
        if int(l[0]) not in hard or n > 12:
            continue
        e = l[5:5 + 2 * E]
        inner = [p for p in zip(e[::2], e[1::2]) if not (int(p[0]) < n and int(p[1]) < n)]
        for _ in range(5):                                  # 隨機改收縮別的邊
            o.append(' '.join([str(2000 + k), l[1], l[2], l[3], '1'] + e + list(random.choice(inner))) + '\n')
            k += 1
    open(out, 'w').writelines(o)
else:
    fail = 0

    def eq(name, got, want):
        global fail
        ok = got == want
        fail += not ok
        print('OK  ' if ok else 'DIFF', name, got, '' if ok else f'（筆記：{want}）')

    R = rows(sys.argv[2])
    D = [r for r in R if r[5] == 0]
    C = [r for r in R if r[5] > 0]
    per = lambda L: [sum(r[1] == n for r in L) for n in range(6, 15)]
    eq('構形總數', len(R), 633)
    eq('D 可約', len(D), 249)
    eq('C 可約', len(C), 384)
    eq('檢查失敗', sum(r[9] > 0 for r in R), 0)
    eq('D 依外圈 6..14', per(D), [1, 1, 4, 7, 21, 44, 93, 52, 26])
    eq('C 依外圈 6..14', per(C), [0, 0, 1, 1, 10, 37, 82, 142, 111])
    eq('第 4 號（全部,直接好,救不回,收縮後,其中救不回）',
       [int(r[i]) for r in R if r[0] == 4 for i in (3, 4, 5, 8, 9)], [273, 81, 153, 18, 0])
    print('     計算時間（秒）', round(sum(r[-1] for r in R)))
    K = rows(sys.argv[3])
    eq('單獨 5 度頂點不可約', [r[5] > 0 and r[9] > 0 for r in K if r[0] == 1001], [True])
    T = [r for r in K if r[0] >= 2000]
    eq('改收縮別的邊（次數,被拒絕）', [len(T), sum(r[9] > 0 for r in T)], [655, 498])
    if len(sys.argv) > 4:
        s = collections.Counter(); d = collections.Counter(); m = 0
        for l in open(sys.argv[4]):
            j = json.loads(l); m = max(m, j.pop('maxdeg')); j.pop('seed')
            for k, v in j.pop('posdeg').items():
                d[int(k)] += v
            s.update(j)
        eq('三角剖分,頂點', [s['tri'], s['v']], [863, 117506])
        eq('全部規則（正電荷頂點,找不到構形）', [s['pos'], s['MISSING']], [50201, 0])
        eq('只用規則 1（正電荷頂點,找不到構形）', [s['r1pos'], s['r1missing']], [79656, 1132])
        eq('正電荷頂點的度數', sorted(d.items()),
           [(5, 13248), (6, 24114), (7, 10588), (8, 2009), (9, 222), (10, 19), (11, 1)])
        eq('圖中最大度數', m, 25)
    print('全部相符' if not fail else f'{fail} 項不符')
    sys.exit(fail > 0)
