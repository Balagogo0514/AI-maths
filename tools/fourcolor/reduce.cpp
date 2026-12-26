// 可約構形的檢查（圖論 §8.12）。用法：./reduce <cfg.txt> <第幾份> <共幾份> <外圈大小>
//
// 外圈的 4 著色換成「相鄰兩點顏色的差」（Tait 邊著色，三種顏色 0,1,2，用三進位編碼）。
// live = 還救不回來的著色。對顏色 0 以外的兩色，Kempe 鏈在外面兩兩配對且不交叉，
// 每一對兩端的顏色「相同」或「相異」（帶正負號的不交叉配對）。
// 某個配對底下所有對調的結果都還是 live，這個配對才算「擋得住」；
// 一種著色對三種顏色都有擋得住的配對，才留在 live。反覆做到不變為止。
// 每行輸出：編號 外圈 內部頂點數 著色數 直接好的 救不回來的 輪數 收縮邊數 收縮後著色數 其中救不回來的 秒
// 著色數都把顏色互換視為同一種。只檢查顏色條件，不檢查收縮的幾何條件。
#include <bits/stdc++.h>
using namespace std; typedef unsigned char u8; typedef vector<vector<pair<int,int>>> MM;
int P3[16];
void gen(vector<int> pos,vector<pair<int,int>>&cur,MM&out){ // noncrossing matchings of pos
  if(pos.empty()){out.push_back(cur);return;}
  function<void(vector<vector<int>>)> go=[&](vector<vector<int>> st){
    while(!st.empty()&&st.back().empty())st.pop_back();
    if(st.empty()){out.push_back(cur);return;}
    vector<int> s=st.back();st.pop_back();
    for(size_t j=1;j<s.size();j+=2){cur.push_back({s[0],s[j]});auto t=st;t.push_back(vector<int>(s.begin()+j+1,s.end()));t.push_back(vector<int>(s.begin()+1,s.begin()+j));go(t);cur.pop_back();}
  };go({pos});}
