const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:1600}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('gorev')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-gorev')).contentFrame(); await f.click('[data-tab="org"]'); await pg.waitForTimeout(500);
 console.log((await f.locator('.tree').first().innerText()).replace(/\n+/g,' | ').slice(0,900)); console.log(E.slice(0,3)); await b.close(); })();
