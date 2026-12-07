const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1500,height:900},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 await pg.evaluate(()=>showTab('etiket')); await pg.waitForTimeout(4000);
 const f=await (await pg.$('#f-plan')).contentFrame();
 const n=await f.locator('[data-lopen]').count(); console.log('rows',n);
 // find a group with >1 serial
 await f.locator('[data-lopen]').first().click(); await pg.waitForTimeout(1500);
 console.log('btns', await f.locator('[data-lxls]').count(), await f.locator('[data-lgxls]').count());
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:8000}).catch(()=>null), f.locator('[data-lxls]').first().click()]);
 if(dl){ await dl.saveAs(S+'/e1.xlsx'); console.log('dl',dl.suggestedFilename()); }
 if(await f.locator('[data-lgxls]').count()){ const [d2]=await Promise.all([pg.waitForEvent('download',{timeout:8000}).catch(()=>null), f.locator('[data-lgxls]').first().click()]); if(d2){await d2.saveAs(S+'/e2.xlsx'); console.log('dl2',d2.suggestedFilename());} }
 await pg.screenshot({path:S+'/etk.png'});
 console.log('ERR',E.slice(0,5)); await b.close(); })();
