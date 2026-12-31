// 用 GitHub 採用的 MathJax 4 再檢查一次公式（math.js 是第 3 版，兩版對 \text{…} 的處理不同）。用法：node tools/check/math4.mjs
// 第 4 版預設載入 textmacros：\text{} 裡的 # & _ ^ 會報錯，% 會被當成註解而悄悄消失，所以另外比對百分號的個數。
import fs from 'fs';
import {mathjax} from '@mathjax/src/js/mathjax.js';
import {TeX} from '@mathjax/src/js/input/tex.js';
import {liteAdaptor} from '@mathjax/src/js/adaptors/liteAdaptor.js';
import {RegisterHTMLHandler} from '@mathjax/src/js/handlers/html.js';
import {SerializedMmlVisitor} from '@mathjax/src/js/core/MmlTree/SerializedMmlVisitor.js';
import {STATE} from '@mathjax/src/js/core/MathItem.js';
const PK={base:'Base',ams:'Ams',newcommand:'Newcommand',noundefined:'NoUndefined',textmacros:'TextMacros',action:'Action',bbox:'Bbox',boldsymbol:'Boldsymbol',braket:'Braket',cancel:'Cancel',color:'Color',enclose:'Enclose',extpfeil:'Extpfeil',unicode:'Unicode',verb:'Verb'};
for(const p in PK)await import(`@mathjax/src/js/input/tex/${p}/${PK[p]}Configuration.js`);
RegisterHTMLHandler(liteAdaptor());
const v=new SerializedMmlVisitor(),h=mathjax.document('',{InputJax:new TeX({packages:Object.keys(PK)})});
const root=new URL('../../',import.meta.url).pathname;let n=0,bad=0;
for(const f of ['README.md','tools/README.md',...fs.readdirSync(root+'docs').filter(x=>x.endsWith('.md')).map(x=>'docs/'+x)]){
  const s=fs.readFileSync(root+f,'utf8').replace(/^```[\s\S]*?^```/gm,'').replace(/\$`([^\n]+?)`\$/g,(a,b)=>'$'+b+'$').replace(/(?<!`)`[^`\n]+`(?!`)/g,' ');
  const items=[],rest=s.replace(/\$\$([\s\S]+?)\$\$/g,(a,b)=>{items.push([true,b]);return ' '});
  for(const m of rest.matchAll(/\$([^$\n]+?)\$/g))items.push([false,m[1]]);
  for(const [display,t] of items){
    n++;const o=v.visitTree(h.convert(t,{display,end:STATE.CONVERT}));
    const e=(o.match(/data-mjx-error="([^"]*)"/)||o.match(/mathcolor="red"/)||[])[0];
    const pct=x=>(x.match(/%/g)||[]).length,lost=pct(t)!==pct(o.replace(/data-latex="[^"]*"/g,''));
    if(e||lost){bad++;console.log(f,e||'百分號消失',t.replace(/\s+/g,' ').slice(0,100))}
  }
}
console.log('MathJax 4 公式',n,'errors',bad);process.exitCode=bad?1:0;
