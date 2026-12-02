const { chromium } = require('playwright');
const S='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:900},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('cal')); await pg.waitForTimeout(5000);
 const fr=pg.frames().find(f=>/kalite/.test(f.name()+f.url())) || await (await pg.$('#f-kalite')).contentFrame();
 await fr.locator('text=Cihaz listesi').first().click().catch(e=>console.log('tab',e.message)); await pg.waitForTimeout(800); 
 const rows=fr.locator('tbody input[type=checkbox]'); console.log('rows',await rows.count()); for(let i=0;i<3;i++) await rows.nth(i).check().catch(()=>{});
 await pg.waitForTimeout(500);
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:8000}).catch(()=>null), fr.click('#calLblXl')]); if(dl){ await dl.saveAs(S+'lbl.xlsx'); console.log('xlsx',dl.suggestedFilename()); }
 // open first device detail
 await fr.locator('tbody tr td:nth-child(3)').first().click().catch(()=>{}); await pg.waitForTimeout(800);
 const lb=fr.locator('[data-callbl]'); console.log('lbl cb',await lb.count()); if(await lb.count()){ await lb.first().check(); await pg.waitForTimeout(800); console.log(await fr.locator('[data-callbl]').first().isChecked(), await fr.locator('label:has([data-callbl])').first().innerText()); }
 await pg.screenshot({path:S+'cal1.png'});
 // plan: etiket tab all excel
 await pg.evaluate(()=>showTab('etiket')); await pg.waitForTimeout(5000);
 const pf=await (await pg.$('#f-plan')).contentFrame();
 const ax=pf.locator('#l-allx'); console.log('allx',await ax.count());
 if(await ax.count()){ const [d2]=await Promise.all([pg.waitForEvent('download',{timeout:10000}).catch(()=>null), ax.click()]); if(d2){ await d2.saveAs(S+'etall.xlsx'); console.log('xlsx',d2.suggestedFilename()); } }
 console.log(E.slice(0,5)); await b.close(); })();
