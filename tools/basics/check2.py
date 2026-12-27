"""第二批基礎筆記（梯度下降、損失函數、矩陣）可計算敘述的查核。需要 numpy，數秒。"""
import math,sys
import numpy as np
np.seterr(all='ignore');r=np.random.default_rng(0);bad=0;N=np.linalg.norm
def ok(name,got,want=True):
    global bad
    g=got==want;bad+=not g;print('OK  ' if g else 'DIFF',name,got,'' if g else f'（筆記：{want}）')
R=lambda x,k=3:round(float(x),k)
# ===== 梯度下降
def gd(eta,n=100):
    p=np.array([3.,1.5])
    for _ in range(n):p=p-eta*np.array([2,8])*p
    return N(p)
def steps(eta):
    p=np.array([3.,1.5]);n=0
    while N(p)>1e-6 and n<10**5:p=p-eta*np.array([2,8])*p;n+=1
    return n
ok('x²+4y²：η=0.24 收斂、0.25 不收斂、0.26 發散',(gd(.24)<1e-3,1<gd(.25)<2,gd(.26)>1e3),(True,)*3)
ok('走到 1e-6 的步數 η=0.02,0.1,0.18,0.2,0.24',tuple(map(steps,(.02,.1,.18,.2,.24))),(366,67,34,30,171))
def adam(g,lr=.1,n=1,wd=0,l2=0,x=None,dec=False):
    x=np.zeros_like(g(0)) if x is None else x.copy();m=v=0
    for t in range(1,n+1):
        G=g(x)+l2*x;m=.9*m+.1*G;v=.999*v+.001*G*G
        if dec:x=x*(1-lr*wd)
        x=x-lr*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
    return x
c=np.array([1.,-3,10]);f=lambda s:(lambda x:s*(x-c)*np.array([1,.01,100]))
ok('Adam：損失乘 1000，50 步後的位置相同；第一步每個參數都走 lr',(bool(N(adam(f(1),n=50)-adam(f(1000),n=50))<1e-4),bool(abs(abs(adam(f(1)))-.1).max()<1e-6)),(True,True))
x0=np.array([5.,5,5]);l=.1;lr=.01;g=f(1)(x0)
ok('SGD：L2 與權重衰減同一步',bool(N((x0-lr*(g+l*x0))-((1-lr*l)*x0-lr*g))<1e-12))
def shrink(sig,dec,n=3000,k=400):
    q=np.random.default_rng(1);x=np.full(k,5.);m=v=0   # 梯度只有雜訊（平均 0），看參數從 5 縮到多少
    for t in range(1,n+1):
        G=sig*q.standard_normal(k)+(0 if dec else l*x);m=.9*m+.1*G;v=.999*v+.001*G*G
        if dec:x=x*(1-1e-3*l)
        x=x-1e-3*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
    return R(x.mean(),1)
ok('Adam 走 3000 步，參數由 5 縮到多少（梯度雜訊 0.1、1、10）：混入 L2、解耦',(tuple(shrink(u,0) for u in(.1,1,10)),tuple(shrink(u,1) for u in(.1,1,10))),((2.4,3.8,4.9),(3.7,3.7,3.7)))
# 梯度累積
W=r.standard_normal(4);X=r.standard_normal((12,4));y=r.standard_normal(12);gr=lambda I:2*X[I].T@(X[I]@W-y[I])/len(I);full=gr(np.arange(12));mic=[gr(np.arange(i,i+3)) for i in(0,3,6,9)]
ok('累積：平均 = 大 batch；總和是 4 倍',(bool(N(np.mean(mic,0)-full)<1e-12),R(N(np.sum(mic,0))/N(full))),(True,4.0))
# 殘差：96 層
def prod(res,s,L=96,d=64,seed=0):
    q=np.random.default_rng(seed);g=q.standard_normal(d);g/=N(g)
    for _ in range(L):
        J=s*q.standard_normal((d,d))/math.sqrt(d);g=g@J+(g if res else 0)
    return N(g)
