const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1300,height:900}}); const E=[]; let cur='login'; const seen=new Set(); const push=x=>{ if(!seen.has(x)){ seen.add(x); console.log(x);} };
 pg.on('pageerror',e=>push(cur+' | PAGEERR | '+e.message)); pg.on('console',m=>{ if(m.type()==='error') push(cur+' | CONSOLE | '+m.text().slice(0,200)+' @'+(m.location().url||'').slice(0,40)); });
 pg.on('requestfailed',r=>push(cur+' | REQFAIL | '+r.url().slice(0,100)+' '+(r.failure()||{}).errorText)); pg.on('response',r=>{ if(r.status()>=400) push(cur+' | HTTP '+r.status()+' | '+r.url().slice(0,100)); });
 await pg.goto('http://127.0.0.1:8099/'); await pg.waitForTimeout(1500); await pg.fill('#u','adikici'); await pg.fill('#p','1'); await pg.click('button[type=submit]'); await pg.waitForTimeout(9000);
 const tabs=await pg.evaluate(()=>TABS.map(t=>t[0])); const subs=await pg.evaluate(()=>SUBS.map(t=>t[0]));
 const visit=async()=>{ await pg.waitForTimeout(2500);
   for (const f of pg.frames()) { if (f===pg.mainFrame()) continue; let vis=false; try{ vis=await f.evaluate(()=>!document.hidden && document.body && document.body.offsetHeight>0);}catch(e){} if(!vis) continue;
     const sels=['[data-tab]','button.tab','[data-f="tab"]','[data-view]','[data-v]','.seg button','[data-st]'];
     for (const s of sels) { const n=await f.locator(s).count(); for (let i=0;i<Math.min(n,8);i++){ const el=f.locator(s).nth(i); try{ if(await el.isVisible() && (await el.evaluate(e=>e.tagName))!=='SELECT' && (await el.evaluate(e=>e.tagName))!=='INPUT'){ const t=(await el.innerText()).slice(0,20); cur=cur.split(' > ')[0]+' > '+t; await el.click({timeout:800}); await pg.waitForTimeout(250);} }catch(e){} } } } };
 for (const t of tabs){ if(t==='ayar') continue; cur=t; await pg.evaluate(k=>showTab(k),t); console.log('# '+cur.split(' > ')[0]); await visit(); }
 for (const s of subs){ cur='ayar/'+s; await pg.evaluate(k=>showTab('ayar',k),s); console.log('# '+cur.split(' > ')[0]); await visit(); }
 const u=[...new Set(E)]; console.log(u.length+' unique'); console.log(u.join('\n')); await b.close(); })();
