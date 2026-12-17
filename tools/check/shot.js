// 把 SVG/HTML 截成 PNG，用來目視檢查圖示。需要全域的 playwright（NODE_PATH=$(npm root -g)）。
// 用法：NODE_PATH=$(npm root -g) node tools/check/shot.js <絕對路徑.svg> <輸出.png> <寬> <高>
const { chromium } = require('playwright');
(async()=>{ const [,, svg, png, w, h]=process.argv;
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:+w,height:+h}});
 await p.goto('file://'+svg); await p.screenshot({path:png}); await b.close();})();
