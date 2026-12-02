const { chromium } = require('playwright');
const S='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:1000}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(5000);
 const f=await (await pg.$('#f-plan')).contentFrame(); await f.click('[data-pkst="all"]'); await pg.waitForTimeout(800);
 const fe=f.locator('[data-pkfedit]'); console.log('fat edit btns', await fe.count());
 if(await fe.count()){ await fe.first().click(); await pg.waitForTimeout(2500); console.log('serials', await f.locator('[data-fsu]').count(), 'checked', await f.locator('[data-fsu]:checked').count(), 'ferm', await f.locator('[data-ferm]').count());
   await pg.screenshot({path:S+'fatedit.png'}); await f.click('[data-pex="ok"]'); await pg.waitForTimeout(2000); }
 console.log(E.slice(0,4)); await b.close(); })();
