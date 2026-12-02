const { chromium } = require('playwright'); const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:1000},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(4000);
 await pg.evaluate(()=>showTab('fat')); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 await f.click('#projNew2'); await f.waitForTimeout(800); await f.fill('#f_no','77777'); await f.press('#f_no','Tab'); await f.waitForTimeout(1500);
 await f.evaluate(()=>{ const d=document.querySelector('details[data-det="itpsv"]'); if(d) d.open=true; }); await pg.waitForTimeout(500);
 console.log('cb', await f.$$eval('[data-itpoff]',x=>x.map(c=>c.dataset.itpoff+':'+c.checked).join(',')));
 await f.evaluate(()=>{ const c=document.querySelector('[data-itpoff="tpia"]'); if(c&&!c.checked){ c.click(); } }); await pg.waitForTimeout(1000);
 const sel=f.locator('select[data-f="fatType"]'); console.log('ft sel', await sel.count()); if(await sel.count()){ await sel.first().selectOption('run1'); await pg.waitForTimeout(1200); }
 const b2=f.locator('button',{hasText:'Word FAT prosedürü indir'}).first();
 await b2.click(); await pg.waitForTimeout(800); const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:15000}).catch(()=>null), b2.click()]); if(dl){ await dl.saveAs(SP+'proc.docx'); console.log('ok'); } else console.log('nodl', await f.evaluate(()=>document.getElementById('dlMsg').innerText));
 console.log(E.slice(0,3)); await b.close(); })();
