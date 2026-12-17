// แปลง SVG ทุกเฟรมในโฟลเดอร์เป็น PNG
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = process.argv[2];
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort();
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const f of files) {
    await p.setContent(`<style>body{margin:0}</style>${fs.readFileSync(path.join(dir, f), 'utf8')}`);
    await p.screenshot({ path: path.join(dir, f.replace('.svg', '.png')) });
  }
  await b.close();
})();
