const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:800}});
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('s5')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-s5')).contentFrame();
 await f.evaluate(()=>{ setTimeout(()=>{ null.x; },10); setTimeout(()=>{ Promise.reject(new Error('deneme red')); },20); }); await pg.waitForTimeout(1500);
 await pg.evaluate(()=>showTab('ayar','hata')); await pg.waitForTimeout(1500);
 console.log((await pg.locator('#pg-ayar').innerText()).slice(0,600)); await pg.screenshot({path:process.argv[2]+'/err.png'});
 await pg.click('#erClr'); await pg.waitForTimeout(800); console.log((await pg.locator('#pg-ayar').innerText()).slice(0,120)); await b.close(); })();
