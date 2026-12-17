"""用 GitHub 自己的 Markdown 解析器（cmark-gfm）檢查每個 $$ 獨立公式是否整段留在同一個段落／清單項目裡，
沒有被切成標題、清單、引用或程式碼區塊。這只驗證「區塊結構」，不含 GitHub 之後的數學式渲染。
需要：pip install cmarkgfm
用法：python3 tools/check/blocks.py [docs/X.md …]；不給檔名則檢查 docs/*.md 全部。
"""
import sys,glob,os,re
try:
    import cmarkgfm
    from cmarkgfm.cmark import Options
except ImportError:
    print('需要 cmarkgfm：pip install cmarkgfm（略過此檢查）');sys.exit(0)
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
files=sys.argv[1:] or sorted(glob.glob(os.path.join(root,'docs','*.md')))
tot=0;bad=[]
for f in files:
    src=open(f,encoding='utf8').read()
    h=cmarkgfm.github_flavored_markdown_to_html(src,options=Options.CMARK_OPT_UNSAFE|Options.CMARK_OPT_SOURCEPOS)
    blocks=[(int(m[1]),int(m[3]),m[0]) for m in re.findall(r'<(p|li|h\d|pre|blockquote)[^>]*data-sourcepos="(\d+):(\d+)-(\d+):(\d+)"',h)]
    lines=src.split('\n');fence=False;i=0
    while i<len(lines):
        if lines[i].startswith('```'):fence=not fence
        if not fence and lines[i].strip()=='$$':
            j=i+1
            while j<len(lines) and lines[j].strip()!='$$':j+=1
            if j>=len(lines):break
            tot+=1;a,b=i+1,j+1
            if not any(t in('p','li') and s<=a and e>=b for s,e,t in blocks):
                bad.append((os.path.basename(f),a,b));print('公式區塊被切開：%s:%d-%d'%bad[-1])
            i=j
        i+=1
print('獨立公式區塊',tot,'被切開',len(bad))
sys.exit(1 if bad else 0)
