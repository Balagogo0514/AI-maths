"""檢查數學式在 GitHub 上會不會走樣。GitHub 先把公式當一般 Markdown 處理，再交給 MathJax，所以光用 MathJax 檢查不夠。
用法：python3 tools/check/ghmath.py [檔案 …]          # 離線：列出會走樣的行與建議寫法（不給檔名＝README.md 與 docs/*.md）
      python3 tools/check/ghmath.py --fix [檔案 …]    # 離線：直接改寫
      python3 tools/check/ghmath.py --live [分支]     # 連線：抓 GitHub 實際輸出，逐條和本機原文比對（先 push；需 gh 已登入）
      python3 tools/check/ghmath.py --summary         # 只列統計（run.sh 用）
需要：pip install cmarkgfm
會走樣的寫法 → 改成：
  \\, \\; \\! \\{ \\} \\| 與 \\\\（反斜線被吃掉）→ \\thinspace \\mkern5mu \\negthinspace \\lbrace \\rbrace \\Vert \\cr
  \\% \\# \\_（反斜線被吃掉）→ 行內用反引號寫法 $`64\\%`$；獨立公式要自己換說法（例如 \\lvert\\lbrace…\\rbrace\\rvert），只報告不改寫
  \\text{%} \\text{#} \\text{a_b}（GitHub 的 MathJax 4 會報錯或把 % 吃掉）→ 同上
  * < >（變成斜體或被重複轉義）            → \\ast \\lt \\gt
  標點後的 _（變成斜體，如 \\mathbb{F}_{p}）→ 底線後加一個空格（只在真的會被吃掉時才改）
  ](（變成連結）                          → ]{}(
  行內矩陣（含 &）、連結文字裡的公式、緊接在 - 或 / 後面的公式 → 用反引號寫法 $`…`$（GitHub 專用，別的閱讀器可能會多顯示反引號）
  *…* 斜體裡的公式（不會被認成公式）      → 用 <i>…</i>
  非 ASCII 字元或全形空白後緊接 $         → 中間放一個半形空格
  $$ 區塊前後沒有空行、縮排在清單裡的三行式 $$ → 補空行、寫成一行
"""
import re,sys,os,glob,html,subprocess,difflib
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
MAP={r'\,':r'\thinspace',r'\;':r'\mkern5mu',r'\!':r'\negthinspace',r'\{':r'\lbrace',r'\}':r'\rbrace',r'\|':r'\Vert','\\\\':r'\cr','*':r'\ast','<':r'\lt','>':r'\gt'}
INL=re.compile(r'(?<![\\$`])\$(?![$`])([^$\n]+?)\$')
SPEC=re.compile(r'\\[%#_]|\\text\{[^{}]*(?<!\\)[%#&_^][^{}]*\}')   # \text{} 裡的特殊字元，GitHub（MathJax 4）不接受
def spec(s):return re.sub(r'\\text\{([%#_])\}',r'\\\1',s)
CODE=re.compile(r'\$`.*?`\$|(?<!`)`[^`\n]+`(?!`)')
def math(s):
    s=re.sub(r'(\\text\{[^{}]*\})',lambda m:m[1].replace(r'\_','_'),s).replace('](',']{}(')
    s=re.sub(r'\^\*',r'^{\\ast}',s)
    def one(m):
        r=MAP.get(m[0])
        if r is None:return m[0]
        return r+(' ' if r[-1]!='}' and s[m.end():m.end()+1].isalpha() else '')
    return re.sub(r'\\.|[*<>]',one,s)
def under(block,ms):
    """用 GitHub 的解析器渲染這一段；公式走樣就把標點後的底線隔開"""
    import cmarkgfm
    from cmarkgfm.cmark import Options
    sq=lambda x:re.sub(r'\s+','',x).replace(r'\|','|')
    H=sq(html.unescape(cmarkgfm.github_flavored_markdown_to_html(block,options=Options.CMARK_OPT_UNSAFE)))
    for m in ms:
        if '_' in m and sq(m) not in H:block=block.replace(m,re.sub(r'(?<=[^\w\s\\])_(?=\S)','_ ',m))
    return block
def outer(l):
    """一行文字：處理行內公式與它周圍的字元"""
    hold=[];nd=[]
    def k(x):hold.append(x);return f'\x00{len(hold)-1}\x00'
    def un(x):
        while '\x00' in x:x=re.sub('\x00(\\d+)\x00',lambda m:hold[int(m[1])],x)
        return x
    def f(m):
        if '&' in m[1] or SPEC.search(m[1]):return k('$`'+spec(m[1])+'`$')
        a=k('$'+math(m[1]).strip()+'$');nd.append(a);return a
    tick=lambda a:k('$`'+un(a)[1:-1]+'`$')
    l=CODE.sub(lambda m:k(m[0]),l)
    l=re.sub(r'\$\$.*?\$\$',lambda m:k(math(m[0])),l)
    l=INL.sub(f,l)
    if nd:l=re.sub(r'(?<![*\\])\*(?![*\s])((?:\*\*(?=\S).+?(?<=\S)\*\*|[^*])+?)(?<![\s*])\*(?!\*)',lambda m:f'<i>{m[1]}</i>' if any(n in m[0] for n in nd) else m[0],l)
    l=re.sub(r'\[([^\[\]]*)\]\(',lambda m:'['+re.sub('\x00\\d+\x00',lambda q:tick(q[0]) if q[0] in nd else q[0],m[1])+'](',l)
    for n in nd:
        if re.search(r'[-/]'+n,l):l=l.replace(n,tick(n))
        else:l=re.sub(r'(?<=[^\s(*>|\x00])'+n,' '+n,l)
    l=re.sub('\u3000+(?=\x00)',' ',l);out=un(l)
    return under(out,[un(n) for n in nd]+re.findall(r'\$\$.*?\$\$',CODE.sub('',out)))
