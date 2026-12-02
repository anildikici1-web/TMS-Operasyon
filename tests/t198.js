const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:1100}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1200); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 const before=await pg.evaluate(()=>DATA.people.map(p=>p.name+':'+PERM_TABS.map(([k])=>permOf(k,sessionFrom(p.id)||{role:'none'})).join('')).join(' | '));
 await pg.evaluate(()=>showTab('ayar','kisi')); await pg.waitForTimeout(1000);
 await pg.click('#orgInit'); await pg.waitForTimeout(1500);
 const after=await pg.evaluate(()=>DATA.people.map(p=>p.name+':'+PERM_TABS.map(([k])=>permOf(k,sessionFrom(p.id)||{role:'none'})).join('')).join(' | '));
 console.log('BEFORE', before); console.log('AFTER ', after);
 console.log('notes', JSON.stringify(await pg.evaluate(()=>DATA.org.notes)));
 console.log('npos', await pg.evaluate(()=>DATA.org.pos.length), 'QORG', await pg.evaluate(()=>QORG.length));
 await pg.screenshot({path:S+'/org1.png'});
 // select a position
 await pg.locator('[data-ogpos="qctl"]').click(); await pg.waitForTimeout(500);
 await pg.locator('[data-oxt="fat|n"]').click(); await pg.waitForTimeout(500);
 const sefa=await pg.evaluate(()=>{ const p=DATA.people.find(p=>/Sefa/.test(p.name)); return p&&[p.pos,permOf('fat',sessionFrom(p.id)||{})]; }); console.log('sefa', JSON.stringify(sefa));
 await pg.screenshot({path:S+'/org2.png'});
 const pid=await pg.evaluate(()=>DATA.people.find(p=>/Sefa/.test(p.name)).id); await pg.locator(`[data-ogper="${pid}"]`).first().click(); await pg.waitForTimeout(500); await pg.screenshot({path:S+'/org3.png'});
 // drag person to unassigned
 await pg.locator(`[data-ogper="${pid}"]`).first().dragTo(pg.locator('[data-ogun]')); await pg.waitForTimeout(600); console.log('sefa pos after drag', await pg.evaluate(id=>DATA.people.find(p=>p.id===id).pos,pid));
 await pg.locator(`[data-ogper="${pid}"]`).first().dragTo(pg.locator('[data-ogpos="qctl"]')); await pg.waitForTimeout(600); console.log('sefa pos after drag2', await pg.evaluate(id=>DATA.people.find(p=>p.id===id).pos,pid));
 await pg.evaluate(()=>showTab('gorev')); await pg.waitForTimeout(2000);
 console.log(E.slice(0,5)); await b.close(); })();
