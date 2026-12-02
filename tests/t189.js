const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 console.log(await pg.evaluate(()=>[...document.querySelectorAll('iframe')].map(f=>f.id).join(',')));
 await pg.evaluate(()=>showTab('plan')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-plan')).contentFrame();
 await f.locator('td.clk[data-u]').first().click();
 await pg.waitForTimeout(800); console.log('btn', await f.locator('[data-pkfrom]').count());
 if (await f.locator('[data-pkfrom]').count()) { await f.locator('[data-pkfrom]').click(); await pg.waitForTimeout(4000);
   const pf=f; console.log('tab', await pg.evaluate(()=>TAB)); await pg.screenshot({path:S+'/pkfrom.png'}); console.log(await pf.evaluate(()=>document.body.innerText.slice(0,400)));
   await pg.screenshot({path:S+'/pkfrom.png'}); }
 console.log(E.slice(0,3)); await b.close(); })();