struct M{int base;u8 k;int d[7];}; // code of member = base + sum of chosen d (pair 0 fixed)
int main(int c,char**v){if(c<5){fprintf(stderr,"用法: reduce cfg.txt part mod ring\n");return 1;}int part=atoi(v[2]),mod=atoi(v[3]),want=atoi(v[4]);P3[0]=1;for(int i=1;i<16;i++)P3[i]=3*P3[i-1];
 ifstream f(v[1]);string line;map<int,vector<M>> cache;int idx=0;
 while(getline(f,line)){istringstream is(line);int id,n,V,E,K;is>>id>>n>>V>>E>>K;if(n!=want)continue;if(idx++%mod!=part)continue;
  vector<array<int,2>> e(E),ce(K);for(auto&x:e)is>>x[0]>>x[1];for(auto&x:ce)is>>x[0]>>x[1];
  auto T=chrono::steady_clock::now();int N=P3[n];
  auto&ms=cache[n];
  if(ms.empty()){MM tm[8];for(int k=0;k<=n/2;k++){vector<int>p(2*k);iota(p.begin(),p.end(),0);vector<pair<int,int>>cur;gen(p,cur,tm[k]);}
   for(int S=0;S<(1<<n);S++){int pc=__builtin_popcount(S);if(pc%2)continue;int k=pc/2;vector<int>p;for(int i=0;i<n;i++)if(S>>i&1)p.push_back(i);
    if(k==0){if(n%2==0){M m;m.base=0;m.k=0;ms.push_back(m);}continue;}
    for(auto&t:tm[k])for(int sg=0;sg<(1<<k);sg++){if((__builtin_popcount(sg)-n)&1)continue; // sg bit=differ
      M m;m.k=k;m.base=0;for(int j=0;j<k;j++){int a=P3[p[t[j].first]],b=P3[p[t[j].second]];if(sg>>j&1){m.base+=a+2*b;m.d[j]=a-b;}else{m.base+=a+b;m.d[j]=a+b;}}ms.push_back(m);}}}
  // permutations of codes
  static int pn=0;static vector<int> rot,sw;if(pn!=n){pn=n;rot.assign(N,0);sw.assign(N,0);for(int x=0;x<N;x++){int r=0,s=0,y=x;for(int i=0;i<n;i++){int d=y%3;y/=3;r+=(d+1)%3*P3[i];s+=(d?3-d:0)*P3[i];}rot[x]=r;sw[x]=s;}}
  auto colour=[&](bool contract,vector<u8>&g){ // mark ring edge codes; colours in Z2xZ2
    vector<vector<pair<int,int>>> adj(V);auto isc=[&](int a,int b){for(auto&x:ce)if((x[0]==a&&x[1]==b)||(x[0]==b&&x[1]==a))return true;return false;};
    for(auto&x:e){int q=contract&&isc(x[0],x[1]);adj[x[0]].push_back({x[1],q});adj[x[1]].push_back({x[0],q});}
    vector<int> ord;vector<char> in(V,0);for(int s=0;s<V;s++){int b=-1,bv=-1;for(int i=0;i<V;i++)if(!in[i]){int w=0;for(auto&a:adj[i])w+=in[a.first]*100;w+=adj[i].size();if(w>bv)bv=w,b=i;}in[b]=1;ord.push_back(b);}
    vector<int> col(V,-1);long cnt=0;
    function<void(int)> go=[&](int s){if(s==V){cnt++;int code=0;for(int i=0;i<n;i++){int x=col[i]^col[(i+1)%n];if(!x)return;code+=(x-1)*P3[i];}
        if(!g[code]){int y=code;for(int r=0;r<3;r++){g[y]=1;g[sw[y]]=1;y=rot[y];}}return;}
      int v=ord[s];for(int q=0;q<(s==0?1:4);q++){bool ok=true;for(auto&a:adj[v])if(col[a.first]>=0&&((col[a.first]==q)!=(a.second==1))){ok=false;break;}if(ok){col[v]=q;go(s+1);col[v]=-1;}}};
    go(0);};
  vector<u8> good(N,0),live(N,0),fl;colour(false,good);long tot=0,g0=0;
  for(int x=0;x<N;x++){int c[3]={0,0,0},y=x;for(int i=0;i<n;i++){c[y%3]++;y/=3;}if((c[0]-n)%2==0&&(c[1]-n)%2==0&&(c[2]-n)%2==0){tot++;if(good[x])g0++;else live[x]=1;}}
  vector<u8> dead(ms.size(),0);long L=tot-g0;int it=0;
  while(L){fl.assign(N,0);it++;
   for(size_t i=0;i<ms.size();i++){if(dead[i])continue;auto&m=ms[i];int F=m.k?1<<(m.k-1):1;int code=m.base;bool ok=live[code];int g=0;
     for(int j=1;ok&&j<F;j++){int b=__builtin_ctz(j);g^=1<<b;code+=(g>>b&1)?m.d[b+1]:-m.d[b+1];ok=live[code];}
     if(!ok){dead[i]=1;continue;}
     code=m.base;g=0;fl[code]=1;for(int j=1;j<F;j++){int b=__builtin_ctz(j);g^=1<<b;code+=(g>>b&1)?m.d[b+1]:-m.d[b+1];fl[code]=1;}}
   for(int x=0;x<N;x++)if(fl[x])fl[sw[x]]=1;
   long L2=0;for(int x=0;x<N;x++)if(live[x]){int a=rot[x],b=rot[a];if(!(fl[x]&&fl[a]&&fl[b]))live[x]=2;else L2++;}
   for(int x=0;x<N;x++)if(live[x]==2)live[x]=0;
   if(L2==L)break;L=L2;}
  long bad=-1,cc=0;{vector<u8> h(N,0);colour(true,h);bad=0;for(int x=0;x<N;x++)if(h[x]){cc++;if(live[x])bad++;}}
  printf("%d %d %d %ld %ld %ld %d %d %ld %ld %.2f\n",id,n,V-n,tot/6,g0/6,L/6,it,K,cc/6,bad,chrono::duration<double>(chrono::steady_clock::now()-T).count());fflush(stdout);
 }}
