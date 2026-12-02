const { chromium } = require('playwright');
const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1400,height:1000},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.click('#nav button[data-t="fat"]'); await pg.waitForTimeout(6000);
 let f=await (await pg.$('iframe.on')).contentFrame();
 await f.click('#projNew2'); await f.waitForTimeout(800); await f.fill('#f_no','77777'); await f.press('#f_no','Tab'); await f.waitForTimeout(1500);
 console.log(await f.evaluate(async()=>{ const P=await window.__tmsFatProjects(); const p=P[0]; return JSON.stringify(await window.__tmsPunchAdd({pr:p.pr||p.no,pid:p.pid||p.id,text:'FAT deneme',dept:'Production'})); }));
 await pg.waitForTimeout(1500); await pg.click('#nav button[data-t="punch"]'); await pg.waitForTimeout(5000);
 f=await (await pg.$('iframe.on')).contentFrame();
 const n=await f.$$eval('[data-pkdm]',x=>x.length); console.log('dm buttons',n);
 await f.click('[data-pkdm^="fat|"]'); await f.waitForTimeout(400);
 await f.check('.pkdlg [data-pedep="Purchasing"]'); await f.fill('.pkdlg [data-pedue="Purchasing"]','2026-11-30');
 await pg.screenshot({path:SP+'dm.png'}); await f.click('.pkdlg [data-pex="ok"]'); await f.waitForTimeout(1200);
 console.log(await f.$eval('[data-pkdm^="fat|"]',x=>x.closest('article').innerText.replace(/\n/g,' | ')));
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.click('text=Excel: listelenenler (fotolu)')]); if(dl){ await dl.saveAs(SP+'pk3.xlsx'); console.log('saved'); }
 console.log(E.slice(0,3)); await b.close(); })();
