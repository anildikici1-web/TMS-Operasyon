const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900},acceptDownloads:true}); const E=[]; pg.on('pageerror',e=>E.push(e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/TUNNEL|404/.test(m.text())) E.push('c:'+m.text()); });
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(7000);
 await pg.evaluate(()=>showTab('proses')); await pg.waitForTimeout(5000);
 const f=await (await pg.$('#f-proses')).contentFrame();
 for (const id of ['mek','vak']) { const r=await f.evaluate(id=>{ const r=Object.values(R).find(x=>x.form===id&&x.status==='done'); if(r){ CUR=r; render(); return r.id;} return null; },id);
   if(!r && id==='vak'){ await f.evaluate(()=>{ TAB='vak'; CUR=null; render(); }); await f.fill('#sq','251160'); await f.click('[data-act="find"]'); await f.click('[data-ut="dis"]'); await f.click('[data-act="create"]'); await pg.waitForTimeout(500);
     const n=await f.locator('[data-ans][data-v="ok"]').count(); for(let i=0;i<n;i++) await f.locator('[data-ans][data-v="ok"]').nth(i).click();
     const vi=f.locator('[data-val]'); for(let i=0;i<await vi.count();i++) await vi.nth(i).fill(String(10+i)); await pg.waitForTimeout(700); await f.click('[data-res="kabul"]'); await f.click('[data-act="done"]'); await pg.waitForTimeout(3000); }
   const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:15000}).catch(()=>null), f.click('[data-act="xlsx"]')]); if(dl){ await dl.saveAs('/tmp/claude-0/-home-claude/236bb9ef-c71a-5adc-b662-6718cfb4bd12/scratchpad/'+id+'.xlsx'); console.log('xlsx',dl.suggestedFilename()); } }
 console.log(E.slice(0,5)); await b.close(); })();
