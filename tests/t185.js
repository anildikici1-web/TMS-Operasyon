const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:700}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('s5')); await pg.waitForTimeout(2500); const f=await (await pg.$('#f-s5')).contentFrame();
 await f.setInputFiles('#fFiles', S+'/d.pptx'); await pg.waitForTimeout(3000);
 console.log((await f.locator('#upCard').innerText()).replace(/\n/g,' | ')); await pg.screenshot({path:S+'/s5d.png'}); console.log(E); await b.close(); })();
