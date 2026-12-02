const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(5000);
 const f=await (await pg.$('#f-plan')).contentFrame();
 await f.click('[data-pkst="new"]'); await f.fill('#pka-q','6782'); await pg.waitForTimeout(300); await f.click('[data-pkapr="6782"]'); await pg.waitForTimeout(400);
 const ty=f.locator('[data-pkaty="ic"]'); if(await ty.count()) await ty.click();
 await f.selectOption('#pka-sn',{index:1}); await f.fill('#pka-tx','Excel seri test'); const dep=f.locator('[data-pkadep]').first(); if(await dep.count()) await dep.click(); await f.click('#pka-add'); await pg.waitForTimeout(1500);
 await pg.evaluate(async()=>{ const st=parent.TMSHUB?parent.TMSHUB.store('punchm'):null; });
 await f.click('[data-pkst="open"]'); await f.fill('#pkq-qn','Excel seri test'); await pg.waitForTimeout(800);
 for (const [nm,i] of [['Cem Tuzla',0],['Ümit Ay',0]]) { await pg.evaluate(n=>{ SESSION.name=n; },nm);
   await f.locator('[data-pmclose]').first().click(); await pg.waitForTimeout(500); await f.locator('[data-scs]').nth(i).check(); await f.selectOption('#sc-act','Düzeltildi');
   await f.locator('[data-scph]').first().setInputFiles('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/t.jpg'); await pg.waitForTimeout(2500);
   const ann=f.locator('.pkan [data-a="ok"]'); if(await ann.count()) { await ann.click(); await pg.waitForTimeout(1000); }
   const ok=f.locator('.pkdlg [data-pex="ok"]'); await ok.last().click(); await pg.waitForTimeout(1500); }
 await pg.evaluate(()=>{ SESSION.name='Anıl Dikici'; });
 await f.click('[data-pkst="closed"]').catch(()=>{}); await f.click('[data-pkst="open"]'); await pg.waitForTimeout(500);
 await f.locator('[data-pksel]').first().check(); await pg.waitForTimeout(300);
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.locator('[data-pkxl="sel"]').first().click()]); if(dl){ await dl.saveAs('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/pk2.xlsx'); console.log('xlsx ok'); }
 console.log(E.slice(0,3)); await b.close(); })();
