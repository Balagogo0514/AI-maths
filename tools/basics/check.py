"""四篇基礎筆記（SVD、Bayes、Entropy、Information-Theory）可計算敘述的查核。需要 numpy，約 5 秒。"""
import heapq,math,sys
import numpy as np
r=np.random.default_rng(0);bad=0
def ok(name,got,want=True):
    global bad
    g=got==want;bad+=not g;print('OK  ' if g else 'DIFF',name,got,'' if g else f'（筆記：{want}）')
N=np.linalg.norm
# ---- SVD
e=[]
for _ in range(100):
    m,n=r.integers(2,9,2);A=r.standard_normal((m,n));U,s,Vt=np.linalg.svd(A);S=np.zeros((m,n));S[range(len(s)),range(len(s))]=s
    w=np.sqrt(np.clip(np.sort(np.linalg.eigvalsh(A.T@A))[::-1][:len(s)],0,None))
    x=r.standard_normal((n,200));x/=N(x,axis=0)
    e+=[N(U@S@Vt-A),abs(w-s).max(),abs(N(A)-math.sqrt((s**2).sum())),max(0,N(A@x,axis=0).max()-s[0]),abs(N(A@Vt[0])-s[0])]
ok('SVD：重建、特徵值平方根、兩種範數',max(e)<1e-10)
win=0;gap=0
for _ in range(100):
    A=r.standard_normal((8,6));U,s,Vt=np.linalg.svd(A,full_matrices=False);k=2;best=math.sqrt((s[k:]**2).sum());gap=max(gap,abs(N(A-(U[:,:k]*s[:k])@Vt[:k])-best))
    B=r.standard_normal((8,k));q=1e9
    for _ in range(200):C=np.linalg.lstsq(B,A,rcond=None)[0];B=np.linalg.lstsq(C.T,A.T,rcond=None)[0].T
    win+=N(A-B@C)>=best-1e-9
ok('Eckart–Young：誤差公式、交替最小平方找不到更好的',(gap<1e-10,win),(True,100))
ok('壓縮比 1000x1000、k=50',round(1e6/(50*2001),1),10.0)
amp=[];sq=[];rid=[]
for _ in range(100):
    A=r.standard_normal((6,6));s=np.linalg.svd(A)[1];k=s[0]/s[-1];U,_,Vt=np.linalg.svd(A);b=A@Vt[0];d=1e-6*U[:,-1]
    x=np.linalg.solve(A,b);amp.append((N(np.linalg.solve(A,b+d)-x)/N(x))/(N(d)/N(b))/k)
    T=r.standard_normal((9,4));c=np.linalg.cond(T);sq.append(np.linalg.cond(T.T@T)/c**2);l=.5;t=np.linalg.svd(T)[1];rid.append(np.linalg.cond(T.T@T+l*np.eye(4))<np.linalg.cond(T.T@T))
    y=r.standard_normal(9);assert N(np.linalg.pinv(T)@y-np.linalg.lstsq(T,y,rcond=None)[0])<1e-10
ok('條件數：最壞放大率剛好是 κ、法方程是 κ²、加 λI 後變小',(max(abs(np.array(amp)-1))<1e-3,max(abs(np.array(sq)-1))<1e-6,all(rid)),(True,True,True))
X=r.standard_normal((500,5))@r.standard_normal((5,5));X-=X.mean(0);_,s,Vt=np.linalg.svd(X,full_matrices=False);w,V=np.linalg.eigh(np.cov(X.T));ok('PCA：右奇異向量 = 共變異矩陣的特徵向量，σ²/(n-1) = 變異數',bool(abs(abs((Vt@V[:,::-1]).diagonal())-1).max()<1e-8 and abs(s**2/499-w[::-1]).max()<1e-8))
ok('LoRA 參數量 4096x4096、r=8：比例',round(8*8192/4096**2*100,2),.39)
# ---- Bayes
ok('垃圾郵件：後驗、隱含的正常郵件出現率',(round(.7*.2/.25,2),round((.25-.14)/.8,4)),(.56,.1375))
def post(p,se,fp):return se*p/(se*p+fp*(1-p))
a=post(.001,.99,.01);ok('罕見疾病：一次陽性、連續兩次獨立陽性',(round(a,3),round(post(a,.99,.01),3)),(.090,.908))
# Naive Bayes 重複特徵
ok('Naive Bayes：同一個特徵算 1、2、4 次',tuple(round(.2*.7**k/(.2*.7**k+.8*.1375**k),2) for k in(1,2,4)),(.56,.87,.99))
# ---- 熵
H=lambda p:-sum(x*math.log2(x) for x in np.ravel(p) if x>0)
z=0
for _ in range(200):
    p=r.dirichlet(np.ones(4));a=p[0]+p[1];z=max(z,abs(H(p)-H([a,1-a])-a*H(p[:2]/a)-(1-a)*H(p[2:]/(1-a))));assert H(p)<=2+1e-12
