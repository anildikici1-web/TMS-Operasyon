const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:1000},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(4000);
 await pg.evaluate(()=>showTab('fat')); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 await f.click('#projNew2'); await f.waitForTimeout(800); await f.fill('#f_no','77777'); await f.press('#f_no','Tab'); await f.waitForTimeout(1500);
 const btn=f.locator('button',{hasText:'Excel ITP indir'}).first(); if(!(await btn.count())){ await f.evaluate(()=>{ const x=[...document.querySelectorAll('[data-tab]')].find(x=>/çıktı|indir|belge/i.test(x.textContent)); x&&x.click(); }); await pg.waitForTimeout(1500); }
 console.log('tabs', await f.evaluate(()=>[...document.querySelectorAll('[data-tab]')].map(x=>x.textContent.trim()).join('|')));
 const b2=f.locator('button',{hasText:'Excel ITP indir'}).first(); console.log('btn', await b2.count());
 if(await b2.count()){ const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:8000}).catch(()=>null), b2.click()]); await pg.waitForTimeout(1500); console.log('dl', !!dl, await f.evaluate(()=>{ const m=document.getElementById('dlMsg'); return m?m.innerText:''; })); }
 console.log('eksikler', await f.evaluate(()=>document.body.innerText.match(/\d+ ITP satırı[^\n]*/)?.[0]||'-'));
 console.log(E.slice(0,3)); await b.close(); })();
