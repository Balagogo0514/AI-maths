# 重算 docs/Trigonometric-Functions.md 與 docs/Euler-Identity.md 標「已驗證」的敘述。只需要 numpy；數字不符以非 0 結束。
import numpy as np, math, sys
bad=0
def ck(name,got,want,tol):
    global bad
    ok=bool(np.all(np.abs(np.asarray(got,float)-np.asarray(want,float))<=tol));bad+=not ok
    print('相符' if ok else '不符',name,np.round(got,6) if not ok else '')
s,c,t=np.sin,np.cos,np.tan;r=np.random.default_rng(0);pi=np.pi
# 三角函數：全部公式各代 1,000 組隨機角
A,B=r.uniform(-1.4,1.4,(2,1000))
ids={'和角 sin':s(A+B)-s(A)*c(B)-c(A)*s(B),'和角 cos':c(A+B)-c(A)*c(B)+s(A)*s(B),'差角 sin':s(A-B)-s(A)*c(B)+c(A)*s(B),'差角 cos':c(A-B)-c(A)*c(B)-s(A)*s(B),
'倍角':abs(s(2*A)-2*s(A)*c(A))+abs(c(2*A)-1+2*s(A)**2)+abs(c(2*A)-2*c(A)**2+1),'半角':abs(s(A/2)**2-(1-c(A))/2)+abs(c(A/2)**2-(1+c(A))/2),
'畢氏':abs(1+t(A)**2-1/c(A)**2)*c(A)**2+abs(s(A)**2+c(A)**2-1),
'積化和差':abs(s(A)*s(B)-(c(A-B)-c(A+B))/2)+abs(c(A)*c(B)-(c(A-B)+c(A+B))/2)+abs(s(A)*c(B)-(s(A+B)+s(A-B))/2),
'和差化積':abs(s(A)+s(B)-2*s((A+B)/2)*c((A-B)/2))+abs(s(A)-s(B)-2*c((A+B)/2)*s((A-B)/2))+abs(c(A)+c(B)-2*c((A+B)/2)*c((A-B)/2))+abs(c(A)-c(B)+2*s((A+B)/2)*s((A-B)/2)),
'正切和差':abs(s(A+B)*(1-t(A)*t(B))-c(A+B)*(t(A)+t(B)))+abs(s(A-B)*(1+t(A)*t(B))-c(A-B)*(t(A)-t(B)))}
for k,v in ids.items():ck('公式 '+k,np.abs(v).max(),0,1e-11)
x=r.uniform(-.95,.95,1000);h=1e-6;d=lambda f:(f(x+h)-f(x-h))/2/h
ck('反函數導數',max(np.abs(d(np.arcsin)-1/np.sqrt(1-x*x)).max(),np.abs(d(np.arccos)+1/np.sqrt(1-x*x)).max(),np.abs(d(np.arctan)-1/(1+x*x)).max()),0,1e-6)
ck('arcsin+arccos=π/2',np.abs(np.arcsin(x)+np.arccos(x)-pi/2).max(),0,1e-12);ck('arcsin(sin 2)',np.arcsin(s(2)),1.1416,5e-5)
u=1e-4*pi/180;ck('角度制 sin h/h',s(u)/1e-4,.01745,5e-6);ck('角度制 (cos h-1)/h',(c(u)-1)/1e-4,0,1e-6)
q=r.uniform(1e-3,pi/2-1e-3,10000);ck('夾擠 sin h<h<tan h',np.mean((s(q)<q)&(q<t(q))),1,0)
P=lambda T:np.array([s(2*pi*T/24),c(2*pi*T/24)]);D=lambda a,b:np.linalg.norm(P(a)-P(b))
ck('小時編碼距離 23-0, 0-1, 0-12',[D(23,0),D(0,1),D(0,12)],[.261,.261,2],5e-4);ck('只用 sin：3 點與 9 點',P(3)[0]-P(9)[0],0,1e-12)
v=np.mean([[c(np.radians(a)),s(np.radians(a))] for a in(1,359)],0);ck('1°與359°平均',[180,np.degrees(np.arctan2(v[1],v[0]))],[(1+359)/2,0],1e-9)
ck('atan 與 atan2 (-1,-1)',[np.degrees(np.arctan(1)),np.degrees(np.arctan2(-1,-1))],[45,-135],1e-9)
d_=64;w=1e4**(-np.arange(0,d_,2)/d_);e=0
for p in range(50):
    for k in(1,7,30):e=max(e,abs(s((p+k)*w)-s(p*w)*c(k*w)-c(p*w)*s(k*w)).max(),abs(c((p+k)*w)-c(p*w)*c(k*w)+s(p*w)*s(k*w)).max())
