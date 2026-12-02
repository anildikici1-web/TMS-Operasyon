const { chromium } = require('playwright'); const X='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/kal.xlsx', SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:950},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(4000);
 await pg.evaluate(()=>showTab('cal')); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 { const [fc0]=await Promise.all([pg.waitForEvent('filechooser'), f.locator('#calImport').first().click()]); await fc0.setFiles(X); await pg.waitForTimeout(4000); }
 const tab=async t=>{ await f.evaluate(t=>{ const x=[...document.querySelectorAll('button,a')].find(x=>x.textContent.trim()===t); x&&x.click(); },t); await pg.waitForTimeout(1200); };
 await tab('Cihaz listesi');
 console.log('dupbanner', await f.evaluate(()=>{ const a=[...document.querySelectorAll('.alert.bad')].map(x=>x.textContent.slice(0,160)); return a.join(' | '); }));
 // yeni cihaz + kopyala
 await f.click('#calNew'); await pg.waitForTimeout(1200);
 const opts=await f.$$eval('select[data-calcopy] option',o=>o.length); console.log('copy opts', opts);
 await f.selectOption('select[data-calcopy]', {index:1}); await pg.waitForTimeout(1200);
 console.log('after copy', await f.evaluate(()=>['name','brand','model','calNo','serial'].map(k=>{ const e=document.querySelector(`[data-cal="${k}"]`); return k+'='+(e?e.value:'?'); }).join(' ')));
 // aynı kalibrasyon no yaz -> uyarı
 const first=await f.evaluate(()=>[...document.querySelectorAll('table.cgrid tbody tr td.mono, table.cgrid tbody tr td')].map(x=>x.textContent).find(t=>/^0186K-/.test(t)));
 await f.fill('[data-cal="calNo"]', first||'0186K-0526-00264'); await pg.waitForTimeout(1500);
 console.log('dup', await f.evaluate(()=>{ const a=document.querySelector('.caled .alert.bad'); return a?a.textContent.slice(0,140):'none'; }));
 console.log('undo btn', await f.evaluate(()=>{ const b=document.querySelector('[data-calrevert]'); return b?b.textContent:'none'; }));
 await f.evaluate(()=>document.querySelector('[data-calrevert]').click()); await pg.waitForTimeout(1000);
 console.log('after undo calNo=', await f.evaluate(()=>document.querySelector('[data-cal="calNo"]').value));
 // seçip etiket pdf
 await f.evaluate(()=>{ const cb=[...document.querySelectorAll('table.cgrid tbody tr input[type=checkbox]')]; cb[0].click(); cb[2].click(); cb[4].click(); }); await pg.waitForTimeout(800);
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), f.evaluate(()=>document.querySelector('#calLblPdf').click())]); if(dl){ await dl.saveAs(SP+'lbl.pdf'); console.log('lbl pdf ok'); } else console.log('no dl', await f.$eval('#calMsg',m=>m.textContent));
 await f.evaluate(()=>document.querySelector('[data-callbl="siparis"]').click()); await pg.waitForTimeout(800); console.log('msg', await f.$eval('#calMsg',m=>m.textContent));
 await tab('Zimmet'); console.log('zim', await f.evaluate(()=>document.querySelector('.rechead')?document.body.innerText.match(/\d+ kişi · \d+ zimmetli cihaz · \d+ zimmetsiz/)?.[0]:'none'));
 await pg.screenshot({path:SP+'zim.png'});
 console.log(E.slice(0,4)); await b.close(); })();
