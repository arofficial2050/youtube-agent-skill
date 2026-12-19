// Render an HTML file to an image: node render_html.js in.html out.(png|jpg) WIDTH HEIGHT
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [inp, out, w, h] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(inp));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  const jpg = out.endsWith('.jpg');
  await p.screenshot({ path: out, type: jpg ? 'jpeg' : 'png', ...(jpg ? { quality: 93 } : {}) });
  await b.close();
})();