ck('位置編碼平移=旋轉',e,0,1e-12)
# 小網路擬合 sin 2πx + 0.35 sin 8πx：直接輸入 x，或先做 Fourier 特徵（b=1,2,4,8）
def fit(ff,steps,seed):
    g=np.random.default_rng(seed);X=np.linspace(0,1,128,endpoint=False);Y=s(2*pi*X)+.35*s(8*pi*X)
    I=np.concatenate([[f(2*pi*b*X)] for b in(1,2,4,8) for f in(s,c)]).T if ff else (2*X-1)[:,None]
    z=[I.shape[1],64,64,1];W=[g.normal(0,1/math.sqrt(z[i]),(z[i],z[i+1])) for i in range(3)]+[np.zeros(z[i+1]) for i in range(3)];m=[0*a for a in W];n=[0*a for a in W];out=[]
    for k in range(1,steps+1):
        a1=np.tanh(I@W[0]+W[3]);a2=np.tanh(a1@W[1]+W[4]);o=(a2@W[2]+W[5])[:,0];R=o-Y
        if k in(100,300,1000,steps):out.append((abs(2*np.mean(o*s(2*pi*X))),abs(2*np.mean(o*s(8*pi*X)))/.35,math.sqrt(np.mean(R*R))))
        G=2*R[:,None]/len(X);g2=G@W[2].T*(1-a2**2);g1=g2@W[1].T*(1-a1**2);gr=[I.T@g1,a1.T@g2,a2.T@G,g1.sum(0),g2.sum(0),G.sum(0)]
        for i in range(6):
            m[i]=.9*m[i]+.1*gr[i];n[i]=.999*n[i]+.001*gr[i]**2;W[i]=W[i]-1e-3*(m[i]/(1-.9**k))/(np.sqrt(n[i]/(1-.999**k))+1e-8)
    return out
FIT={ff:np.mean([fit(ff,3000,q) for q in range(3)],0) for ff in(0,1)}
lo,hi=FIT[0],FIT[1]
ck('直接輸入 x：高頻學到幾成',lo[1:,1],[.17,.68,.96],.03);ck('Fourier 特徵：高頻學到幾成',hi[1:,1],1,.01);ck('300 步時兩者的低頻',[lo[1,0],hi[1,0]],1,.02)
# 歐拉
E=lambda n:(1+1j*pi/n)**n
ck('(1+iπ/n)^n 離 -1',[abs(E(n)+1) for n in(5,10,100,1000)],[1.393,.614,.051,.0049],6e-4);ck('誤差約 π²/2n',abs(E(10000)+1)*2e4/pi**2,1,1e-3)
S=lambda k:sum((1j*pi)**j/math.factorial(j) for j in range(k+1))
ck('級數部分和 實部',[S(k).real for k in(5,10,15,20)],[.1239,-1.0018,-1.000004,-1],[5e-5,5e-5,5e-7,1e-10]);ck('級數部分和 虛部',[S(k).imag for k in(5,10,15,20)],[.5240,.0069,-8e-7,-5e-10],[5e-5,5e-5,5e-8,5e-11])
J=np.array([[0,-1.],[1,0]]);M=lambda z:z.real*np.eye(2)+z.imag*J;e1=e2=0
for _ in range(200):
    a,b=r.normal(size=2)+1j*r.normal(size=2);u=r.uniform(-3,3);X=np.eye(2);Tm=np.eye(2)
    for k in range(1,40):Tm=Tm@(u*J)/k;X=X+Tm
    e1=max(e1,abs(M(a)@M(b)-M(a*b)).max(),abs(M(a)+M(b)-M(a+b)).max());e2=max(e2,abs(X-M(np.exp(1j*u))).max(),abs(X-np.array([[c(u),-s(u)],[s(u),c(u)]])).max())
ck('a+bi 對應 aI+bJ 保持加乘',e1,0,1e-12);ck('矩陣指數=旋轉矩陣',e2,0,1e-12)
w=np.exp(2j*pi)**.5;v=np.exp(2j*pi*.5);ck('(e^a)^b 與 e^(ab)',[abs(w.real),v.real],[1,-1],1e-12);ck('e^(iπ)=e^(3iπ)=e^(-iπ)=-1',[abs(np.exp(1j*pi*k)+1) for k in(1,3,-1)],0,1e-12)
print('全部相符' if not bad else f'{bad} 項不符');sys.exit(bad>0)
