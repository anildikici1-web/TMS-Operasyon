const { chromium } = require('playwright');
const S='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(10000);
 await pg.evaluate(()=>showTab('proses')); await pg.waitForTimeout(4000);
 let f=await (await pg.$('#f-proses')).contentFrame();
 const ax=await f.evaluate(()=>{ const u=UNITS.find(u=>/ISAOX/.test(u.mo)); return u&&u.sn; }); console.log('atex sn',ax);
 // DWE tab + VC serial -> blocked
 await f.click('[data-tab="dwe"]'); await f.fill('#sq','251160'); await f.click('[data-act="find"]'); await pg.waitForTimeout(500);
 console.log('dwe block:', await f.locator('text=Bu form bu cihaz için kullanılmıyor').count(), 'create btn', await f.locator('[data-act="create"]').count());
 // vak form
 const vs=await f.evaluate(()=>{ const u=UNITS.find(u=>/^V[CP]/.test(u.mo)&&!recsOf(u.k,'vak').length&&!/ISAOX/.test(u.mo)); return u&&u.sn; }); console.log('vak sn',vs);
 await f.click('[data-tab="vak"]'); await f.fill('#sq',vs); await f.click('[data-act="find"]'); await pg.waitForTimeout(500);
 const ex=f.locator('[data-rec]').first(); 
 if(await f.locator('[data-act="create"]').count()) await f.click('[data-act="create"]'); else await ex.click(); await pg.waitForTimeout(800);
 const vals={vak5:['16','23.8','18','23.89','0.5'],vak6:['525','522','5'],vak7:['R513A','6','0.5']};
 for(const [k,a] of Object.entries(vals)) for(let j=0;j<a.length;j++){ const l=f.locator('[data-val="'+k+'"][data-j="'+j+'"]'); if(await l.count()) await l.fill(a[j]); }
 const n=await f.locator('[data-ans][data-v="ok"]').count(); for(let i=0;i<n;i++) await f.locator('[data-ans][data-v="ok"]').nth(i).click();
 await f.locator('[data-ans][data-v="red"]').nth(1).click(); await f.locator('[data-ans][data-v="na"]').nth(2).click();
 await pg.waitForTimeout(800);
 await f.click('[data-res="kabul"]').catch(()=>{}); await f.click('[data-act="done"]').catch(()=>{}); await pg.waitForTimeout(3000);
 let [dl]=await Promise.all([pg.waitForEvent('download',{timeout:15000}).catch(()=>null), f.click('[data-act="xlsx"]')]); if(dl){ await dl.saveAs(S+'vak.xlsx'); console.log('xlsx',dl.suggestedFilename()); }
 await f.click('[data-act="back"]');
 // ATEX: elk tab
 if(ax){ await f.click('[data-tab="elk"]'); await f.fill('#sq',ax); await f.click('[data-act="find"]'); await pg.waitForTimeout(500);
   console.log('atex box', await f.locator('text=ATEX çeklistleri').count(), await f.locator('[data-fid]').count());
   await pg.screenshot({path:S+'atx1.png'});
   const c=f.locator('[data-fid="atxp"]'); if(await c.count()){ await c.click(); await pg.waitForTimeout(800);
     const n2=await f.locator('[data-ans][data-v="ok"]').count(); console.log('atxp items',n2); for(let i=0;i<n2;i++) await f.locator('[data-ans][data-v="ok"]').nth(i).click();
     await f.locator('[data-ans][data-v="red"]').nth(0).click(); await f.locator('[data-ans][data-v="na"]').nth(3).click(); await pg.waitForTimeout(600);
     [dl]=await Promise.all([pg.waitForEvent('download',{timeout:15000}).catch(()=>null), f.click('[data-act="xlsx"]')]); if(dl){ await dl.saveAs(S+'atxp.xlsx'); console.log('xlsx',dl.suggestedFilename()); } } }
 console.log(E.slice(0,5)); await b.close(); })();
