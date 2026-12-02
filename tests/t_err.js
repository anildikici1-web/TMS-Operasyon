const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); pg.on('pageerror',e=>console.log('ERR',e.message)); pg.on('console',m=>{ if(m.type()==='error') console.log('CON',m.text().slice(0,200)); });
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('proses')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-proses')).contentFrame(); console.log(await f.evaluate(()=>typeof TMSQR+' '+typeof UNITS)); await b.close(); })();
