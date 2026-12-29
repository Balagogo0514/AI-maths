// 用 MathJax 逐條渲染 Markdown 裡的 $…$ 與 $$…$$，印出渲染失敗的公式；不認得的指令會被畫成紅字，也算失敗。
// 用法：node tools/check/math.js docs/X.md [docs/Y.md …]；不給檔名則檢查 docs/*.md 全部。
const {mathjax}=require('mathjax-full/js/mathjax.js');const {TeX}=require('mathjax-full/js/input/tex.js');
const {liteAdaptor}=require('mathjax-full/js/adaptors/liteAdaptor.js');const {RegisterHTMLHandler}=require('mathjax-full/js/handlers/html.js');
const {AllPackages}=require('mathjax-full/js/input/tex/AllPackages.js');const {SVG}=require('mathjax-full/js/output/svg.js');
const fs=require('fs'),path=require('path');
const adaptor=liteAdaptor();RegisterHTMLHandler(adaptor);
// 只載入網頁版 MathJax 預設會有的套件（含 autoload 會自動載入的）。載入 mathtools、mhchem 等會讓「頁面上其實不認得」的指令漏網。
const PK=['base','ams','newcommand','noundefined','action','amscd','bbox','boldsymbol','braket','cancel','color','enclose','extpfeil','html','unicode','verb'].filter(p=>AllPackages.includes(p));
const html=mathjax.document('',{InputJax:new TeX({packages:PK}),OutputJax:new SVG({fontCache:'none'})});
const docs=path.join(__dirname,'..','..','docs');
let files=process.argv.slice(2);
if(!files.length)files=fs.readdirSync(docs).filter(f=>f.endsWith('.md')).map(f=>path.join(docs,f));
let totalF=0,totalBad=0;
for(const file of files){
  const s=fs.readFileSync(file,'utf8').replace(/\$`([^\n]+?)`\$/g,(a,b)=>'$'+b+'$');/* GitHub 專用的反引號寫法 $`…`$ */const items=[];let m;
  const rest=s.replace(/\$\$([\s\S]+?)\$\$/g,(a,b)=>{items.push(['display',b]);return ' '});
  const inl=/\$([^$\n]+?)\$/g;while((m=inl.exec(rest)))items.push(['inline',m[1]]);
  let bad=0;
  for(const [k,t] of items){const out=adaptor.outerHTML(html.convert(t,{display:k==='display'}));
    if(/merror|data-mjx-error|(fill|mathcolor)="red"/.test(out)){bad++;console.log('ERROR',path.basename(file),k,t.slice(0,80));}}
  totalF+=items.length;totalBad+=bad;
  if(files.length===1)console.log('formulas',items.length,'errors',bad);
}
if(files.length>1)console.log('files',files.length,'formulas',totalF,'errors',totalBad);
process.exitCode=totalBad?1:0;
