const { chromium } = require('playwright'); const X='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/kal.xlsx';
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1500,height:950}}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('file:///home/claude/tmc/dist/TMS_Kalite_Merkezi.html'); await pg.waitForTimeout(1000);
 await pg.fill('#lu','adikici'); await pg.fill('#lp','1'); await pg.click('.lbtn'); await pg.waitForTimeout(4000);
 await pg.evaluate(()=>showTab('cal')); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 const cnt=()=>f.evaluate(()=>({rows:document.querySelectorAll('table.cgrid tbody tr').length, need:[...document.querySelectorAll('table.cgrid tbody tr')].filter(r=>/Kalibre edilmelidir/.test(r.textContent)).length}));
 console.log('start', JSON.stringify(await cnt()));
 // listeye geç
 const btns=await f.$$eval('button',bs=>bs.map(b=>b.id).filter(Boolean)); console.log(btns.filter(x=>/calImp/.test(x)).join(','));
 if(!btns.includes('calImportSup')){ await f.evaluate(()=>{ const t=[...document.querySelectorAll('button,a')].find(x=>/^Cihaz listesi$/.test(x.textContent.trim())); t&&t.click(); }); await pg.waitForTimeout(1000); }
 // önce supDate'leri silip yalnız tedarik al
 { const [fc0]=await Promise.all([pg.waitForEvent('filechooser'), f.locator('#calImport').first().click()]); await fc0.setFiles(X); await pg.waitForTimeout(4000); console.log('full', await f.$eval('#calMsg',m=>m.textContent)); }
 const [fc]=await Promise.all([pg.waitForEvent('filechooser'), f.locator('#calImportSup').first().click()]); await fc.setFiles(X); await pg.waitForTimeout(3000);
 console.log('msg', await f.$eval('#calMsg',m=>m.textContent)); console.log('after', JSON.stringify(await cnt()));
 console.log('cols', await f.evaluate(()=>[...document.querySelectorAll('table.cgrid thead th')].map(c=>c.textContent.trim()).join('|')));
 await f.evaluate(()=>{ const t=[...document.querySelectorAll('button,a')].find(x=>/^Cihaz listesi$/.test(x.textContent.trim())); t&&t.click(); }); await pg.waitForTimeout(1500);
 console.log('legend', await f.evaluate(()=>[...document.querySelectorAll('.clegend button')].map(x=>x.textContent).join('|')));
 await pg.screenshot({path:'/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/cal.png'});
 console.log(E.slice(0,3)); await b.close(); })();
