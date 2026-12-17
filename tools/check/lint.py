"""檢查 Markdown 裡幾個在 GitHub 上容易渲染失敗的寫法（只報告，不修改）。
用法：python3 tools/check/lint.py [docs/X.md …]；不給檔名則檢查 docs/*.md 全部。
檢查項：
  1. \\operatorname（GitHub 不支援）
  2. （僅提示，不算問題）\\text{…} 內含中日韓文字：MathJax（本站與 Artifact 用的引擎）實測可正常渲染；GitHub 上是否有問題未證實
  3. 非 ASCII 字元後面緊接 $（行內數學式前缺空格）
  4. 獨立公式（$$ 區塊）內有一行會中斷段落：整行只有 = 或 -（變成標題）、以「- 」「+ 」「* 」或「1. 」開頭（變成清單）、以 # 或 > 開頭
     （僅行首 =、+、- 後面緊接算式，例如「=\\sin x」「+b」，經 cmark-gfm 驗證不會中斷，不算問題）
  5. SVG 圖檔不是合法 XML（docs/figures/*.svg）
"""
import re,sys,glob,os
import xml.dom.minidom as minidom
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
SUMMARY='--summary' in sys.argv
args=[a for a in sys.argv[1:] if a!='--summary']
files=args or sorted(glob.glob(os.path.join(root,'docs','*.md')))
CJK=r'[\u3001-\u9fff\uff00-\uffef]'
import collections
n=0;cat=collections.Counter();info=collections.Counter()
def rep(f,i,msg,line):
    global n;n+=1;cat[msg]+=1
    if not SUMMARY:print(f"{os.path.basename(f)}:{i}: {msg}: {line.strip()[:70]}")
for f in files:
    fence=False;disp=False
    for i,line in enumerate(open(f,encoding='utf8'),1):
        if line.startswith('```'):fence=not fence
        if fence:continue
        if '\\operatorname' in line:rep(f,i,'\\operatorname',line)
        for m in re.finditer(r'\\text\{([^}]*)\}',line):
            if re.search(CJK,m.group(1)):
                info[f]+=1
                if not SUMMARY:print(f"{os.path.basename(f)}:{i}: （提示）\\text 內含中文：{m.group(0)}")
                break
        if line.strip()=='$$':
            disp=not disp;continue
        if disp and re.match(r'\s{0,3}((=+|-+)\s*$|[-+*]\s|\d{1,9}[.)]\s|#{1,6}\s|>)',line):rep(f,i,'獨立公式內有一行會被 Markdown 當成標題/清單/引用',line)
        if not disp and re.search(r'[^\x00-\x7f\u3000]\$(?!\$)',line) and not line.lstrip().startswith('|') :
            rep(f,i,'非 ASCII 後緊接 $（需加空格）',line)
if args:  # 指定了筆記時，只檢查它們引用的圖
    svgs=sorted({os.path.join(root,'docs','figures',m) for f in files for m in re.findall(r'figures/([\w.-]+\.svg)',open(f,encoding='utf8').read())})
else:
    svgs=sorted(glob.glob(os.path.join(root,'docs','figures','*.svg')))
for s in svgs:
    try:minidom.parse(s)
    except Exception as e:
        n+=1;cat['SVG 不是合法 XML']+=1
        if not SUMMARY:print(os.path.basename(s),'不是合法 XML:',e)
        else:print('  無效 SVG：',os.path.basename(s))
for k,v in cat.items():print('  %-30s %d'%(k,v)) if SUMMARY else None
print('提示（不算問題）：\\text 內含中文共',sum(info.values()),'處；MathJax 實測可正常渲染，GitHub 上未證實')
print('lint 問題數',n);sys.exit(1 if n else 0)
