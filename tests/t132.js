const { chromium } = require('playwright'); const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1600,height:950}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(4000);
 await pg.evaluate(()=>showTab('plan')); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 console.log('kpi', await f.evaluate(()=>[...document.querySelectorAll('#kpis .kpi')].map(x=>x.innerText.replace(/\s+/g,' ')).join(' | ')));
 const go=async t=>{ await f.evaluate(t=>{ const x=[...document.querySelectorAll('[data-tab],button,a')].find(x=>x.textContent.trim().toLowerCase().startsWith(t)); x&&x.click(); },t); await pg.waitForTimeout(1500); };
 await go('takip'); console.log('takip th', await f.evaluate(()=>[...document.querySelectorAll('thead th')].map(x=>x.textContent.trim()).slice(-3).join('|')), await f.$$eval('textarea[data-note]',x=>x.length));
 await go('tamamlananlar'); const n=await f.$$eval('[data-dhte]',x=>x.length); console.log('dhte', n);
 if(n){ const before=await f.$eval('[data-dhte]',x=>x.textContent); await f.evaluate(()=>document.querySelector('[data-dhte]').click()); await pg.waitForTimeout(800); console.log('toggle', before,'->', await f.$eval('[data-dhte]',x=>x.textContent));
   await f.fill('[data-dhnote]','deneme not'); await f.press('[data-dhnote]','Tab'); await pg.waitForTimeout(800); console.log('note', await f.$eval('[data-dhnote]',x=>x.value)); }
 console.log(E.slice(0,4)); await b.close(); })();
