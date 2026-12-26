"""把 Coq 印出的建構指令還原成圖，寫成 cfg.txt 給 reduce.cpp 讀。

建構指令由右往左執行，一開始外圈是兩個頂點：
  CpR n  把外圈的起點轉 n 格
  CpY    在外圈前兩個頂點之間插入一個新頂點
  CpH    用新頂點蓋住外圈第二個頂點，後者變成內部
收縮邊的編號對應「不在外圈上的邊」，最晚變成內部的排最前面。
cfg.txt 每行：編號 外圈大小 頂點數 邊數 收縮邊數 各邊 收縮邊；外圈頂點是 0..n-1。
同時核對：邊數符合 3V-3-n、外圈成環、內部度數與 Coq 的比對樹一致。
"""
import re,collections
t=open('configs.out').read();q=open('quizzes.out').read()
Q=[sorted(int(x) for x in re.findall(r'Qa(\d+)',s)) for s in q.split(';')]
C=re.findall(r'\((true|false), \[:: ([\d; ]+)\], \[:: ([^\]]+)\]\)',t);assert len(C)==633==len(Q)
out=open('cfg.txt','w');rs=collections.Counter();cs=collections.Counter()
for i,(sym,cc,pr) in enumerate(C):
    st=pr.split(';')[::-1];ring=[0,1];E={(0,1)};nv=2;ker=[];first=True
    key=lambda a,b:(min(a,b),max(a,b))
    def add(a,b):
        assert key(a,b) not in E;E.add(key(a,b))
    for s in st:
        s=s.strip()
        if s.startswith('CpR'):n=int(s[3:]);ring=ring[n:]+ring[:n] if n<len(ring) else ring
        elif s=='CpY':
            a,b=ring[0],ring[1];v=nv;nv+=1;add(a,v);add(v,b)
            if not first:ker.insert(0,(a,b))
            first=False;ring=[a,v]+ring[1:]
        elif s=='CpH':
            a,b,c=ring[0],ring[1],ring[2];v=nv;nv+=1;add(a,v);add(b,v);add(c,v)
            ker=[(b,v),(a,b),(b,c)]+ker;ring=[a,v]+ring[2:]
        else:raise 0
    n=len(ring);deg=collections.Counter(x for e in E for x in e);R=set(ring)
    assert len(E)==3*nv-3-n and all(key(ring[j],ring[(j+1)%n]) in E for j in range(n))
    assert sorted(deg[v] for v in range(nv) if v not in R)==Q[i],i
    assert len(ker)==len(E)-n and all(key(*e) in E for e in ker)
    c=[int(x) for x in cc.split(';')];assert all(x<len(ker) for x in c)
    m={v:j for j,v in enumerate(ring)}
    for v in range(nv):
        if v not in m:m[v]=len(m)
    ce=[ker[x] for x in c];rs[n]+=1;cs[len(ce)]+=1
    out.write(f"{i+1} {n} {nv} {len(E)} {len(ce)} "+' '.join(f"{m[a]} {m[b]}" for a,b in sorted(E))+' '+' '.join(f"{m[a]} {m[b]}" for a,b in ce)+'\n')
print(sorted(rs.items()),sorted(cs.items()))
