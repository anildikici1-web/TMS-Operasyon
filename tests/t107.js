const { chromium } = require('playwright');
const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1400,height:1000},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(6000);
 await pg.click('#nav button[data-t="fat"]'); await pg.waitForTimeout(6000);
 { const k=await (await pg.$('iframe.on')).contentFrame(); await k.click('#projNew2'); await k.waitForTimeout(800); await k.fill('#f_no','77777'); await k.press('#f_no','Tab'); await k.waitForTimeout(1500); }
 await pg.click('#nav button[data-t="punch"]'); await pg.waitForTimeout(5000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 const pr=await f.evaluate(()=>{ const u=unitsAll()[0]; UI.__pka.pr=String(u.pr).trim(); UI.__pk.st='new'; render(); return UI.__pka.pr; }); await f.waitForTimeout(800); console.log('pr',pr);
 await f.click('[data-pkadep="Design"]'); await f.waitForTimeout(200);
 const di=await f.$$('[data-pkadue]'); console.log('due inputs',di.length);
 await f.fill('[data-pkadue="Design"]','2026-11-25'); await f.dispatchEvent('[data-pkadue="Design"]','change');
 await f.fill('#pka-tx','Çoklu birim deneme'); await pg.screenshot({path:SP+'pkadd.png'}); await f.click('#pka-add'); await f.waitForTimeout(2500);
 
 await f.evaluate(()=>{ UI.__pk.st='open'; render(); }); await f.waitForTimeout(800);
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.click('text=Excel: listelenenler (fotolu)')]); if(dl){ await dl.saveAs(SP+'pk2.xlsx'); console.log('saved'); }

 const html=await f.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/Excel/i.test(b.textContent)).map(b=>b.outerHTML.slice(0,120)).join('\n')); console.log(html);
 console.log(E.slice(0,3)); await b.close(); })();
