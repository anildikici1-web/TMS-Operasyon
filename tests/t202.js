const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:900}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(800);
 // give Sefa's position (mtt) imr lider + imalat tab e
 await pg.locator('[data-ogpos="mtt"] .oct').click(); await pg.waitForTimeout(400); await pg.selectOption('[data-oxv="imr"]','lider'); await pg.waitForTimeout(400); await pg.locator('[data-oxt="imalat|e"]').click(); await pg.waitForTimeout(600);
 console.log('sefa x', await pg.evaluate(()=>JSON.stringify(DATA.people.find(p=>/Sefa/.test(p.name)).x)));
 await pg.screenshot({path:S+'/im3.png'});
 await pg.evaluate(()=>showTab('ayar','imalat')); await pg.waitForTimeout(4000); const f=await (await pg.$('#f-imalat')).contentFrame();
 console.log('set visible', await f.locator('#imSet').isVisible(), 'fi', await f.locator('#imFi').innerText());
 await pg.screenshot({path:S+'/im4.png'});
 await pg.evaluate(()=>showTab('imalat')); await pg.waitForTimeout(1500); console.log('main: set hidden', await f.locator('#imSet').isHidden(), 'folderBtn visible', await f.locator('#folderBtn').isVisible(), 'tabs visible', await f.locator('#tabProj').isVisible());
 // login as sefa
 const c2=await b.newContext(); const p2=await c2.newPage({viewport:{width:1400,height:800}}); p2.on('pageerror',e=>E.push('S '+e.message));
 await p2.goto('http://127.0.0.1:8099/'); await p2.waitForTimeout(1000); await p2.fill('#u','sgulbas'); await p2.fill('#p','s1'); await p2.click('button[type=submit]'); await p2.waitForTimeout(7000);
 await p2.evaluate(()=>showTab('imalat')); await p2.waitForTimeout(4000); const f2=await (await p2.$('#f-imalat')).contentFrame(); await f2.locator('#tabProj').click(); await p2.waitForTimeout(800);
 console.log('sefa who', await f2.locator('#userBox').innerText());
 console.log(E.slice(0,5)); await b.close(); })();
