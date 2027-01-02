// 在本機瀏覽器開啟 build.py 產生的網頁並檢查：公式數與失敗數、圖數、漏出來的 ** 或 SVGFIGURE、手機寬度會不會左右捲動、頁內錨點。
// 用法：NODE_PATH=$(npm root -g) node tools/page/preview.js 頁面.html [更多頁面…] [--shot 圖.png [--at 小節標題的一段字]]
// 需要全域 playwright，以及 tools/check 的 npm 依賴（markdown-it、mathjax-full；代替網頁裡的 cdnjs，不必連外）。有問題就以非 0 結束。
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const lib = path.join(__dirname, '../check/node_modules');
const local = { 'markdown-it.min.js': 'markdown-it/dist/markdown-it.min.js', 'tex-svg.js': 'mathjax-full/es5/tex-svg.js' };
const argv = process.argv.slice(2), opt = {};
for (const k of ['shot', 'at']) { const i = argv.indexOf('--' + k); if (i >= 0) opt[k] = argv.splice(i, 2)[1]; }

(async () => {
  const browser = await chromium.launch();
  let bad = 0;
  const check = async file => {
    const page = await browser.newPage({ viewport: { width: 900, height: 1400 }, deviceScaleFactor: opt.shot ? 2 : 1 });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route(/^https?:/, r => {
      const f = local[path.basename(new URL(r.request().url()).pathname)];
      return f ? r.fulfill({ path: path.join(lib, f), contentType: 'text/javascript' }) : r.abort();
    });
    // 與發佈後相同：外面包一層 html/body
    const html = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + fs.readFileSync(file, 'utf8');
    await page.route('http://page.test/', r => r.fulfill({ body: html, contentType: 'text/html; charset=utf-8' }));
    await page.goto('http://page.test/');
    await page.evaluate(async () => { await MathJax.startup.promise; await MathJax.typesetPromise([]); await MathJax.startup.document.whenReady?.(() => 0); });
    await page.waitForFunction(() => { const n = document.querySelectorAll('mjx-container').length, same = n === window._n; window._n = n; return same; }, null, { polling: 400, timeout: 90000 });
    const r = await page.evaluate(() => {
      const text = document.getElementById('doc').cloneNode(true);
      text.querySelectorAll('mjx-container,pre,code,svg').forEach(e => e.remove());
      const t = text.textContent, f = [...document.querySelectorAll('#doc mjx-container')].map(e => e.textContent).join(' ');
      return {
        公式: document.querySelectorAll('mjx-container').length,
        公式失敗: document.querySelectorAll('mjx-merror,[data-mjx-error]').length,
        圖: document.querySelectorAll('#doc figure>svg').length, 應有圖: _svgFigures.length,
        漏出: (t.match(/.{0,12}(SVGFIGURE|XMATHX|XCODEX|\*\*|\$).{0,12}/g) || []).concat(f.match(/.{0,12}X(CODE|MATH)X.{0,12}/g) || []),
        壞錨點: [...document.querySelectorAll('#doc a[href^="#"]')].map(a => decodeURIComponent(a.getAttribute('href').slice(1))).filter(i => !document.getElementById(i)),
      };
    });
    await page.setViewportSize({ width: 390, height: 1400 });
    await page.waitForTimeout(600);
    r.手機超出 = await page.evaluate(() => Math.max(0, document.documentElement.scrollWidth - innerWidth));
    const fail = errors.length || r.公式失敗 || r.圖 !== r.應有圖 || r.漏出.length || r.壞錨點.length || r.手機超出;
    bad += !!fail;
    console.log(fail ? '有問題' : '通過', path.basename(file), JSON.stringify({ ...r, ...(errors.length && { 腳本錯誤: errors }) }));
    if (opt.shot) {
      await page.setViewportSize({ width: 900, height: 1400 });
      if (opt.at) await page.locator('#doc h1,#doc h2,#doc h3,#doc h4', { hasText: opt.at }).last().evaluate(e => e.scrollIntoView());
      await page.screenshot({ path: opt.shot });
    }
    await page.close();
  };
  const queue = [...argv];
  await Promise.all([1, 2, 3, 4].map(async () => { while (queue.length) { const f = queue.shift(); try { await check(f); } catch (e) { bad++; console.log('有問題', path.basename(f), e.message.split('\n')[0]); } } }));
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
