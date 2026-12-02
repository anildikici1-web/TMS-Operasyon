const { chromium } = require('playwright');
const S='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(5000);
 const f=await (await pg.$('#f-plan')).contentFrame();
 await f.click('[data-pkst="wait"]'); await pg.waitForTimeout(800);
 console.log('sub', await f.locator('[data-pksub]').allInnerTexts());
 await f.click('[data-pksub="q"]'); await pg.waitForTimeout(500); console.log('q list', await f.locator('.pkcard, .pkc').count());
 const ph=f.locator('[data-pkphed]').first(); console.log('sonra foto btn', await f.locator('[data-pkphed]').count());
 if(await ph.count()){ await ph.click(); await pg.waitForTimeout(800); await f.locator('[data-phadd]').first().setInputFiles(S+'t.jpg'); await pg.waitForTimeout(2000);
   const ann=f.locator('.pkan [data-a="ok"]'); if(await ann.count()){ await ann.click(); await pg.waitForTimeout(800); }
   console.log('new imgs', await f.locator('#ph-new img').count(), 'cur', await f.locator('#ph-cur img').count());
   await f.click('[data-phx="ok"]'); await pg.waitForTimeout(1500); }
 // reject first q approval
 await f.click('[data-pksub=""]'); await pg.waitForTimeout(300); console.log('tekrar ac in wait', await f.locator('[data-pmtog]').count(), 'red btn', await f.locator('[data-apred]').count());
 const ap=f.locator('[data-apred^="ic"]').first(); if(await ap.count()){ await ap.click(); await pg.waitForTimeout(500); const c=f.locator('[data-api]').first(); if(await c.count()) await c.check(); await f.click('[data-apx="rej"]'); await pg.waitForTimeout(400); console.log('empty-note blocked', await f.locator('#ap-nt').count()); await f.fill('#ap-nt','Kablo bağlantısı fotoğrafta görünmüyor'); await f.click('[data-apx="rej"]'); await pg.waitForTimeout(1500); }
 await f.click('[data-pkst="open"]'); await pg.waitForTimeout(600); console.log('open sub', await f.locator('[data-pksub]').allInnerTexts());
 await f.click('[data-pksub="reo"]'); await pg.waitForTimeout(500); await pg.screenshot({path:S+'reo.png'});
 console.log(E.slice(0,4)); await b.close(); })();
