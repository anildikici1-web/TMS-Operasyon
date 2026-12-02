const { chromium } = require('playwright');
const S='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(5000);
 const f=await (await pg.$('#f-plan')).contentFrame();
 await f.click('[data-pkst="wait"]'); await pg.waitForTimeout(800); console.log('sonra foto btn', await f.locator('[data-pkphed]').count());
 await f.locator('[data-pmedit]').first().click(); await pg.waitForTimeout(800);
 const a=f.locator('img[data-perma]'); console.log('after imgs', await a.count(), 'before imgs', await f.locator('img[data-perm]').count());
 if(await a.count()>1) await f.locator('[data-peda]').first().click(); console.log('lightbox', await f.locator('.pklb').count());
 await f.locator('.pe-afile').first().setInputFiles(S+'t.jpg'); await pg.waitForTimeout(2000); const ann=f.locator('.pkan [data-a="ok"]'); if(await ann.count()){ await ann.click(); await pg.waitForTimeout(800); }
 await pg.screenshot({path:S+'edit.png'});
 await f.click('[data-pex="ok"]'); await pg.waitForTimeout(1500); await f.locator('[data-pmedit]').first().click(); await pg.waitForTimeout(800); console.log('after imgs now', await f.locator('img[data-perma]').count()); console.log(E.slice(0,4)); await b.close(); })();
