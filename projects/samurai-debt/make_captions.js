// สร้างภาพคำบรรยาย (PNG พื้นใส) ด้วย Chromium เพื่อให้สระ/วรรณยุกต์ไทยถูกต้อง
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const tl = JSON.parse(fs.readFileSync(path.join(__dirname,'timeline.json')));
const out = path.join(__dirname,'build');
const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const fmt = s => s.split('|').map(l => esc(l).replace(/\{(.+?)\}/g,'<span class="k">$1</span>')).join('<br>');
const css = `body{margin:0;background:transparent;font-family:Prompt}
 .cap{display:inline-block;max-width:960px;background:#FFF6E2;border:9px solid #1b1b1b;border-radius:34px;
   padding:14px 40px 22px;text-align:center;font-weight:700;font-size:64px;line-height:1.42;color:#1b1b1b;
   box-shadow:0 10px 0 #1b1b1b}
 .k{color:#D7263D}
 .era{display:inline-block;background:#1b1b1b;color:#FFF3D6;font-weight:700;font-size:40px;padding:10px 40px 16px;border-radius:50px}`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:1080,height:1920} });
  const shot = async (html, file) => {
    await p.setContent(`<style>${css}</style><div id="x" style="display:inline-block;padding:4px 4px 16px">${html}</div>`);
    await p.evaluate(() => document.fonts.ready);
    await (await p.$('#x')).screenshot({ path: path.join(out,file), omitBackground:true });
  };
  for (const [i,l] of tl.lines.entries()) await shot(`<div class="cap">${fmt(l.cap)}</div>`, `cap${String(i+1).padStart(2,'0')}.png`);
  await shot(`<div class="era">${esc(tl.era)}</div>`, 'era.png');
  await b.close();
})();