ok('熵：分組公理、不超過 log n',z<1e-12)
ok('H(P2), H(P3), -ln 0.7',(round(math.log(2),3),round(math.log(3),3),round(-math.log(.7),3)),(.693,1.099,.357))
# ---- 資訊論
kl=lambda p,q:sum(x*math.log2(x/y) for x,y in zip(np.ravel(p),np.ravel(q)) if x>0)
z=0;up=0
for _ in range(200):
    P=r.dirichlet(np.ones(12)).reshape(3,4);a,b=P.sum(1),P.sum(0);I=H(a)+H(b)-H(P);Hc=sum(b[j]*H(P[:,j]/b[j]) for j in range(4))
    z=max(z,abs(I-kl(P,np.outer(a,b))),abs(I-(H(a)-Hc)));assert 0<=I<=min(H(a),H(b));up+=any(H(P[:,j]/b[j])>H(a) for j in range(4))
    W=r.dirichlet(np.ones(3),4);Q=P@W;assert H(a)+H(Q.sum(0))-H(Q)<=I+1e-12
    p,q=r.dirichlet(np.ones(5),2);z=max(z,abs(-(p*np.log2(q)).sum()-H(p)-kl(p,q)))
ok('互資訊三種寫法、交叉熵分解、資料處理不等式',z<1e-12);ok('個別的 y 讓熵變大的組數（200 組）',up,86)
def huff(p):
    h=[(x,i) for i,x in enumerate(p)];heapq.heapify(h);L=0;c=len(p)
    while len(h)>1:a=heapq.heappop(h);b=heapq.heappop(h);L+=a[0]+b[0];c+=1;heapq.heappush(h,(a[0]+b[0],c))
    return L
f=0
for _ in range(500):p=r.dirichlet(np.ones(6)*.5);f+=H(p)-1e-12<=huff(p)<H(p)+1
ok('Huffman 在 [H, H+1)',f,500)
ok('Huffman：(1/2,1/4,1/8,1/8) 剛好等於 H；(0.9,0.1) 每符號',(huff([.5,.25,.125,.125])-H([.5,.25,.125,.125]),round(H([.9,.1]),3),huff([.9,.1])),(0,.469,1))
import itertools
ok('(0.9,0.1) 每 3、6 個一組編碼',tuple(round(huff([math.prod(t) for t in itertools.product((.9,.1),repeat=k)])/k,3) for k in(3,6)),(.533,.470))
g=[max((H([q*(1-ep)+(1-q)*ep,1-q*(1-ep)-(1-q)*ep])-H([ep,1-ep])) for q in np.linspace(0,1,1001)) for ep in(.05,.11,.3)]
ok('BSC 容量 = 1-H(ε)',all(abs(x-1+H([e,1-e]))<1e-9 for x,e in zip(g,(.05,.11,.3))))
ok('10 dB、20 dB、骰子、撲克牌',tuple(round(x,2) for x in(math.log2(11),math.log2(101),math.log2(6),math.log2(52))),(3.46,6.66,2.58,5.70))
# 前向/反向 KL：單一高斯擬合兩團
x=np.linspace(-8,8,4001);n=lambda m,s:np.exp(-(x-m)**2/2/s/s)/s/math.sqrt(2*math.pi);P=.5*n(-2,.5)+.5*n(2,.5);dx=x[1]-x[0]
K=lambda a,b:float((a*np.log((a+1e-300)/(b+1e-300))).sum()*dx)
G=[(m,s) for m in np.arange(0,3.01,.1) for s in np.arange(.3,3.01,.05)]
F=min(G,key=lambda t:K(P,n(*t)));R=min(G,key=lambda t:K(n(*t),P));ok('單一高斯擬合兩團：前向、反向的（平均, 標準差）',tuple(round(float(v),2) for v in F+R),(0.0,2.05,2.0,.5))
# 條件下微分熵
ok('微分熵：均勻 (0,0.1) 為負；同變異數下高斯最大',(math.log(.1)<0,.5*math.log(2*math.pi*math.e/12)>0),(True,True))
print('全部相符' if not bad else f'{bad} 項不符');sys.exit(bad>0)
