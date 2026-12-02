const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(5000);
 const f=await (await pg.$('#f-plan')).contentFrame(); await f.click('[data-pkst="all"]'); await pg.waitForTimeout(1500);
 console.log(await f.locator('.pkds').count(), (await f.locator('.pkds').first().innerText()).slice(0,300));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pkds.png'}); console.log(E.slice(0,3)); await b.close(); })();