def conv(t):
    """回傳 (改寫後全文, [(行號, 原文, 建議)])"""
    L=t.split('\n');o=[];rep=[];fence=False;i=0
    bare=lambda x:re.sub(r'^[\s>]*','',x)
    while i<len(L):
        l=L[i];mark=re.match(r'\s*(```|~~~)',l)
        if mark:fence=not fence
        if fence or mark:o.append(l);i+=1;continue
        if CODE.sub('',l).count('$$')!=1:
            n=outer(l) if '$' in l else l
            if n!=l:rep.append((i+1,l,n))
            o.append(n);i+=1;continue
        j=i+1
        while '$$' not in L[j]:j+=1
        src=L[i:j+1];q=[re.match(r'(\s*>\s?)?',x)[0] for x in src]
        b=[a+math(x[len(a):]) for a,x in zip(q,src)]
        if SPEC.search('\n'.join(src)):rep.append((i+1,'\n'.join(src),'（獨立公式裡不能用 \\% \\# \\_ 或 \\text{} 特殊字元，請換寫法）'))
        s='\n'.join(b);s=under(s,[s[s.index('$$'):]])
        if len(src)==3 and re.match(r'\s{2,}\$\$\s*$',l):s=re.match(r'\s*',l)[0]+'$$'+s.split('\n')[1].strip()+'$$'
        gap='>' if q[0] else ''
        if l.lstrip(' >').startswith('$$') and o and bare(o[-1]):s=gap+'\n'+s
        if L[j].rstrip().endswith('$$') and j+1<len(L) and bare(L[j+1]) and not re.match(r'\s*([-+*]|\d+[.)])\s|\s*#',L[j+1]):s+='\n'+gap
        if s!='\n'.join(src):rep.append((i+1,'\n'.join(src),s))
        o+=s.split('\n');i=j+1
    return '\n'.join(o),rep
def live(ref):
    from concurrent.futures import ThreadPoolExecutor
    def git(*a):return subprocess.run(['git','-C',ROOT,*a],capture_output=True,text=True).stdout.strip()
    repo=re.search(r'([\w.-]+/[\w.-]+?)(?:\.git)?$',git('remote','get-url','origin'))[1]
    fs=['README.md','tools/README.md']+sorted('docs/'+x for x in os.listdir(ROOT+'/docs') if x.endswith('.md'))
    def get(f):
        for _ in range(4):
            r=subprocess.run(['gh','api','-H','Accept: application/vnd.github.html+json',f'repos/{repo}/contents/{f}?ref={ref}'],capture_output=True,text=True)
            if r.returncode==0:return r.stdout
    def src(t):
        bt=[];t=re.sub(r'^```.*?^```',' ',t,flags=re.S|re.M)
        t=re.sub(r'\$`(.*?)`\$',lambda m:(bt.append(m[1]),f'$\x01{len(bt)-1}\x01$')[1],t)
        t=re.sub(r'^>\s?','',re.sub(r'(?<!`)`[^`\n]+`(?!`)',' ',t),flags=re.M)
        return [re.sub('\x01(\\d+)\x01',lambda q:bt[int(q[1])],m[0]) for m in re.finditer(r'\$\$.*?\$\$|(?<!\\)\$[^$\n]+?\$',t,re.S)]
    nz=lambda s:re.sub(r'\s+','',s);tot=bad=0
    with ThreadPoolExecutor(6) as ex:
        for f,h in zip(fs,ex.map(get,fs)):
            if not h:print('抓不到',f);bad+=1;continue
            a=[nz(x) for x in src(open(os.path.join(ROOT,f),encoding='utf8').read())];tot+=len(a)
            b=[nz(html.unescape(html.unescape(x))) for x in re.findall(r'<math-renderer[^>]*>(.*?)</math-renderer>',h,re.S)]
            for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,False).get_opcodes():
                if tag=='equal':continue
                bad+=max(i2-i1,j2-j1)
                for x in a[i1:i2]:print(f'{f}: 原文 {x[:120]}')
                for x in b[j1:j2]:print(f'{f}: GitHub {x[:120]}')
    print('GitHub 實際輸出：公式',tot,'不符',bad);return bad
if __name__=='__main__':
    av=sys.argv[1:]
    if '--live' in av:
        rest=[a for a in av if a!='--live'];sys.exit(1 if live(rest[0] if rest else 'master') else 0)
    try:import cmarkgfm
    except ImportError:print('需要 cmarkgfm：pip install cmarkgfm（略過此檢查）');sys.exit(0)
    fs=[a for a in av if not a.startswith('--')] or [ROOT+'/README.md']+sorted(glob.glob(ROOT+'/docs/*.md'));n=0
    for p in fs:
        t=open(p,encoding='utf8').read();new,rep=conv(t);n+=len(rep)
        if '--summary' in av:
            for i,_,_ in rep:print(f'  {os.path.basename(p)}:{i}')
        else:
            for i,a,b in rep:print(f'{os.path.basename(p)}:{i}\n  原：{a.strip()[:160]}\n  改：{b.strip()[:160]}')
        if '--fix' in av and rep:open(p,'w',encoding='utf8').write(new)
    print('GitHub 上會走樣的公式行數',n);sys.exit(1 if n else 0)