T={(res,s):float(np.exp(np.mean([np.log(prod(res,s,seed=k)) for k in range(20)]))) for res in(0,1) for s in(.05,.1,.5,.9,1,1.1)}
ok('96 層梯度大小（幾何平均）',{k:float(f'{v:.2g}') for k,v in T.items() if k[1] in(.1,.5,1)},{(0,.1):4.3e-97,(0,.5):5.5e-30,(0,1):.43,(1,.1):1.6,(1,.5):3.6e4,(1,1):1.7e14})
ok('殘差的反例 F(x)=-x：I+J 的範數',R(N(np.eye(3)-np.eye(3))),0.0)
A=np.array([[0,2.],[0,0]]);ok('譜半徑 0 的 A 與 Aᵀ 交替相乘 10 次後的範數',(max(abs(np.linalg.eigvals(A)))==0,R(N(np.linalg.matrix_power(A@A.T,5),2))),(True,1024.0))
# ===== 損失
D=np.array([1,2,3,4,100.]);t=np.linspace(0,110,1100001);h=lambda u:np.where(abs(u)<=1,u*u/2,abs(u)-.5)
ok('有離群值時的最佳常數：MSE、MAE、Huber(δ=1)',(R(D.mean()),R(np.median(D)),R(t[np.argmin(sum(h(t-d) for d in D))],2)),(22.0,3.0,3.0))
sg=lambda z:1/(1+np.exp(-z));bce=lambda z,y:max(z,0)-z*y+math.log1p(math.exp(-abs(z)))
p=sg(-10.);ok('z=-10,y=1：BCE 與 MSE(sigmoid) 對 z 的梯度',(R(p-1,5),float(f'{2*(p-1)*p*(1-p):.2g}')),(-.99995,-9.1e-5))
ok('手算 BCE：z=40,y=0 與穩定寫法',(float(-np.log(1-sg(40.))),bce(40,0)),(math.inf,40.0))
e=np.exp(np.array([1000.,0]));ok('softmax 直接算 z=1000',bool(np.isnan((e/e.sum())[0])))
ls=lambda z:z-z.max()-np.log(np.exp(z-z.max()).sum());ce=lambda z,k:-ls(np.asarray(z,float))[k]
ok('先 softmax 再 CrossEntropyLoss：損失的下限（2,10,1000 類）',tuple(R(ce([1.]+[0]*(C-1),0)) for C in(2,10,1000)),(.313,1.461,5.909))
ok('先 sigmoid 再 BCEWithLogits：正、負樣本的下限',(R(bce(1,1)),R(bce(0,0))),(.313,.693))
def train(double,n=2000,lr=.5):
    z=np.zeros(10);y=np.eye(10)[0]
    for _ in range(n):
        q=np.exp(ls(z))
        if double:
            u=np.exp(ls(q))-y;g=(np.diag(q)-np.outer(q,q))@u
        else:g=q-y
        z=z-lr*g
    return R(np.exp(ls(z))[0],4),n
def reach(double,p=.9):
    z=np.zeros(10);y=np.eye(10)[0]
    for n in range(10**5):
        q=np.exp(ls(z))
        if q[0]>=p:return n
        z=z-.5*((np.diag(q)-np.outer(q,q))@(np.exp(ls(q))-y) if double else q-y)
