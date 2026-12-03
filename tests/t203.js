const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:800}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('ayar','imalat')); await pg.waitForTimeout(4000); const f=await (await pg.$('#f-imalat')).contentFrame();
 console.log('set:', (await f.locator('#imSet').innerText()).replace(/\n/g,' | '));
 await pg.screenshot({path:S+'/im5.png'});
 await pg.evaluate(()=>showTab('imalat')); await pg.waitForTimeout(1500); console.log('banner hidden', await f.locator('#imBanner').isHidden(), 'folderBtn', await f.locator('#folderBtn').isVisible());
 console.log(E.slice(0,4)); await b.close(); })();
