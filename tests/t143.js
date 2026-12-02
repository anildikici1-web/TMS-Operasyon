const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:1000},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('etiket')); await pg.waitForTimeout(6000);
 const f=await (await pg.$('iframe.on')).contentFrame();
 const cbs=f.locator('[data-lsel]'); console.log('groups', await cbs.count());
 for(let i=0;i<Math.min(2,await cbs.count());i++){ await cbs.nth(i).check(); await pg.waitForTimeout(400); }
 console.log('btn', await f.evaluate(()=>{const x=document.getElementById('l-multix'); return x?x.textContent+' dis='+x.disabled:'yok';}));
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:15000}).catch(()=>null), f.click('#l-multix').then(()=>pg.waitForTimeout(3000))]);
 if(dl){ await dl.saveAs('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/etk.xlsx'); console.log('dl', dl.suggestedFilename()); } else console.log('no download', await f.evaluate(()=>[...document.querySelectorAll('.toast,#toast,.pkmsg')].map(x=>x.textContent).join('|')));
 console.log(E.slice(0,3)); await b.close(); })();
