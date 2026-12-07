const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await (await b.newContext({viewport:{width:1400,height:1000}})).newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('ik')); await pg.waitForTimeout(3000); const f=await (await pg.$('#f-ik')).contentFrame();
 await f.click('nav.tabs a:has-text("Ayarlar")'); await f.setInputFiles('#bkFile','/home/claude/out/TMS_DISC_ekle_Onur_Anil.json'); await pg.waitForTimeout(600); await f.click('#bkGo'); await pg.waitForTimeout(1500);
 await f.click('nav.tabs a:has-text("Kişiler")'); await pg.waitForTimeout(400); await f.locator('#kBody tr.click:has-text("Anıl")').click(); await pg.waitForTimeout(1500);
 console.log((await f.locator('#rBody .page').nth(2).innerText()).slice(0,200));
 console.log('ERR',E.slice(0,5)); await b.close(); })();