ok('單一樣本 10 類，正確類別機率到 0.9 的步數：正確、重複 softmax',(reach(0),reach(1)),(23,51))
ok('Focal γ=2：p=0.5,0.9,0.99 的損失倍率',tuple(R((1-p)**2,4) for p in(.5,.9,.99)),(.25,.01,.0001))
kl=lambda P,Q:sum(a*math.log(a/b) for a,b in zip(P,Q) if a)
ok('KL：0.6→0.85、反向',(R(kl((.9,.1),(.6,.4)),4),R(kl((.9,.1),(.85,.15)),4),R(kl((.6,.4),(.9,.1)),4)),(.2263,.0109,.3112))
C=10;ep=.1;P=np.full(C,ep/C);P[0]+=1-ep;ok('Label smoothing ε=0.1、10 類：正確類別目標、最低損失、最佳 logit 差',(R(P[0]),R(-(P*np.log(P)).sum()),R(math.log(P[0]/P[1]))),(.91,.5,4.511))
# ===== 矩陣
x=np.array([1.,2]);y=np.array([3.,4]);M=r.standard_normal((4,3));B=r.standard_normal((3,5));ok('內積、外積、AB=外積和',(x@y==11,np.outer(x,y).tolist(),bool(N(sum(np.outer(M[:,k],B[k]) for k in range(3))-M@B)<1e-12)),(True,[[3.,4.],[6.,8.]],True))
W=r.standard_normal((3,4));x=r.standard_normal(4);L=lambda W:(np.tanh(W@x)**2).sum();d=2*np.tanh(W@x)*(1-np.tanh(W@x)**2);G=np.zeros((3,4))
for i in range(3):
    for j in range(4):E=np.zeros((3,4));E[i,j]=1e-6;G[i,j]=(L(W+E)-L(W-E))/2e-6
ok('線性層梯度 = δxᵀ（對照數值微分）',bool(abs(G-np.outer(d,x)).max()<1e-8))
A3=np.array([[1,1,1],[2,-1,1],[1,2,-1.]]);ok('聯立方程、行列式',(np.round(np.linalg.solve(A3,[6,3,2]),9).tolist(),R(np.linalg.det(A3))),([1.,2.,3.],7.0))
A2=np.array([[1.5,.5],[.3,1.2]]);ok('圖的 A：det',R(np.linalg.det(A2)),1.65)
z=0
for _ in range(200):P,Q=r.standard_normal((2,5,5));z=max(z,abs(np.linalg.det(P@Q)-np.linalg.det(P)*np.linalg.det(Q)),abs(np.prod(np.linalg.eigvals(P))-np.linalg.det(P)))
ok('det(AB)、det=特徵值乘積（200 組，含複數特徵值）',z<1e-9)
I=.1*np.eye(100);H=np.diag([1e8,1e-8]);ok('det 不代表接近奇異：0.1I₁₀₀ 與 diag(1e8,1e-8) 的 det、條件數',(float(f'{np.linalg.det(I):.0e}'),R(np.linalg.cond(I)),R(np.linalg.det(H)),float(f'{np.linalg.cond(H):.0e}')),(1e-100,1.0,1.0,1e16))
def elim(A,b,piv):
    A=A.astype(float).copy();b=b.astype(float).copy();n=len(b)
    for k in range(n):
        if piv:i=k+np.argmax(abs(A[k:,k]));A[[k,i]]=A[[i,k]];b[[k,i]]=b[[i,k]]
        for i in range(k+1,n):m=A[i,k]/A[k,k];A[i]-=m*A[k];b[i]-=m*b[k]
    x=np.zeros(n)
    for k in range(n-1,-1,-1):x[k]=(b[k]-A[k,k+1:]@x[k+1:])/A[k,k]
    return x.tolist()
E=np.array([[1e-20,1],[1,1]]);ok('小 pivot：不換列、換列',(elim(E,np.array([1,2]),0),elim(E,np.array([1,2]),1)),([0.0,1.0],[1.0,1.0]))
V=np.array([[1,1],[1,-1],[2,2.]]);ok('多一條重複方程：有全零列仍是唯一解（rank=變數個數）',(int(np.linalg.matrix_rank(V)),np.round(np.linalg.lstsq(V,[3,1,6],rcond=None)[0],9).tolist()),(2,[2.,1.]))
print('全部相符' if not bad else f'{bad} 項不符');sys.exit(bad>0)
