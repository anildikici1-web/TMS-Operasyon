const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1600,height:1000}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1000);
 if (await pg.locator('#orgInit').count()) await pg.click('#orgInit'); else { await pg.click('#ogReseed'); await pg.click('#ogReseed'); }
 await pg.waitForTimeout(1500);
 console.log('pos', await pg.evaluate(()=>DATA.org.pos.length), JSON.stringify(await pg.evaluate(()=>DATA.people.map(p=>p.name+'→'+((posById(p.pos)||{}).tr||'-')))));
 const w=await pg.evaluate(()=>document.querySelector('.ocw').scrollWidth); console.log('chart width', w);
 await pg.setViewportSize({width:1600,height:1300}); await pg.screenshot({path:S+'/oc1.png'});
 await pg.locator('[data-ogpos="qctl"]').click(); await pg.waitForTimeout(500); await pg.screenshot({path:S+'/oc2.png'});
 console.log(E.slice(0,5)); await b.close(); })();
