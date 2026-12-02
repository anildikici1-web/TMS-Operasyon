const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1600,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('ayar','proses')); await pg.waitForTimeout(5000);
 let f=await (await pg.$('#f-proses')).contentFrame();
 console.log(JSON.stringify(await f.evaluate(()=>["ISAOX10045 DIŞ ÜNİTE","IRA105035 (ATEX Zone 2 Motor - PLC)","IRAX25045","HSCX70 Zone I / Zone II","VP3500H3","GDTWX60","FCU-201","ISAO10045","VSX 350 Zone 21"].map(m=>[m,atexOf(m),modelOf({mo:m})]))));
 console.log(E.slice(0,3)); await b.close(); })();
