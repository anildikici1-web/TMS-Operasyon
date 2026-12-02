const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:850}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.screenshot({path:S+'/cn.png'}); await pg.evaluate(()=>showTab('s5')); await pg.waitForTimeout(2000); await pg.screenshot({path:S+'/cn2.png'}); console.log(E.slice(0,3)); await b.close(); })();
