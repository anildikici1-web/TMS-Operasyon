const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:1000}});
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1500); const h=await pg.evaluate(()=>{ const e=document.getElementById('pg-ayar'); return e.scrollHeight; }); await pg.setViewportSize({width:1500,height:Math.min(h+200,6000)}); await pg.waitForTimeout(500); await pg.screenshot({path:S+'/ay.png'});
 console.log((await pg.locator('#pg-ayar h3, #pg-ayar h2').allInnerTexts()).join(' | '));
 await b.close(); })();
