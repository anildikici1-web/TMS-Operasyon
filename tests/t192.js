const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:1000}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('test')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-test')).contentFrame();
 const tabs=await f.locator('nav button, .tabs button, [data-tab]').allInnerTexts(); console.log(tabs.slice(0,12).join('|'));
 const t=f.locator('text=Test Bilgileri').first(); if(await t.count()) { await t.click(); await pg.waitForTimeout(1200); }
 const el=f.locator('text=Kondenser hava debisi').first(); console.log('found', await el.count()); if(await el.count()){ await el.scrollIntoViewIfNeeded(); await pg.screenshot({path:S+'/dsg.png'}); }
 console.log(E.slice(0,3)); await b.close(); })();
