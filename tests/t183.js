const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:700}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 for (const t of ['etiket','plan','cal']) { await pg.evaluate(k=>showTab(k),t); await pg.waitForTimeout(2500); await pg.screenshot({path:process.argv[2]+'/f_'+t+'.png'}); }
 const fr=await (await pg.$('#f-plan')).contentFrame(); console.log(await fr.evaluate(()=>getComputedStyle(document.querySelector('th')||document.body).fontFamily), E.slice(0,3)); await b.close(); })();
