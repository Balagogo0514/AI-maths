// 把 tools/mermaid/*.mmd 轉成 docs/figures/*.svg。需要 playwright 與 mermaid 套件（npm i mermaid@11）。
// 用法：MERMAID=<mermaid.min.js 的路徑> node tools/mermaid/render.js [名稱…]
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const OUT=path.join(__dirname,'..','..','docs','figures');
(async()=>{
  const want=process.argv.slice(2),names=fs.readdirSync(__dirname).filter(f=>f.endsWith('.mmd')).map(f=>f.slice(0,-4)).filter(n=>!want.length||want.includes(n));
  const b=await chromium.launch(),p=await b.newPage();await p.setContent('<body></body>');await p.addScriptTag({path:process.env.MERMAID});
  for(const n of names){
    const src=fs.readFileSync(path.join(__dirname,n+'.mmd'),'utf8');
    const r=await p.evaluate(async([n,src])=>{
      mermaid.initialize({startOnLoad:false,theme:'base',htmlLabels:false,flowchart:{htmlLabels:false,nodeSpacing:34,rankSpacing:38,padding:12,subGraphTitleMargin:{top:8,bottom:16},wrappingWidth:400},
        themeVariables:{fontFamily:'system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif',fontSize:'15px',primaryColor:'#eaf2fc',primaryBorderColor:'#2a78d6',primaryTextColor:'#0b0b0b',lineColor:'#6f6d68',clusterBkg:'#ffffff',clusterBorder:'#d0d0d0',edgeLabelBackground:'#fcfcfb'}});
      const {svg}=await mermaid.render(n,src);const h=document.createElement('div');h.innerHTML=svg;document.body.append(h);const e=h.firstElementChild,v=e.viewBox.baseVal,P=14;
      const [x,y,w,H]=[v.x-P,v.y-P,v.width+2*P,v.height+2*P].map(k=>+k.toFixed(1));
      e.setAttribute('viewBox',[x,y,w,H].join(' '));e.setAttribute('width',w);e.setAttribute('height',H);e.removeAttribute('style');
      const q=document.createElementNS('http://www.w3.org/2000/svg','rect');for(const [k,z] of Object.entries({x,y,width:w,height:H,rx:10,fill:'#fcfcfb'}))q.setAttribute(k,z);
      e.insertBefore(q,e.querySelector('style').nextSibling);const s=new XMLSerializer().serializeToString(e);h.remove();return [s,w,H,s.includes('foreignObject')]},[n,src]);
    fs.writeFileSync(path.join(OUT,n+'.svg'),r[0]);console.log(n,r[1],r[2],r[3]?'有 foreignObject':'',r[0].length);
  }
  await b.close();
})();
