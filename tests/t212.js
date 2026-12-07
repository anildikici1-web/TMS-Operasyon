const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1400,height:1000}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('ik')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-ik')).contentFrame();
 
 
 await f.click('nav.tabs a:has-text("Genel bakış")'); await pg.waitForTimeout(800);
 await f.click('[data-mapd="Kalite Kontrol"].chip'); await pg.waitForTimeout(500);
 console.log("grid",await f.locator("#mapGrid .mcard").count()); await f.locator("#mapGrid").scrollIntoViewIfNeeded(); await f.locator("#mapGrid").screenshot({path:S+"/grid.png"});
 await f.click('nav.tabs a:has-text("Kişiler")'); await pg.waitForTimeout(400); console.log((await f.locator('#kBody').innerText()).replace(/\n/g,' | ').slice(0,300));
 console.log('ERR',E.slice(0,5)); await b.close(); })();
