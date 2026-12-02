const { chromium } = require('playwright'); const SP='/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/';
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1400,height:1000},acceptDownloads:true}); const pg=await ctx.newPage(); const E=[]; pg.on('pageerror',e=>E.push(e.message));
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(2000); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(8000);
 await pg.evaluate(()=>showTab('fat')); await pg.waitForTimeout(6000);
 let f=await (await pg.$('iframe.on')).contentFrame();
 await f.click('#projNew2'); await f.waitForTimeout(800); await f.fill('#f_no','6782'); await f.press('#f_no','Tab'); await f.waitForTimeout(1500);
 await f.evaluate(async()=>{ const P=await window.__tmsFatProjects(); const p=P.find(x=>(x.pr||x.no)==='6782'); await window.__tmsPunchAdd({pr:'6782',pid:p.pid||p.id,text:'Conta eksik',dept:'Production'}); });
 await pg.evaluate(()=>showTab('punch')); await pg.waitForTimeout(6000);
 const g=await (await pg.$('iframe.on')).contentFrame();
 await g.locator('[data-pknote$="|new"]').first().click(); await pg.waitForTimeout(500);
 await g.fill('#pkn-t','Mehmet Bey ile görüşüldü, yeni conta sipariş edilecek'); await g.click('[data-pknx="ok"]'); await pg.waitForTimeout(3000);
 console.log('notes', await g.evaluate(()=>[...document.querySelectorAll('.pknotes')].map(x=>x.innerText.replace(/\s+/g,' ')).join(' / ')));
 const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:20000}).catch(()=>null), g.click('[data-pkxl="list"]')]); if(dl){ await dl.saveAs(SP+'pn.xlsx'); console.log('xlsx'); }
 // FAT tarafında kayıt
 await pg.evaluate(()=>showTab('fat')); await pg.waitForTimeout(3000); f=await (await pg.$('iframe.on')).contentFrame();
 console.log(E.slice(0,4)); await b.close(); })();
