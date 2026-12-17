"""把筆記裡的文字參考 `X.md` §N.M 轉成可點的連結 [`X.md` §N.M](X.md#錨點)。
用法：python3 tools/check/linkify.py          # 乾跑，只印統計（理想結果：改動檔案為空）
      python3 tools/check/linkify.py apply    # 實際寫回
內建安全檢查：移除連結語法後，前後文字必須完全相同。標題含數學式或程式碼時只連到檔案層級。
"""
import re,glob,os,sys,json,collections
APPLY=len(sys.argv)>1 and sys.argv[1]=="apply"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
files={os.path.basename(p):p for p in glob.glob('docs/*.md')}
def slug(h):
    h=h.strip().lower()
    h=re.sub(r'[^\w\- ]','',h,flags=re.U)
    return h.replace(' ','-')
heads={}   # file -> {secnum: (slug, has_math)}
for n,p in files.items():
    used=collections.Counter();d={};infence=False
    for line in open(p):
        if line.startswith('```'):infence=not infence
        if infence:continue
        m=re.match(r'(#{1,6})\s+(.*)',line)
        if not m:continue
        text=m.group(2).strip();s=slug(text)
        k=used[s];used[s]+=1
        sid=s if k==0 else f"{s}-{k}"
        mm=re.match(r'(\d+(?:\.\d+)*)[\.\s]',text)
        if mm and mm.group(1) not in d:
            weird=('$' in text) or ('`' in text) or ('*' in text) or ('[' in text)
            d[mm.group(1)]=(sid,weird)
    heads[n]=d
SEC=r'(?:\s*[（(]?\s*§\s*(\d+(?:\.\d+)?)|\s*第\s*(\d+(?:\.\d+)?)\s*節|\s+(\d+\.\d+)(?![\d.]))'
pat=re.compile(r'`([A-Za-z0-9_-]+\.md)`('+SEC+')?')
stats=collections.Counter();unres=[];changed={}
for n,p in files.items():
    lines=open(p).read().split('\n');infence=False;out=[];cnt=0
    for line in lines:
        if line.startswith('```'):infence=not infence
        if infence or line.startswith('#'):out.append(line);continue
        def rep(m):
            global cnt
            f=m.group(1)
            if m.start()>0 and line[m.start()-1]=='[':return m.group(0)
            if line[m.end():m.end()+2]=='](':return m.group(0)
            if f not in files:stats['missing']+=1;return m.group(0)
            if f==n:stats['self']+=1;return m.group(0)
            sec=m.group(3) or m.group(4) or m.group(5)
            url=f
            if sec:
                h=heads[f].get(sec)
                if h and not h[1]:url=f+'#'+h[0];stats['anchor']+=1
                else:
                    stats['file_only_'+('weird' if h else 'nosec')]+=1
                    if not h:unres.append((n,f,sec))
                text=m.group(0)
            else:
                text=m.group(0);stats['file']+=1
            cnt+=1
            return '['+text+']('+url+')'
        out.append(pat.sub(rep,line))
    new='\n'.join(out)
    if cnt:changed[n]=cnt
    if APPLY and cnt:open(p,'w').write(new)
    # safety: stripping links from new and old text must give identical text
    SR=re.compile(r'\[((?:`[^`]*`[^\]]*?)|[^\]]*?)\]\(([A-Za-z0-9_-]+\.md(?:#[^)]*)?)\)')
    old='\n'.join(lines)
    assert SR.sub(lambda m:m.group(1),new)==SR.sub(lambda m:m.group(1),old),("內容被改動",n)
print("APPLY" if APPLY else "DRY-RUN",dict(stats));print("改動檔案:",changed,"共",sum(changed.values()));print("找不到章節:",unres)
