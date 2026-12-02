const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:800}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(5000); const f=await (await pg.$('#f-plan')).contentFrame();
 console.log(await f.locator('.pktabs button').allInnerTexts()); await f.click('[data-pkst="red"]'); await pg.waitForTimeout(600); console.log(await f.locator('text=listeleniyor').first().innerText());
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/redtab.png'}); console.log(E.slice(0,3)); await b.close(); })();
